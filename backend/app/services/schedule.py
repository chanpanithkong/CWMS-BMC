"""Who may use which bay when. All reservations of the system go through `claim` (FR-025 to 033)."""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Optional
import uuid

from sqlalchemy import select, update

from app.core.context import Ctx
from app.core.exceptions import conflict, unprocessable
from app.models.auth import Branch
from app.models.crm import VEHICLE_CLASSES
from app.models.operations import Allocation, Bay, Equipment, Outage, Stage
from app.services.policy import business_date, opening, rule

ACTIVE = ("held", "confirmed")
SLACK = timedelta(minutes=60)  # a vehicle may wait this long between two stages before the time is not offered


@dataclass
class Slot:
    stage: dict[str, Any]
    bay: Bay
    equipment: Optional[Equipment]
    starts_at: datetime
    ends_at: datetime

    @property
    def blocked_until(self) -> datetime:
        return self.ends_at + timedelta(minutes=self.stage["cleanup_min"])


def fits(bay: Bay, bay_type: str, class_code: str) -> bool:
    return bay.active and bay.capability == bay_type and VEHICLE_CLASSES.index(bay.max_class) >= VEHICLE_CLASSES.index(class_code)


async def expire_holds(ctx: Ctx, branch_id: uuid.UUID) -> None:
    """FR-028: claims whose time is over give the bay back before anybody looks for a free one."""
    await ctx.db.execute(update(Allocation).where(Allocation.branch_id == branch_id, Allocation.status == "held", Allocation.hold_until <= ctx.now)
                         .values(status="expired").execution_options(synchronize_session="fetch"))


class Calendar:
    """The bays and machines of one branch with everything that blocks them. Loaded once, then asked many times."""

    def __init__(self, ctx: Ctx, branch: Branch):
        self.ctx, self.branch = ctx, branch
        self.bays: list[Bay] = []
        self.machines: list[Equipment] = []
        self.busy: dict[uuid.UUID, list[tuple[datetime, datetime, Optional[uuid.UUID]]]] = {}

    @classmethod
    async def load(cls, ctx: Ctx, branch: Branch, first: datetime, last: datetime, lock: bool = False, ignore: Iterable[uuid.UUID] = ()) -> "Calendar":
        """`lock`: hold the bays and machines, always in the order of their ids, until the transaction ends. `ignore`: own claims that will be replaced."""
        me, now, skip = cls(ctx, branch), ctx.now, set(ignore)
        for model, into in ((Bay, me.bays), (Equipment, me.machines)):
            stmt = select(model).where(model.branch_id == branch.id).order_by(model.id)
            into.extend(await ctx.all(stmt.with_for_update().execution_options(populate_existing=True) if lock else stmt))
        if lock:
            await expire_holds(ctx, branch.id)
        me.bays.sort(key=lambda b: (VEHICLE_CLASSES.index(b.max_class), b.code))  # keep the large bays for large vehicles
        claims = (await ctx.db.execute(
            select(Allocation, Stage.status).outerjoin(Stage, Stage.id == Allocation.stage_id)
            .where(Allocation.branch_id == branch.id, Allocation.status.in_(ACTIVE), Allocation.starts_at < last))).all()
        for a, stage_status in claims:
            end = a.blocked_until
            if stage_status in ("active", "paused") and end < now:  # FR-059: the vehicle is still inside, whatever the plan said
                end = now + timedelta(minutes=max(a.buffer_min, 1))
            if a.id in skip or end <= first or (a.status == "held" and a.hold_until and a.hold_until <= now):
                continue
            me.busy.setdefault(a.bay_id, []).append((a.starts_at, end, a.id))
            if a.equipment_id:
                me.busy.setdefault(a.equipment_id, []).append((a.starts_at, end, a.id))
        for o in await ctx.all(select(Outage).where(Outage.branch_id == branch.id, Outage.start_at < last)):
            end = blocked_end(o, now)
            if end is None or end > first:
                me.busy.setdefault(o.bay_id or o.equipment_id, []).append((o.start_at, end or last + timedelta(days=365), None))
        return me

    def free(self, resource_id: uuid.UUID, start: datetime, end: datetime) -> bool:
        """Half-open intervals: work may start in the minute in which the cleaning before it ends."""
        return all(e <= start or s >= end for s, e, _ in self.busy.get(resource_id, ()))

    def place(self, stage: dict[str, Any], class_code: str, start: datetime, bay_id: Optional[uuid.UUID] = None) -> Optional[Slot]:
        end = start + timedelta(minutes=stage["duration_min"])
        until = end + timedelta(minutes=stage["cleanup_min"])
        kind = stage.get("equipment_kind")
        machine = next((m for m in self.machines if m.kind == kind and m.available and self.free(m.id, start, until)), None) if kind else None
        if kind and machine is None:
            return None
        bay = next((b for b in self.bays if fits(b, stage["bay_type"], class_code) and (bay_id is None or b.id == bay_id) and self.free(b.id, start, until)), None)
        return Slot(stage, bay, machine, start, end) if bay else None

    def plan(self, stages: list[dict[str, Any]], class_code: str, start: datetime, latest: Optional[datetime] = None) -> Optional[list[Slot]]:
        """All stages or nothing. The first one starts exactly at `start`, the others as soon as a bay is free."""
        slots: list[Slot] = []
        day = opening(self.branch, business_date(self.branch, start))
        if day is None or start < day[0]:
            return None
        added: list[uuid.UUID] = []
        try:
            at = start
            for n, stage in enumerate(stages):
                slot, latest_start = None, at if n == 0 else at + SLACK
                while slot is None and at <= latest_start:
                    slot = self.place(stage, class_code, at)
                    if slot is None:
                        at += timedelta(minutes=5)
                if slot is None or slot.ends_at > day[1] or (latest and slot.ends_at > latest):
                    return None
                slots.append(slot)
                for r in filter(None, (slot.bay.id, slot.equipment.id if slot.equipment else None)):
                    self.busy.setdefault(r, []).append((slot.starts_at, slot.blocked_until, None))
                    added.append(r)
                at = slot.ends_at + timedelta(minutes=stage["wait_min"])
            return slots
        finally:
            for r in added:
                self.busy[r].pop()

    def search(self, stages: list[dict[str, Any]], class_code: str, first: datetime, last: datetime, limit: int = 8, step: int = 15) -> list[list[Slot]]:
        """Possible starts on quarter hours, for the customer to choose from."""
        found: list[list[Slot]] = []
        at = max(first, self.ctx.now)
        at = at.replace(second=0, microsecond=0)
        if at < max(first, self.ctx.now) or at.minute % step:
            at += timedelta(minutes=step - at.minute % step)
        while at < last and len(found) < limit:
            slots = self.plan(stages, class_code, at)
            if slots:
                found.append(slots)
            at += timedelta(minutes=step)
        return found


def blocked_end(o: Outage, now: datetime) -> Optional[datetime]:
    """FR-032: the planned end does not open a resource again, only a person does. None = still closed."""
    if o.cleared_at:
        return o.cleared_at
    return o.end_at if o.end_at > now else None


def busy(alternative: Optional[list[Slot]] = None, code: str = "RESOURCE_BUSY") -> Exception:
    return conflict(code, "No bay is free for all stages at this time", "មិនមានកន្លែងទំនេរសម្រាប់គ្រប់ជំហាននៅពេលនេះទេ",
                    {"alternative": [describe(s) for s in alternative]} if alternative else None)


def describe(s: Slot) -> dict[str, Any]:
    return {"service_id": s.stage["service_id"], "name_en": s.stage["name_en"], "name_km": s.stage["name_km"], "bay_id": str(s.bay.id), "bay": s.bay.code,
            "equipment": s.equipment.asset_tag if s.equipment else None, "starts_at": s.starts_at.isoformat(), "ends_at": s.ends_at.isoformat(),
            "blocked_until": s.blocked_until.isoformat()}


def promise(branch: Branch, slots: list[Slot]) -> datetime:
    return slots[-1].ends_at + timedelta(minutes=int(rule(branch, "promise_margin_minutes")))


async def claim(ctx: Ctx, branch: Branch, slots: list[Slot], *, status: str, booking_id: Optional[uuid.UUID] = None, hold_until: Optional[datetime] = None,
                stage_ids: Optional[list[uuid.UUID]] = None) -> list[Allocation]:
    """Write the reservations. The caller has loaded the calendar with `lock=True` in the same transaction."""
    rows = []
    for n, s in enumerate(slots):
        rows.append(await ctx.add(Allocation(
            branch_id=branch.id, bay_id=s.bay.id, booking_id=booking_id, stage_id=stage_ids[n] if stage_ids else None, starts_at=s.starts_at, ends_at=s.ends_at,
            hold_until=hold_until, buffer_min=s.stage["cleanup_min"], equipment_id=s.equipment.id if s.equipment else None, blocked_until=s.blocked_until,
            sequence_no=n + 1, service_id=uuid.UUID(s.stage["service_id"]), status=status)))
    return rows


async def plan_or_refuse(ctx: Ctx, branch: Branch, stages: list[dict[str, Any]], class_code: str, start: datetime, ignore: Iterable[uuid.UUID] = ()) -> list[Slot]:
    """Lock the branch, find the slots for one start, or answer 409 with the next time that is possible."""
    if start < ctx.now - timedelta(minutes=5):
        raise unprocessable("IN_THE_PAST", "This time is already over", "ពេលវេលានេះបានកន្លងផុតហើយ")
    day = opening(branch, business_date(branch, start))
    if day is None or not day[0] <= start < day[1]:
        raise unprocessable("OUTSIDE_HOURS", f"{branch.code} is closed at this time", f"សាខា {branch.code} បិទនៅពេលនេះ")
    calendar = await Calendar.load(ctx, branch, start - timedelta(days=1), start + timedelta(days=3), lock=True, ignore=ignore)
    slots = calendar.plan(stages, class_code, start)
    if slots is None:
        later = calendar.search(stages, class_code, start, start + timedelta(days=2), limit=1)
        raise busy(later[0] if later else None)
    return slots


def merged_minutes(intervals: list[tuple[datetime, datetime]], first: datetime, last: datetime) -> float:
    """Minutes inside [first, last) that are covered by at least one interval (FR-031: closures count once)."""
    total, at = 0.0, first
    for s, e in sorted(intervals):
        s, e = max(s, at), min(e, last)
        if e > s:
            total += (e - s).total_seconds() / 60
            at = e
    return total


async def release(ctx: Ctx, rows: Iterable[Allocation], reason: str) -> None:
    for a in rows:
        if a.status == "held" or a.status == "confirmed":
            a.status = "released"
            a.release_reason = reason
            ctx.touch(a)
    await ctx.db.flush()


# ---------------------------------------------------------------------------- a stage really begins and ends
async def _next_start(ctx: Ctx, a: Allocation, column: Any, value: Any) -> Optional[datetime]:
    return (await ctx.db.execute(select(Allocation.starts_at).where(column == value, Allocation.id != a.id, Allocation.status.in_(ACTIVE), Allocation.starts_at >= a.starts_at)
                                 .order_by(Allocation.starts_at).limit(1))).scalar()


async def _fit(ctx: Ctx, a: Allocation, ends_at: datetime) -> bool:
    """Set the end, but never over the next reservation of the bay or machine. False = the next one is affected."""
    until, whole = ends_at + timedelta(minutes=a.buffer_min), True
    for column, value in ((Allocation.bay_id, a.bay_id), (Allocation.equipment_id, a.equipment_id)):
        limit = await _next_start(ctx, a, column, value) if value else None
        if limit and limit < until:
            until, whole = max(limit, a.starts_at + timedelta(seconds=1)), False
    a.ends_at, a.blocked_until = min(ends_at, until), until
    if a.ends_at <= a.starts_at:
        a.ends_at = a.starts_at + timedelta(seconds=1)
        a.blocked_until = max(a.blocked_until, a.ends_at)
    await ctx.db.flush()
    return whole


async def occupy(ctx: Ctx, branch: Branch, a: Allocation, minutes: int, bay_id: Optional[uuid.UUID] = None, class_code: str = "MOTO", bay_type: str = "") -> bool:
    """The vehicle drives in now: check the real state of the bay, then move the claim to the real time."""
    now = ctx.now
    calendar = await Calendar.load(ctx, branch, now - timedelta(days=1), now + timedelta(days=1), lock=True, ignore=[a.id])
    bay = next((b for b in calendar.bays if b.id == (bay_id or a.bay_id)), None)
    if bay is None or not fits(bay, bay_type or bay.capability, class_code):
        raise conflict("RESOURCE_BUSY", "This bay cannot be used for this stage", "កន្លែងនេះមិនអាចប្រើសម្រាប់ជំហាននេះបានទេ")
    for r in filter(None, (bay.id, a.equipment_id)):
        if not calendar.free(r, now, now + timedelta(minutes=1)):
            raise conflict("RESOURCE_BUSY", f"{bay.code if r == bay.id else 'The equipment'} is still in use or closed", f"{bay.code} កំពុងប្រើ ឬបិទ")
    a.bay_id, a.starts_at = bay.id, now
    a.ends_at = a.blocked_until = now + timedelta(seconds=1)
    if a.status == "held":
        a.status = "confirmed"
    ctx.touch(a)
    return await _fit(ctx, a, now + timedelta(minutes=max(minutes, 1)))


async def leave(ctx: Ctx, a: Allocation, at: datetime) -> bool:
    """The stage is over: the bay stays closed only for the cleaning."""
    ctx.touch(a)
    return await _fit(ctx, a, at)


def utilisation(bays: list[Bay], claims: list[Allocation], outages: list[Outage], first: datetime, last: datetime, now: datetime) -> list[dict[str, Any]]:
    """FR-033: work, cleaning and closures are three numbers. Capacity = opening time less closures."""
    rows = []
    for bay in bays:
        mine = [a for a in claims if a.bay_id == bay.id and a.status == "confirmed"]
        closed = merged_minutes([(o.start_at, blocked_end(o, now) or max(last, now)) for o in outages if o.bay_id == bay.id], first, last)
        busy_min = merged_minutes([(a.starts_at, a.ends_at) for a in mine], first, last)
        with_cleaning = merged_minutes([(a.starts_at, a.blocked_until) for a in mine], first, last)
        capacity = (last - first).total_seconds() / 60 - closed
        rows.append({"bay_id": str(bay.id), "bay": bay.code, "occupied_min": round(busy_min, 1), "cleanup_min": round(with_cleaning - busy_min, 1), "closed_min": round(closed, 1),
                     "capacity_min": round(capacity, 1), "percent": round(busy_min / capacity * 100, 1) if capacity > 0 else 0})
    return rows
