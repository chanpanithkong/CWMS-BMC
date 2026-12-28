"""M08 Quality and collection."""
from typing import Any, Optional
import uuid

from fastapi import Depends
from pydantic import Field
from sqlalchemy import Select, select

from app.api.v1.intake import add_key_event, photos
from app.api.v1.production import add_stage, my_stage_ids
from app.core.context import Ctx, need
from app.core.exceptions import AppException, conflict, forbidden, not_found, unprocessable
from app.core.states import move
from app.models.auth import User
from app.models.crm import Custodian, Customer, Vehicle
from app.models.custody import ZONES, Check, Handover, Incident, Inspection, KeyCustody, Photo, Rework
from app.models.finance import Invoice
from app.models.operations import Job, Stage
from app.models.people import Assignment
from app.schemas.common import ok
from app.services.outbox import queue_message
from app.services.policy import branch_number
from app.services.resource import Body, Edit, Resource, Version, edits, must_be, other_person, vehicle_name

ZONE = "^(" + "|".join(ZONES) + ")$"


# ------------------------------------------------------------------------------------------------ checks
class Result(Body):
    key: str
    passed: bool
    note: Optional[str] = Field(None, max_length=300)
    zone: Optional[str] = Field(None, pattern=ZONE)


class CheckIn(Body):
    job_id: uuid.UUID
    stage_id: Optional[uuid.UUID] = None
    results: list[Result] = Field(..., min_length=1, max_length=200)


async def _my(ctx: Ctx, stmt: Select) -> Select:
    return stmt.where(Check.job_id.in_(select(Stage.job_id).where(Stage.id.in_(my_stage_ids(ctx))))) if ctx.floor_only else stmt


checks = Resource("checks", Check, "Check", "qac", search=("status",), search_in={"job_id": (Job, ("doc_no",))}, order="-checked_at", dated="checked_at", limit=_my)


async def template(ctx: Ctx, job_id: uuid.UUID) -> list[dict[str, Any]]:
    """The points of every service that was really done, as they were sold (FR-061)."""
    out = []
    for s in await ctx.all(select(Stage).where(Stage.job_id == job_id, Stage.is_rework.is_(False), Stage.status != "cancelled").order_by(Stage.sequence_no)):
        out += [{"key": f"{s.sequence_no}:{c['key']}", "label": c["label"], "label_km": c.get("label_km") or c["label"], "mandatory": bool(c.get("mandatory")), "stage_id": str(s.id),
                 "service": s.snapshot["name_en"], "service_km": s.snapshot["name_km"], "revision": s.snapshot["revision"]} for c in s.checklist]
    return out


async def last_check(ctx: Ctx, job_id: uuid.UUID) -> Optional[Check]:
    return await ctx.one(select(Check).where(Check.job_id == job_id).order_by(Check.checked_at.desc(), Check.created_at.desc()))


@checks.router.get("/template/{job_id}", summary="What has to be checked on this job, and what the last check found")
async def check_template(job_id: uuid.UUID, ctx: Ctx = Depends(need("qac", "view"))):
    await ctx.get(Job, job_id, "Job")
    last = await last_check(ctx, job_id)
    found = {r["key"]: r for r in last.results} if last else {}
    return ok([{**p, "last": found.get(p["key"], {}).get("passed"), "note": found.get(p["key"], {}).get("note")} for p in await template(ctx, job_id)])


checks.reads("API-QAC-001/002/005")


@checks.command("record", "API-QAC-004")
async def record_check(ctx: Ctx, body: CheckIn):
    """Check the finished work. After a correction only the failed points are needed; the others keep their result."""
    job = await ctx.get(Job, body.job_id, "Job", lock=True)
    must_be(job, "checking", "rework")
    points = {p["key"]: p for p in await template(ctx, job.id)}
    given = {r.key: r for r in body.results}
    if set(given) - set(points):
        raise unprocessable("ERR_VALIDATION_FAILED", "Unknown point: " + ", ".join(sorted(set(given) - set(points))))
    last = await last_check(ctx, job.id)
    earlier = {r["key"]: r for r in last.results if r["passed"]} if last else {}
    results, missing = [], []
    for key, p in points.items():
        r = given.get(key)
        if r:
            results.append({"key": key, "label": p["label"], "label_km": p["label_km"], "mandatory": p["mandatory"], "passed": r.passed, "note": r.note, "zone": r.zone, "stage_id": p["stage_id"]})
        elif key in earlier:
            results.append({**earlier[key], "carried": True})
        elif p["mandatory"]:
            missing.append(p["label"])
    if missing:
        raise unprocessable("CHECKLIST_INCOMPLETE", "Not checked: " + ", ".join(missing), "មិនទាន់ត្រួតពិនិត្យ៖ " + ", ".join(p["label_km"] for p in points.values() if p["label"] in missing), {"missing": missing})
    passed = all(r["passed"] for r in results if r["mandatory"])
    row = await ctx.add(Check(branch_id=job.branch_id, job_id=job.id, stage_id=body.stage_id, template_revision=max([p["revision"] for p in points.values()], default=1), results=results,
                              reviewer_id=ctx.user.id, checked_at=ctx.now, passed=passed, status="passed" if passed else "failed"))
    await checks.log(ctx, "RECORD", row, new={"passed": passed, "failed": [r["label"] for r in results if not r["passed"]]})
    return row


async def _open_reworks(ctx: Ctx, job_id: uuid.UUID) -> list[Rework]:
    return await ctx.all(select(Rework).where(Rework.job_id == job_id, Rework.status == "open"))


@checks.action("approve", "API-QAC-003")
async def approve_check(ctx: Ctx, row: Check):
    """Release the work as good. For premium services somebody who did not work on it has to do this (FR-062)."""
    if ctx.floor_only:
        raise forbidden("The final approval needs an inspector, a lead or a manager")
    job = await ctx.get(Job, row.job_id, "Job", lock=True)
    must_be(row, "passed")
    latest = await last_check(ctx, job.id)
    if latest.id != row.id:
        raise conflict("INVALID_STATE", "There is a newer check of this job", "មានការត្រួតពិនិត្យថ្មីជាងនេះសម្រាប់ការងារនេះ")
    if await _open_reworks(ctx, job.id):
        raise unprocessable("QC_REQUIRED", "A correction is still open", "នៅមានការកែតម្រូវមិនទាន់បិទ")
    must_be(job, "checking")
    done = await ctx.all(select(Stage).where(Stage.job_id == job.id, Stage.status != "cancelled"))
    if any(s.snapshot.get("premium_review") for s in done):
        workers = {a.user_id for a in await ctx.all(select(Assignment).where(Assignment.stage_id.in_([s.id for s in done]), Assignment.status != "planned"))}
        if ctx.user.id in workers:
            raise AppException(403, "INDEPENDENT_REVIEW", "You worked on this vehicle. Somebody else has to approve premium work.", "អ្នកបានធ្វើការលើរថយន្តនេះ។ ត្រូវឱ្យអ្នកផ្សេងអនុម័ត។")
    move(job, "ready")
    job.finished_at = ctx.now
    ctx.touch(job)
    row.approved_by = ctx.user.id
    await checks.change(ctx, row, {"status": "approved"}, "APPROVE")
    await _prepare_handover(ctx, job)
    customer, vehicle = await ctx.db.get(Customer, job.customer_id), await ctx.db.get(Vehicle, job.vehicle_id)
    await queue_message(ctx.db, branch_id=job.branch_id, customer=customer, event_ref=f"ready:{job.id}", payload_ref=f"jobs/{job.id}", now=ctx.now,
                        en=f"{vehicle_name(vehicle)} is ready for collection at {ctx.branch.name_en}. Reference {job.doc_no}.",
                        km=f"{vehicle_name(vehicle)} រួចរាល់សម្រាប់ការមកយកនៅ {ctx.branch.name_km or ctx.branch.name_en}។ លេខយោង {job.doc_no}។")
    return row


# ------------------------------------------------------------------------------------------------ reworks
class ReworkIn(Body):
    check_id: uuid.UUID
    reason: str = Field(..., min_length=3, max_length=500)
    owner_id: Optional[uuid.UUID] = None
    minutes: int = Field(15, ge=5, le=1440)


reworks = Resource("reworks", Rework, "Correction", "qac", search=("doc_no", "reason"), search_in={"job_id": (Job, ("doc_no",))}, order="-opened_at", dated="opened_at")
reworks.reads("API-QAC-006/007/010")


@reworks.command("open", "API-QAC-009")
async def open_rework(ctx: Ctx, body: ReworkIn):
    """Correct what the check found, without a charge for the customer (FR-063). One correction per check."""
    check = await ctx.get(Check, body.check_id, "Check", lock=True)
    have = await ctx.one(select(Rework).where(Rework.check_id == check.id))
    if have:
        return have
    must_be(check, "failed")
    job = await ctx.get(Job, check.job_id, "Job", lock=True)
    must_be(job, "checking", "rework")
    if body.owner_id and not await ctx.db.get(User, body.owner_id):
        raise not_found("User")
    bad = next(r for r in check.results if not r["passed"] and r["mandatory"])
    source = await ctx.db.get(Stage, uuid.UUID(bad["stage_id"]))
    last = await ctx.one(select(Stage).where(Stage.job_id == job.id).order_by(Stage.sequence_no.desc()))
    copy = {**source.snapshot, "name_en": f"Correction: {source.snapshot['name_en']}", "name_km": f"កែតម្រូវ៖ {source.snapshot['name_km']}", "duration_min": body.minutes, "equipment_kind": None, "wait_min": 0,
            "checklist": [{"key": r["key"].replace(":", "_"), "label": r["label"], "label_km": r["label_km"], "mandatory": True} for r in check.results if not r["passed"]]}
    copy.pop("stopped_early", None)
    stage = await add_stage(ctx, job, copy, source.snapshot.get("class_code", ""), last.sequence_no + 1, None, rework=True, minutes=body.minutes)
    row = await ctx.add(Rework(branch_id=job.branch_id, job_id=job.id, check_id=check.id, stage_id=stage.id, reason=body.reason, owner_id=body.owner_id or job.lead_id, opened_at=ctx.now, status="open",
                               doc_no=await branch_number(ctx.db, ctx.branch, "RWK", ctx.now)))
    if job.status == "checking":
        move(job, "rework")
        ctx.touch(job)
    await reworks.log(ctx, "OPEN", row, new={"failed": [c["label"] for c in copy["checklist"]]}, reason=body.reason)
    return row


@reworks.action("close", "API-QAC-008")
async def close_rework(ctx: Ctx, row: Rework):
    """Close it with a new check that passed (FR-064)."""
    must_be(row, "open")
    stage = await ctx.db.get(Stage, row.stage_id)
    if stage.status != "completed":
        raise conflict("STAGES_OPEN", "The corrective work is not finished", "ការងារកែតម្រូវមិនទាន់ចប់ទេ")
    check = await last_check(ctx, row.job_id)
    if check.id == row.check_id or not check.passed or check.checked_at < stage.ended_at:
        raise unprocessable("QC_REQUIRED", "Check the work again first. Only a passed check closes the correction.", "សូមត្រួតពិនិត្យការងារម្តងទៀតជាមុនសិន។ មានតែលទ្ធផលជាប់ទេដែលបិទការកែតម្រូវបាន។")
    move(row, "closed")
    row.closed_at, row.recheck_id = ctx.now, check.id
    ctx.touch(row)
    await ctx.db.flush()
    job = await ctx.get(Job, row.job_id, "Job", lock=True)
    if not await _open_reworks(ctx, job.id):
        move(job, "checking")
        ctx.touch(job)
    await reworks.log(ctx, "CLOSE", row, new={"recheck": str(check.id)})
    return row


# ------------------------------------------------------------------------------------------------ handovers
class HandoverIn(Body):
    job_id: uuid.UUID
    custodian_id: uuid.UUID
    collector_ref: str = Field(..., min_length=1, max_length=150)


class HandoverEdit(Edit):
    custodian_id: Optional[uuid.UUID] = None
    collector_ref: Optional[str] = Field(None, min_length=1, max_length=150)


class VerifyCollector(Version):
    verification_ref: str = Field(..., min_length=3, max_length=200)
    custodian_id: Optional[uuid.UUID] = None  # another authorized person came
    collector_ref: Optional[str] = Field(None, min_length=1, max_length=150)


class Release(Version):
    exception_reason: Optional[str] = Field(None, min_length=5, max_length=500)


async def unpaid(ctx: Ctx, job_id: uuid.UUID) -> Optional[str]:
    """None when the invoice is settled or covered by valid fleet authority (FR-069), otherwise what is missing."""
    from app.api.v1.fleet import verify_fleet_release

    invoice = await ctx.one(select(Invoice).where(Invoice.job_id == job_id, Invoice.status != "voided"))
    if invoice is None or invoice.status == "draft":
        return "There is no invoice"
    if invoice.balance <= 0:
        return None
    if await verify_fleet_release(ctx, invoice):
        return None
    return f"{invoice.currency} {invoice.balance:,.2f} is open on {invoice.doc_no}"


async def _gates(ctx: Ctx, row: Handover, out: dict) -> None:
    job = await ctx.db.get(Job, row.job_id)
    visit = await ctx.db.get(Inspection, job.inspection_id)
    key = await ctx.one(select(KeyCustody).where(KeyCustody.inspection_id == visit.id))
    out |= {"payment_open": await unpaid(ctx, job.id), "quality": job.status in ("ready", "collected"), "key": {"tag": key.tag, "holder": key.holder_ref} if key else None,
            "belongings": visit.belongings, "condition_map": visit.condition_map, "job_status": job.status}


handovers = Resource("handovers", Handover, "Collection", "qac", search=("doc_no", "collector_ref"), search_in={"job_id": (Job, ("doc_no",))}, detail=_gates)


@handovers.router.get("/collectors/{job_id}", summary="Who may take this vehicle")
async def collectors(job_id: uuid.UUID, ctx: Ctx = Depends(need("qac", "view"))):
    job = await ctx.get(Job, job_id, "Job")
    rows = (await ctx.db.execute(select(Custodian, Customer).join(Customer, Customer.id == Custodian.customer_id).where(Custodian.vehicle_id == job.vehicle_id, Custodian.status == "assigned"))).all()
    return ok([{"id": str(c.id), "name": p.name, "authority": c.authority, "valid": _valid(ctx, c, job)} for c, p in rows])


handovers.reads("API-QAC-011/013/017")


def _valid(ctx: Ctx, c: Optional[Custodian], job: Job) -> bool:
    return c is not None and c.vehicle_id == job.vehicle_id and c.status == "assigned" and c.authority in ("owner", "collector") and (c.valid_until is None or c.valid_until > ctx.now)


async def _may_collect(ctx: Ctx, custodian_id: uuid.UUID, job: Job) -> None:
    if not _valid(ctx, await ctx.db.get(Custodian, custodian_id, populate_existing=True), job):  # FR-013/014: also a right that ended today
        raise AppException(403, "NOT_AUTHORIZED_COLLECTOR", "This person may not take the vehicle", "បុគ្គលនេះមិនមានសិទ្ធិយករថយន្តទេ")


async def _prepare_handover(ctx: Ctx, job: Job) -> None:
    """The collection desk finds the collection prepared for the owner; another person can be chosen when the collector is verified."""
    if await ctx.one(select(Handover).where(Handover.job_id == job.id)):
        return
    people = [c for c in await ctx.all(select(Custodian).where(Custodian.vehicle_id == job.vehicle_id, Custodian.status == "assigned")) if _valid(ctx, c, job)]
    first = min(people, key=lambda c: (c.customer_id != job.customer_id, c.authority != "owner", c.created_at), default=None)
    if first:
        name = (await ctx.db.get(Customer, first.customer_id)).name
        await ctx.add(Handover(job_id=job.id, custodian_id=first.id, collector_ref=name, branch_id=job.branch_id, status="draft", doc_no=await branch_number(ctx.db, ctx.branch, "HND", ctx.now)))


@handovers.create("API-QAC-012")
async def create_handover(ctx: Ctx, body: HandoverIn):
    """Prepare the collection."""
    job = await ctx.get(Job, body.job_id, "Job", lock=True)
    have = await ctx.one(select(Handover).where(Handover.job_id == job.id))
    if have:
        return have
    if job.status != "ready":
        raise unprocessable("QC_REQUIRED", "The quality check of this job is not approved", "ការត្រួតពិនិត្យគុណភាពនៃការងារនេះមិនទាន់បានអនុម័តទេ")
    await _may_collect(ctx, body.custodian_id, job)
    row = await ctx.add(Handover(**body.model_dump(), branch_id=job.branch_id, status="draft", doc_no=await branch_number(ctx.db, ctx.branch, "HND", ctx.now)))
    await handovers.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@handovers.edit("API-QAC-014")
async def edit_handover(ctx: Ctx, row: Handover, body: HandoverEdit):
    """Another person comes."""
    must_be(row, "draft", "verified")
    values = {k: v for k, v in edits(body).items() if v}
    if "custodian_id" in values:
        await _may_collect(ctx, values["custodian_id"], await ctx.db.get(Job, row.job_id))
    await handovers.change(ctx, row, values)
    if row.status == "verified" and values:  # what was verified was the other person
        row.status, row.verification_ref = "draft", None
    return row


@handovers.action("verify", "API-QAC-015")
async def verify_handover(ctx: Ctx, row: Handover, body: VerifyCollector):
    """Compare the person with the proof."""
    must_be(row, "draft")
    await _may_collect(ctx, body.custodian_id or row.custodian_id, await ctx.db.get(Job, row.job_id))
    values = {k: v for k, v in body.model_dump(exclude={"row_version"}).items() if v}
    return await handovers.change(ctx, row, {"status": "verified", **values}, "VERIFY")


@handovers.action("release", "API-QAC-016")
async def release_handover(ctx: Ctx, row: Handover, body: Release):
    """Give the vehicle and the key back, once. Person, quality and payment are checked together at this moment (FR-065, FR-066)."""
    if row.status == "released":
        return row
    must_be(row, "verified")
    job = await ctx.get(Job, row.job_id, "Job", lock=True)
    if job.status != "ready":
        raise unprocessable("QC_REQUIRED", "The quality check of this job is not approved", "ការត្រួតពិនិត្យគុណភាពនៃការងារនេះមិនទាន់បានអនុម័តទេ")
    await _may_collect(ctx, row.custodian_id, job)
    owing = await unpaid(ctx, job.id)
    if owing:
        if not body.exception_reason:
            raise conflict("PAYMENT_PENDING", f"{owing}. A manager can allow an exception.", "ការទូទាត់មិនទាន់ចប់។ អ្នកគ្រប់គ្រងអាចអនុញ្ញាតករណីលើកលែង។", {"open": owing})
        if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER"):
            raise forbidden("Only the branch manager can release a vehicle that is not paid")
        other_person(row.updated_by, ctx, "this exception")  # not the person who verified the collector
        row.approved_by, row.exception_reason = ctx.user.id, body.exception_reason
        await ctx.review("unpaid_release", f"{job.doc_no} was released unpaid: {owing}", "jobs", job.id, row.branch_id, f"/bil/workspace?job={job.id}")
    visit = await ctx.get(Inspection, job.inspection_id, "Inspection", lock=True)
    held = await ctx.one(select(KeyCustody).where(KeyCustody.inspection_id == visit.id).with_for_update())
    if held:
        row.key_event_id = (await add_key_event(ctx, visit, "return", row.collector_ref, held.tag, held, f"Collection {row.doc_no}")).id
    move(row, "released")
    row.released_at = ctx.now
    ctx.touch(row)
    move(job, "collected")
    ctx.touch(job)
    await handovers.log(ctx, "RELEASE", row, new={"collector": row.collector_ref, "key": held.tag if held else None, "open": owing}, reason=body.exception_reason)
    return row


# ------------------------------------------------------------------------------------------------ incidents
class IncidentIn(Body):
    job_id: uuid.UUID
    zone: str = Field(..., pattern=ZONE)
    description: str = Field(..., min_length=5, max_length=1000)
    evidence_refs: list[uuid.UUID] = Field(default_factory=list, max_length=20)
    owner_id: Optional[uuid.UUID] = None


class Resolve(Version):
    decision: str = Field(..., min_length=5, max_length=1000)
    release_hold: bool = True


async def _evidence(ctx: Ctx, row: Incident, out: dict) -> None:
    """FR-067: the record of the same zone at intake, with its time."""
    visit = await ctx.db.get(Inspection, (await ctx.db.get(Job, row.job_id)).inspection_id)
    out["intake"] = {"inspection_id": str(visit.id), "doc_no": visit.doc_no, "recorded_at": visit.created_at.isoformat(), "marks": visit.condition_map.get(row.zone, []), "acknowledged_by": visit.acknowledged_by,
                     "photos": await photos.present(ctx, await ctx.all(select(Photo).where(Photo.inspection_id == visit.id, Photo.zone == row.zone)))}


incidents = Resource("incidents", Incident, "Incident", "qac", search=("doc_no", "description", "zone"), search_in={"job_id": (Job, ("doc_no",))}, detail=_evidence)
incidents.reads("API-QAC-018/019/022")


@incidents.command("open", "API-QAC-021")
async def open_incident(ctx: Ctx, body: IncidentIn):
    """The customer reports damage or a loss. All photos of the visit are kept until this is solved (FR-068)."""
    job = await ctx.get(Job, body.job_id, "Job")
    known = {p.id for p in await ctx.all(select(Photo).where(Photo.id.in_(body.evidence_refs), Photo.inspection_id == job.inspection_id))} if body.evidence_refs else set()
    if set(body.evidence_refs) - known:
        raise unprocessable("OTHER_VISIT", "One of the photos belongs to another visit", "រូបថតមួយជារបស់ការមកផ្សេង")
    row = await ctx.add(Incident(branch_id=job.branch_id, job_id=job.id, zone=body.zone, description=body.description, evidence_refs=[str(x) for x in body.evidence_refs],
                                 owner_id=body.owner_id or job.lead_id, hold=True, status="open", doc_no=await branch_number(ctx.db, ctx.branch, "INC", ctx.now)))
    await ctx.review("incident", f"{row.doc_no}: {body.description[:120]}", "incidents", row.id, row.branch_id, f"/qac/incidents?id={row.id}")
    await incidents.log(ctx, "OPEN", row, new={"zone": body.zone})
    return row


@incidents.action("resolve", "API-QAC-020")
async def resolve_incident(ctx: Ctx, row: Incident, body: Resolve):
    """Write down the decision."""
    must_be(row, "open")
    if ctx.floor_only:
        raise forbidden("An inspector, a lead or a manager decides about incidents")
    return await incidents.change(ctx, row, {"status": "resolved", "decision": body.decision, "hold": not body.release_hold}, "RESOLVE", body.decision[:300])


routers = [checks.router, reworks.router, handovers.router, incidents.router]
