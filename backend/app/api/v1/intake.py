"""M06 Intake and key custody."""
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib
from typing import Any, Optional
import uuid

from fastapi import Depends, File, Form, Header, UploadFile
from fastapi.responses import Response
from pydantic import Field, field_validator, model_validator
from sqlalchemy import func, select

from app.api.v1.crm import has_consent, record_consent
from app.core.context import Ctx, need
from app.core.exceptions import AppException, conflict, forbidden, unprocessable
from app.core.states import move
from app.models.auth import Branch
from app.models.crm import Consent, Customer, Vehicle
from app.models.custody import ZONES, Estimate, Inspection, KeyCustody, KeyEvent, Photo
from app.models.operations import Booking, Change, Job, Stage, Ticket
from app.services.policy import branch_number, rule
from app.services.pricing import Item, make_scope, price_scope, stored
from app.services.resource import Body, Edit, Reason, Resource, Version, dump, must_be
from app.services.schedule import Calendar, promise
from app.services.storage_service import load_object, store_object

MARKS = ("scratch", "dent", "chip", "crack", "stain", "missing", "other")
IMAGE_TYPES = ((b"\xff\xd8\xff", "image/jpeg", "jpg"), (b"\x89PNG\r\n\x1a\n", "image/png", "png"), (b"RIFF", "image/webp", "webp"))
MAX_PHOTO = 10 * 1024 * 1024


# ------------------------------------------------------------------------------------------------ inspections
class Mark(Body):
    kind: str
    note: Optional[str] = Field(None, max_length=200)

    @field_validator("kind")
    @classmethod
    def _kind(cls, v):
        if v not in MARKS:
            raise ValueError("Choose one of: " + ", ".join(MARKS))
        return v


class InspectionIn(Body):
    ticket_id: uuid.UUID
    vehicle_id: uuid.UUID
    condition_map: dict[str, list[Mark]] = Field(default_factory=dict)
    belongings: list[str] = Field(default_factory=list, max_length=40)
    photo_decision: str = Field("declined", pattern="^(granted|declined)$")

    @field_validator("condition_map")
    @classmethod
    def _zones(cls, v):
        if set(v) - set(ZONES):
            raise ValueError("Unknown zone: " + ", ".join(sorted(set(v) - set(ZONES))))
        return v


class Acknowledge(Version):
    acknowledged_by: Optional[str] = Field(None, max_length=150)
    exception_reason: Optional[str] = Field(None, max_length=500)

    @model_validator(mode="after")
    def _one(self):
        if bool(self.acknowledged_by) == bool(self.exception_reason):
            raise ValueError("Give the name of the customer who agreed, or the reason why nobody could")
        return self


async def _intake(ctx: Ctx, row: Inspection, out: dict) -> None:
    out["photos"] = await photos.present(ctx, await ctx.all(select(Photo).where(Photo.inspection_id == row.id).order_by(Photo.captured_at)))
    out["estimates"] = await estimates.present(ctx, await ctx.all(select(Estimate).where(Estimate.inspection_id == row.id).order_by(Estimate.revision.desc())))
    key = await ctx.one(select(KeyCustody).where(KeyCustody.inspection_id == row.id))
    out["key"] = {"tag": key.tag, "holder": key.holder_ref, "since": key.since.isoformat(), "last_event_id": str(key.last_event_id)} if key else None
    job = await ctx.one(select(Job).where(Job.inspection_id == row.id))
    out["job"] = {"id": str(job.id), "doc_no": job.doc_no, "status": job.status} if job else None


inspections = Resource("inspections", Inspection, "Inspection", "int", search=("doc_no",),
                       search_in={"customer_id": (Customer, ("name", "phone")), "vehicle_id": (Vehicle, ("plate", "normalized_plate", "temporary_ref")), "ticket_id": (Ticket, ("token",))}, detail=_intake)


@inspections.router.get("/zones", summary="The zones of the vehicle drawing")
async def zones(ctx: Ctx = Depends(need("int", "view"))):
    return {"success": True, "data": {"zones": ZONES, "marks": MARKS}}


inspections.reads("API-INT-001/002/005")


@inspections.command("record", "API-INT-004")
async def record_inspection(ctx: Ctx, body: InspectionIn):
    """Write down the condition of the vehicle, zone by zone, before anybody works on it (FR-043)."""
    ticket = await ctx.get(Ticket, body.ticket_id, "Ticket", lock=True)
    have = await ctx.one(select(Inspection).where(Inspection.ticket_id == ticket.id))
    if have:
        raise conflict("DUPLICATE_INSPECTION", f"This visit has the intake {have.doc_no} already", f"ការមកនេះមានការទទួល {have.doc_no} រួចហើយ", {"inspection_id": str(have.id)})
    if ticket.vehicle_id != body.vehicle_id:  # NFR-28
        raise conflict("WRONG_VEHICLE", "This is not the vehicle of the ticket. Compare the plate.", "នេះមិនមែនជារថយន្តរបស់សំបុត្រនេះទេ។ សូមប្រៀបធៀបស្លាកលេខ។")
    if ticket.status == "waiting":
        move(ticket, "called")
        ticket.called_at = ctx.now
    move(ticket, "admitted")
    ctx.touch(ticket)
    vehicle = await ctx.db.get(Vehicle, body.vehicle_id)
    row = await ctx.add(Inspection(
        doc_no=await branch_number(ctx.db, ctx.branch, "INT", ctx.now), branch_id=ticket.branch_id, ticket_id=ticket.id, vehicle_id=vehicle.id, customer_id=ticket.customer_id,
        inspector_id=ctx.user.id, condition_map={z: [m.model_dump() for m in marks] for z, marks in body.condition_map.items() if marks}, belongings=body.belongings,
        photo_decision=body.photo_decision, registration=dump(vehicle, ("created_at", "updated_at", "created_by", "updated_by", "row_version"))))
    await record_consent(ctx, {"customer_id": ticket.customer_id, "purpose": "intake_photo", "channel": "in_person", "decision": body.photo_decision, "evidence_ref": row.doc_no})
    await inspections.log(ctx, "RECORD", row, new={"condition_map": row.condition_map, "belongings": row.belongings})
    return row


@inspections.action("acknowledge", "API-INT-003")
async def acknowledge(ctx: Ctx, row: Inspection, body: Acknowledge):
    """The customer agrees with this version of the record, or staff write why nobody could sign (FR-044)."""
    must_be(row, "recorded")
    values: dict[str, Any] = {"status": "acknowledged", "acknowledged_at": ctx.now, "acknowledged_by": body.acknowledged_by} if body.acknowledged_by else \
        {"status": "exception", "exception_reason": body.exception_reason}
    version = row.row_version
    await inspections.change(ctx, row, values, "ACKNOWLEDGE", body.exception_reason)
    await inspections.log(ctx, "ACKNOWLEDGED_VERSION", row, new={"record_revision": version})
    return row


# ------------------------------------------------------------------------------------------------ photos
async def _photo_view(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["url"] = f"/photos/{r.id}/content" if r.status == "stored" else None


photos = Resource("photos", Photo, "Photo", "int", search=("zone", "purpose"), search_in={"inspection_id": (Inspection, ("doc_no",))}, hide=("object_ref", "storage"), order="-captured_at",
                  dated="captured_at", extra=_photo_view)
photos.reads("API-INT-006/007/010")


@photos.router.post("/register", summary="API-INT-009 Store a photo of one zone, with the consent of this customer (FR-045)")
async def register_photo(file: UploadFile = File(...), inspection_id: uuid.UUID = Form(...), zone: str = Form(...), purpose: str = Form("intake", pattern="^(intake|progress|result|incident)$"),
                         stage_id: Optional[uuid.UUID] = Form(None), consent_id: Optional[uuid.UUID] = Form(None), idempotency_key: Optional[str] = Header(None, max_length=100),
                         ctx: Ctx = Depends(need("int", "manage"))):
    data = await file.read(MAX_PHOTO + 1)
    if len(data) > MAX_PHOTO:
        raise unprocessable("FILE_TOO_LARGE", "The photo is larger than 10 MB", "រូបថតធំជាង 10 MB")
    kind = next(((t, e) for magic, t, e in IMAGE_TYPES if data.startswith(magic) and (t != "image/webp" or data[8:12] == b"WEBP")), None)
    if kind is None:  # SEC-19: what is inside counts, not the name of the file
        raise unprocessable("FILE_TYPE", "Only JPEG, PNG and WebP photos are possible", "អាចប្រើបានតែរូបថត JPEG, PNG និង WebP")
    if zone not in ZONES:
        raise unprocessable("ERR_VALIDATION_FAILED", "Unknown zone")
    digest = hashlib.sha256(data).hexdigest()

    async def work():
        visit = await ctx.get(Inspection, inspection_id, "Inspection")
        if stage_id:
            stage = await ctx.get(Stage, stage_id, "Stage")
            if (await ctx.db.get(Job, stage.job_id)).inspection_id != visit.id:
                raise unprocessable("OTHER_VISIT", "This stage belongs to another visit", "ជំហាននេះជារបស់ការមកផ្សេង")
        consent = await ctx.db.get(Consent, consent_id) if consent_id else await ctx.one(
            select(Consent).where(Consent.customer_id == visit.customer_id, Consent.purpose == "intake_photo").order_by(Consent.at_time.desc(), Consent.created_at.desc()))
        if consent is None or consent.customer_id != visit.customer_id or consent.purpose != "intake_photo" or not await has_consent(ctx, visit.customer_id, "intake_photo"):
            raise AppException(422, "CONSENT_REQUIRED", "This customer has not agreed to photos", "អតិថិជននេះមិនបានយល់ព្រមឱ្យថតរូបទេ")
        name = f"photos/{ctx.branch.code}/{uuid.uuid4().hex}.{kind[1]}"
        backend = await store_object(name, data, kind[0])
        row = await ctx.add(Photo(branch_id=visit.branch_id, inspection_id=visit.id, stage_id=stage_id, purpose=purpose, zone=zone, object_ref=name, storage=backend, content_type=kind[0],
                                  checksum=digest, consent_id=consent.id, captured_at=ctx.now, expires_at=ctx.now + timedelta(days=int(rule(ctx.branch, "photo_retention_days")))))
        await photos.log(ctx, "REGISTER", row, new={"zone": zone, "checksum": digest})
        return row

    return await photos._run(ctx, idempotency_key, {"inspection_id": str(inspection_id), "zone": zone, "purpose": purpose, "file": digest}, work, 200, True)


@photos.router.get("/{record_id}/content", summary="The picture. The right to see it is checked every time (FR-046)")
async def photo_content(record_id: uuid.UUID, ctx: Ctx = Depends(need("int", "view"))):
    row = await ctx.get(Photo, record_id, "Photo")
    consent = await ctx.db.get(Consent, row.consent_id)
    if row.status != "stored" or (row.expires_at and row.expires_at <= ctx.now) or consent.decision != "granted":
        raise AppException(410, "PHOTO_REMOVED", "This photo is no longer available", "រូបថតនេះលែងមានទៀតហើយ")
    data = await load_object(row.object_ref, row.storage)
    if data is None or hashlib.sha256(data).hexdigest() != row.checksum:
        raise AppException(410, "PHOTO_REMOVED", "The file is missing or was changed", "ឯកសារបាត់ ឬត្រូវបានកែប្រែ")
    return Response(data, media_type=row.content_type, headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})


@photos.action("redact", "API-INT-008")
async def redact_photo(ctx: Ctx, row: Photo, body: Reason):
    """Hide a photo from everybody (FR-046)."""
    must_be(row, "stored")
    return await photos.change(ctx, row, {"status": "redacted", "redacted_at": ctx.now, "redaction_reason": body.reason}, "REDACT", body.reason)


# ------------------------------------------------------------------------------------------------ keys
class KeyIn(Body):
    inspection_id: uuid.UUID
    action: str = Field(..., pattern="^(checkin|transfer|return)$")
    recipient_ref: str = Field(..., min_length=1, max_length=150)
    tag: Optional[str] = Field(None, pattern=r"^[A-Za-z0-9\-]{1,20}$")
    from_ref: Optional[str] = Field(None, max_length=150)
    reason: Optional[str] = Field(None, max_length=300)


class Reconcile(Body):
    recipient_ref: str = Field(..., min_length=1, max_length=150)
    reason: str = Field(..., min_length=5, max_length=300)


async def _key_view(ctx: Ctx, rows, out):
    last = {c.last_event_id for c in await ctx.all(select(KeyCustody).where(KeyCustody.last_event_id.in_([r.id for r in rows])))} if rows else set()
    for r, o in zip(rows, out):
        o["current"] = r.id in last


key_events = Resource("key-events", KeyEvent, "Key event", "int", search=("tag", "recipient_ref"), search_in={"inspection_id": (Inspection, ("doc_no",))}, order="-event_at", dated="event_at",
                      extra=_key_view)
key_events.reads("API-INT-011/012")


def key_conflict(en: str, km: str) -> AppException:
    return conflict("KEY_CONFLICT", en, km)


async def add_key_event(ctx: Ctx, visit: Inspection, action: str, recipient: str, tag: str, held: Optional[KeyCustody], reason: Optional[str] = None) -> KeyEvent:
    event = await ctx.add(KeyEvent(inspection_id=visit.id, tag=tag, actor_id=ctx.user.id, recipient_ref=recipient, action=action, event_at=ctx.now, branch_id=visit.branch_id, reason=reason,
                                   previous_id=held.last_event_id if held else None))
    if action == "return":
        await ctx.db.delete(held)
    elif held:
        held.holder_ref, held.last_event_id, held.since = recipient, event.id, ctx.now
    else:
        ctx.db.add(KeyCustody(branch_id=visit.branch_id, tag=tag, inspection_id=visit.id, holder_ref=recipient, last_event_id=event.id, since=ctx.now))
    await ctx.db.flush()
    await key_events.log(ctx, action.upper(), event, new={"tag": tag, "recipient": recipient, "intake": visit.doc_no}, reason=reason)
    return event


@key_events.command("record", "API-INT-014")
async def record_key(ctx: Ctx, body: KeyIn):
    """Take a key in, or pass it on. The person who gives it must be the one who has it (FR-047, FR-048)."""
    visit = await ctx.get(Inspection, body.inspection_id, "Inspection", lock=True)
    held = await ctx.one(select(KeyCustody).where(KeyCustody.inspection_id == visit.id).with_for_update())
    if body.action == "checkin":
        if not body.tag:
            raise unprocessable("TAG_REQUIRED", "Give the number of the key tag", "សូមបញ្ជាក់លេខស្លាកសោ")
        tag = body.tag.upper()
        other = await ctx.one(select(KeyCustody).where(KeyCustody.branch_id == visit.branch_id, KeyCustody.tag == tag))
        if held or other:
            raise key_conflict(f"{'This vehicle has the tag ' + held.tag if held else tag + ' is used for another vehicle'}", f"ស្លាក {held.tag if held else tag} កំពុងប្រើ")
        if await ctx.one(select(KeyEvent).where(KeyEvent.inspection_id == visit.id, KeyEvent.action == "return")):
            raise key_conflict("The key of this visit was given back already", "សោនៃការមកនេះបានប្រគល់វិញរួចហើយ")
        return await add_key_event(ctx, visit, "checkin", body.recipient_ref, tag, None, body.reason)
    if held is None:
        raise key_conflict("There is no key of this vehicle here", "មិនមានសោរថយន្តនេះនៅទីនេះទេ")
    if (body.from_ref or "").strip() != held.holder_ref:
        raise key_conflict(f"{held.holder_ref} has the key now, not {body.from_ref or 'the person you gave'}", f"{held.holder_ref} កំពុងកាន់សោ")
    if body.action == "return":
        job = await ctx.one(select(Job).where(Job.inspection_id == visit.id))
        if job and job.status != "cancelled":
            raise conflict("COLLECTION_REQUIRED", "Give the key back at the collection desk", "សូមប្រគល់សោវិញនៅកន្លែងប្រគល់រថយន្ត")
        if not body.reason:
            raise unprocessable("REASON_REQUIRED", "Give a reason", "សូមបញ្ជាក់មូលហេតុ")
    return await add_key_event(ctx, visit, body.action, body.recipient_ref, held.tag, held, body.reason)


@key_events.action("reconcile", "API-INT-013")
async def reconcile_key(ctx: Ctx, row: KeyEvent, body: Reconcile):
    """A manager found out where the key really is. The old events stay."""
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "PRODUCTION_LEAD"):
        raise forbidden("Only a manager can correct the holder of a key")
    held = await ctx.one(select(KeyCustody).where(KeyCustody.inspection_id == row.inspection_id).with_for_update())
    if held is None or held.last_event_id != row.id:
        raise key_conflict("Use the last event of this key", "សូមប្រើព្រឹត្តិការណ៍ចុងក្រោយនៃសោនេះ")
    return await add_key_event(ctx, await ctx.db.get(Inspection, row.inspection_id), "reconcile", body.recipient_ref, row.tag, held, body.reason)


# ------------------------------------------------------------------------------------------------ estimates
class EstimateIn(Body):
    inspection_id: uuid.UUID
    items: Optional[list[Item]] = Field(None, max_length=20)
    promotion_codes: list[str] = Field(default_factory=list, max_length=5)
    promised_at: Optional[datetime] = None


class EstimateEdit(Edit):
    items: Optional[list[Item]] = Field(None, min_length=1, max_length=20)
    promotion_codes: Optional[list[str]] = Field(None, max_length=5)
    promised_at: Optional[datetime] = None


class Accept(Version):
    revision: int
    total: Decimal
    accepted_by: str = Field(..., min_length=1, max_length=150)
    evidence_ref: str = Field(..., min_length=3, max_length=200)


async def _estimate_view(ctx: Ctx, rows, out):
    changes = {c.estimate_id for c in await ctx.all(select(Change).where(Change.estimate_id.in_([r.id for r in rows])))} if rows else set()
    for r, o in zip(rows, out):
        o["for_change"] = r.id in changes
        o["overdue"] = r.status == "submitted" and r.expires_at <= ctx.now


estimates = Resource("estimates", Estimate, "Estimate", "int", search=("doc_no",), search_in={"inspection_id": (Inspection, ("doc_no",))}, extra=_estimate_view)
estimates.reads("API-INT-015/017/022")


async def next_revision(ctx: Ctx, inspection_id: uuid.UUID) -> int:
    return ((await ctx.db.execute(select(func.max(Estimate.revision)).where(Estimate.inspection_id == inspection_id))).scalar() or 0) + 1


async def _work_out(ctx: Ctx, branch: Branch, visit: Inspection, items: Optional[list[Item]], codes: list[str], promised_at: Optional[datetime]) -> dict[str, Any]:
    """Services, price and collection time, all from the server (FR-049)."""
    vehicle = await ctx.db.get(Vehicle, visit.vehicle_id)
    booking = await ctx.db.get(Booking, (await ctx.db.get(Ticket, visit.ticket_id)).booking_id) if (await ctx.db.get(Ticket, visit.ticket_id)).booking_id else None
    if items:
        scope = await make_scope(ctx, items, vehicle.class_code)
        same = booking is not None and [s["service_id"] for s in booking.scope["stages"]] == [s["service_id"] for s in scope["stages"]]
        scope = booking.scope if same else scope
    elif booking:
        scope, same = booking.scope, True
    else:
        raise unprocessable("SERVICES_REQUIRED", "Choose the services", "សូមជ្រើសរើសសេវា")
    priced = await price_scope(ctx, branch, scope, codes, ctx.now)
    if promised_at is None:
        promised_at = booking.promised_at if same and booking.promised_at and booking.promised_at > ctx.now else None
    if promised_at is None:
        calendar = await Calendar.load(ctx, branch, ctx.now - timedelta(days=1), ctx.now + timedelta(days=5))
        found = calendar.search(scope["stages"], scope["class_code"], ctx.now, ctx.now + timedelta(days=3), limit=1, step=5)
        promised_at = promise(branch, found[0]) if found else ctx.now + timedelta(minutes=sum(s["duration_min"] + s["wait_min"] for s in scope["stages"]) + int(rule(branch, "promise_margin_minutes")))
    return {"lines": stored(priced["lines"]), "stages": scope["stages"], "promotions": priced["promotions"], "currency": priced["currency"], "promised_at": promised_at,
            **{k: priced[k] for k in ("gross", "discount", "tax", "total")}}


async def new_estimate(ctx: Ctx, branch: Branch, visit: Inspection, values: dict[str, Any]) -> Estimate:
    last = await ctx.one(select(Estimate).where(Estimate.inspection_id == visit.id).order_by(Estimate.revision.desc()))
    return await ctx.add(Estimate(branch_id=visit.branch_id, inspection_id=visit.id, revision=await next_revision(ctx, visit.id), supersedes_id=last.id if last else None, status="draft",
                                  expires_at=ctx.now + timedelta(minutes=int(rule(branch, "estimate_valid_minutes"))), doc_no=await branch_number(ctx.db, branch, "EST", ctx.now), **values))


@estimates.create("API-INT-016")
async def create_estimate(ctx: Ctx, body: EstimateIn):
    """Offer services and a price. Without a list the services of the booking are taken (FR-049)."""
    visit = await ctx.get(Inspection, body.inspection_id, "Inspection", lock=True)
    if await ctx.one(select(Job).where(Job.inspection_id == visit.id)):
        raise conflict("JOB_OPEN", "The work has begun. Use a change request.", "ការងារបានចាប់ផ្តើមហើយ។ សូមប្រើសំណើផ្លាស់ប្តូរ។")
    row = await new_estimate(ctx, ctx.branch, visit, await _work_out(ctx, ctx.branch, visit, body.items, body.promotion_codes, body.promised_at))
    await estimates.log(ctx, "CREATE", row, new={"revision": row.revision, "total": row.total})
    return row


async def _not_a_change(ctx: Ctx, row: Estimate) -> None:
    if await ctx.one(select(Change).where(Change.estimate_id == row.id)):
        raise conflict("CHANGE_REQUEST", "This revision belongs to a change request. Decide it there.", "កំណែនេះជារបស់សំណើផ្លាស់ប្តូរ។ សូមសម្រេចនៅទីនោះ។")


@estimates.edit("API-INT-018")
async def edit_estimate(ctx: Ctx, row: Estimate, body: EstimateEdit):
    """Change a draft. An offer that was shown gets a new revision instead."""
    must_be(row, "draft")
    await _not_a_change(ctx, row)
    items = body.items or [Item(**{f"{x['kind']}_id": x["id"]}) for x in row.lines]
    codes = row.promotions if body.promotion_codes is None else body.promotion_codes
    values = await _work_out(ctx, ctx.branch, await ctx.db.get(Inspection, row.inspection_id), items, codes, body.promised_at)
    return await estimates.change(ctx, row, values)


@estimates.action("submit", "API-INT-019")
async def submit_estimate(ctx: Ctx, row: Estimate):
    """Show the offer to the customer. An older open offer of this visit ends."""
    await _not_a_change(ctx, row)
    must_be(row, "draft")
    for other in await ctx.all(select(Estimate).where(Estimate.inspection_id == row.inspection_id, Estimate.status == "submitted")):
        move(other, "expired")
        ctx.touch(other)
    return await estimates.change(ctx, row, {"status": "submitted", "expires_at": ctx.now + timedelta(minutes=int(rule(ctx.branch, "estimate_valid_minutes")))}, "SUBMIT")


async def accept_exactly(ctx: Ctx, row: Estimate, revision: int, total: Decimal, by: str, evidence: str) -> None:
    """FR-050/051: a yes is a yes to this revision and this amount, and to nothing else."""
    must_be(row, "submitted")
    if row.expires_at <= ctx.now:
        move(row, "expired")
        ctx.touch(row)
        await ctx.refuse_and_keep(conflict("ESTIMATE_EXPIRED", "This offer is over. Make a new one.", "ការផ្តល់តម្លៃនេះផុតកំណត់។ សូមបង្កើតថ្មី។"))
    if revision != row.revision or total != row.total:
        raise conflict("STALE_SCOPE", f"The customer agreed to another version. This one is revision {row.revision}: {row.currency} {row.total:,.2f}",
                       f"អតិថិជនបានយល់ព្រមលើកំណែផ្សេង។ កំណែនេះគឺ {row.revision}៖ {row.currency} {row.total:,.2f}", {"revision": row.revision, "total": float(row.total)})
    move(row, "accepted")
    row.accepted_at, row.accepted_by, row.evidence_ref = ctx.now, by, evidence
    ctx.touch(row)
    await ctx.db.flush()
    await estimates.log(ctx, "ACCEPT", row, new={"revision": revision, "total": total, "accepted_by": by, "evidence_ref": evidence})


@estimates.action("accept", "API-INT-020")
async def accept_estimate(ctx: Ctx, row: Estimate, body: Accept):
    """Record the yes of the customer for exactly this offer."""
    await _not_a_change(ctx, row)
    await accept_exactly(ctx, row, body.revision, body.total, body.accepted_by, body.evidence_ref)
    return row


@estimates.action("decline", "API-INT-021")
async def decline_estimate(ctx: Ctx, row: Estimate, body: Reason):
    """The customer does not want it."""
    await _not_a_change(ctx, row)
    must_be(row, "submitted")
    return await estimates.change(ctx, row, {"status": "declined"}, "DECLINE", body.reason)


routers = [inspections.router, photos.router, key_events.router, estimates.router]
