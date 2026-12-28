"""M07 Wash and detailing operations."""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Optional
import uuid

from fastapi import Depends
from pydantic import Field
from sqlalchemy import Select, select

from app.api.v1.bkg import claims_of, deposits
from app.api.v1.intake import accept_exactly, estimates, new_estimate
from app.core.context import Ctx, need
from app.core.exceptions import conflict, not_found, unprocessable
from app.core.states import move
from app.models.auth import User
from app.models.catalogue import Service
from app.models.crm import Customer, Vehicle
from app.models.custody import Estimate, Inspection, KeyCustody
from app.models.finance import Invoice
from app.models.operations import Allocation, Change, Job, Stage, StageEvent, Ticket
from app.models.people import Assignment
from app.models.platform import Grant
from app.models.stock import Product, Standard
from app.schemas.common import ok
from app.services.policy import branch_number, rule
from app.services.pricing import Item, Items, loaded, make_scope, price_scope, stored, totals
from app.services.resource import Body, Edit, Reason, Resource, Version, dump, edits, must_be, other_person, vehicle_name
from app.services.schedule import ACTIVE, Calendar, busy, claim, leave, occupy, promise, release

LIVE = ("open", "active", "checking", "rework")


def my_stage_ids(ctx: Ctx) -> Select:
    return select(Assignment.stage_id).where(Assignment.user_id == ctx.user.id, Assignment.status != "planned")


async def _my_jobs(ctx: Ctx, stmt: Select) -> Select:
    return stmt.where(Job.id.in_(select(Stage.job_id).where(Stage.id.in_(my_stage_ids(ctx))))) if ctx.floor_only else stmt


async def _my_stages(ctx: Ctx, stmt: Select) -> Select:
    return stmt.where(Stage.id.in_(my_stage_ids(ctx))) if ctx.floor_only else stmt


# ------------------------------------------------------------------------------------------------ minutes
def active_minutes(events: list[StageEvent], now: datetime) -> tuple[float, float]:
    """FR-058: minutes of work and minutes of pause, from the events only. A correction replaces the time of the event it names."""
    fixed = {e.corrects_id: datetime.fromisoformat(e.evidence["event_at"]) for e in sorted(events, key=lambda e: e.created_at) if e.kind == "correction" and e.evidence.get("event_at")}
    work = pause = 0.0
    state, since = None, None
    for e in sorted((e for e in events if e.kind in ("start", "pause", "resume", "complete", "stop")), key=lambda e: (fixed.get(e.id, e.event_at), e.created_at)):
        at = fixed.get(e.id, e.event_at)
        if state == "work":
            work += (at - since).total_seconds() / 60
        elif state == "pause":
            pause += (at - since).total_seconds() / 60
        state, since = {"start": "work", "resume": "work", "pause": "pause"}.get(e.kind), at
    if state:
        extra = (now - since).total_seconds() / 60
        work, pause = (work + extra, pause) if state == "work" else (work, pause + extra)
    return round(work, 1), round(pause, 1)


async def events_of(ctx: Ctx, stage_ids: list[uuid.UUID]) -> dict[uuid.UUID, list[StageEvent]]:
    out: dict[uuid.UUID, list[StageEvent]] = {i: [] for i in stage_ids}
    for e in await ctx.all(select(StageEvent).where(StageEvent.stage_id.in_(stage_ids)).order_by(StageEvent.event_at)) if stage_ids else []:
        out[e.stage_id].append(e)
    return out


async def log_event(ctx: Ctx, stage: Stage, kind: str, reason: Optional[str] = None, evidence: Optional[dict[str, Any]] = None, corrects: Optional[uuid.UUID] = None) -> StageEvent:
    return await ctx.add(StageEvent(branch_id=stage.branch_id, stage_id=stage.id, actor_id=ctx.user.id, kind=kind, event_at=ctx.now, reason=reason, evidence=evidence or {}, corrects_id=corrects))


# ------------------------------------------------------------------------------------------------ jobs
class OpenJob(Body):
    inspection_id: uuid.UUID
    lead_id: Optional[uuid.UUID] = None


class StartJob(Version):
    key_exception: Optional[str] = Field(None, min_length=5, max_length=300)


async def _job_view(ctx: Ctx, rows, out):
    ids = [r.id for r in rows]
    stages = await ctx.all(select(Stage).where(Stage.job_id.in_(ids)).order_by(Stage.sequence_no)) if ids else []
    for r, o in zip(rows, out):
        mine = [s for s in stages if s.job_id == r.id and s.status != "cancelled"]
        o["progress"] = f"{sum(s.status == 'completed' for s in mine)}/{len(mine)}"
        o["overdue"] = r.status in LIVE and r.promised_at < ctx.now


async def _job_detail(ctx: Ctx, row: Job, out: dict) -> None:
    out["stages"] = await stages.present(ctx, await ctx.all(select(Stage).where(Stage.job_id == row.id).order_by(Stage.sequence_no)))
    out["changes"] = await changes.present(ctx, await ctx.all(select(Change).where(Change.job_id == row.id).order_by(Change.created_at)))
    visit = await ctx.db.get(Inspection, row.inspection_id)
    out["condition_map"], out["belongings"] = visit.condition_map, visit.belongings
    key = await ctx.one(select(KeyCustody).where(KeyCustody.inspection_id == visit.id))
    out["key"] = {"tag": key.tag, "holder": key.holder_ref} if key else None
    if not ctx.floor_only:
        out["estimate"] = await estimates.show(ctx, await ctx.db.get(Estimate, row.estimate_id))


jobs = Resource("jobs", Job, "Job", "job", search=("doc_no",), search_in={"customer_id": (Customer, ("name", "phone")), "vehicle_id": (Vehicle, ("plate", "normalized_plate", "temporary_ref"))},
                order="-opened_at", dated="opened_at", extra=_job_view, detail=_job_detail, limit=_my_jobs)


@jobs.router.get("/board", summary="Everything that is in the house now, for the screen in the workshop")
async def board(branch_id: Optional[uuid.UUID] = None, ctx: Ctx = Depends(need("job", "view"))):
    branch = await ctx.pick_branch(branch_id)
    rows = await ctx.all(await _my_jobs(ctx, select(Job).where(Job.branch_id == branch.id, Job.status.in_((*LIVE, "ready"))).order_by(Job.promised_at)))
    out = await jobs.present(ctx, rows)
    stmt = select(Stage).where(Stage.job_id.in_([r.id for r in rows])).order_by(Stage.sequence_no)
    all_stages = await ctx.all(await _my_stages(ctx, stmt))
    shown = await stages.present(ctx, all_stages)
    for r, o in zip(rows, out):
        o["stages"] = [s for s in shown if s["job_id"] == str(r.id) and s["status"] != "cancelled"]
        v = await ctx.db.get(Vehicle, r.vehicle_id)
        o["vehicle"] = vehicle_name(v)
        o["class_code"] = v.class_code
    keys = {k.inspection_id: k for k in await ctx.all(select(KeyCustody).where(KeyCustody.inspection_id.in_([r.inspection_id for r in rows])))}
    for r, o in zip(rows, out):
        o["key_tag"] = keys[r.inspection_id].tag if r.inspection_id in keys else None
    return ok({"now": ctx.now.isoformat(), "jobs": out})


jobs.reads("API-JOB-001/002/007")


async def _lead(ctx: Ctx, branch_id: uuid.UUID, wanted: Optional[uuid.UUID]) -> uuid.UUID:
    if wanted:
        if not await ctx.db.get(User, wanted):
            raise not_found("User")
        return wanted
    if ctx.user.has_role(branch_id, "PRODUCTION_LEAD") and not ctx.user.is_super:
        return ctx.user.id
    lead = await ctx.one(select(Grant).where(Grant.branch_id == branch_id, Grant.role_code == "PRODUCTION_LEAD", Grant.status == "active", Grant.starts_at <= ctx.now).order_by(Grant.starts_at))
    return lead.user_id if lead else ctx.user.id


async def add_stage(ctx: Ctx, job: Job, copy: dict[str, Any], class_code: str, number: int, before: Optional[Stage], rework: bool = False, minutes: Optional[int] = None) -> Stage:
    """One operation with its own copy of the service and of the material standard that is valid now (FR-078)."""
    service_id = uuid.UUID(copy["service_id"])
    norms = [] if rework else (await ctx.db.execute(select(Standard, Product).join(Product, Product.id == Standard.product_id)
                                                    .where(Standard.service_id == service_id, Standard.class_code == class_code, Standard.status == "published"))).all()
    return await ctx.add(Stage(
        branch_id=job.branch_id, job_id=job.id, service_id=service_id, sequence_no=number, predecessor_id=before.id if before else None, planned_min=minutes or copy["duration_min"],
        checklist=[{**c, "done": False, "note": None} for c in copy["checklist"]], snapshot={**copy, "class_code": class_code}, is_rework=rework, status="planned",
        standards=[{"product_id": str(p.id), "sku": p.sku, "label": p.label, "expected": float(s.expected), "base_unit": p.base_unit, "revision": s.revision} for s, p in norms],
        doc_no=await branch_number(ctx.db, ctx.branch, "STG", ctx.now)))


@jobs.command("open", "API-JOB-006")
async def open_job(ctx: Ctx, body: OpenJob):
    """Open the work order of an intake. Asking again gives the same one (FR-052)."""
    visit = await ctx.get(Inspection, body.inspection_id, "Inspection", lock=True)
    have = await ctx.one(select(Job).where(Job.inspection_id == visit.id))
    if have:
        return have
    if visit.status not in ("acknowledged", "exception"):  # FR-044
        raise conflict("ACKNOWLEDGEMENT_REQUIRED", "The customer has not agreed with the intake record, and no exception was written", "អតិថិជនមិនទាន់យល់ព្រមលើកំណត់ត្រាទទួលរថយន្តទេ")
    offer = await ctx.one(select(Estimate).where(Estimate.inspection_id == visit.id, Estimate.status == "accepted").order_by(Estimate.revision.desc()))
    if offer is None:  # FR-053
        raise conflict("SCOPE_NOT_ACCEPTED", "The customer has not accepted an estimate", "អតិថិជនមិនទាន់ទទួលយកការប៉ាន់ស្មានតម្លៃទេ")
    branch, class_code = ctx.branch, visit.registration["class_code"]
    row = await ctx.add(Job(branch_id=branch.id, inspection_id=visit.id, estimate_id=offer.id, opened_at=ctx.now, promised_at=offer.promised_at, original_promised_at=offer.promised_at,
                            lead_id=await _lead(ctx, branch.id, body.lead_id), customer_id=visit.customer_id, vehicle_id=visit.vehicle_id, status="open",
                            doc_no=await branch_number(ctx.db, branch, "JOB", ctx.now)))
    made: list[Stage] = []
    for n, copy in enumerate(offer.stages, start=1):
        made.append(await add_stage(ctx, row, copy, class_code, n, made[-1] if made else None))
    ticket = await ctx.db.get(Ticket, visit.ticket_id)
    claims = await claims_of(ctx, ticket.booking_id) if ticket.booking_id else []
    if claims and [str(a.service_id) for a in claims] == [c["service_id"] for c in offer.stages]:
        for a, s in zip(claims, made):
            a.stage_id = s.id
            ctx.touch(a)
    else:
        await release(ctx, claims, "The services changed at intake")
        calendar = await Calendar.load(ctx, branch, ctx.now - timedelta(days=1), ctx.now + timedelta(days=5), lock=True)
        at = ctx.now.replace(second=0, microsecond=0) + timedelta(minutes=1)
        slots = calendar.plan(offer.stages, class_code, at) or next(iter(calendar.search(offer.stages, class_code, at, at + timedelta(days=3), limit=1, step=5)), None)
        if slots is None:
            raise busy()
        await claim(ctx, branch, slots, status="confirmed", booking_id=ticket.booking_id, stage_ids=[s.id for s in made])
        if promise(branch, slots) > offer.promised_at + timedelta(minutes=5):
            await ctx.review("late_promise", f"{row.doc_no}: the next free bay is later than the promised collection. Call the customer.", "jobs", row.id, branch.id, f"/job/jobs?id={row.id}")
    await jobs.log(ctx, "OPEN", row, new={"doc_no": row.doc_no, "estimate": offer.doc_no, "revision": offer.revision})
    return row


async def _may_begin(ctx: Ctx, job: Job, key_exception: Optional[str]) -> None:
    """FR-053: work starts with an accepted scope and a key in the hands of the house."""
    if job.status != "open":
        return
    key = await ctx.one(select(KeyCustody).where(KeyCustody.inspection_id == job.inspection_id))
    if key is None and not key_exception:
        raise conflict("KEY_REQUIRED", "The key of this vehicle was not checked in. Record it, or give a reason.", "សោរថយន្តនេះមិនទាន់បានចុះបញ្ជីទេ។ សូមកត់ត្រា ឬបញ្ជាក់មូលហេតុ។")
    move(job, "active")
    ctx.touch(job)
    await jobs.log(ctx, "START", job, reason=key_exception)


@jobs.action("start", "API-JOB-003")
async def start_job(ctx: Ctx, row: Job, body: StartJob):
    """Begin the work order."""
    must_be(row, "open")
    await _may_begin(ctx, row, body.key_exception)
    return row


@jobs.action("complete", "API-JOB-004")
async def complete_job(ctx: Ctx, row: Job):
    """All stages are done: send it to the quality check."""
    must_be(row, "active")
    left = await ctx.all(select(Stage).where(Stage.job_id == row.id, Stage.status.notin_(("completed", "cancelled"))))
    if left:
        raise conflict("STAGES_OPEN", f"{len(left)} stage(s) are not finished", f"នៅមាន {len(left)} ជំហានមិនទាន់ចប់")
    if await ctx.one(select(Change).where(Change.job_id == row.id, Change.status == "submitted")):
        raise conflict("CHANGE_OPEN", "A change request waits for the customer", "សំណើផ្លាស់ប្តូរកំពុងរង់ចាំអតិថិជន")
    move(row, "checking")
    ctx.touch(row)
    await jobs.log(ctx, "COMPLETE", row)
    return row


@jobs.action("cancel", "API-JOB-005")
async def cancel_job(ctx: Ctx, row: Job, body: Reason):
    """Stop early. What was done and used stays on record (FR-060)."""
    must_be(row, "open", "active")
    if await ctx.one(select(Invoice).where(Invoice.job_id == row.id, Invoice.status.in_(("issued", "settled")))):
        raise conflict("INVOICE_ISSUED", "Void the invoice first", "សូមលុបវិក្កយបត្រជាមុនសិន")
    for s in await ctx.all(select(Stage).where(Stage.job_id == row.id)):
        if s.status == "planned":
            move(s, "cancelled")
        elif s.status in ("active", "paused"):
            if s.status == "paused":
                move(s, "active")
            move(s, "completed")
            s.ended_at, s.snapshot = ctx.now, {**s.snapshot, "stopped_early": True}
            await log_event(ctx, s, "stop", body.reason)
        else:
            continue
        ctx.touch(s)
        a = await _claim_of(ctx, s)
        if a and s.status == "completed":
            await leave(ctx, a, ctx.now)
        elif a:
            await release(ctx, [a], body.reason)
    for c in await ctx.all(select(Change).where(Change.job_id == row.id, Change.status.in_(("draft", "submitted")))):
        if c.status == "draft":
            move(c, "submitted")
        await _refuse(ctx, c, "The job was cancelled")
    move(row, "cancelled")
    row.cancel_reason, row.finished_at = body.reason, ctx.now
    ctx.touch(row)
    ticket = await ctx.db.get(Ticket, (await ctx.db.get(Inspection, row.inspection_id)).ticket_id)
    if ticket.booking_id and [p for p in await deposits(ctx, ticket.booking_id) if p.invoice_id is None and p.amount > p.refunded]:
        await ctx.review("deposit", f"{row.doc_no} was cancelled: decide about the deposit", "bookings", ticket.booking_id, row.branch_id, f"/bkg/bookings?id={ticket.booking_id}")
    await jobs.log(ctx, "CANCEL", row, reason=body.reason)
    return row


# ------------------------------------------------------------------------------------------------ stages
class StageIn(Body):
    job_id: uuid.UUID
    service_id: uuid.UUID


class StageEdit(Edit):
    planned_min: int = Field(..., ge=1, le=1440)


class StartStage(StartJob):
    bay_id: Optional[uuid.UUID] = None


class CheckItem(Body):
    key: str
    done: bool
    note: Optional[str] = Field(None, max_length=200)


class CompleteStage(Version):
    checklist: list[CheckItem] = Field(default_factory=list, max_length=60)


async def _stage_view(ctx: Ctx, rows, out):
    ids = [r.id for r in rows]
    events = await events_of(ctx, ids)
    claims = {a.stage_id: a for a in await ctx.all(select(Allocation).where(Allocation.stage_id.in_(ids), Allocation.status.in_(ACTIVE)))} if ids else {}
    from app.models.operations import Bay

    bays = {b.id: b.code for b in await ctx.all(select(Bay).where(Bay.id.in_([a.bay_id for a in claims.values()])))} if claims else {}
    people = (await ctx.db.execute(select(Assignment, User).join(User, User.id == Assignment.user_id).where(Assignment.stage_id.in_(ids), Assignment.status == "assigned"))).all() if ids else []
    for r, o in zip(rows, out):
        a = claims.get(r.id)
        o["name_en"], o["name_km"] = r.snapshot.get("name_en"), r.snapshot.get("name_km")
        o["active_min"], o["paused_min"] = active_minutes(events[r.id], ctx.now)
        o["bay"], o["bay_id"], o["planned_start"] = (bays.get(a.bay_id), str(a.bay_id), a.starts_at.isoformat()) if a else (None, None, None)
        o["staff"] = [{"id": str(u.id), "name": u.full_name_en, "name_km": u.full_name_km} for x, u in people if x.stage_id == r.id]
        o["overdue"] = r.status == "active" and o["active_min"] > r.planned_min


async def _stage_detail(ctx: Ctx, row: Stage, out: dict) -> None:
    out["events"] = await stage_events.present(ctx, (await events_of(ctx, [row.id]))[row.id])
    out["materials"] = await material_use(ctx, row)


async def material_use(ctx: Ctx, row: Stage) -> list[dict[str, Any]]:
    """FR-078: used against the standard that was captured when the job was opened."""
    from app.models.stock import Movement

    used: dict[str, Decimal] = {}
    for m in await ctx.all(select(Movement).where(Movement.stage_id == row.id)):
        used[str(m.product_id)] = used.get(str(m.product_id), Decimal("0")) - m.delta
    norms = {n["product_id"]: n for n in row.standards}
    out = []
    for pid in {*used, *norms}:
        p = await ctx.db.get(Product, uuid.UUID(pid))
        actual, expected = float(used.get(pid, 0)), float(norms.get(pid, {}).get("expected", 0))
        out.append({"product_id": pid, "label": p.label, "base_unit": p.base_unit, "actual": actual, "expected": expected, "variance": round(actual - expected, 6)})
    return sorted(out, key=lambda x: x["label"])


stages = Resource("stages", Stage, "Stage", "job", search=("doc_no",), search_in={"job_id": (Job, ("doc_no",)), "service_id": (Service, ("name_en", "name_km"))}, extra=_stage_view, detail=_stage_detail,
                  limit=_my_stages)
stages.reads("API-JOB-008/010/016")


async def _claim_of(ctx: Ctx, s: Stage) -> Optional[Allocation]:
    return await ctx.one(select(Allocation).where(Allocation.stage_id == s.id, Allocation.status.in_(ACTIVE)))


@stages.create("API-JOB-009")
async def create_stage(ctx: Ctx, body: StageIn):
    """Add a stage that the customer has accepted but that is missing in the work order."""
    job = await ctx.get(Job, body.job_id, "Job", lock=True)
    must_be(job, "open", "active")
    offer = await ctx.db.get(Estimate, job.estimate_id)
    copy = next((s for s in offer.stages if s["service_id"] == str(body.service_id)), None)
    mine = await ctx.all(select(Stage).where(Stage.job_id == job.id).order_by(Stage.sequence_no))
    if copy is None or any(s.service_id == body.service_id and s.status != "cancelled" for s in mine):
        raise conflict("SCOPE_NOT_ACCEPTED", "Only a service that the customer accepted can be added. Use a change request.", "អាចបន្ថែមបានតែសេវាដែលអតិថិជនបានយល់ព្រម។ សូមប្រើសំណើផ្លាស់ប្តូរ។")
    row = await add_stage(ctx, job, copy, (await ctx.db.get(Vehicle, job.vehicle_id)).class_code, mine[-1].sequence_no + 1 if mine else 1, mine[-1] if mine else None)
    await stages.log(ctx, "CREATE", row)
    return row


@stages.edit("API-JOB-011")
async def edit_stage(ctx: Ctx, row: Stage, body: StageEdit):
    """Change the planned minutes before the work begins."""
    must_be(row, "planned")
    return await stages.change(ctx, row, edits(body))


async def _place(ctx: Ctx, job: Job, s: Stage, bay_id: Optional[uuid.UUID], minutes: int) -> None:
    """Drive into the planned bay, or into another free one."""
    a, copy = await _claim_of(ctx, s), s.snapshot
    class_code = copy.get("class_code") or (await ctx.db.get(Vehicle, job.vehicle_id)).class_code
    if a is None:
        calendar = await Calendar.load(ctx, ctx.branch, ctx.now - timedelta(days=1), ctx.now + timedelta(days=1), lock=True)
        slot = calendar.place({**copy, "duration_min": max(minutes, 1)}, class_code, ctx.now, bay_id)
        if slot is None:
            raise busy()
        await claim(ctx, ctx.branch, [slot], status="confirmed", stage_ids=[s.id])
    elif not await occupy(ctx, ctx.branch, a, minutes, bay_id, class_code, copy["bay_type"]):
        await ctx.review("late_bay", f"{s.doc_no} will not be finished before the next reservation of this bay", "allocations", a.id, a.branch_id, f"/bay/allocations?id={a.id}")


@stages.action("start", "API-JOB-012")
async def start_stage(ctx: Ctx, row: Stage, body: StartStage):
    """Begin the work, after the stage before it and its resting time (FR-054)."""
    must_be(row, "planned")
    job = await ctx.get(Job, row.job_id, "Job", lock=True)
    must_be(job, "rework") if row.is_rework else must_be(job, "open", "active")
    before = await ctx.db.get(Stage, row.predecessor_id) if row.predecessor_id else None
    if before and before.status not in ("completed", "cancelled"):
        raise conflict("PREDECESSOR_OPEN", f"{before.snapshot['name_en']} is not finished", f"{before.snapshot['name_km']} មិនទាន់ចប់ទេ")
    if row.ready_after and ctx.now < row.ready_after:
        raise conflict("STAGE_WAITING", "The resting time is not over", "ពេលរង់ចាំមិនទាន់ផុតទេ", {"ready_after": row.ready_after.isoformat()})
    await _may_begin(ctx, job, body.key_exception)
    await _place(ctx, job, row, body.bay_id, row.planned_min)
    move(row, "active")
    row.started_at = ctx.now
    ctx.touch(row)
    await log_event(ctx, row, "start")
    await stages.log(ctx, "START", row)
    return row


@stages.action("complete", "API-JOB-013")
async def complete_stage(ctx: Ctx, row: Stage, body: CompleteStage):
    """Finish. Every mandatory point has to be ticked (FR-055)."""
    must_be(row, "active")
    given = {c.key: c for c in body.checklist}
    row.checklist = [{**c, "done": given[c["key"]].done, "note": given[c["key"]].note} if c["key"] in given else c for c in row.checklist]
    missing = [c["label"] for c in row.checklist if c.get("mandatory") and not c.get("done")]
    if missing:
        raise unprocessable("CHECKLIST_INCOMPLETE", "Not finished: " + ", ".join(missing), "មិនទាន់ចប់៖ " + ", ".join(c.get("label_km") or c["label"] for c in row.checklist if c["label"] in missing), {"missing": missing})
    move(row, "completed")
    row.ended_at = ctx.now
    ctx.touch(row)
    await log_event(ctx, row, "complete")
    a = await _claim_of(ctx, row)
    if a:
        await leave(ctx, a, ctx.now)
    after = await ctx.one(select(Stage).where(Stage.predecessor_id == row.id, Stage.status == "planned"))
    if after and not row.is_rework:
        after.ready_after = ctx.now + timedelta(minutes=int(row.snapshot.get("wait_min") or 0))
        ctx.touch(after)
    await stages.log(ctx, "COMPLETE", row)
    return row


@stages.action("pause", "API-JOB-014")
async def pause_stage(ctx: Ctx, row: Stage, body: Reason):
    """Stop for a while. The bay stays occupied (FR-059)."""
    must_be(row, "active")
    await log_event(ctx, row, "pause", body.reason)
    return await stages.change(ctx, row, {"status": "paused"}, "PAUSE", body.reason)


@stages.action("resume", "API-JOB-015")
async def resume_stage(ctx: Ctx, row: Stage, body: StartStage):
    """Go on. If the bay was given back, a free one is needed."""
    must_be(row, "paused")
    if await _claim_of(ctx, row) is None:
        done, _ = active_minutes((await events_of(ctx, [row.id]))[row.id], ctx.now)
        await _place(ctx, await ctx.db.get(Job, row.job_id), row, body.bay_id, max(int(row.planned_min - done), 5))
    await log_event(ctx, row, "resume")
    return await stages.change(ctx, row, {"status": "active"}, "RESUME")


# ------------------------------------------------------------------------------------------------ changes
class ChangeIn(Body):
    job_id: uuid.UUID
    reason: str = Field(..., min_length=5, max_length=500)
    items: list[Item] = Items
    promised_at: Optional[datetime] = None


class ChangeEdit(Edit):
    reason: Optional[str] = Field(None, min_length=5, max_length=500)
    items: Optional[list[Item]] = Field(None, min_length=1, max_length=20)
    promised_at: Optional[datetime] = None


class Approve(Version):
    total: Decimal
    approved_by_ref: str = Field(..., min_length=1, max_length=150)
    evidence_ref: str = Field(..., min_length=3, max_length=200)


async def _change_view(ctx: Ctx, rows, out):
    found = {e.id: e for e in await ctx.all(select(Estimate).where(Estimate.id.in_([r.estimate_id for r in rows])))} if rows else {}
    for r, o in zip(rows, out):
        e = found[r.estimate_id]
        o |= {"revision": e.revision, "currency": e.currency, "total": float(e.total), "promised_at": e.promised_at.isoformat()}


async def _change_detail(ctx: Ctx, row: Change, out: dict) -> None:
    if not ctx.floor_only:
        out["estimate"] = await estimates.show(ctx, await ctx.db.get(Estimate, row.estimate_id))


changes = Resource("changes", Change, "Change request", "job", search=("doc_no", "reason"), search_in={"job_id": (Job, ("doc_no",))}, extra=_change_view, detail=_change_detail)
changes.reads("API-JOB-017/019/024")


async def _more(ctx: Ctx, job: Job, items: list[Item], promised_at: Optional[datetime]) -> tuple[dict[str, Any], Decimal]:
    """The accepted lines word for word, and the new ones at the price of today without the old promotion."""
    base, class_code = await ctx.db.get(Estimate, job.estimate_id), (await ctx.db.get(Vehicle, job.vehicle_id)).class_code
    known = {s["service_id"] for s in base.stages}
    scope = await make_scope(ctx, [i for i in items if str(i.service_id) not in known], class_code) if any(str(i.service_id) not in known for i in items) else {"stages": [], "items": []}
    if not scope["items"]:
        raise unprocessable("NOTHING_NEW", "These services are in the work order already", "សេវាទាំងនេះមានក្នុងការងាររួចហើយ")
    extra = await price_scope(ctx, ctx.branch, scope, [], ctx.now)
    if extra["currency"] != base.currency:
        raise unprocessable("MIXED_CURRENCY", "The prices of these services are in different currencies")
    old = loaded(base.lines)
    lines = old + [{**x, "line_id": f"{len(old) + n}-{x['kind']}-{x['id']}"} for n, x in enumerate(extra["lines"], start=1)]
    whole = totals(lines, base.currency)
    minutes = sum(s["duration_min"] + s["cleanup_min"] + s["wait_min"] for s in scope["stages"])
    return ({"lines": stored(whole["lines"]), "stages": base.stages + scope["stages"], "promotions": base.promotions, "currency": base.currency, "gross": whole["gross"], "discount": whole["discount"],
             "tax": whole["tax"], "total": whole["total"], "promised_at": promised_at or max(job.promised_at, ctx.now) + timedelta(minutes=minutes)}, whole["total"] - base.total)


@changes.create("API-JOB-018")
async def create_change(ctx: Ctx, body: ChangeIn):
    """Propose more work and a later collection. Nothing is billed before the customer agrees (FR-056)."""
    job = await ctx.get(Job, body.job_id, "Job", lock=True)
    must_be(job, "open", "active")
    if await ctx.one(select(Change).where(Change.job_id == job.id, Change.status.in_(("draft", "submitted")))):
        raise conflict("CHANGE_OPEN", "Decide the open change request first", "សូមសម្រេចសំណើផ្លាស់ប្តូរដែលនៅបើកជាមុនសិន")
    if await ctx.one(select(Invoice).where(Invoice.job_id == job.id, Invoice.status.in_(("issued", "settled")))):
        raise conflict("INVOICE_ISSUED", "The invoice is issued already", "វិក្កយបត្រត្រូវបានចេញរួចហើយ")
    values, delta = await _more(ctx, job, body.items, body.promised_at)
    offer = await new_estimate(ctx, ctx.branch, await ctx.db.get(Inspection, job.inspection_id), values)
    row = await ctx.add(Change(branch_id=job.branch_id, job_id=job.id, estimate_id=offer.id, reason=body.reason, requested_by=ctx.user.id, delta=delta, status="draft",
                               doc_no=await branch_number(ctx.db, ctx.branch, "CHG", ctx.now)))
    await changes.log(ctx, "CREATE", row, new={"delta": delta, "revision": offer.revision}, reason=body.reason)
    return row


@changes.edit("API-JOB-020")
async def edit_change(ctx: Ctx, row: Change, body: ChangeEdit):
    """Change a draft."""
    must_be(row, "draft")
    values = {"reason": body.reason} if body.reason else {}
    offer = await ctx.db.get(Estimate, row.estimate_id)
    if body.items:
        fresh, values["delta"] = await _more(ctx, await ctx.db.get(Job, row.job_id), body.items, body.promised_at)
        await estimates.change(ctx, offer, fresh)
    elif body.promised_at:
        await estimates.change(ctx, offer, {"promised_at": body.promised_at})
    return await changes.change(ctx, row, values)


@changes.action("submit", "API-JOB-021")
async def submit_change(ctx: Ctx, row: Change):
    """Ask the customer."""
    must_be(row, "draft")
    await estimates.change(ctx, await ctx.db.get(Estimate, row.estimate_id),
                           {"status": "submitted", "expires_at": ctx.now + timedelta(minutes=int(rule(ctx.branch, "estimate_valid_minutes")))}, "SUBMIT")
    return await changes.change(ctx, row, {"status": "submitted"}, "SUBMIT")


@changes.action("approve", "API-JOB-022")
async def approve_change(ctx: Ctx, row: Change, body: Approve):
    """The customer agreed to the new total and the new time. The person who asked for the change cannot record this (SEC-04)."""
    must_be(row, "submitted")
    other_person(row.requested_by, ctx, "this change")
    job = await ctx.get(Job, row.job_id, "Job", lock=True)
    must_be(job, "open", "active")
    offer = await ctx.db.get(Estimate, row.estimate_id)
    from app.api.v1.fleet import revalidate_fleet_ceiling

    await revalidate_fleet_ceiling(ctx, job, offer.total)
    await accept_exactly(ctx, offer, offer.revision, body.total, body.approved_by_ref, body.evidence_ref)
    mine = await ctx.all(select(Stage).where(Stage.job_id == job.id).order_by(Stage.sequence_no))
    class_code = (await ctx.db.get(Vehicle, job.vehicle_id)).class_code
    base = await ctx.db.get(Estimate, job.estimate_id)
    copies, made, last = offer.stages[len(base.stages):], [], mine[-1] if mine else None
    for n, copy in enumerate(copies, start=1):
        last = await add_stage(ctx, job, copy, class_code, mine[-1].sequence_no + n if mine else n, last)
        made.append(last)
    if mine and mine[-1].status == "completed" and made:
        made[0].ready_after = mine[-1].ended_at + timedelta(minutes=int(mine[-1].snapshot.get("wait_min") or 0))
    calendar = await Calendar.load(ctx, ctx.branch, ctx.now - timedelta(days=1), ctx.now + timedelta(days=5), lock=True)
    claims = [a.ends_at for a in await ctx.all(select(Allocation).where(Allocation.stage_id.in_([s.id for s in mine]), Allocation.status.in_(ACTIVE)))]
    at = max([ctx.now.replace(second=0, microsecond=0) + timedelta(minutes=1), *claims])
    slots = calendar.plan(copies, class_code, at) or next(iter(calendar.search(copies, class_code, at, at + timedelta(days=3), limit=1, step=5)), None)
    if slots is None:
        raise busy()
    await claim(ctx, ctx.branch, slots, status="confirmed", stage_ids=[s.id for s in made])
    old = {"estimate_id": str(job.estimate_id), "promised_at": job.promised_at.isoformat()}
    job.estimate_id, job.promised_at = offer.id, offer.promised_at
    ctx.touch(job)
    await jobs.log(ctx, "CHANGE_APPROVED", job, old=old, new={"estimate": offer.doc_no, "promised_at": offer.promised_at.isoformat()})
    return await changes.change(ctx, row, {"status": "approved", "decision_at": ctx.now, "evidence_ref": body.evidence_ref, "approved_by_ref": body.approved_by_ref}, "APPROVE")


async def _refuse(ctx: Ctx, row: Change, reason: str) -> None:
    offer = await ctx.db.get(Estimate, row.estimate_id)
    if offer.status == "draft":
        move(offer, "submitted")
    if offer.status == "submitted":
        move(offer, "declined")
        ctx.touch(offer)
    await changes.change(ctx, row, {"status": "declined", "decision_at": ctx.now}, "DECLINE", reason)


@changes.action("decline", "API-JOB-023")
async def decline_change(ctx: Ctx, row: Change, body: Reason):
    """The customer does not want it. The job goes on as it was (FR-057)."""
    must_be(row, "submitted")
    await _refuse(ctx, row, body.reason)
    return row


# ------------------------------------------------------------------------------------------------ stage events
class Note(Body):
    stage_id: uuid.UUID
    reason: str = Field(..., min_length=2, max_length=500)
    evidence: dict[str, Any] = Field(default_factory=dict)


class Correct(Body):
    event_at: datetime
    reason: str = Field(..., min_length=5, max_length=500)


async def _my_events(ctx: Ctx, stmt: Select) -> Select:
    return stmt.where(StageEvent.stage_id.in_(my_stage_ids(ctx))) if ctx.floor_only else stmt


stage_events = Resource("stage-events", StageEvent, "Stage event", "job", search=("kind", "reason"), search_in={"stage_id": (Stage, ("doc_no",))}, order="-event_at", dated="event_at", limit=_my_events)
stage_events.reads("API-JOB-025/026")


@stage_events.command("record", "API-JOB-028")
async def record_event(ctx: Ctx, body: Note):
    """Add a note to a stage. Start, pause and finish have their own buttons."""
    stage = await stages.find(ctx, body.stage_id)
    row = await log_event(ctx, stage, "note", body.reason, body.evidence)
    await stage_events.log(ctx, "RECORD", row, new=dump(row))
    return row


@stage_events.action("correct", "API-JOB-027")
async def correct_event(ctx: Ctx, row: StageEvent, body: Correct):
    """Correct a time. The first entry stays, the new one names it (FR-058)."""
    if ctx.floor_only:
        raise conflict("LEAD_REQUIRED", "Ask the production lead to correct a time", "សូមឱ្យប្រធានផលិតកម្មកែពេលវេលា")
    if row.kind not in ("start", "pause", "resume", "complete") or body.event_at > ctx.now:
        raise unprocessable("NOT_CORRECTABLE", "This entry cannot get this time", "កំណត់ត្រានេះមិនអាចមានពេលនេះបានទេ")
    entry = await log_event(ctx, await ctx.db.get(Stage, row.stage_id), "correction", body.reason, {"event_at": body.event_at.isoformat(), "was": row.event_at.isoformat()}, row.id)
    await stage_events.log(ctx, "CORRECT", entry, old={"event_at": row.event_at}, new={"event_at": body.event_at}, reason=body.reason)
    return entry


routers = [jobs.router, stages.router, changes.router, stage_events.router]
