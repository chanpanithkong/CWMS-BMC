"""M04 Bays and equipment."""
from datetime import date, datetime, timedelta
from typing import Any, Optional
import uuid

from fastapi import Depends
from pydantic import Field, model_validator
from sqlalchemy import or_, select

from app.api.v1.cat import BAY
from app.api.v1.crm import CLASS
from app.core.context import Ctx, need
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.auth import Branch
from app.models.crm import Vehicle
from app.models.operations import Allocation, Bay, Booking, Equipment, Job, Outage, Stage
from app.schemas.common import ok
from app.services.policy import branch_number, business_date, opening, rule
from app.services.resource import Body, Edit, Reason, Resource, dump, edits, must_be, vehicle_name
from app.services.schedule import ACTIVE, Calendar, blocked_end, release, utilisation


async def flag_affected(ctx: Ctx, column: Any, value: uuid.UUID, what: str, first: Optional[datetime] = None, last: Optional[datetime] = None) -> int:
    """FR-026: nobody loses a place silently. Every reservation that is touched becomes a task."""
    stmt = select(Allocation).where(column == value, Allocation.status.in_(ACTIVE), Allocation.blocked_until > (first or ctx.now))
    rows = await ctx.all(stmt.where(Allocation.starts_at < last) if last else stmt)
    for a in rows:
        await ctx.review("affected_allocation", f"{what}: move the reservation {a.doc_no}", "allocations", a.id, a.branch_id, f"/bay/allocations?id={a.id}")
    return len(rows)


# ------------------------------------------------------------------------------------------------ bays
class BayIn(Body):
    branch_id: Optional[uuid.UUID] = None
    code: str = Field(..., pattern=r"^[A-Z0-9\-]{1,20}$")
    capability: str = Field(..., pattern=BAY)
    max_class: str = Field(..., pattern=CLASS)


class BayEdit(Edit):
    capability: Optional[str] = Field(None, pattern=BAY)
    max_class: Optional[str] = Field(None, pattern=CLASS)


async def _bay_state(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["status"] = "active" if r.active else "blocked"


bays = Resource("bays", Bay, "Bay", "bay", search=("code", "capability"), order="code", extra=_bay_state)


async def _day(ctx: Ctx, branch_id: Optional[uuid.UUID], day: Optional[date]) -> tuple[Branch, date, Optional[tuple[datetime, datetime]]]:
    branch = await ctx.pick_branch(branch_id)
    day = day or business_date(branch, ctx.now)
    return branch, day, opening(branch, day)


@bays.router.get("/schedule", summary="All bays of one day with their reservations and closures")
async def schedule(branch_id: Optional[uuid.UUID] = None, day: Optional[date] = None, ctx: Ctx = Depends(need("bay", "view"))):
    branch, day, hours = await _day(ctx, branch_id, day)
    first, last = hours or (ctx.now, ctx.now)
    rows = await ctx.all(select(Bay).where(Bay.branch_id == branch.id).order_by(Bay.code))
    stmt = (select(Allocation, Stage, Booking).outerjoin(Stage, Stage.id == Allocation.stage_id).outerjoin(Booking, Booking.id == Allocation.booking_id)
            .where(Allocation.branch_id == branch.id, Allocation.status.in_(ACTIVE), Allocation.starts_at < last, Allocation.blocked_until > first))
    claims = [x for x in (await ctx.db.execute(stmt)).all() if x[0].status == "confirmed" or not x[0].hold_until or x[0].hold_until > ctx.now]
    jobs = {j.id: j for j in await ctx.all(select(Job).where(Job.id.in_([s.job_id for _, s, _ in claims if s])))}
    vehicles = {v.id: v for v in await ctx.all(select(Vehicle).where(Vehicle.id.in_([b.vehicle_id for _, _, b in claims if b] + [j.vehicle_id for j in jobs.values()])))}
    outages = await ctx.all(select(Outage).where(Outage.branch_id == branch.id, Outage.start_at < last, or_(Outage.cleared_at.is_(None), Outage.cleared_at > first)))
    out = []
    for bay in rows:
        mine = []
        for a, s, b in claims:
            if a.bay_id != bay.id:
                continue
            j = jobs.get(s.job_id) if s else None
            v = vehicles.get(j.vehicle_id if j else b.vehicle_id if b else None)
            mine.append({"id": str(a.id), "starts_at": a.starts_at.isoformat(), "ends_at": a.ends_at.isoformat(), "blocked_until": a.blocked_until.isoformat(), "status": a.status,
                         "stage_status": s.status if s else None, "doc_no": j.doc_no if j else b.doc_no if b else a.doc_no, "vehicle": vehicle_name(v) if v else None,
                         "service": s.snapshot.get("name_en") if s else None, "service_km": s.snapshot.get("name_km") if s else None})
        out.append({**dump(bay), "allocations": sorted(mine, key=lambda x: x["starts_at"]),
                    "outages": [{"id": str(o.id), "starts_at": o.start_at.isoformat(), "ends_at": (blocked_end(o, ctx.now) or last).isoformat(), "reason": o.reason} for o in outages if o.bay_id == bay.id]})
    return ok({"branch": branch.code, "day": day.isoformat(), "opens": first.isoformat() if hours else None, "closes": last.isoformat() if hours else None, "bays": out})


@bays.router.get("/utilisation", summary="Occupied, cleaning and closed minutes per bay")
async def bay_utilisation(branch_id: Optional[uuid.UUID] = None, day: Optional[date] = None, ctx: Ctx = Depends(need("bay", "view"))):
    branch, day, hours = await _day(ctx, branch_id, day)
    if not hours:
        return ok([])
    rows = await ctx.all(select(Bay).where(Bay.branch_id == branch.id).order_by(Bay.code))
    claims = await ctx.all(select(Allocation).where(Allocation.branch_id == branch.id, Allocation.starts_at < hours[1], Allocation.blocked_until > hours[0]))
    outages = await ctx.all(select(Outage).where(Outage.branch_id == branch.id, Outage.start_at < hours[1]))
    return ok(utilisation(rows, claims, outages, *hours, ctx.now))


bays.reads("API-BAY-001/003/007")


@bays.create("API-BAY-002")
async def create_bay(ctx: Ctx, body: BayIn):
    """Add a bay with what it can do and the largest vehicle it takes (FR-025)."""
    branch = await ctx.pick_branch(body.branch_id)
    if await ctx.one(select(Bay).where(Bay.branch_id == branch.id, Bay.code == body.code)):
        raise conflict("DUPLICATE_BAY", f"{branch.code} has a bay {body.code} already", f"{branch.code} មានកន្លែង {body.code} រួចហើយ")
    row = await ctx.add(Bay(**body.model_dump(exclude={"branch_id"}), branch_id=branch.id))
    await bays.log(ctx, "CREATE", row, new=body.model_dump(exclude={"branch_id"}))
    return row


@bays.edit("API-BAY-004")
async def edit_bay(ctx: Ctx, row: Bay, body: BayEdit):
    """Change what a bay can do."""
    values = edits(body)
    if values:
        await flag_affected(ctx, Allocation.bay_id, row.id, f"The bay {row.code} was changed")
    return await bays.change(ctx, row, values)


@bays.action("activate", "API-BAY-005")
async def activate_bay(ctx: Ctx, row: Bay):
    """Use the bay again."""
    return await bays.change(ctx, row, {"active": True, "blocked_reason": None}, "ACTIVATE")


@bays.action("block", "API-BAY-006")
async def block_bay(ctx: Ctx, row: Bay, body: Reason):
    """Take the bay out of the choices and make a task for each reservation in it (FR-026)."""
    count = await flag_affected(ctx, Allocation.bay_id, row.id, f"The bay {row.code} is blocked")
    await bays.change(ctx, row, {"active": False, "blocked_reason": body.reason}, "BLOCK", body.reason)
    return {**await bays.show(ctx, row), "affected": count}


# ------------------------------------------------------------------------------------------------ allocations
class AllocationIn(Body):
    bay_id: uuid.UUID
    starts_at: datetime
    ends_at: datetime
    buffer_min: int = Field(0, ge=0, le=240)
    equipment_id: Optional[uuid.UUID] = None

    @model_validator(mode="after")
    def _order(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("The end must be after the start")
        return self


class AllocationEdit(Edit):
    bay_id: Optional[uuid.UUID] = None
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    equipment_id: Optional[uuid.UUID] = None


async def _who(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["overdue"] = bool(r.status == "held" and r.hold_until and r.hold_until <= ctx.now)


allocations = Resource("allocations", Allocation, "Allocation", "bay", search=("doc_no",), search_in={"bay_id": (Bay, ("code",)), "booking_id": (Booking, ("doc_no",))},
                       order="-starts_at", dated="starts_at", extra=_who)
allocations.reads("API-BAY-008/010/014")


async def _check_free(ctx: Ctx, branch: Branch, a: Allocation) -> None:
    calendar = await Calendar.load(ctx, branch, a.starts_at - timedelta(days=1), a.blocked_until + timedelta(days=1), lock=True, ignore=[a.id] if a.id else [])
    bay = next((b for b in calendar.bays if b.id == a.bay_id), None)
    machine = next((m for m in calendar.machines if m.id == a.equipment_id), None)
    if bay is None or (a.equipment_id and machine is None):
        raise not_found("Bay or equipment")
    if not bay.active or not calendar.free(bay.id, a.starts_at, a.blocked_until):
        raise conflict("RESOURCE_BUSY", f"{bay.code} is not free in this time", f"{bay.code} មិនទំនេរនៅពេលនេះទេ")
    if machine and (not machine.available or not calendar.free(machine.id, a.starts_at, a.blocked_until)):
        raise conflict("RESOURCE_BUSY", f"{machine.asset_tag} is not free in this time", f"{machine.asset_tag} មិនទំនេរនៅពេលនេះទេ")


@allocations.create("API-BAY-009")
async def create_allocation(ctx: Ctx, body: AllocationIn):
    """Hold a bay by hand, for example for the own vehicles."""
    bay = await ctx.get(Bay, body.bay_id, "Bay")
    branch = ctx.branch
    row = Allocation(**body.model_dump(), branch_id=branch.id, blocked_until=body.ends_at + timedelta(minutes=body.buffer_min), status="held",
                     hold_until=ctx.now + timedelta(minutes=int(rule(branch, "hold_minutes"))))
    await _check_free(ctx, branch, row)
    row.doc_no = await branch_number(ctx.db, branch, "ALC", ctx.now)
    await ctx.add(row)
    await allocations.log(ctx, "CREATE", row, new=body.model_dump() | {"bay": bay.code})
    return row


@allocations.edit("API-BAY-011")
async def edit_allocation(ctx: Ctx, row: Allocation, body: AllocationEdit):
    """Move a held claim, or a confirmed one whose work did not begin, to another bay or time."""
    must_be(row, *ACTIVE)
    stage = await ctx.db.get(Stage, row.stage_id) if row.stage_id else None
    if stage and stage.status != "planned":
        raise conflict("INVALID_STATE", "The work in this bay has begun", "ការងារនៅកន្លែងនេះបានចាប់ផ្តើមហើយ")
    values = {k: v for k, v in edits(body).items() if v is not None or k == "equipment_id"}
    values["blocked_until"] = (values.get("ends_at") or row.ends_at) + timedelta(minutes=row.buffer_min)
    if (values.get("ends_at") or row.ends_at) <= (values.get("starts_at") or row.starts_at):
        raise unprocessable("INTERVAL_INVALID", "The end must be after the start", "ពេលបញ្ចប់ត្រូវនៅក្រោយពេលចាប់ផ្តើម")
    probe = Allocation(id=row.id, **{k: values.get(k, getattr(row, k)) for k in ("bay_id", "starts_at", "blocked_until", "equipment_id")})
    await _check_free(ctx, ctx.branch, probe)
    return await allocations.change(ctx, row, values)


@allocations.action("reserve", "API-BAY-012")
async def reserve_allocation(ctx: Ctx, row: Allocation):
    """Turn a live hold into a firm claim (FR-028: not when the hold is over)."""
    must_be(row, "held", "expired")
    if row.status == "expired" or (row.hold_until and row.hold_until <= ctx.now):
        row.status = "expired"
        await ctx.refuse_and_keep(conflict("HOLD_EXPIRED", "The hold is over. Look for a free time again.", "ការកក់ទុកបានផុតកំណត់។ សូមរកពេលទំនេរម្តងទៀត។"))
    if row.booking_id:
        raise conflict("INVALID_STATE", "Confirm the booking instead", "សូមបញ្ជាក់ការកក់ជំនួសវិញ")
    return await allocations.change(ctx, row, {"status": "confirmed", "hold_until": None}, "RESERVE")


@allocations.action("release", "API-BAY-013")
async def release_allocation(ctx: Ctx, row: Allocation, body: Reason):
    """Give the bay back. This is also how a paused vehicle that was driven out frees it (FR-059)."""
    must_be(row, *ACTIVE)
    if row.stage_id:
        if (await ctx.db.get(Stage, row.stage_id)).status == "active":
            raise conflict("INVALID_STATE", "Pause or complete the stage first", "សូមផ្អាក ឬបញ្ចប់ជំហានជាមុនសិន")
    elif row.booking_id and (await ctx.db.get(Booking, row.booking_id)).status in ("held", "confirmed"):
        raise conflict("INVALID_STATE", "Cancel or move the booking instead", "សូមលុប ឬប្តូរពេលការកក់ជំនួសវិញ")
    await release(ctx, [row], body.reason)
    await allocations.log(ctx, "RELEASE", row, reason=body.reason)
    return row


# ------------------------------------------------------------------------------------------------ equipment
class EquipmentIn(Body):
    branch_id: Optional[uuid.UUID] = None
    asset_tag: str = Field(..., min_length=1, max_length=40)
    kind: str = Field(..., min_length=2, max_length=40)
    service_due: date


class EquipmentEdit(Edit):
    service_due: Optional[date] = None


class Assign(Body):
    row_version: Optional[int] = None
    allocation_id: Optional[uuid.UUID] = None


async def _due(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["status"] = "available" if r.available else "withdrawn"
        o["overdue"] = r.service_due < ctx.now.date()


equipment = Resource("equipment", Equipment, "Equipment", "bay", search=("asset_tag", "kind"), order="asset_tag", extra=_due)
equipment.reads("API-BAY-015/017/021")


@equipment.create("API-BAY-016")
async def create_equipment(ctx: Ctx, body: EquipmentIn):
    """Register a machine that stages need."""
    branch = await ctx.pick_branch(body.branch_id)
    if await ctx.one(select(Equipment).where(Equipment.branch_id == branch.id, Equipment.asset_tag == body.asset_tag)):
        raise conflict("DUPLICATE_EQUIPMENT", "This asset tag exists already", "ស្លាកឧបករណ៍នេះមានរួចហើយ")
    row = await ctx.add(Equipment(**body.model_dump(exclude={"branch_id"}), branch_id=branch.id))
    await equipment.log(ctx, "CREATE", row, new=body.model_dump(exclude={"branch_id"}))
    return row


@equipment.edit("API-BAY-018")
async def edit_equipment(ctx: Ctx, row: Equipment, body: EquipmentEdit):
    """Change the date of the next service."""
    return await equipment.change(ctx, row, edits(body))


@equipment.action("assign", "API-BAY-019")
async def assign_equipment(ctx: Ctx, row: Equipment, body: Assign):
    """Bring a machine back into use, or give it to one reservation (FR-029)."""
    if body.allocation_id is None:
        return await equipment.change(ctx, row, {"available": True}, "ASSIGN")
    if not row.available:  # FR-030
        raise conflict("RESOURCE_BUSY", f"{row.asset_tag} is withdrawn", f"{row.asset_tag} ត្រូវបានដកចេញពីការប្រើប្រាស់")
    a = await ctx.get(Allocation, body.allocation_id, "Allocation", lock=True)
    must_be(a, *ACTIVE)
    if a.branch_id != row.branch_id:
        raise unprocessable("OTHER_BRANCH", "The machine is in another branch", "ម៉ាស៊ីននៅសាខាផ្សេង")
    probe = Allocation(id=a.id, bay_id=a.bay_id, starts_at=a.starts_at, blocked_until=a.blocked_until, equipment_id=row.id)
    await _check_free(ctx, ctx.branch, probe)
    a.equipment_id = row.id
    ctx.touch(a)
    await equipment.log(ctx, "ASSIGN", row, new={"allocation": a.doc_no})
    return row


@equipment.action("withdraw", "API-BAY-020")
async def withdraw_equipment(ctx: Ctx, row: Equipment, body: Reason):
    """Take a machine out of use. Reservations that need it become tasks (FR-030)."""
    count = await flag_affected(ctx, Allocation.equipment_id, row.id, f"The equipment {row.asset_tag} is withdrawn")
    await equipment.change(ctx, row, {"available": False}, "WITHDRAW", body.reason)
    return {**await equipment.show(ctx, row), "affected": count}


# ------------------------------------------------------------------------------------------------ outages
class OutageIn(Body):
    bay_id: Optional[uuid.UUID] = None
    equipment_id: Optional[uuid.UUID] = None
    start_at: datetime
    end_at: datetime
    reason: str = Field(..., min_length=3, max_length=300)

    @model_validator(mode="after")
    def _rules(self):
        if (self.bay_id is None) == (self.equipment_id is None):
            raise ValueError("Choose a bay or a machine")
        if self.end_at <= self.start_at:
            raise ValueError("The end must be after the start")
        return self


async def _overdue(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["overdue"] = r.cleared_at is None and r.end_at <= ctx.now


outages = Resource("outages", Outage, "Outage", "bay", search=("reason",), search_in={"bay_id": (Bay, ("code",)), "equipment_id": (Equipment, ("asset_tag",))},
                   order="-start_at", dated="start_at", extra=_overdue)
outages.reads("API-BAY-022/023/026")


@outages.command("open", "API-BAY-025")
async def open_outage(ctx: Ctx, body: OutageIn):
    """Close a bay or a machine for a time (FR-031)."""
    target = await ctx.get(Bay, body.bay_id, "Bay") if body.bay_id else await ctx.get(Equipment, body.equipment_id, "Equipment")
    row = await ctx.add(Outage(**body.model_dump(), branch_id=target.branch_id))
    column = Allocation.bay_id if body.bay_id else Allocation.equipment_id
    count = await flag_affected(ctx, column, target.id, f"{getattr(target, 'code', None) or target.asset_tag} is closed", body.start_at, body.end_at)
    await outages.log(ctx, "OPEN", row, new=body.model_dump(), reason=body.reason)
    return {**await outages.show(ctx, row), "affected": count}


@outages.action("close", "API-BAY-024")
async def close_outage(ctx: Ctx, row: Outage, body: Reason):
    """A person says that the resource is safe again. The clock alone never does (FR-032)."""
    must_be(row, "open")
    return await outages.change(ctx, row, {"status": "cleared", "cleared_by": ctx.user.id, "cleared_at": ctx.now}, "CLEAR", body.reason)


routers = [bays.router, allocations.router, equipment.router, outages.router]
