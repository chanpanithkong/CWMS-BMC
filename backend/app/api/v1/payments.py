"""M12 Payments and reconciliation."""
from datetime import datetime
from decimal import Decimal
from typing import Any, Optional
import uuid

from pydantic import Field, model_validator
from sqlalchemy import select

from app.api.v1.billing import booking_of_job, settle
from app.core.context import Ctx
from app.core.exceptions import AppException, conflict, forbidden, unprocessable
from app.core.states import move
from app.models.auth import User
from app.models.custody import KeyCustody
from app.models.finance import Credit, Invoice, Journal, Payment, Refund, Shift
from app.models.operations import Booking, Stage
from app.models.people import ProviderEvent
from app.models.platform import Terminal
from app.models.stock import Movement, Receipt
from app.services.common import get_system_settings, next_document_number
from app.services.policy import branch_number, cents
from app.services.resource import Body, Edit, Reason, Resource, Version, edits, must_be, other_person, plain

ZERO = Decimal("0")
METHOD = "^(cash|qr|card|bank)$"
RIEL_STEP = Decimal("0.02")  # the smallest note is 100 riel: up to two cents cannot be paid in cash
IN_THE_AIR = ("submitted", "uncertain", "verified")


# ------------------------------------------------------------------------------------------------ shifts
class OpenShift(Body):
    terminal_id: uuid.UUID
    opening: Decimal = Field(ZERO, ge=0, max_digits=14, decimal_places=2)
    opening_khr: Decimal = Field(ZERO, ge=0, max_digits=14, decimal_places=0)


class CloseShift(Version):
    counted: Decimal = Field(..., ge=0, max_digits=14, decimal_places=2)
    counted_khr: Decimal = Field(ZERO, ge=0, max_digits=14, decimal_places=0)
    variance_reason: Optional[str] = Field(None, max_length=500)


async def expected_cash(ctx: Ctx, row: Shift) -> dict[str, Decimal]:
    """FR-100: only cash that went through this drawer. QR and card money never lies in it."""
    out = {"USD": row.opening, "KHR": row.opening_khr}
    for p in await ctx.all(select(Payment).where(Payment.shift_id == row.id, Payment.method == "cash", Payment.status.in_(("verified", "applied")))):
        out[p.currency] += p.amount
    for r in await ctx.all(select(Refund).where(Refund.shift_id == row.id, Refund.status == "paid")):
        out[r.currency] -= r.amount
    return out


async def _shift_view(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        if r.status == "open":
            live = await expected_cash(ctx, r)
            o["expected"], o["expected_khr"] = float(live["USD"]), float(live["KHR"])
        if r.counted is not None:
            o["variance"], o["variance_khr"] = float(r.counted - r.expected), float((r.counted_khr or ZERO) - (r.expected_khr or ZERO))
            o["needs_approval"] = bool(o["variance"] or o["variance_khr"]) and r.variance_approved_by is None


async def _shift_detail(ctx: Ctx, row: Shift, out: dict) -> None:
    out["payments"] = await payments.present(ctx, await ctx.all(select(Payment).where(Payment.shift_id == row.id).order_by(Payment.created_at)))
    keys = await ctx.all(select(KeyCustody).where(KeyCustody.branch_id == row.branch_id).order_by(KeyCustody.since))
    paused = await ctx.all(select(Stage).where(Stage.branch_id == row.branch_id, Stage.status == "paused"))
    out["open_work"] = {"keys": [{"tag": k.tag, "holder": k.holder_ref, "since": k.since.isoformat()} for k in keys], "paused": [{"doc_no": s.doc_no, "name": s.snapshot.get("name_en")} for s in paused]}


shifts = Resource("shifts", Shift, "Shift", "pay", search=("doc_no",), search_in={"cashier_id": (User, ("full_name_en", "username"))}, extra=_shift_view, detail=_shift_detail)
shifts.reads("API-PAY-017/018/021")


async def my_shift(ctx: Ctx, branch_id: uuid.UUID) -> Shift:
    row = await ctx.one(select(Shift).where(Shift.cashier_id == ctx.user.id, Shift.status == "open", Shift.branch_id == branch_id).with_for_update())
    if row is None:
        raise conflict("SHIFT_REQUIRED", "Open your drawer first. Cash needs a shift.", "សូមបើកវេនរបស់អ្នកជាមុនសិន។ សាច់ប្រាក់ត្រូវការវេន។")
    return row


@shifts.command("open", "API-PAY-020")
async def open_shift(ctx: Ctx, body: OpenShift):
    """Start a drawer with counted money."""
    terminal = await ctx.get(Terminal, body.terminal_id, "Terminal")
    if terminal.status != "paired":
        raise conflict("TERMINAL_REVOKED", "This device is not paired", "ឧបករណ៍នេះមិនបានភ្ជាប់ទេ")
    if ctx.terminal is not None and ctx.terminal.id != terminal.id:
        raise conflict("OTHER_TERMINAL", "Open the drawer of the device you are using", "សូមបើកវេននៃឧបករណ៍ដែលអ្នកកំពុងប្រើ")
    have = await ctx.one(select(Shift).where(Shift.status == "open", (Shift.cashier_id == ctx.user.id) | (Shift.terminal_id == terminal.id)))
    if have:
        raise conflict("SHIFT_OPEN", f"The shift {have.doc_no} is still open", f"វេន {have.doc_no} នៅបើកនៅឡើយ")
    row = await ctx.add(Shift(branch_id=terminal.branch_id, terminal_id=terminal.id, cashier_id=ctx.user.id, opening=body.opening, opening_khr=body.opening_khr, status="open",
                              doc_no=await branch_number(ctx.db, ctx.branch, "SHF", ctx.now)))
    await shifts.log(ctx, "OPEN", row, new={"opening": body.opening, "opening_khr": body.opening_khr})
    return row


@shifts.action("close", "API-PAY-019")
async def close_shift(ctx: Ctx, row: Shift, body: CloseShift):
    """Count the drawer. A difference needs a reason and later a manager (FR-101)."""
    must_be(row, "open")
    if row.cashier_id != ctx.user.id and not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER"):
        raise forbidden("Only the cashier or a manager can close this drawer")
    if await ctx.one(select(Payment).where(Payment.shift_id == row.id, Payment.method == "cash", Payment.status == "submitted")):
        raise conflict("PAYMENTS_OPEN", "A cash payment of this shift is not finished", "ការទូទាត់សាច់ប្រាក់ក្នុងវេននេះមិនទាន់ចប់ទេ")
    live = await expected_cash(ctx, row)
    differs = body.counted != live["USD"] or body.counted_khr != live["KHR"]
    if differs and not body.variance_reason:
        raise unprocessable("VARIANCE_REASON", f"The drawer differs by USD {body.counted - live['USD']:,.2f} and KHR {body.counted_khr - live['KHR']:,.0f}. Write the reason.",
                            "សាច់ប្រាក់មិនត្រូវគ្នា។ សូមសរសេរមូលហេតុ។", {"variance": float(body.counted - live["USD"]), "variance_khr": float(body.counted_khr - live["KHR"])})
    row.counted, row.counted_khr, row.expected, row.expected_khr = body.counted, body.counted_khr, live["USD"], live["KHR"]
    row.variance_reason, row.closed_at = body.variance_reason if differs else None, ctx.now
    move(row, "closed")
    ctx.touch(row)
    if differs:
        await ctx.review("cash_variance", f"{row.doc_no}: difference of USD {row.counted - row.expected:,.2f} and KHR {row.counted_khr - row.expected_khr:,.0f}", "shifts", row.id, row.branch_id, f"/pay/shifts?id={row.id}")
    await shifts.log(ctx, "CLOSE", row, new={"counted": row.counted, "expected": row.expected, "counted_khr": row.counted_khr, "expected_khr": row.expected_khr}, reason=row.variance_reason)
    return row


@shifts.action("approve-variance", "FR-101")
async def approve_variance(ctx: Ctx, row: Shift):
    """A manager has looked at the difference."""
    must_be(row, "closed")
    other_person(row.cashier_id, ctx, "this difference")
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
        raise forbidden("A manager or finance officer has to approve a difference")
    if row.counted == row.expected and row.counted_khr == row.expected_khr:
        raise conflict("INVALID_STATE", "There is no difference", "មិនមានភាពខុសគ្នាទេ")
    return await shifts.change(ctx, row, {"variance_approved_by": ctx.user.id}, "APPROVE_VARIANCE", row.variance_reason)


# ------------------------------------------------------------------------------------------------ payments
class PaymentIn(Body):
    invoice_id: Optional[uuid.UUID] = None
    booking_id: Optional[uuid.UUID] = None
    method: str = Field(..., pattern=METHOD)
    amount: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2)
    currency: str = Field("USD", pattern="^(USD|KHR)$")
    reference: Optional[str] = Field(None, min_length=3, max_length=100)

    @model_validator(mode="after")
    def _target(self):
        if (self.invoice_id is None) == (self.booking_id is None):
            raise ValueError("A payment is for a bill or, as a deposit, for a booking")
        if self.currency == "KHR" and self.amount != self.amount.to_integral_value():
            raise ValueError("Riel has no cents")
        return self


class PaymentEdit(Edit):
    amount: Optional[Decimal] = Field(None, gt=0, max_digits=14, decimal_places=2)
    reference: Optional[str] = Field(None, min_length=3, max_length=100)


class Outcome(Version):
    outcome: str = Field("verified", pattern="^(verified|uncertain|failed)$")
    confirmation: Optional[str] = Field(None, min_length=3, max_length=200)


class Apply(Version):
    invoice_id: Optional[uuid.UUID] = None


payments = Resource("payments", Payment, "Payment", "pay", search=("doc_no", "reference"), search_in={"invoice_id": (Invoice, ("doc_no",)), "booking_id": (Booking, ("doc_no",))}, hide=("operation_key",))
payments.reads("API-PAY-001/003/008")


async def _value(ctx: Ctx, amount: Decimal, currency: str, base: str, due: Optional[Decimal]) -> dict[str, Any]:
    """FR-104: the rate of this moment is stored with the payment, together with the rounding."""
    fx, version = Decimal("1"), None
    if currency != base:
        s = await get_system_settings(ctx.db)
        rate = Decimal(str(s.exchange_rate_khr))
        fx, version = (rate, f"KHR/USD {rate.normalize():f}") if currency == "KHR" else (Decimal("1") / rate, f"USD/KHR {rate.normalize():f}")
    applied, rounding = cents(amount / fx, base), ZERO
    if due is not None and currency == "KHR" and base == "USD" and applied != due and abs(due - applied) <= RIEL_STEP:
        rounding, applied = due - applied, due
    return {"fx": fx, "rate_version": version, "applied": applied, "rounding": rounding}


async def _due(ctx: Ctx, invoice: Invoice, but: Optional[uuid.UUID] = None) -> Decimal:
    """What is still open, less the money that is on its way."""
    waiting = [p for p in await ctx.all(select(Payment).where(Payment.invoice_id == invoice.id, Payment.status.in_(IN_THE_AIR))) if p.id != but]
    return invoice.balance - sum((p.applied for p in waiting), ZERO)


async def _check_amount(ctx: Ctx, row: Payment) -> None:
    if row.invoice_id:
        invoice = await ctx.get(Invoice, row.invoice_id, "Invoice", lock=True)
        if invoice.status != "issued":
            raise conflict("INVALID_STATE", f"The bill is {invoice.status}", f"វិក្កយបត្រស្ថិតក្នុងស្ថានភាព {invoice.status}")
        due = await _due(ctx, invoice, row.id)
        for k, v in (await _value(ctx, row.amount, row.currency, invoice.currency, due)).items():
            setattr(row, k, v)
        if row.applied > due:
            raise unprocessable("OVERPAYMENT", f"Only {invoice.currency} {due:,.2f} is open", f"នៅសល់តែ {invoice.currency} {due:,.2f}", {"due": float(due)})
        return
    booking = await ctx.get(Booking, row.booking_id, "Booking")
    must_be(booking, "held", "confirmed", "arrived")
    for k, v in (await _value(ctx, row.amount, row.currency, ctx.branch.currency, None)).items():
        setattr(row, k, v)


@payments.create("API-PAY-002")
async def create_payment(ctx: Ctx, body: PaymentIn):
    """Prepare a payment for a bill, or a deposit for a booking."""
    target = await ctx.get(Invoice, body.invoice_id, "Invoice") if body.invoice_id else await ctx.get(Booking, body.booking_id, "Booking")
    if body.method != "cash" and body.reference and await ctx.one(select(Payment).where(Payment.method == body.method, Payment.reference == body.reference)):
        raise conflict("DUPLICATE_REFERENCE", f"The reference {body.reference} was used already", f"លេខយោង {body.reference} ត្រូវបានប្រើរួចហើយ")
    row = Payment(**body.model_dump(), id=uuid.uuid4(), branch_id=target.branch_id, status="draft", operation_key=f"{ctx.user.id}:{ctx.operation.key}"[:120])
    if body.method == "cash":
        row.reference = None
    await _check_amount(ctx, row)
    row.doc_no = await branch_number(ctx.db, ctx.branch, "RCP", ctx.now)
    await ctx.add(row)
    await payments.log(ctx, "CREATE", row, new={"amount": row.amount, "currency": row.currency, "method": row.method})
    return row


@payments.edit("API-PAY-004")
async def edit_payment(ctx: Ctx, row: Payment, body: PaymentEdit):
    """Correct a draft."""
    must_be(row, "draft")
    await payments.change(ctx, row, {k: v for k, v in edits(body).items() if v})
    await _check_amount(ctx, row)
    return row


@payments.action("submit", "API-PAY-005")
async def submit_payment(ctx: Ctx, row: Payment):
    """Take the money, or ask the provider for it."""
    must_be(row, "draft")
    if row.method == "cash":
        row.shift_id = (await my_shift(ctx, row.branch_id)).id
    elif not row.reference:
        raise unprocessable("REFERENCE_REQUIRED", "Give the reference of the transaction", "សូមបញ្ជាក់លេខយោងប្រតិបត្តិការ")
    await _check_amount(ctx, row)
    move(row, "submitted")
    ctx.touch(row)
    await payments.log(ctx, "SUBMIT", row)
    return row


async def mark_verified(ctx: Ctx, row: Payment, how: str) -> None:
    move(row, "verified")
    row.confirmed_at, row.confirmation = ctx.now, how
    ctx.touch(row)
    await ctx.db.flush()
    await payments.log(ctx, "VERIFY", row, new={"confirmation": how})


@payments.action("verify", "API-PAY-006")
async def verify_payment(ctx: Ctx, row: Payment, body: Outcome):
    """Is the money really here? Cash: the cashier counted it. Everything else: the provider told us, or somebody else saw it on the bank statement (FR-097)."""
    must_be(row, "submitted", "uncertain")
    if body.outcome != "verified":
        if row.method != "cash" and not body.confirmation:
            raise unprocessable("REASON_REQUIRED", "Write what the provider said", "សូមសរសេរអ្វីដែលអ្នកផ្តល់សេវាបានប្រាប់")
        move(row, body.outcome)
        row.confirmation = body.confirmation
        ctx.touch(row)
        if body.outcome == "uncertain":
            await ctx.review("payment_uncertain", f"{row.doc_no}: the result of {row.currency} {row.amount:,.2f} ({row.reference}) is unknown", "payments", row.id, row.branch_id, f"/pay/payments?id={row.id}")
        await payments.log(ctx, body.outcome.upper(), row, reason=body.confirmation)
        return row
    if row.method == "cash":
        if row.shift_id is None or (await ctx.db.get(Shift, row.shift_id)).cashier_id != ctx.user.id:
            raise forbidden("The cashier who took the money has to count it")
        await mark_verified(ctx, row, "Counted")
        return row
    event = await ctx.one(select(ProviderEvent).where(ProviderEvent.payment_id == row.id, ProviderEvent.outcome.in_(("matched", "reconciled"))))
    if event is None:
        if not body.confirmation or not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
            raise conflict("PAYMENT_PENDING", "The provider has not confirmed this payment. A manager or finance officer can confirm it from the bank statement.",
                           "អ្នកផ្តល់សេវាមិនទាន់បញ្ជាក់ការទូទាត់នេះទេ។ អ្នកគ្រប់គ្រង ឬមន្ត្រីហិរញ្ញវត្ថុអាចបញ្ជាក់ពីរបាយការណ៍ធនាគារ។")
        other_person(row.created_by, ctx, "this confirmation")
    await mark_verified(ctx, row, f"Provider event {event.event_ref}" if event else body.confirmation)
    return row


async def apply_to(ctx: Ctx, row: Payment, invoice: Invoice) -> None:
    must_be(row, "verified")
    if invoice.status != "issued":
        raise conflict("INVALID_STATE", f"The bill is {invoice.status}", f"វិក្កយបត្រស្ថិតក្នុងស្ថានភាព {invoice.status}")
    if row.is_deposit:
        booking = await booking_of_job(ctx, invoice.job_id)
        if booking is None or booking.id != row.booking_id:
            raise conflict("OTHER_VISIT", "This deposit belongs to another booking", "ប្រាក់កក់នេះជារបស់ការកក់ផ្សេង")
        row.applied = min(row.applied, await _due(ctx, invoice, row.id))  # what is left over can be paid back
        row.invoice_id = invoice.id
    if row.applied <= 0 or row.applied > invoice.balance:
        raise unprocessable("OVERPAYMENT", "Nothing is open on this bill", "វិក្កយបត្រនេះគ្មានប្រាក់ត្រូវបង់ទេ")
    move(row, "applied")
    row.applied_at = ctx.now
    ctx.touch(row)
    invoice.paid += row.applied
    await payments.log(ctx, "APPLY", row, new={"invoice": invoice.doc_no, "applied": row.applied})
    await settle(ctx, invoice)


@payments.action("apply", "API-PAY-007")
async def apply_payment(ctx: Ctx, row: Payment, body: Apply):
    """Use the money for one bill, and for one only (FR-096)."""
    must_be(row, "verified")
    if row.invoice_id and body.invoice_id and row.invoice_id != body.invoice_id:
        raise conflict("ALREADY_APPLIED", "This payment is for another bill", "ការទូទាត់នេះសម្រាប់វិក្កយបត្រផ្សេង")
    if not (row.invoice_id or body.invoice_id):
        raise unprocessable("INVOICE_REQUIRED", "Choose the bill", "សូមជ្រើសរើសវិក្កយបត្រ")
    invoice = await ctx.get(Invoice, row.invoice_id or body.invoice_id, "Invoice", lock=True)
    await apply_to(ctx, row, invoice)
    return row


# ------------------------------------------------------------------------------------------------ refunds
class RefundIn(Body):
    payment_id: uuid.UUID
    credit_id: Optional[uuid.UUID] = None
    amount: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2)
    reason: str = Field(..., min_length=5, max_length=500)


class RefundEdit(Edit):
    amount: Optional[Decimal] = Field(None, gt=0, max_digits=14, decimal_places=2)
    reason: Optional[str] = Field(None, min_length=5, max_length=500)


class SubmitRefund(Version):
    provider_ref: Optional[str] = Field(None, min_length=3, max_length=100)


class ReconcileRefund(Version):
    outcome: str = Field(..., pattern="^(paid|uncertain|failed)$")
    provider_ref: Optional[str] = Field(None, min_length=3, max_length=100)
    evidence: str = Field(..., min_length=3, max_length=300)


refunds = Resource("refunds", Refund, "Refund", "pay", search=("doc_no", "reason", "provider_ref"), search_in={"payment_id": (Payment, ("doc_no", "reference"))})
refunds.reads("API-PAY-009/011/016")


async def _refundable(ctx: Ctx, payment: Payment, credit: Optional[Credit], but: Optional[uuid.UUID] = None) -> Decimal:
    """FR-098: at most what was paid, and for a bill at most what was credited. Refunds on their way count."""
    mine = [r for r in await ctx.all(select(Refund).where(Refund.payment_id == payment.id, Refund.status != "failed")) if r.id != but]
    left = payment.amount - sum((r.amount for r in mine), ZERO)
    if payment.status == "verified" and payment.invoice_id is None:
        return left
    if credit is None:
        over = payment.amount - cents(payment.applied * payment.fx, payment.currency) if payment.is_deposit else ZERO  # part of a deposit that the bill did not need
        return min(left, max(over, ZERO))
    others = [r for r in await ctx.all(select(Refund).where(Refund.credit_id == credit.id, Refund.status != "failed")) if r.id != but]
    paid_with = {p.id: p for p in await ctx.all(select(Payment).where(Payment.id.in_([r.payment_id for r in others])))} if others else {}
    used = sum((r.amount / paid_with[r.payment_id].fx for r in others), ZERO)
    invoice = await ctx.db.get(Invoice, credit.invoice_id)
    free = min(credit.amount + credit.tax - used, -invoice.balance - sum(((r.amount / paid_with[r.payment_id].fx) for r in others if r.status != "paid"), ZERO))
    return min(left, cents(max(free, ZERO) * payment.fx, payment.currency))


async def _check_refund(ctx: Ctx, row: Refund) -> None:
    payment = await ctx.get(Payment, row.payment_id, "Payment", lock=True)
    must_be(payment, "verified", "applied")
    credit = await ctx.get(Credit, row.credit_id, "Credit") if row.credit_id else None
    if credit:
        must_be(credit, "posted")
        if credit.invoice_id != payment.invoice_id:
            raise unprocessable("OTHER_INVOICE", "The credit and the payment are not for the same bill", "ឥណទាន និងការទូទាត់មិនមែនសម្រាប់វិក្កយបត្រតែមួយទេ")
    limit = await _refundable(ctx, payment, credit, row.id)
    if row.amount > limit:
        raise unprocessable("REFUND_LIMIT", f"At most {payment.currency} {limit:,.2f} can be paid back", f"អាចសងវិញបានច្រើនបំផុត {payment.currency} {limit:,.2f}", {"limit": float(limit)})


@refunds.create("API-PAY-010")
async def create_refund(ctx: Ctx, body: RefundIn):
    """Ask to pay money back."""
    payment = await ctx.get(Payment, body.payment_id, "Payment", lock=True)
    row = Refund(**body.model_dump(), id=uuid.uuid4(), branch_id=payment.branch_id, currency=payment.currency, status="draft")
    await _check_refund(ctx, row)
    row.doc_no = await branch_number(ctx.db, ctx.branch, "RFD", ctx.now)
    await ctx.add(row)
    await refunds.log(ctx, "CREATE", row, new={"payment": payment.doc_no, "amount": row.amount}, reason=body.reason)
    return row


@refunds.edit("API-PAY-012")
async def edit_refund(ctx: Ctx, row: Refund, body: RefundEdit):
    """Correct the request."""
    must_be(row, "draft")
    await refunds.change(ctx, row, {k: v for k, v in edits(body).items() if v})
    row.created_by = ctx.user.id  # who changed the amount cannot approve it
    await _check_refund(ctx, row)
    return row


@refunds.action("approve", "API-PAY-013")
async def approve_refund(ctx: Ctx, row: Refund):
    """Another person, a manager or finance officer, agrees."""
    must_be(row, "draft")
    other_person(row.created_by, ctx, "this refund")
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
        raise forbidden("A manager or finance officer has to approve refunds")
    await _check_refund(ctx, row)
    return await refunds.change(ctx, row, {"status": "approved", "approved_by": ctx.user.id}, "APPROVE")


async def _paid_back(ctx: Ctx, row: Refund, provider_ref: Optional[str]) -> None:
    move(row, "paid")
    row.paid_at, row.provider_ref = ctx.now, provider_ref or row.provider_ref
    ctx.touch(row)
    payment = await ctx.get(Payment, row.payment_id, "Payment", lock=True)
    payment.refunded += row.amount
    if row.credit_id:
        invoice = await ctx.get(Invoice, payment.invoice_id, "Invoice", lock=True)
        invoice.refunded += cents(row.amount / payment.fx, invoice.currency)
        ctx.touch(invoice)
    await ctx.db.flush()


@refunds.action("submit", "API-PAY-014")
async def submit_refund(ctx: Ctx, row: Refund, body: SubmitRefund):
    """Pay it: from the own drawer, or through the provider."""
    must_be(row, "approved")
    payment = await ctx.db.get(Payment, row.payment_id)
    move(row, "submitted")
    if payment.method == "cash":
        shift = await my_shift(ctx, row.branch_id)
        if (await expected_cash(ctx, shift))[row.currency] < row.amount:
            raise conflict("DRAWER_EMPTY", "There is not enough cash in the drawer", "មិនមានសាច់ប្រាក់គ្រប់គ្រាន់ក្នុងថតទេ")
        row.shift_id = shift.id
        await _paid_back(ctx, row, None)
    else:
        row.provider_ref = body.provider_ref
        ctx.touch(row)
    await refunds.log(ctx, "SUBMIT", row, new={"status": row.status, "provider_ref": row.provider_ref})
    return row


@refunds.action("reconcile", "API-PAY-015")
async def reconcile_refund(ctx: Ctx, row: Refund, body: ReconcileRefund):
    """Write down what the provider really did. An unknown result blocks a second payout (FR-099)."""
    if row.status == "paid" and body.outcome == "paid":
        return row  # the same news twice is one refund
    must_be(row, "submitted", "uncertain")
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
        raise forbidden("A manager or finance officer has to reconcile refunds")
    if body.outcome == "paid":
        await _paid_back(ctx, row, body.provider_ref)
    elif body.outcome == "uncertain":
        if row.status != "uncertain":
            move(row, "uncertain")
        await ctx.review("refund_uncertain", f"{row.doc_no}: the result of the refund of {row.currency} {row.amount:,.2f} is unknown", "refunds", row.id, row.branch_id, f"/pay/refunds?id={row.id}")
    else:
        if row.status == "submitted":
            move(row, "uncertain")
        move(row, "failed")
    ctx.touch(row)
    await refunds.log(ctx, f"RECONCILE_{body.outcome.upper()}", row, new={"provider_ref": row.provider_ref}, reason=body.evidence)
    return row


# ------------------------------------------------------------------------------------------------ journals
ACCOUNTS = {"101": "Drawer", "102": "Provider clearing", "110": "Receivables", "130": "Materials", "190": "Currency exchange", "201": "Supplier payable", "210": "Deposits", "211": "Tax payable",
            "220": "Prepaid plans", "400": "Service income", "501": "Materials consumed"}  # 190 and 211 are proposals of this build; Finance decides


class GenerateJournal(Body):
    branch_id: Optional[uuid.UUID] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None


async def _account_names(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["account_name"] = ACCOUNTS.get(r.account)


journals = Resource("journals", Journal, "Journal line", "pay", search=("event_ref", "batch_ref", "account"), order="-posted_at", dated="posted_at", extra=_account_names)
journals.reads("API-PAY-022/023")

Entry = tuple[str, str, Decimal, str]


def _tender(p: Payment) -> str:
    return "101" if p.method == "cash" else "102"


def _money_in(p: Payment, against: str, base: str, value: Decimal) -> list[Entry]:
    """Riel in the drawer is riel in the books. The two sides meet on the exchange account."""
    if p.currency == base:
        return [(_tender(p), "DR", p.amount, base), (against, "CR", p.amount, base)]
    return [(_tender(p), "DR", p.amount, p.currency), ("190", "CR", p.amount, p.currency), ("190", "DR", value, base), (against, "CR", value, base)]


async def _sources(ctx: Ctx, branch_id: uuid.UUID, base: str) -> list[tuple[str, datetime, list[Entry]]]:
    """Every business event that belongs in the books, with its entries (SRS Appendix F)."""
    out: list[tuple[str, datetime, list[Entry]]] = []
    bills = {i.id: i for i in await ctx.all(select(Invoice).where(Invoice.branch_id == branch_id, Invoice.issued_at.is_not(None)))}
    for i in bills.values():
        entry = [("110", "DR", i.total, i.currency), ("400", "CR", i.total - i.tax, i.currency), ("211", "CR", i.tax, i.currency)]
        out.append((f"invoice:{i.id}", i.issued_at, entry))
        if i.voided_at:
            out.append((f"invoice:{i.id}:void", i.voided_at, _opposite(entry)))
    for p in await ctx.all(select(Payment).where(Payment.branch_id == branch_id, Payment.status.in_(("verified", "applied")))):
        value = p.applied - p.rounding
        if p.is_deposit:
            whole = cents(p.amount / p.fx, base)
            out.append((f"deposit:{p.id}", p.confirmed_at, _money_in(p, "210", base, whole)))
            if p.status == "applied":
                out.append((f"deposit:{p.id}:apply", p.applied_at, [("210", "DR", p.applied, base), ("110", "CR", p.applied, base)]))
        elif p.status == "applied":
            entry = _money_in(p, "110", bills[p.invoice_id].currency, value)
            if p.rounding:  # up to two cents that no riel note can pay
                a, b = ("190", "110") if p.rounding > 0 else ("110", "190")
                entry += [(a, "DR", abs(p.rounding), base), (b, "CR", abs(p.rounding), base)]
            out.append((f"payment:{p.id}", p.applied_at, entry))
    for c in await ctx.all(select(Credit).where(Credit.branch_id == branch_id, Credit.status == "posted")):
        cur = bills[c.invoice_id].currency
        out.append((f"credit:{c.id}", c.posted_at, [("400", "DR", c.amount, cur), ("211", "DR", c.tax, cur), ("110", "CR", c.amount + c.tax, cur)]))
    for r in await ctx.all(select(Refund).where(Refund.branch_id == branch_id, Refund.status == "paid")):
        p = await ctx.db.get(Payment, r.payment_id)
        against = "110" if r.credit_id else "210"
        if r.currency == base:
            entry = [(against, "DR", r.amount, base), (_tender(p), "CR", r.amount, base)]
        else:
            value = cents(r.amount / p.fx, base)
            entry = [(against, "DR", value, base), ("190", "CR", value, base), ("190", "DR", r.amount, r.currency), (_tender(p), "CR", r.amount, r.currency)]
        out.append((f"refund:{r.id}", r.paid_at, entry))
    rows = (await ctx.db.execute(select(Movement, Receipt.currency).outerjoin(Receipt, Receipt.id == Movement.receipt_id).where(Movement.branch_id == branch_id))).all()
    origin = {m.id: m for m, _ in rows}
    for m, cur in rows:
        kind = origin[m.reversed_id].reason if m.reversed_id in origin else m.reason
        value = cents(abs(m.cost), cur or base)
        against = "201" if kind == "receipt" else "501"
        entry = [("130", "DR", value, cur or base), (against, "CR", value, cur or base)]
        out.append((f"movement:{m.id}", m.event_at, entry if m.delta > 0 else _opposite(entry)))
    # EX-06 / EX-07: prepaid plan sales and committed wash redemptions
    from app.models.memberships import Membership, Redemption

    mems = await ctx.all(select(Membership).where(Membership.branch_id == branch_id, Membership.activated_at.is_not(None)))
    for mem in mems:
        price = cents(Decimal(str(mem.snapshot.get("price", "0"))), mem.snapshot.get("currency", base))
        cur = mem.snapshot.get("currency", base)
        if price > ZERO:
            pay = await ctx.db.get(Payment, mem.payment_id) if mem.payment_id else None
            acct = _tender(pay) if pay else "101"
            out.append((f"membership:{mem.id}", mem.activated_at, [(acct, "DR", price, cur), ("220", "CR", price, cur)]))
    reds = await ctx.all(select(Redemption).where(Redemption.branch_id == branch_id, Redemption.status == "committed", Redemption.committed_at.is_not(None)))
    for red in reds:
        mem = await ctx.db.get(Membership, red.membership_id)
        if mem is None:
            continue
        inc = int(mem.snapshot.get("included_count", 0))
        cur = mem.snapshot.get("currency", base)
        price = Decimal(str(mem.snapshot.get("price", "0")))
        if inc > 0 and price > ZERO:
            earned = cents(price * Decimal(red.units) / Decimal(inc), cur)
            if earned > ZERO:
                out.append((f"redemption:{red.id}", red.committed_at, [("220", "DR", earned, cur), ("400", "CR", earned, cur)]))
    return out


def _opposite(entry: list[Entry]) -> list[Entry]:
    return [(a, "CR" if side == "DR" else "DR", amount, cur) for a, side, amount, cur in entry]


async def post_entry(ctx: Ctx, branch_id: uuid.UUID, ref: str, batch: str, entry: list[Entry], at: datetime, reversal_of: Optional[str] = None) -> list[Journal]:
    """FR-102: the debits and credits of one event are equal in each currency, or nothing is written."""
    summed: dict[tuple[str, str, str], Decimal] = {}
    for account, side, amount, cur in entry:
        summed[(account, side, cur)] = summed.get((account, side, cur), ZERO) + amount
    for cur in {k[2] for k in summed}:
        if sum((v if k[1] == "DR" else -v for k, v in summed.items() if k[2] == cur), ZERO) != 0:
            raise AppException(500, "JOURNAL_UNBALANCED", f"The entry {ref} is not balanced in {cur}")
    return [await ctx.add(Journal(branch_id=branch_id, event_ref=ref, batch_ref=batch, account=a, side=s, amount=v, currency=cur, posted_at=at, reversal_of=reversal_of)) for (a, s, cur), v in summed.items() if v]


@journals.command("generate", "API-PAY-025")
async def generate_journal(ctx: Ctx, body: GenerateJournal):
    """Write the entries of all events that are not in the books yet. Running it twice writes nothing twice."""
    if not ctx.user.has_role((branch := await ctx.pick_branch(body.branch_id)).id, "FINANCE_OFFICER", "BRANCH_MANAGER"):
        raise forbidden("Finance prepares the journal")
    await ctx.db.execute(select(type(branch).id).where(type(branch).id == branch.id).with_for_update())
    have = set((await ctx.db.execute(select(Journal.event_ref).where(Journal.branch_id == branch.id))).scalars())
    news = sorted((x for x in await _sources(ctx, branch.id, branch.currency) if x[0] not in have and (not body.date_from or x[1] >= body.date_from) and (not body.date_to or x[1] < body.date_to)), key=lambda x: x[1])
    if not news:
        return {"batch_ref": None, "events": 0, "lines": 0}
    batch = await next_document_number(ctx.db, f"{branch.code}-JRN", pad=6)
    made = [row for ref, at, entry in news for row in await post_entry(ctx, branch.id, ref, batch, entry, at)]
    await ctx.audit("GENERATE", "Journal", batch, new={"events": len(news), "lines": len(made)})
    sums: dict[str, Decimal] = {}
    for row in made:
        if row.side == "DR":
            sums[row.currency] = sums.get(row.currency, ZERO) + row.amount
    return {"batch_ref": batch, "events": len(news), "lines": len(made), "totals": {k: plain(v) for k, v in sums.items()}}


@journals.action("reverse", "API-PAY-024")
async def reverse_journal(ctx: Ctx, row: Journal, body: Reason):
    """Book the opposite of the whole event. The first entry stays (FR-103)."""
    if not ctx.user.has_role(row.branch_id, "FINANCE_OFFICER", "BRANCH_MANAGER"):
        raise forbidden("Finance corrects the journal")
    if row.reversal_of or row.event_ref.endswith(":rev"):
        raise conflict("INVALID_STATE", "This is a reversal already", "នេះជាការបញ្ច្រាសរួចហើយ")
    ref = f"{row.event_ref}:rev"
    if await ctx.one(select(Journal).where(Journal.event_ref == ref)):
        raise conflict("ALREADY_REVERSED", "This event was reversed already", "ព្រឹត្តិការណ៍នេះត្រូវបានបញ្ច្រាសរួចហើយ")
    whole = await ctx.all(select(Journal).where(Journal.event_ref == row.event_ref))
    batch = await next_document_number(ctx.db, f"{ctx.branch.code}-JRN", pad=6)
    made = await post_entry(ctx, row.branch_id, ref, batch, _opposite([(x.account, x.side, x.amount, x.currency) for x in whole]), ctx.now, row.event_ref)
    await journals.log(ctx, "REVERSE", made[0], new={"of": row.event_ref}, reason=body.reason)
    return made[0]


routers = [payments.router, refunds.router, shifts.router, journals.router]
