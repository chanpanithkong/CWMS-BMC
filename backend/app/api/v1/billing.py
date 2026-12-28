"""M11 Billing and checkout."""
import asyncio
from decimal import Decimal
from typing import Any, Optional
import uuid

from fastapi import Depends
from fastapi.responses import Response
from pydantic import Field
from sqlalchemy import func, select

from app.core.context import Ctx, need
from app.core.exceptions import AppException, conflict, forbidden, not_found, unprocessable
from app.core.states import move
from app.models.crm import Customer, Vehicle
from app.models.custody import Estimate, Inspection
from app.models.finance import Credit, Document, Invoice, InvoiceLine, Payment
from app.models.operations import Booking, Job, Ticket

from app.schemas.common import ok
from app.services.common import get_system_settings
from app.services.policy import branch_number, cents, local
from app.services.pricing import loaded
from app.services.receipt import render_receipt
from app.services.resource import Body, Edit, Reason, Resource, dump, edits, must_be, other_person, vehicle_name
from app.services.storage_service import load_object, store_object

ZERO = Decimal("0")
BILLABLE = ("checking", "rework", "ready", "collected")


async def lines_of(ctx: Ctx, invoice_id: uuid.UUID) -> list[InvoiceLine]:
    return await ctx.all(select(InvoiceLine).where(InvoiceLine.invoice_id == invoice_id).order_by(InvoiceLine.source_ref))


async def booking_of_job(ctx: Ctx, job_id: uuid.UUID) -> Optional[Booking]:
    return await ctx.one(select(Booking).join(Ticket, Ticket.booking_id == Booking.id).join(Inspection, Inspection.ticket_id == Ticket.id).join(Job, Job.inspection_id == Inspection.id).where(Job.id == job_id))


async def settle(ctx: Ctx, invoice: Invoice) -> None:
    """Issued and nothing open any more: settled."""
    if invoice.status == "issued" and invoice.balance <= 0:
        move(invoice, "settled")
        invoice.settled_at = ctx.now
        await invoices.log(ctx, "SETTLE", invoice, new={"paid": invoice.paid, "credited": invoice.credited})
    ctx.touch(invoice)
    await ctx.db.flush()


# ------------------------------------------------------------------------------------------------ invoices
class InvoiceIn(Body):
    job_id: uuid.UUID


class InvoiceEdit(Edit):
    customer_id: Optional[uuid.UUID] = None


async def _invoice_view(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["balance"] = float(r.balance)


async def _invoice_detail(ctx: Ctx, row: Invoice, out: dict) -> None:
    out["lines"] = await lines.present(ctx, await lines_of(ctx, row.id))
    booking = await booking_of_job(ctx, row.job_id) if row.job_id else None
    paid = await ctx.all(select(Payment).where(Payment.invoice_id == row.id).order_by(Payment.created_at))
    open_deposits = await ctx.all(select(Payment).where(Payment.booking_id == booking.id, Payment.invoice_id.is_(None), Payment.status.in_(("submitted", "verified")))) if booking else []
    out["payments"] = [dump(p) for p in paid]
    out["deposits"] = [dump(p) for p in open_deposits]
    out["credits"] = [dump(c) for c in await ctx.all(select(Credit).where(Credit.invoice_id == row.id).order_by(Credit.created_at))]
    out["documents"] = await documents.present(ctx, await ctx.all(select(Document).where(Document.invoice_id == row.id).order_by(Document.copy_no)))


invoices = Resource("invoices", Invoice, "Invoice", "bil", search=("doc_no",), search_in={"customer_id": (Customer, ("name", "phone")), "job_id": (Job, ("doc_no",))}, extra=_invoice_view, detail=_invoice_detail)


@invoices.router.get("/billable", summary="Jobs that can be paid now")
async def billable(branch_id: Optional[uuid.UUID] = None, ctx: Ctx = Depends(need("bil", "view"))):
    from app.api.v1.production import jobs

    stmt = select(Job).where(Job.status.in_(("checking", "rework", "ready")))
    stmt = stmt.where(Job.branch_id == (await ctx.pick_branch(branch_id)).id) if branch_id else await ctx.scoped(stmt, Job.branch_id)
    rows = await ctx.all(stmt.order_by(Job.promised_at).limit(200))
    bills = {i.job_id: i for i in await ctx.all(select(Invoice).where(Invoice.job_id.in_([r.id for r in rows]), Invoice.status != "voided"))} if rows else {}
    out = await jobs.present(ctx, rows)
    for r, o in zip(rows, out):
        i = bills.get(r.id)
        o["invoice"] = {"id": str(i.id), "doc_no": i.doc_no, "status": i.status, "total": float(i.total), "balance": float(i.balance), "currency": i.currency} if i else None
    return ok(out)


invoices.reads("API-BIL-001/003/007")


async def _fill(ctx: Ctx, row: Invoice, offer: Estimate) -> None:
    """Every line comes from the accepted estimate, word for word and cent for cent (FR-088, FR-091)."""
    have = {x.source_ref: x for x in await lines_of(ctx, row.id)}
    wanted = {x["line_id"]: x for x in loaded(offer.lines)}
    for ref, x in have.items():
        if ref not in wanted:
            await ctx.db.delete(x)
    for ref, x in wanted.items():
        line = have.get(ref) or InvoiceLine(branch_id=row.branch_id, invoice_id=row.id, source_ref=ref, created_by=ctx.user.id)
        line.package_id, line.service_id = (uuid.UUID(x["id"]), None) if x["kind"] == "package" else (None, uuid.UUID(x["id"]))
        line.description, line.description_km = x["name_en"], x["name_km"]
        line.gross, line.discount, line.tax, line.net = x["gross"], x["discount"], x["tax"], x["net"]
        ctx.db.add(line)
    row.estimate_id, row.currency = offer.id, offer.currency
    await ctx.db.flush()
    await _sum(ctx, row)


async def _sum(ctx: Ctx, row: Invoice) -> None:
    mine = await lines_of(ctx, row.id)
    row.subtotal, row.discount, row.tax = (sum((getattr(x, k) for x in mine), ZERO) for k in ("gross", "discount", "tax"))
    row.total = sum((x.net + x.tax for x in mine), ZERO)
    await ctx.db.flush()


@invoices.create("API-BIL-002")
async def create_invoice(ctx: Ctx, body: InvoiceIn):
    """Prepare the bill of a finished job from what the customer accepted."""
    job = await ctx.get(Job, body.job_id, "Job", lock=True)
    have = await ctx.one(select(Invoice).where(Invoice.job_id == job.id, Invoice.status != "voided"))
    if have:
        return have
    if job.status not in BILLABLE:
        raise conflict("INVALID_STATE", "Finish the work before the bill is made", "សូមបញ្ចប់ការងារមុនពេលធ្វើវិក្កយបត្រ")
    from app.api.v1.fleet import active_job_authorization

    auth = await active_job_authorization(ctx, job.id)
    row = await ctx.add(Invoice(branch_id=job.branch_id, job_id=job.id, customer_id=job.customer_id, authorization_id=auth.id if auth else None, status="draft", doc_no=None))
    await _fill(ctx, row, await ctx.db.get(Estimate, job.estimate_id))
    await invoices.log(ctx, "CREATE", row, new={"job": job.doc_no, "total": row.total})
    return row


@invoices.edit("API-BIL-004")
async def edit_invoice(ctx: Ctx, row: Invoice, body: InvoiceEdit):
    """Change who gets the bill, before it is issued. After that only a credit can correct it (FR-089)."""
    must_be(row, "draft")
    if body.customer_id and not await ctx.db.get(Customer, body.customer_id):
        raise not_found("Customer")
    return await invoices.change(ctx, row, {k: v for k, v in edits(body).items() if v})


@invoices.action("issue", "API-BIL-005")
async def issue_invoice(ctx: Ctx, row: Invoice):
    """Give it a number and freeze it."""
    must_be(row, "draft")
    job = await ctx.db.get(Job, row.job_id)
    if row.authorization_id is None and job is not None:
        from app.api.v1.fleet import active_job_authorization

        auth = await active_job_authorization(ctx, job.id)
        if auth is not None:
            row.authorization_id = auth.id
    if row.estimate_id != job.estimate_id:
        await _fill(ctx, row, await ctx.db.get(Estimate, job.estimate_id))
    mine = await lines_of(ctx, row.id)
    await _sum(ctx, row)
    if not mine:
        raise unprocessable("NO_LINES", "The bill is empty", "វិក្កយបត្រគ្មានធាតុ")
    row.doc_no = await branch_number(ctx.db, ctx.branch, "INV", ctx.now)
    row.issued_at = ctx.now
    move(row, "issued")
    s, vehicle = await get_system_settings(ctx.db), await ctx.db.get(Vehicle, job.vehicle_id)
    row.snapshot = {
        "doc_no": row.doc_no, "issued_at": local(ctx.branch, ctx.now).strftime("%d/%m/%Y %H:%M"), "org": ctx.branch.name_en or s.org_name_en, "org_km": ctx.branch.name_km or ctx.branch.name_en, "address": ctx.branch.address,
        "job": job.doc_no, "customer": (await ctx.db.get(Customer, row.customer_id)).name, "vehicle": vehicle_name(vehicle), "class_code": vehicle.class_code, "currency": row.currency,
        "lines": [{"source_ref": x.source_ref, "description": x.description, "description_km": x.description_km, **{k: str(getattr(x, k)) for k in ("gross", "discount", "tax", "net")}} for x in mine],
        **{k: str(getattr(row, k)) for k in ("subtotal", "discount", "tax", "total")}}
    await invoices.log(ctx, "ISSUE", row, new={"doc_no": row.doc_no, "total": row.total})
    await settle(ctx, row)  # a free job owes nothing
    return row


@invoices.action("void", "API-BIL-006")
async def void_invoice(ctx: Ctx, row: Invoice, body: Reason):
    """Cancel a bill that nobody paid. The number stays used."""
    must_be(row, "issued")
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
        raise forbidden("A manager or finance officer has to void a bill")
    if await ctx.one(select(Payment).where(Payment.invoice_id == row.id, Payment.status.in_(("submitted", "uncertain", "verified", "applied")))) or row.credited:
        raise conflict("PAYMENTS_EXIST", "There are payments or credits on this bill. Use a credit.", "មានការទូទាត់ ឬឥណទានលើវិក្កយបត្រនេះ។ សូមប្រើឥណទាន។")
    move(row, "voided")
    row.voided_at, row.void_reason = ctx.now, body.reason
    ctx.touch(row)
    await invoices.log(ctx, "VOID", row, reason=body.reason)
    return row


# ------------------------------------------------------------------------------------------------ lines
class LineIn(Body):
    invoice_id: uuid.UUID
    source_ref: str = Field(..., max_length=100)


class LineEdit(Edit):
    description: Optional[str] = Field(None, min_length=2, max_length=200)
    description_km: Optional[str] = Field(None, max_length=200)


lines = Resource("lines", InvoiceLine, "Bill line", "bil", search=("description", "description_km", "source_ref"), search_in={"invoice_id": (Invoice, ("doc_no",))})
lines.reads("API-BIL-008/010/014")


async def _draft_of(ctx: Ctx, invoice_id: uuid.UUID) -> tuple[Invoice, dict[str, Any]]:
    invoice = await ctx.get(Invoice, invoice_id, "Invoice", lock=True)
    must_be(invoice, "draft")
    offer = await ctx.db.get(Estimate, invoice.estimate_id)
    return invoice, {x["line_id"]: x for x in loaded(offer.lines)}


@lines.create("API-BIL-009")
async def create_line(ctx: Ctx, body: LineIn):
    """Put an accepted service on the bill. What nobody accepted cannot be billed (FR-056)."""
    invoice, approved = await _draft_of(ctx, body.invoice_id)
    if body.source_ref not in approved:
        raise unprocessable("LINE_NOT_APPROVED", "The customer has not accepted this", "អតិថិជនមិនទាន់យល់ព្រមលើធាតុនេះទេ")
    await _fill(ctx, invoice, await ctx.db.get(Estimate, invoice.estimate_id))
    return next(x for x in await lines_of(ctx, invoice.id) if x.source_ref == body.source_ref)


@lines.edit("API-BIL-011")
async def edit_line(ctx: Ctx, row: InvoiceLine, body: LineEdit):
    """Change the text of a line. Amounts come from the estimate."""
    await _draft_of(ctx, row.invoice_id)
    return await lines.change(ctx, row, {k: v for k, v in edits(body).items() if v})


@lines.action("calculate", "API-BIL-012")
async def calculate_line(ctx: Ctx, row: InvoiceLine):
    """Work out the amounts again from the accepted estimate (FR-090)."""
    invoice, _ = await _draft_of(ctx, row.invoice_id)
    await _fill(ctx, invoice, await ctx.db.get(Estimate, invoice.estimate_id))
    await lines.log(ctx, "CALCULATE", row, new={k: getattr(row, k) for k in ("gross", "discount", "tax", "net")})
    return row


@lines.action("verify", "API-BIL-013")
async def verify_line(ctx: Ctx, row: InvoiceLine):
    """Compare the line with its source."""
    invoice = await ctx.db.get(Invoice, row.invoice_id)
    source = next((x for x in loaded((await ctx.db.get(Estimate, invoice.estimate_id)).lines) if x["line_id"] == row.source_ref), None)
    if source is None or any(source[k] != getattr(row, k) for k in ("gross", "discount", "tax", "net")):
        raise conflict("LINE_DIFFERS", "This line is not the same as in the accepted estimate", "ធាតុនេះខុសពីការប៉ាន់ស្មានតម្លៃដែលបានយល់ព្រម")
    return await lines.change(ctx, row, {"verified_at": ctx.now}, "VERIFY")


# ------------------------------------------------------------------------------------------------ credits
class CreditIn(Body):
    invoice_id: uuid.UUID
    line_id: uuid.UUID
    amount: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2)
    reason: str = Field(..., min_length=5, max_length=500)


class CreditEdit(Edit):
    amount: Optional[Decimal] = Field(None, gt=0, max_digits=14, decimal_places=2)
    reason: Optional[str] = Field(None, min_length=5, max_length=500)


credits = Resource("credits", Credit, "Credit", "bil", search=("doc_no", "reason"), search_in={"invoice_id": (Invoice, ("doc_no",))})
credits.reads("API-BIL-015/017/021")


async def _credit_amounts(ctx: Ctx, invoice: Invoice, line: InvoiceLine, amount: Decimal, but: Optional[uuid.UUID] = None) -> tuple[Decimal, Decimal]:
    """FR-092: all credits of a line together are never more than the line."""
    earlier = [c for c in await ctx.all(select(Credit).where(Credit.line_id == line.id)) if c.id != but]
    used, used_tax = sum((c.amount for c in earlier), ZERO), sum((c.tax for c in earlier), ZERO)
    amount = cents(amount, invoice.currency)
    if used + amount > line.net:
        raise unprocessable("CREDIT_LIMIT", f"At most {invoice.currency} {line.net - used:,.2f} can be credited on this line", f"អាចផ្តល់ឥណទានបានច្រើនបំផុត {invoice.currency} {line.net - used:,.2f}")
    return amount, cents(line.tax * (used + amount) / line.net, invoice.currency) - used_tax if line.net else ZERO


@credits.create("API-BIL-016")
async def create_credit(ctx: Ctx, body: CreditIn):
    """Ask for a correction of an issued bill (FR-089)."""
    invoice = await ctx.get(Invoice, body.invoice_id, "Invoice", lock=True)
    must_be(invoice, "issued", "settled")
    line = await ctx.db.get(InvoiceLine, body.line_id)
    if line is None or line.invoice_id != invoice.id:
        raise not_found("Bill line")
    amount, tax = await _credit_amounts(ctx, invoice, line, body.amount)
    row = await ctx.add(Credit(branch_id=invoice.branch_id, invoice_id=invoice.id, line_id=line.id, amount=amount, tax=tax, reason=body.reason, requested_by=ctx.user.id, status="draft",
                               doc_no=await branch_number(ctx.db, ctx.branch, "CRN", ctx.now)))
    await credits.log(ctx, "CREATE", row, new={"invoice": invoice.doc_no, "amount": amount, "tax": tax}, reason=body.reason)
    return row


@credits.edit("API-BIL-018")
async def edit_credit(ctx: Ctx, row: Credit, body: CreditEdit):
    """Change the request."""
    must_be(row, "draft")
    values = {k: v for k, v in edits(body).items() if v}
    if body.amount:
        invoice = await ctx.get(Invoice, row.invoice_id, "Invoice", lock=True)
        values["amount"], values["tax"] = await _credit_amounts(ctx, invoice, await ctx.db.get(InvoiceLine, row.line_id), body.amount, row.id)
        values["requested_by"] = ctx.user.id
    return await credits.change(ctx, row, values)


@credits.action("approve", "API-BIL-019")
async def approve_credit(ctx: Ctx, row: Credit):
    """Another person, a manager or finance officer, agrees (FR-093)."""
    must_be(row, "draft")
    other_person(row.requested_by, ctx, "this credit")
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
        raise forbidden("A manager or finance officer has to approve credits")
    return await credits.change(ctx, row, {"status": "approved", "approved_by": ctx.user.id}, "APPROVE")


@credits.action("post", "API-BIL-020")
async def post_credit(ctx: Ctx, row: Credit):
    """Book it on the bill."""
    from app.api.v1.staff import adjust_incentives

    must_be(row, "approved")
    invoice = await ctx.get(Invoice, row.invoice_id, "Invoice", lock=True)
    move(row, "posted")
    row.posted_at = ctx.now
    ctx.touch(row)
    invoice.credited += row.amount + row.tax
    await credits.log(ctx, "POST", row, new={"invoice": invoice.doc_no, "amount": row.amount + row.tax})
    await settle(ctx, invoice)
    await adjust_incentives(ctx, invoice, row)
    return row


# ------------------------------------------------------------------------------------------------ documents
class Generate(Body):
    invoice_id: uuid.UUID
    locale: str = Field("both", pattern="^(en|km|zh|both)$")
    paper: str = Field("80MM", pattern="^(80MM|A5|A4)$")


async def _document_view(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["url"] = f"/documents/{r.id}/content"
        o["copy"] = r.copy_no > 1


documents = Resource("documents", Document, "Document", "bil", search=("locale",), search_in={"invoice_id": (Invoice, ("doc_no",))}, hide=("artifact_ref", "storage", "payload"), extra=_document_view)
documents.reads("API-BIL-022/023/026")


async def _print(ctx: Ctx, invoice: Invoice, locale: str, paper: str, payload: dict[str, Any], copy_no: int) -> Document:
    name = f"receipts/{invoice.doc_no}-{locale}-{copy_no}-{uuid.uuid4().hex[:8]}.pdf"
    storage = await store_object(name, await asyncio.to_thread(render_receipt, payload, locale, copy_no, paper), "application/pdf")
    return await ctx.add(Document(branch_id=invoice.branch_id, invoice_id=invoice.id, locale=locale, artifact_ref=name, storage=storage, copy_no=copy_no, payload={**payload, "paper": paper}))


@documents.command("generate", "API-BIL-025")
async def generate_document(ctx: Ctx, body: Generate):
    """Make the receipt once and keep it (FR-094). Asking again gives the same one."""
    invoice = await ctx.get(Invoice, body.invoice_id, "Invoice", lock=True)
    must_be(invoice, "issued", "settled")
    have = await ctx.one(select(Document).where(Document.invoice_id == invoice.id, Document.locale == body.locale, Document.copy_no == 1))
    if have:
        return have
    paid = await ctx.all(select(Payment).where(Payment.invoice_id == invoice.id, Payment.status == "applied").order_by(Payment.applied_at))
    payload = {**invoice.snapshot, "balance": str(invoice.balance), "credited": str(invoice.credited),
               "payments": [{"method": p.method, "amount": str(p.amount), "currency": p.currency, "fx": str(p.fx), "deposit": p.is_deposit} for p in paid]}
    row = await _print(ctx, invoice, body.locale, body.paper, payload, 1)
    await documents.log(ctx, "GENERATE", row, new={"invoice": invoice.doc_no})
    return row


@documents.action("reprint", "API-BIL-024")
async def reprint_document(ctx: Ctx, row: Document):
    """Print it again, marked as a copy with its number (FR-095). It is not a second sale."""
    invoice = await ctx.get(Invoice, row.invoice_id, "Invoice", lock=True)
    last = (await ctx.db.execute(select(func.max(Document.copy_no)).where(Document.invoice_id == invoice.id, Document.locale == row.locale))).scalar()
    copy = await _print(ctx, invoice, row.locale, row.payload.get("paper", "80MM"), {k: v for k, v in row.payload.items() if k != "paper"}, last + 1)
    await documents.log(ctx, "REPRINT", copy, new={"invoice": invoice.doc_no, "copy_no": copy.copy_no})
    return copy


@documents.router.get("/{record_id}/content", summary="The PDF")
async def document_content(record_id: uuid.UUID, ctx: Ctx = Depends(need("bil", "view"))):
    row = await ctx.get(Document, record_id, "Document")
    data = await load_object(row.artifact_ref, row.storage)
    if data is None:
        raise AppException(410, "FILE_REMOVED", "The file is missing", "ឯកសារបាត់")
    invoice = await ctx.db.get(Invoice, row.invoice_id)
    return Response(data, media_type="application/pdf", headers={"Content-Disposition": f'inline; filename="{invoice.doc_no}.pdf"', "Cache-Control": "no-store"})


routers = [invoices.router, lines.router, credits.router, documents.router]
