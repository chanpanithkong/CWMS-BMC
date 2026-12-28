"""M10 Memberships and rewards: prepaid plans, memberships, redemptions and loyalty points."""
from datetime import datetime, timedelta
from decimal import Decimal
import math
from typing import Any, Optional
import uuid

from pydantic import Field
from sqlalchemy import func, select

from app.core.context import Ctx
from app.core.exceptions import conflict, not_found, unprocessable
from app.core.states import move
from app.models.catalogue import Service
from app.models.crm import Customer, Vehicle
from app.models.finance import Credit, Invoice, Payment
from app.models.memberships import Membership, Plan, Point, Redemption
from app.models.operations import Booking, Job
from app.services.common import get_system_settings
from app.services.policy import branch_number, cents
from app.services.resource import Body, Edit, Reason, Resource, Version, edits, must_be

ZERO = Decimal("0")
DEFAULT_HOLD_MINUTES = 60
COMPLETABLE_JOBS = ("checking", "rework", "ready", "collected")


# ------------------------------------------------------------------------------------------------ plans
class PlanIn(Body):
    code: str = Field(..., min_length=2, max_length=40)
    name: str = Field(..., min_length=2, max_length=150)
    name_km: Optional[str] = Field(None, max_length=150)
    benefit_service_id: uuid.UUID
    included_count: int = Field(..., ge=1, le=1000)
    valid_days: int = Field(..., ge=1, le=3650)
    price: Decimal = Field(..., ge=0, max_digits=14, decimal_places=2)
    currency: str = Field("USD", pattern="^(USD|KHR)$")
    terms: dict[str, Any] = Field(default_factory=dict)


class PlanEdit(Edit):
    name: Optional[str] = Field(None, min_length=2, max_length=150)
    name_km: Optional[str] = Field(None, max_length=150)
    included_count: Optional[int] = Field(None, ge=1, le=1000)
    valid_days: Optional[int] = Field(None, ge=1, le=3650)
    price: Optional[Decimal] = Field(None, ge=0, max_digits=14, decimal_places=2)
    terms: Optional[dict[str, Any]] = None


plans = Resource("plans", Plan, "Plan", "mem", search=("code", "name", "name_km"), order="-created_at")
plans.reads("API-MEM-001/003/007")


@plans.create("API-MEM-002")
async def create_plan(ctx: Ctx, body: PlanIn):
    """Create a versioned prepaid plan (FR-079)."""
    svc = await ctx.get(Service, body.benefit_service_id, "Service", scoped=False)
    if svc.status != "published":
        raise conflict("INVALID_STATE", "Only a published service can be a plan benefit", "មានតែសេវាកម្មដែលបានផ្សាយប៉ុណ្ណោះដែលអាចដាក់ក្នុងគម្រោងបាន")
    code = body.code.upper()
    last_rev = (await ctx.db.execute(select(func.max(Plan.revision)).where(Plan.code == code))).scalar() or 0
    row = await ctx.add(Plan(
        code=code,
        revision=last_rev + 1,
        name=body.name,
        name_km=body.name_km,
        benefit_service_id=svc.id,
        included_count=body.included_count,
        valid_days=body.valid_days,
        price=cents(body.price, body.currency),
        currency=body.currency,
        terms=body.terms,
        status="draft",
    ))
    await plans.log(ctx, "CREATE", row, new={"code": row.code, "revision": row.revision, "included_count": row.included_count})
    return row


@plans.edit("API-MEM-004")
async def edit_plan(ctx: Ctx, row: Plan, body: PlanEdit):
    """Edit a draft plan. Published or retired plans stay immutable so sold terms never drift (FR-080)."""
    must_be(row, "draft")
    values = {k: v for k, v in edits(body).items() if v is not None}
    if "price" in values:
        values["price"] = cents(values["price"], row.currency)
    return await plans.change(ctx, row, values)


@plans.action("publish", "API-MEM-005")
async def publish_plan(ctx: Ctx, row: Plan):
    """Publish a plan so customers can enroll (FR-079)."""
    must_be(row, "draft")
    svc = await ctx.db.get(Service, row.benefit_service_id)
    if svc is None or svc.status != "published":
        raise conflict("INVALID_STATE", "The benefit service is not published", "សេវាកម្មអត្ថប្រយោជន៍មិនទាន់បានផ្សាយទេ")
    return await plans.change(ctx, row, {"status": "published"}, "PUBLISH")


@plans.action("retire", "API-MEM-006")
async def retire_plan(ctx: Ctx, row: Plan, body: Version):
    """Retire a plan: prevents new enrollments while keeping sold contracts on their terms (FR-080)."""
    must_be(row, "published")
    return await plans.change(ctx, row, {"status": "retired"}, "RETIRE")


# ------------------------------------------------------------------------------------------------ memberships
class MembershipIn(Body):
    plan_id: uuid.UUID
    customer_id: uuid.UUID
    vehicle_id: Optional[uuid.UUID] = None
    branch_id: Optional[uuid.UUID] = None
    starts_at: Optional[datetime] = None
    sale_ref: str = Field(..., min_length=2, max_length=120)
    payment_id: Optional[uuid.UUID] = None


class MembershipEdit(Edit):
    vehicle_id: Optional[uuid.UUID] = None
    sale_ref: Optional[str] = Field(None, min_length=2, max_length=120)
    payment_id: Optional[uuid.UUID] = None


class ActivateMembership(Version):
    payment_id: Optional[uuid.UUID] = None


async def membership_balance(ctx: Ctx, m: Membership, *, expire_holds: bool = False) -> dict[str, int]:
    """Compute included, reserved, committed and available uses for a membership (FR-081, FR-083, FR-084)."""
    included = int(m.snapshot.get("included_count", 0))
    rows = await ctx.all(select(Redemption).where(Redemption.membership_id == m.id, Redemption.status.in_(("reserved", "committed"))))
    reserved = 0
    committed = 0
    for r in rows:
        if r.status == "committed":
            committed += r.units
        elif r.status == "reserved":
            if r.held_until is not None and r.held_until <= ctx.now:
                if expire_holds:
                    move(r, "released")
                    r.reversal_ref = "HOLD_EXPIRED"
                    ctx.touch(r)
            else:
                reserved += r.units
    active = m.status == "active" and m.ends_at > ctx.now
    available = max(0, included - reserved - committed) if active else 0
    return {"included_count": included, "reserved_units": reserved, "committed_units": committed, "remaining_units": available}


async def _membership_view(ctx: Ctx, rows: list[Membership], out: list[dict[str, Any]]) -> None:
    for r, o in zip(rows, out):
        bal = await membership_balance(ctx, r)
        o.update(bal)
        o["plan_code"] = r.snapshot.get("code")
        o["plan_price"] = float(r.snapshot.get("price", 0))
        o["currency"] = r.snapshot.get("currency", "USD")


memberships = Resource(
    "memberships",
    Membership,
    "Membership",
    "mem",
    search=("doc_no", "sale_ref"),
    search_in={"customer_id": (Customer, ("name", "phone")), "plan_id": (Plan, ("code", "name"))},
    extra=_membership_view,
)
memberships.reads("API-MEM-008/010/014")


@memberships.create("API-MEM-009")
async def create_membership(ctx: Ctx, body: MembershipIn):
    """Enroll a customer in a published plan. Remains pending with zero available uses until settled purchase is verified (FR-080, FR-081)."""
    branch = await ctx.pick_branch(body.branch_id)
    plan = await ctx.get(Plan, body.plan_id, "Plan", scoped=False)
    if plan.status != "published":
        raise conflict("PLAN_RETIRED", "Only a published plan can accept new enrollments", "មានតែគម្រោងដែលបានផ្សាយប៉ុណ្ណោះដែលអាចចុះឈ្មោះថ្មីបាន")
    customer = await ctx.get(Customer, body.customer_id, "Customer", scoped=False)
    if body.vehicle_id:
        await ctx.get(Vehicle, body.vehicle_id, "Vehicle", scoped=False)
    elif plan.terms.get("vehicle_specific"):
        raise unprocessable("VEHICLE_REQUIRED", "This plan is restricted to a specific vehicle", "គម្រោងនេះតម្រូវឱ្យកំណត់រថយន្តជាក់លាក់")
    starts_at = body.starts_at or ctx.now
    ends_at = starts_at + timedelta(days=plan.valid_days)
    snapshot = {
        "code": plan.code,
        "revision": plan.revision,
        "name": plan.name,
        "name_km": plan.name_km,
        "benefit_service_id": str(plan.benefit_service_id),
        "included_count": plan.included_count,
        "valid_days": plan.valid_days,
        "price": str(plan.price),
        "currency": plan.currency,
        "terms": plan.terms,
    }
    row = await ctx.add(Membership(
        branch_id=branch.id,
        plan_id=plan.id,
        customer_id=customer.id,
        vehicle_id=body.vehicle_id,
        starts_at=starts_at,
        ends_at=ends_at,
        sale_ref=body.sale_ref,
        payment_id=body.payment_id,
        status="pending",
        doc_no=await branch_number(ctx.db, branch, "MEM", ctx.now),
        snapshot=snapshot,
    ))
    await memberships.log(ctx, "CREATE", row, new={"plan": plan.code, "sale_ref": row.sale_ref})
    return row


@memberships.edit("API-MEM-011")
async def edit_membership(ctx: Ctx, row: Membership, body: MembershipEdit):
    """Update payment reference or vehicle while membership is still pending."""
    must_be(row, "pending")
    values = {k: v for k, v in edits(body).items() if v is not None}
    if "vehicle_id" in values:
        await ctx.get(Vehicle, values["vehicle_id"], "Vehicle", scoped=False)
    return await memberships.change(ctx, row, values)


@memberships.action("activate", "API-MEM-012")
async def activate_membership(ctx: Ctx, row: Membership, body: ActivateMembership):
    """Activate a membership only after verifying settled purchase payment (FR-081)."""
    if row.status == "suspended":
        if row.ends_at <= ctx.now:
            move(row, "expired")
            ctx.touch(row)
            await ctx.refuse_and_keep(conflict("MEMBERSHIP_EXPIRED", "This membership has already expired", "សមាជិកភាពនេះបានផុតកំណត់ហើយ"))
        return await memberships.change(ctx, row, {"status": "active"}, "ACTIVATE")

    must_be(row, "pending")
    price = Decimal(str(row.snapshot.get("price", "0")))
    currency = row.snapshot.get("currency", "USD")
    pay_id = body.payment_id or row.payment_id
    payment: Optional[Payment] = None
    if pay_id:
        payment = await ctx.db.get(Payment, pay_id)
    elif row.sale_ref:
        payment = await ctx.one(select(Payment).where((Payment.doc_no == row.sale_ref) | (Payment.reference == row.sale_ref)))

    if price > ZERO:
        if payment is None or payment.status not in ("verified", "applied"):
            raise conflict(
                "PAYMENT_PENDING",
                "A verified or settled purchase payment is required before activating this membership",
                "ត្រូវការការទូទាត់ដែលបានបញ្ជាក់មុនពេលដំណើរការសមាជិកភាពនេះ",
            )
        paid_value = payment.applied if payment.applied > ZERO else (payment.amount if payment.currency == currency else cents(payment.amount / payment.fx, currency))
        if paid_value < price:
            raise conflict(
                "PAYMENT_SHORT",
                f"Settled payment ({currency} {paid_value:,.2f}) is less than plan price ({currency} {price:,.2f})",
                "ចំនួនទឹកប្រាក់ដែលបានទូទាត់តិចជាងតម្លៃគម្រោង",
            )
        row.payment_id = payment.id

    move(row, "active")
    row.activated_at = ctx.now
    ctx.touch(row)
    await memberships.log(ctx, "ACTIVATE", row, new={"payment_id": str(row.payment_id) if row.payment_id else None})
    return row


@memberships.action("suspend", "API-MEM-013")
async def suspend_membership(ctx: Ctx, row: Membership, body: Reason):
    """Suspend an active membership."""
    must_be(row, "active")
    move(row, "suspended")
    ctx.touch(row)
    await memberships.log(ctx, "SUSPEND", row, reason=body.reason)
    return row


# ------------------------------------------------------------------------------------------------ redemptions
class RedemptionIn(Body):
    membership_id: uuid.UUID
    job_id: Optional[uuid.UUID] = None
    booking_id: Optional[uuid.UUID] = None
    vehicle_id: Optional[uuid.UUID] = None
    branch_id: Optional[uuid.UUID] = None
    units: int = Field(1, ge=1, le=50)
    hold_minutes: int = Field(DEFAULT_HOLD_MINUTES, ge=5, le=1440)


class RedemptionEdit(Edit):
    job_id: Optional[uuid.UUID] = None
    booking_id: Optional[uuid.UUID] = None


class ReserveRedemption(Version):
    hold_minutes: int = Field(DEFAULT_HOLD_MINUTES, ge=5, le=1440)


class CommitRedemption(Version):
    job_id: Optional[uuid.UUID] = None


class ReleaseRedemption(Version):
    reason: Optional[str] = Field(None, max_length=300)
    reversal_ref: Optional[str] = Field(None, max_length=120)


redemptions = Resource(
    "redemptions",
    Redemption,
    "Redemption",
    "mem",
    search=("doc_no", "reversal_ref"),
    search_in={"membership_id": (Membership, ("doc_no", "sale_ref")), "job_id": (Job, ("doc_no",))},
)
redemptions.reads("API-MEM-015/017/022")


async def _check_vehicle_restriction(ctx: Ctx, membership: Membership, vehicle_id: Optional[uuid.UUID], job: Optional[Job], booking: Optional[Booking]) -> Optional[uuid.UUID]:
    """FR-082: a vehicle-specific plan rejects any other vehicle."""
    resolved = vehicle_id or (job.vehicle_id if job else None) or (booking.vehicle_id if booking else None)
    if membership.vehicle_id is not None:
        if resolved is None or resolved != membership.vehicle_id:
            raise conflict(
                "VEHICLE_MISMATCH",
                "This membership is restricted to a different vehicle",
                "សមាជិកភាពនេះត្រូវបានកំណត់សម្រាប់រថយន្តផ្សេង",
            )
    return resolved


@redemptions.create("API-MEM-016")
async def create_redemption(ctx: Ctx, body: RedemptionIn):
    """Lock the remaining balance of a membership and create a reserved hold (FR-082, FR-083)."""
    branch = await ctx.pick_branch(body.branch_id)
    # Lock the membership row across branches so two branches competing for the final use serialize (FR-083)
    membership = await ctx.get(Membership, body.membership_id, "Membership", lock=True, scoped=False)
    if membership.status != "active":
        raise conflict("INVALID_STATE", f"Membership is {membership.status} and cannot be redeemed", "សមាជិកភាពមិនសកម្មទេ មិនអាចប្រើប្រាស់បានទេ")
    if membership.ends_at <= ctx.now:
        move(membership, "expired")
        ctx.touch(membership)
        await ctx.refuse_and_keep(conflict("MEMBERSHIP_EXPIRED", "This membership has expired", "សមាជិកភាពនេះបានផុតកំណត់ហើយ"))

    job = await ctx.get(Job, body.job_id, "Job") if body.job_id else None
    booking = await ctx.get(Booking, body.booking_id, "Booking") if body.booking_id else None
    vehicle_id = await _check_vehicle_restriction(ctx, membership, body.vehicle_id, job, booking)

    bal = await membership_balance(ctx, membership, expire_holds=True)
    if bal["remaining_units"] < body.units:
        raise conflict(
            "NO_REMAINING_USES",
            f"Only {bal['remaining_units']} use(s) left on {membership.doc_no}",
            f"នៅសល់តែ {bal['remaining_units']} ដងប៉ុណ្ណោះលើ {membership.doc_no}",
            bal,
        )

    row = await ctx.add(Redemption(
        branch_id=branch.id,
        membership_id=membership.id,
        job_id=job.id if job else None,
        booking_id=booking.id if booking else None,
        vehicle_id=vehicle_id,
        units=body.units,
        held_until=ctx.now + timedelta(minutes=body.hold_minutes),
        status="reserved",
        doc_no=await branch_number(ctx.db, branch, "RDM", ctx.now),
    ))
    await redemptions.log(ctx, "RESERVE", row, new={"membership": membership.doc_no, "units": row.units})
    return row


@redemptions.edit("API-MEM-018")
async def edit_redemption(ctx: Ctx, row: Redemption, body: RedemptionEdit):
    """Link a job or booking to a reserved redemption."""
    must_be(row, "reserved")
    membership = await ctx.get(Membership, row.membership_id, "Membership", scoped=False)
    values = {k: v for k, v in edits(body).items() if v is not None}
    job = await ctx.get(Job, values["job_id"], "Job") if "job_id" in values else None
    booking = await ctx.get(Booking, values["booking_id"], "Booking") if "booking_id" in values else None
    await _check_vehicle_restriction(ctx, membership, row.vehicle_id, job, booking)
    return await redemptions.change(ctx, row, values)


@redemptions.action("reserve", "API-MEM-019")
async def reserve_redemption(ctx: Ctx, row: Redemption, body: ReserveRedemption):
    """Extend or re-confirm a live reservation hold on a membership balance (FR-083)."""
    must_be(row, "reserved")
    membership = await ctx.get(Membership, row.membership_id, "Membership", lock=True, scoped=False)
    if membership.status != "active" or membership.ends_at <= ctx.now:
        raise conflict("INVALID_STATE", "Membership is no longer active", "សមាជិកភាពលែងសកម្មហើយ")
    row.held_until = ctx.now + timedelta(minutes=body.hold_minutes)
    ctx.touch(row)
    await redemptions.log(ctx, "RESERVE", row, new={"held_until": row.held_until.isoformat()})
    return row


@redemptions.action("commit", "API-MEM-020")
async def commit_redemption(ctx: Ctx, row: Redemption, body: CommitRedemption):
    """Commit a reserved benefit once at authorized completion (FR-084)."""
    must_be(row, "reserved")
    membership = await ctx.get(Membership, row.membership_id, "Membership", lock=True, scoped=False)
    if membership.status not in ("active", "suspended"):
        raise conflict("INVALID_STATE", "Membership is not active", "សមាជិកភាពមិនសកម្មទេ")
    if row.held_until is not None and row.held_until <= ctx.now:
        move(row, "released")
        row.reversal_ref = "HOLD_EXPIRED"
        ctx.touch(row)
        await ctx.refuse_and_keep(conflict("HOLD_EXPIRED", "This reservation hold has expired", "ការកក់អត្ថប្រយោជន៍នេះបានផុតកំណត់ហើយ"))
    job_id = body.job_id or row.job_id
    if job_id is not None:
        job = await ctx.get(Job, job_id, "Job")
        if job.status not in COMPLETABLE_JOBS:
            raise conflict("INVALID_STATE", "Complete the work before committing the prepaid wash", "សូមបញ្ចប់ការងារមុនពេលកាត់ប្រើសមាជិកភាព")
        await _check_vehicle_restriction(ctx, membership, row.vehicle_id, job, None)
        row.job_id = job.id
    move(row, "committed")
    row.committed_at = ctx.now
    row.held_until = None
    ctx.touch(row)
    await redemptions.log(ctx, "COMMIT", row, new={"units": row.units, "job_id": str(row.job_id) if row.job_id else None})
    return row


@redemptions.action("release", "API-MEM-021")
async def release_redemption(ctx: Ctx, row: Redemption, body: ReleaseRedemption):
    """Release an unused hold and restore availability (FR-087)."""
    must_be(row, "reserved")
    move(row, "released")
    row.held_until = None
    row.reversal_ref = body.reversal_ref or "RELEASED"
    ctx.touch(row)
    await redemptions.log(ctx, "RELEASE", row, new={"units": row.units}, reason=body.reason)
    return row


async def release_booking_redemptions(ctx: Ctx, booking_id: uuid.UUID, reason: str = "Booking cancelled") -> int:
    """FR-087: restore any reserved membership benefits tied to a cancelled appointment."""
    held = await ctx.all(select(Redemption).where(Redemption.booking_id == booking_id, Redemption.status == "reserved").with_for_update())
    for r in held:
        move(r, "released")
        r.held_until = None
        r.reversal_ref = f"CANCEL:{booking_id}"
        ctx.touch(r)
        await redemptions.log(ctx, "RELEASE", r, new={"units": r.units}, reason=reason)
    return len(held)


# ------------------------------------------------------------------------------------------------ points
class AwardPoints(Body):
    invoice_id: uuid.UUID
    reason: Optional[str] = Field(None, max_length=300)


class ReversePoints(Version):
    credit_id: Optional[uuid.UUID] = None
    points: Optional[int] = Field(None, ge=1)
    reason: str = Field(..., min_length=3, max_length=300)


points = Resource(
    "points",
    Point,
    "Point entry",
    "mem",
    search=("reason",),
    search_in={"customer_id": (Customer, ("name", "phone")), "invoice_id": (Invoice, ("doc_no",))},
    order="-event_at",
    dated="event_at",
)
points.reads("API-MEM-023/024")


@points.command("award", "API-MEM-026")
async def award_points(ctx: Ctx, body: AwardPoints):
    """Award loyalty points on eligible settled spend: 1 point per whole USD (FR-085, AC-085)."""
    invoice = await ctx.get(Invoice, body.invoice_id, "Invoice", lock=True)
    if invoice.status != "settled":
        raise conflict("INVOICE_NOT_SETTLED", "Points are awarded only on settled invoices", "ពិន្ទុត្រូវបានផ្តល់តែលើវិក្កយបត្រដែលបានទូទាត់រួចប៉ុណ្ណោះ")
    already = await ctx.one(select(Point).where(Point.invoice_id == invoice.id, Point.delta > 0))
    if already is not None:
        return already
    eligible = invoice.total - invoice.tax - invoice.credited
    if invoice.currency == "KHR":
        rate = Decimal(str((await get_system_settings(ctx.db)).exchange_rate_khr or 4000))
        eligible = eligible / rate
    earned = int(math.floor(max(ZERO, eligible)))
    if earned <= 0:
        raise unprocessable("NO_ELIGIBLE_SPEND", "No eligible settled spend for points", "គ្មានការចំណាយដែលមានសិទ្ធិទទួលពិន្ទុទេ")
    row = await ctx.add(Point(
        branch_id=invoice.branch_id,
        customer_id=invoice.customer_id,
        invoice_id=invoice.id,
        delta=earned,
        reason=body.reason or f"Settled invoice {invoice.doc_no}",
        event_at=ctx.now,
    ))
    await points.log(ctx, "AWARD", row, new={"invoice": invoice.doc_no, "delta": earned})
    return row


@points.action("reverse", "API-MEM-025")
async def reverse_points(ctx: Ctx, row: Point, body: ReversePoints):
    """Append a compensating negative point entry for a posted credit (FR-086, AC-086)."""
    if row.delta <= 0:
        raise conflict("INVALID_STATE", "Only an awarded point entry can be reversed", "អាចបញ្ច្រាសបានតែពិន្ទុដែលបានផ្តល់ប៉ុណ្ណោះ")
    invoice = await ctx.get(Invoice, row.invoice_id, "Invoice", lock=True)
    already_reversed = abs(
        (await ctx.db.execute(select(func.coalesce(func.sum(Point.delta), 0)).where(Point.prior_id == row.id, Point.delta < 0))).scalar() or 0
    )
    remaining_award = row.delta - already_reversed
    if remaining_award <= 0:
        raise conflict("ALREADY_REVERSED", "All points from this award have already been reversed", "ពិន្ទុទាំងអស់នៃការផ្តល់នេះត្រូវបានបញ្ច្រាសរួចហើយ")

    credit_id: Optional[uuid.UUID] = None
    if body.credit_id is not None:
        credit = await ctx.get(Credit, body.credit_id, "Credit")
        if credit.invoice_id != invoice.id or credit.status != "posted":
            raise unprocessable("INVALID_CREDIT", "Credit must be posted on the same invoice", "ឥណទានត្រូវតែបានកត់ត្រាលើវិក្កយបត្រដូចគ្នា")
        existing_for_credit = await ctx.one(select(Point).where(Point.credit_id == credit.id))
        if existing_for_credit is not None:
            return existing_for_credit
        amt = credit.amount
        if invoice.currency == "KHR":
            rate = Decimal(str((await get_system_settings(ctx.db)).exchange_rate_khr or 4000))
            amt = amt / rate
        to_reverse = min(remaining_award, int(math.floor(max(ZERO, amt))))
        credit_id = credit.id
    elif body.points is not None:
        if body.points > remaining_award:
            raise unprocessable("POINTS_LIMIT", f"At most {remaining_award} point(s) can be reversed", f"អាចបញ្ច្រាសបានច្រើនបំផុត {remaining_award} ពិន្ទុ")
        to_reverse = body.points
    else:
        to_reverse = remaining_award

    if to_reverse <= 0:
        raise unprocessable("NO_POINTS_TO_REVERSE", "Nothing to reverse for this credit", "គ្មានពិន្ទុត្រូវបញ្ច្រាសទេ")

    comp = await ctx.add(Point(
        branch_id=row.branch_id,
        customer_id=row.customer_id,
        invoice_id=row.invoice_id,
        credit_id=credit_id,
        delta=-to_reverse,
        reason=body.reason,
        prior_id=row.id,
        event_at=ctx.now,
    ))
    await points.log(ctx, "REVERSE", comp, new={"prior_id": str(row.id), "delta": comp.delta}, reason=body.reason)
    return comp


routers = [plans.router, memberships.router, redemptions.router, points.router]
