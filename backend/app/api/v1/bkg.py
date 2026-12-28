"""M05 Bookings and walk-in queue."""
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any, Optional
import uuid

from fastapi import APIRouter, Depends
from pydantic import Field, model_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.crm import CLASS, make_custodian
from app.core.context import Ctx, need
from app.core.database import get_db
from app.core.exceptions import conflict, not_found, unprocessable
from app.core.states import move
from app.models.auth import Branch
from app.models.crm import Custodian, Customer, Vehicle
from app.models.finance import Payment
from app.models.operations import Allocation, Booking, Reminder, Ticket, Waitlist
from app.schemas.common import ok
from app.services.common import next_document_number
from app.services.outbox import reminder_is_current, send_reminder
from app.services.policy import branch_number, business_date, local, opening, rule
from app.services.pricing import Item, Items, make_scope
from app.services.resource import Body, Edit, Reason, Resource, Version, edits, must_be
from app.services.schedule import ACTIVE, Calendar, busy, claim, describe, plan_or_refuse, promise, release

CHANNEL = "^(counter|phone|online|chat)$"
MESSAGE_CHANNEL = "^(sms|chat|email)$"


async def party(ctx: Ctx, customer_id: uuid.UUID, vehicle_id: uuid.UUID) -> tuple[Customer, Vehicle]:
    customer, vehicle = await ctx.db.get(Customer, customer_id), await ctx.db.get(Vehicle, vehicle_id)
    if customer is None or vehicle is None:
        raise not_found("Customer or vehicle")
    if customer.status != "active":
        raise conflict("CUSTOMER_MERGED", "This profile was merged into another one", "ប្រវត្តិរូបនេះត្រូវបានបញ្ចូលទៅក្នុងប្រវត្តិរូបផ្សេង")
    have = await ctx.all(select(Custodian).where(Custodian.vehicle_id == vehicle.id, Custodian.status == "assigned"))
    if not any(c.customer_id == customer.id for c in have):  # the first person is the owner; a later one may not take the vehicle without a proof
        await make_custodian(ctx, vehicle.id, customer.id, "contact" if have else "owner")
    return customer, vehicle


# ------------------------------------------------------------------------------------------------ bookings
class BookingIn(Body):
    customer_id: uuid.UUID
    vehicle_id: uuid.UUID
    branch_id: Optional[uuid.UUID] = None
    requested_at: datetime
    channel: str = Field("counter", pattern=CHANNEL)
    items: list[Item] = Items


class BookingEdit(Edit):
    channel: Optional[str] = Field(None, pattern=CHANNEL)
    items: Optional[list[Item]] = Field(None, min_length=1, max_length=20)


class Search(Body):
    branch_id: Optional[uuid.UUID] = None
    class_code: str = Field(..., pattern=CLASS)
    items: list[Item] = Items
    day: Optional[date] = None
    after: Optional[datetime] = None


class Cancel(Reason):
    outcome: str = Field("cancelled", pattern="^(cancelled|missed)$")


class Reschedule(Version):
    requested_at: datetime


async def claims_of(ctx: Ctx, booking_id: uuid.UUID, only_active: bool = True) -> list[Allocation]:
    stmt = select(Allocation).where(Allocation.booking_id == booking_id).order_by(Allocation.sequence_no, Allocation.starts_at)
    return await ctx.all(stmt.where(Allocation.status.in_(ACTIVE)) if only_active else stmt)


async def deposits(ctx: Ctx, booking_id: uuid.UUID) -> list[Payment]:
    return await ctx.all(select(Payment).where(Payment.booking_id == booking_id, Payment.status.in_(("verified", "applied"))))


async def _summary(ctx: Ctx, rows, out):
    paid: dict[uuid.UUID, Decimal] = {}
    for p in await ctx.all(select(Payment).where(Payment.booking_id.in_([r.id for r in rows]), Payment.status.in_(("verified", "applied")))) if rows else []:
        paid[p.booking_id] = paid.get(p.booking_id, Decimal("0")) + p.amount - p.refunded
    for r, o in zip(rows, out):
        items = r.scope.get("items", [])
        o["services"], o["services_km"] = " + ".join(i["name_en"] for i in items), " + ".join(i["name_km"] for i in items)
        o["overdue"] = r.status == "held" and bool(r.hold_until) and r.hold_until <= ctx.now
        o["deposit"] = float(paid.get(r.id, 0))


async def _allocations(ctx: Ctx, row: Booking, out: dict) -> None:
    from app.api.v1.bay import allocations

    out["allocations"] = await allocations.present(ctx, await claims_of(ctx, row.id, only_active=False))
    ticket = await ctx.one(select(Ticket).where(Ticket.booking_id == row.id))
    out["ticket"] = {"id": str(ticket.id), "token": ticket.token, "status": ticket.status} if ticket else None


bookings = Resource("bookings", Booking, "Booking", "bkg", search=("doc_no",), search_in={"customer_id": (Customer, ("name", "phone")), "vehicle_id": (Vehicle, ("plate", "normalized_plate"))},
                    order="-requested_at", dated="requested_at", extra=_summary, detail=_allocations)


@bookings.router.post("/availability", summary="Free times for these services on one day")
async def availability(body: Search, ctx: Ctx = Depends(need("bkg", "view"))):
    branch = await ctx.pick_branch(body.branch_id)
    scope = await make_scope(ctx, body.items, body.class_code)
    day = body.day or business_date(branch, ctx.now)
    hours = opening(branch, day)
    if not hours or not scope["stages"]:
        return ok([])
    calendar = await Calendar.load(ctx, branch, hours[0] - timedelta(days=1), hours[1] + timedelta(days=1))
    found = calendar.search(scope["stages"], body.class_code, max(hours[0], body.after or hours[0]), hours[1], limit=48, step=15)
    return ok([{"starts_at": s[0].starts_at.isoformat(), "promised_at": promise(branch, s).isoformat(), "stages": [describe(x) for x in s]} for s in found])


bookings.reads("API-BKG-001/003/009")


async def _secure(ctx: Ctx, branch: Branch, row: Booking, start: datetime, status: str) -> None:
    """All stages or none (FR-034): the old claims are ignored while planning and given back in the same transaction."""
    old = await claims_of(ctx, row.id)
    slots = await plan_or_refuse(ctx, branch, row.scope["stages"], row.scope["class_code"], start, ignore=[a.id for a in old])
    await release(ctx, [a for a in old if a.status in ACTIVE], "Replaced by a new time")
    row.hold_until = ctx.now + timedelta(minutes=int(rule(branch, "hold_minutes"))) if status == "held" else None
    row.requested_at, row.promised_at = start, promise(branch, slots)
    await claim(ctx, branch, slots, status=status, booking_id=row.id, hold_until=row.hold_until)


@bookings.create("API-BKG-002")
async def create_booking(ctx: Ctx, body: BookingIn):
    """Hold a time for a vehicle. Every bay and machine it needs is reserved until the hold ends."""
    branch = await ctx.pick_branch(body.branch_id)
    customer, vehicle = await party(ctx, body.customer_id, body.vehicle_id)
    row = await _new_booking(ctx, branch, customer, vehicle, body.requested_at, body.channel, await make_scope(ctx, body.items, vehicle.class_code), "held")
    await bookings.log(ctx, "CREATE", row, new={"doc_no": row.doc_no, "requested_at": row.requested_at.isoformat()})
    return row


async def _new_booking(ctx: Ctx, branch: Branch, customer: Customer, vehicle: Vehicle, start: datetime, channel: str, scope: dict[str, Any], status: str) -> Booking:
    row = Booking(customer_id=customer.id, vehicle_id=vehicle.id, branch_id=branch.id, requested_at=start, channel=channel, scope=scope, status="held",
                  cancellation_policy={k: rule(branch, k) for k in ("grace_minutes", "forfeit_deposit")}, doc_no=await branch_number(ctx.db, branch, "BKG", ctx.now))
    await ctx.add(row)
    await _secure(ctx, branch, row, start, status)
    row.status = status
    return row


@bookings.edit("API-BKG-004")
async def edit_booking(ctx: Ctx, row: Booking, body: BookingEdit):
    """Change the services of a held booking; the bays are planned again."""
    must_be(row, "held")
    values = {k: v for k, v in edits(body).items() if v is not None and k != "items"}
    if body.items:
        values["scope"] = await make_scope(ctx, body.items, row.scope["class_code"])
    await bookings.change(ctx, row, values)
    if body.items:
        await _secure(ctx, ctx.branch, row, row.requested_at, "held")
    return row


@bookings.action("reserve", "API-BKG-005")
async def reserve_booking(ctx: Ctx, row: Booking):
    """Secure all bays again and start a new hold."""
    must_be(row, "held")
    await _secure(ctx, ctx.branch, row, row.requested_at, "held")
    ctx.touch(row)
    await bookings.log(ctx, "RESERVE", row, new={"hold_until": row.hold_until.isoformat()})
    return row


@bookings.action("confirm", "API-BKG-006")
async def confirm_booking(ctx: Ctx, row: Booking):
    """Confirm the time that was quoted, while the hold is alive (FR-035)."""
    must_be(row, "held")
    claims = await claims_of(ctx, row.id)
    if row.hold_until is None or row.hold_until <= ctx.now or len(claims) != len(row.scope["stages"]):
        move(row, "expired")
        for a in claims:
            a.status = "expired"
        await ctx.db.flush()
        calendar = await Calendar.load(ctx, ctx.branch, ctx.now - timedelta(days=1), ctx.now + timedelta(days=5))
        fresh = calendar.search(row.scope["stages"], row.scope["class_code"], max(row.requested_at, ctx.now), max(row.requested_at, ctx.now) + timedelta(days=2), limit=3)
        await bookings.log(ctx, "EXPIRE", row)
        await ctx.refuse_and_keep(conflict("HOLD_EXPIRED", "The hold is over. Choose a time again.", "ការកក់ទុកបានផុតកំណត់។ សូមជ្រើសរើសពេលម្តងទៀត។",
                                           {"alternatives": [s[0].starts_at.isoformat() for s in fresh]}))
    move(row, "confirmed")
    row.hold_until = None
    for a in claims:
        a.status, a.hold_until = "confirmed", None
        ctx.touch(a)
    ctx.touch(row)
    await _plan_reminder(ctx, row)
    await bookings.log(ctx, "CONFIRM", row, new={"promised_at": row.promised_at.isoformat()})
    return row


async def _plan_reminder(ctx: Ctx, row: Booking) -> None:
    """A new schedule makes the older reminders worthless (FR-040)."""
    old = await ctx.all(select(Reminder).where(Reminder.booking_id == row.id, Reminder.status == "scheduled"))
    channel = old[-1].channel if old else "sms"
    for r in old:
        r.status = "suppressed"
        ctx.touch(r)
    at = row.requested_at - timedelta(minutes=int(rule(ctx.branch, "reminder_minutes")))
    if row.status == "confirmed" and at > ctx.now:
        await ctx.add(Reminder(booking_id=row.id, branch_id=row.branch_id, channel=channel, scheduled_at=at, revision=row.revision))
    await ctx.db.flush()


@bookings.action("cancel", "API-BKG-007")
async def cancel_booking(ctx: Ctx, row: Booking, body: Cancel):
    """Cancel, or record that nobody came. A deposit without a clear rule goes to a manager (FR-042)."""
    must_be(row, "held", "confirmed")
    if body.outcome == "missed" and ctx.now < row.requested_at + timedelta(minutes=int(row.cancellation_policy.get("grace_minutes") or 0)):
        raise conflict("TOO_EARLY", "The waiting time for this customer is not over", "ពេលរង់ចាំអតិថិជននេះមិនទាន់ផុតទេ")
    move(row, "expired" if row.status == "held" else body.outcome)
    row.closing_reason, row.hold_until = body.reason, None
    ctx.touch(row)
    await release(ctx, await claims_of(ctx, row.id), body.reason)
    from app.api.v1.memberships import release_booking_redemptions

    await release_booking_redemptions(ctx, row.id, body.reason)
    await _plan_reminder(ctx, row)
    kept = [p for p in await deposits(ctx, row.id) if p.invoice_id is None and p.amount > p.refunded]
    row.deposit_decision = "none"
    if kept:
        forfeit = body.outcome == "missed" and row.cancellation_policy.get("forfeit_deposit") is True
        row.deposit_decision = "forfeit" if forfeit else "review"
        if not forfeit:
            money = ", ".join(f"{p.currency} {p.amount - p.refunded:,.2f}" for p in kept)
            await ctx.review("deposit", f"{row.doc_no} was {body.outcome}: decide about the deposit of {money}", "bookings", row.id, row.branch_id, f"/bkg/bookings?id={row.id}")
    await bookings.log(ctx, body.outcome.upper(), row, new={"deposit": row.deposit_decision}, reason=body.reason)
    return row


@bookings.action("reschedule", "API-BKG-008")
async def reschedule_booking(ctx: Ctx, row: Booking, body: Reschedule):
    """Move to another time. The old time is kept until the new one is secured."""
    must_be(row, "held", "confirmed")
    old = row.requested_at
    await _secure(ctx, ctx.branch, row, body.requested_at, row.status)
    row.revision += 1
    ctx.touch(row)
    await ctx.db.flush()
    await _plan_reminder(ctx, row)
    await bookings.log(ctx, "RESCHEDULE", row, old={"requested_at": old.isoformat()}, new={"requested_at": row.requested_at.isoformat(), "revision": row.revision})
    return row


# ------------------------------------------------------------------------------------------------ tickets
class Arrival(Body):
    booking_id: Optional[uuid.UUID] = None
    customer_id: Optional[uuid.UUID] = None
    vehicle_id: Optional[uuid.UUID] = None
    branch_id: Optional[uuid.UUID] = None
    priority_reason: Optional[str] = Field(None, max_length=200)

    @model_validator(mode="after")
    def _who(self):
        if not self.booking_id and not (self.customer_id and self.vehicle_id):
            raise ValueError("Choose a booking, or a customer and a vehicle")
        return self


class Call(Version):
    counter: Optional[str] = Field(None, max_length=30)


tickets = Resource("tickets", Ticket, "Ticket", "bkg", search=("token", "doc_no"), search_in={"customer_id": (Customer, ("name", "phone")), "vehicle_id": (Vehicle, ("plate", "normalized_plate"))},
                   order="-arrival_at", dated="arrival_at")
tickets.reads("API-BKG-010/011/014")


@tickets.command("register", "API-BKG-013")
async def register_ticket(ctx: Ctx, body: Arrival):
    """The vehicle is here. Scanning it twice gives the same ticket (FR-036)."""
    booking = await ctx.get(Booking, body.booking_id, "Booking", lock=True) if body.booking_id else None
    branch = ctx.branch if booking else await ctx.pick_branch(body.branch_id)
    customer_id, vehicle_id = (booking.customer_id, booking.vehicle_id) if booking else (body.customer_id, body.vehicle_id)
    await ctx.db.execute(select(Vehicle.id).where(Vehicle.id == vehicle_id).with_for_update())  # two counters scan the same vehicle
    have = await ctx.one(select(Ticket).where(Ticket.booking_id == booking.id)) if booking else None
    have = have or await ctx.one(select(Ticket).where(Ticket.vehicle_id == vehicle_id, Ticket.branch_id == branch.id, Ticket.status.in_(("waiting", "called"))))
    if have:
        return have
    if booking:
        must_be(booking, "confirmed")
        move(booking, "arrived")
        ctx.touch(booking)
        for r in await ctx.all(select(Reminder).where(Reminder.booking_id == booking.id, Reminder.status == "scheduled")):
            r.status = "suppressed"
        await bookings.log(ctx, "ARRIVE", booking)
    else:
        await party(ctx, customer_id, vehicle_id)
    day = business_date(branch, ctx.now)
    number = await next_document_number(ctx.db, f"{branch.code}-Q-{day.isoformat()}", with_year=False, pad=1)
    row = await ctx.add(Ticket(booking_id=booking.id if booking else None, customer_id=customer_id, vehicle_id=vehicle_id, branch_id=branch.id, token="Q" + number.rsplit("-", 1)[1],
                               business_date=day, arrival_at=ctx.now, priority_reason=body.priority_reason or None, status="waiting",
                               doc_no=await branch_number(ctx.db, branch, "TKT", ctx.now)))
    await tickets.log(ctx, "REGISTER", row, new={"token": row.token})
    return row


@tickets.action("call", "API-BKG-012")
async def call_ticket(ctx: Ctx, row: Ticket, body: Call):
    """Call the number to a counter."""
    must_be(row, "waiting", "called")
    return await tickets.change(ctx, row, {"status": "called", "called_at": ctx.now, "counter": body.counter or row.counter}, "CALL")


@tickets.action("withdraw", "Appendix H")
async def withdraw_ticket(ctx: Ctx, row: Ticket, body: Reason):
    """The customer left before intake."""
    must_be(row, "waiting")
    if row.booking_id:
        await release(ctx, await claims_of(ctx, row.booking_id), body.reason)
    return await tickets.change(ctx, row, {"status": "withdrawn"}, "WITHDRAW", body.reason)


public = APIRouter(prefix="/public", tags=["public"])


@public.get("/queue/{branch_code}", summary="Numbers for the screen in the waiting room: no plate, no name, no phone (FR-037)")
async def public_queue(branch_code: str, db: AsyncSession = Depends(get_db)):
    from app.core.context import clock

    branch = (await db.execute(select(Branch).where(Branch.code == branch_code.upper(), Branch.is_active.is_(True)))).scalar_one_or_none()
    if branch is None:
        raise not_found("Branch")
    rows = (await db.execute(select(Ticket).where(Ticket.branch_id == branch.id, Ticket.business_date == business_date(branch, clock()), Ticket.status.in_(("waiting", "called")))
                             .order_by(Ticket.arrival_at))).scalars().all()
    called = sorted((t for t in rows if t.status == "called"), key=lambda t: t.called_at, reverse=True)
    return ok({"branch": branch.name_en, "branch_km": branch.name_km or branch.name_en, "called": [{"token": t.token, "counter": t.counter} for t in called[:6]],
               "waiting": [t.token for t in sorted((t for t in rows if t.status == "waiting"), key=lambda t: (t.priority_reason is None, t.arrival_at))]})


# ------------------------------------------------------------------------------------------------ waitlist
class WaitIn(Body):
    customer_id: uuid.UUID
    vehicle_id: uuid.UUID
    branch_id: Optional[uuid.UUID] = None
    earliest: datetime
    latest: datetime
    items: list[Item] = Items

    @model_validator(mode="after")
    def _order(self):
        if self.latest <= self.earliest:
            raise ValueError("The latest time must be after the earliest")
        return self


class WaitEdit(Edit):
    earliest: Optional[datetime] = None
    latest: Optional[datetime] = None


class Offer(Version):
    starts_at: Optional[datetime] = None
    minutes: int = Field(15, ge=1, le=240)


async def _wanted(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        items = r.requirements.get("items", [])
        o["services"], o["services_km"] = " + ".join(i["name_en"] for i in items), " + ".join(i["name_km"] for i in items)


waitlist = Resource("waitlist", Waitlist, "Waiting request", "bkg", search_in={"customer_id": (Customer, ("name", "phone")), "vehicle_id": (Vehicle, ("plate", "normalized_plate"))},
                    order="earliest", dated="earliest", extra=_wanted)
waitlist.reads("API-BKG-015/017/021")


@waitlist.create("API-BKG-016")
async def create_wait(ctx: Ctx, body: WaitIn):
    """Remember a customer who wants a time that is full."""
    branch = await ctx.pick_branch(body.branch_id)
    _, vehicle = await party(ctx, body.customer_id, body.vehicle_id)
    row = await ctx.add(Waitlist(**body.model_dump(exclude={"items", "branch_id"}), branch_id=branch.id, requirements=await make_scope(ctx, body.items, vehicle.class_code)))
    await waitlist.log(ctx, "CREATE", row, new=body.model_dump(mode="json"))
    return row


@waitlist.edit("API-BKG-018")
async def edit_wait(ctx: Ctx, row: Waitlist, body: WaitEdit):
    """Change the time window."""
    must_be(row, "waiting")
    values = {k: v for k, v in edits(body).items() if v}
    if (values.get("latest") or row.latest) <= (values.get("earliest") or row.earliest):
        raise unprocessable("INTERVAL_INVALID", "The latest time must be after the earliest", "ពេលយឺតបំផុតត្រូវនៅក្រោយពេលឆាប់បំផុត")
    return await waitlist.change(ctx, row, values)


@waitlist.action("offer", "API-BKG-019")
async def offer_wait(ctx: Ctx, row: Waitlist, body: Offer):
    """Offer a free time that fits all stages (FR-038). The offer reserves nothing."""
    must_be(row, "waiting", "offered")
    stages, class_code = row.requirements["stages"], row.requirements["class_code"]
    if body.starts_at:
        if not row.earliest <= body.starts_at <= row.latest:
            raise unprocessable("OUTSIDE_WINDOW", "The customer cannot come at this time", "អតិថិជនមិនអាចមកនៅពេលនេះបានទេ")
        await plan_or_refuse(ctx, ctx.branch, stages, class_code, body.starts_at)
        start = body.starts_at
    else:
        calendar = await Calendar.load(ctx, ctx.branch, row.earliest - timedelta(days=1), row.latest + timedelta(days=2))
        found = calendar.search(stages, class_code, row.earliest, row.latest + timedelta(minutes=1), limit=1)
        if not found:
            raise busy()
        start = found[0][0].starts_at
    return await waitlist.change(ctx, row, {"status": "offered", "offered_start": start, "offer_until": ctx.now + timedelta(minutes=body.minutes)}, "OFFER")


@waitlist.action("accept", "API-BKG-020")
async def accept_wait(ctx: Ctx, row: Waitlist):
    """Take the offer. The time is checked again, and never taken from somebody else (FR-039)."""
    must_be(row, "offered")
    if row.offer_until <= ctx.now:
        await waitlist.change(ctx, row, {"status": "waiting", "offer_until": None, "offered_start": None}, "OFFER_EXPIRED")
        await ctx.refuse_and_keep(conflict("OFFER_EXPIRED", "This offer is over. Offer a time again.", "ការផ្តល់ជូននេះបានផុតកំណត់។ សូមផ្តល់ពេលម្តងទៀត។"))
    customer, vehicle = await party(ctx, row.customer_id, row.vehicle_id)
    booking = await _new_booking(ctx, ctx.branch, customer, vehicle, row.offered_start, "phone", row.requirements, "confirmed")
    await _plan_reminder(ctx, booking)
    await bookings.log(ctx, "CONFIRM", booking, new={"doc_no": booking.doc_no, "from": "waitlist"})
    return await waitlist.change(ctx, row, {"status": "accepted", "booking_id": booking.id}, "ACCEPT")


# ------------------------------------------------------------------------------------------------ reminders
class ReminderIn(Body):
    booking_id: uuid.UUID
    channel: str = Field("sms", pattern=MESSAGE_CHANNEL)
    scheduled_at: datetime


class ReminderEdit(Edit):
    channel: Optional[str] = Field(None, pattern=MESSAGE_CHANNEL)
    scheduled_at: Optional[datetime] = None


reminders = Resource("reminders", Reminder, "Reminder", "bkg", search=("channel",), search_in={"booking_id": (Booking, ("doc_no",))}, order="-scheduled_at", dated="scheduled_at")
reminders.reads("API-BKG-022/024/028")


@reminders.create("API-BKG-023")
async def create_reminder(ctx: Ctx, body: ReminderIn):
    """Plan another reminder for the schedule that is valid now."""
    booking = await ctx.get(Booking, body.booking_id, "Booking")
    must_be(booking, "confirmed")
    row = await ctx.add(Reminder(**body.model_dump(), branch_id=booking.branch_id, revision=booking.revision))
    await reminders.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@reminders.edit("API-BKG-025")
async def edit_reminder(ctx: Ctx, row: Reminder, body: ReminderEdit):
    """Change time or channel."""
    must_be(row, "scheduled")
    return await reminders.change(ctx, row, {k: v for k, v in edits(body).items() if v})


@reminders.action("dispatch", "API-BKG-026")
async def dispatch_reminder(ctx: Ctx, row: Reminder):
    """Send it now, if it still tells the truth (FR-040)."""
    must_be(row, "scheduled")
    booking = await reminder_is_current(ctx.db, row)
    if booking is None:
        await reminders.change(ctx, row, {"status": "suppressed"}, "SUPPRESS", "The schedule changed")
        await ctx.refuse_and_keep(conflict("REMINDER_OUTDATED", "The booking was moved or cancelled. This reminder is not sent.", "ការកក់ត្រូវបានប្តូរ ឬលុប។ ការរំលឹកនេះមិនត្រូវបានផ្ញើទេ។"))
    await send_reminder(ctx.db, row, booking, local(ctx.branch, booking.requested_at).strftime("%d/%m/%Y %H:%M"), ctx.branch.name_en, ctx.now)
    await reminders.log(ctx, "DISPATCH", row, new={"message": row.delivery_ref})
    return row


@reminders.action("suppress", "API-BKG-027")
async def suppress_reminder(ctx: Ctx, row: Reminder, body: Reason):
    """Do not send it."""
    must_be(row, "scheduled")
    return await reminders.change(ctx, row, {"status": "suppressed"}, "SUPPRESS", body.reason)


routers = [bookings.router, tickets.router, waitlist.router, reminders.router, public]
