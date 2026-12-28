"""M15 Reporting and integrations, and the list of things that need a decision."""
import asyncio
from datetime import date, datetime, timedelta
from decimal import Decimal
import hashlib
import hmac
from typing import Any, Optional
import uuid

from fastapi import Depends, Query
from fastapi.responses import Response
from pydantic import Field, model_validator
from sqlalchemy import Select, or_, select

from app.api.v1.payments import apply_to, mark_verified
from app.core.config import get_settings
from app.core.context import Ctx, need
from app.core.exceptions import AppException, conflict, forbidden, not_found, unprocessable
from app.core.states import move
from app.models.auth import AuditLog, Branch, User
from app.models.crm import Customer
from app.models.finance import Invoice, Payment, Refund
from app.models.people import Message, ProviderEvent, ReportRun
from app.models.platform import ReviewTask
from app.schemas.common import ok
from app.services.common import in_parts
from app.services.export_service import render_document_pdf, render_excel_workbook
from app.services.outbox import deliver, queue_message
from app.services.policy import business_date, local, rule
from app.services.reports import REPORTS, Report, Scope, totals
from app.services.resource import Body, Edit, Resource, Version, edits, must_be, plain
from app.services.storage_service import load_object, store_object


# ------------------------------------------------------------------------------------------------ reports
class RunReport(Body):
    report_code: str
    branch_id: Optional[uuid.UUID] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None

    @model_validator(mode="after")
    def _range(self):
        if self.date_from and self.date_to and (self.date_to < self.date_from or (self.date_to - self.date_from).days > 731):
            raise ValueError("Choose at most two years, and an end after the start")
        return self


class Export(Version):
    format: str = Field("xlsx", pattern="^(xlsx|pdf)$")


async def _mine(ctx: Ctx, stmt: Select) -> Select:
    return stmt if ctx.user.is_super else stmt.where(ReportRun.owner_id == ctx.user.id)


async def _names(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        spec = REPORTS.get(r.report_code)
        o["name"], o["name_km"] = (spec.name, spec.name_km) if spec else (r.report_code, r.report_code)
        o["count"], o["overdue"] = len(r.result.get("rows", [])), r.expires_at <= ctx.now
        o.pop("result", None)


async def _result(ctx: Ctx, row: ReportRun, out: dict) -> None:
    await _allowed(ctx, row)
    out["result"] = row.result


reports = Resource("reports", ReportRun, "Report", "gov", search=("report_code",), hide=("artifact_ref", "storage"), extra=_names, detail=_result, limit=_mine)
reports.branch_column = None


def _may_run(ctx: Ctx, spec: Report) -> list[uuid.UUID]:
    """The branches where this person may see the source of the report (FR-121)."""
    if ctx.user.is_super:
        return []
    return [b for b in ctx.user.branches if ctx.user.allowed_at(b, "gov", "manage") and ctx.user.allowed_at(b, spec.module, "view")]


@reports.router.get("/catalogue", summary="Reports this person can run")
async def catalogue(ctx: Ctx = Depends(need("gov", "view"))):
    return ok([{"code": r.code, "name": r.name, "name_km": r.name_km, "about": r.about, "about_km": r.about_km, "module": r.module} for r in REPORTS.values() if ctx.user.is_super or _may_run(ctx, r)])


reports.reads("API-GOV-001/002/005")


async def _allowed(ctx: Ctx, row: ReportRun) -> Report:
    """Checked again on every look and every download: a right that ended also ends old reports (FR-122)."""
    spec = REPORTS.get(row.report_code)
    if spec is None:
        raise not_found("Report")
    branches = [uuid.UUID(b) for b in row.filters.get("branch_ids", [])]
    if not ctx.user.is_super and (row.owner_id != ctx.user.id or set(branches) - set(_may_run(ctx, spec))):
        await ctx.deny(f"reports/{row.id}")
    return spec


@reports.command("run", "API-GOV-004")
async def run_report(ctx: Ctx, body: RunReport):
    """Work out one report for the own branches."""
    spec = REPORTS.get(body.report_code)
    if spec is None:
        raise not_found("Report")
    chosen, mine = body.branch_id or await ctx.active_branch(), _may_run(ctx, spec)
    if chosen and not ctx.user.is_super and chosen not in mine:
        await ctx.deny(f"branches/{chosen}")
    if not chosen and not mine and not ctx.user.is_super:
        raise forbidden("Your role cannot see the source of this report")
    stmt = select(Branch).order_by(Branch.code)
    branches = await ctx.all(stmt.where(Branch.id == chosen) if chosen else stmt if ctx.user.is_super else stmt.where(Branch.id.in_(mine)))
    if not branches:
        raise not_found("Branch")
    last = body.date_to or business_date(branches[0], ctx.now)
    first = body.date_from or last - timedelta(days=29)
    rows = await spec.run(Scope(ctx, branches, first, last))
    data = [{k: plain(v) for k, v in r.items()} for r in rows]
    result = {"columns": [{"key": k, "en": en, "km": km, "kind": kind} for k, en, km, kind in spec.columns], "rows": data, "totals": totals(spec, data), "generated_at": ctx.now.isoformat(),
              "branches": [b.code for b in branches], "date_from": first.isoformat(), "date_to": last.isoformat()}
    row = await ctx.add(ReportRun(owner_id=ctx.user.id, branch_id=chosen, report_code=spec.code, result=result, expires_at=ctx.now + timedelta(hours=int(rule(branches[0], "report_valid_hours"))),
                                  filters={"branch_ids": [str(b.id) for b in branches], "date_from": first.isoformat(), "date_to": last.isoformat()}))
    await reports.log(ctx, "RUN", row, new={"report": spec.code, **row.filters})
    return row


@reports.action("export", "API-GOV-003")
async def export_report(ctx: Ctx, row: ReportRun, body: Export):
    """Make a file of it. The file ends together with the report."""
    spec = await _allowed(ctx, row)
    if row.expires_at <= ctx.now:
        raise AppException(410, "EXPORT_EXPIRED", "This report is over. Run it again.", "របាយការណ៍នេះផុតកំណត់។ សូមដំណើរការម្តងទៀត។")
    columns, rows = row.result["columns"], row.result["rows"]
    if body.format == "xlsx":
        data = await asyncio.to_thread(render_excel_workbook, sheet_title=spec.name, headers=[c["en"] for c in columns], rows=[[r.get(c["key"]) for c in columns] for r in rows])
    else:
        data = await asyncio.to_thread(render_document_pdf, title=spec.name, subtitle=f"{row.result['date_from']} – {row.result['date_to']}", org_name=spec.name, org_info=", ".join(row.result["branches"]),
                                   meta_lines=[("Generated", row.result["generated_at"][:16].replace("T", " "))], headers=[c["en"] for c in columns], rows=[[_show(r.get(c["key"]), c["kind"]) for c in columns] for r in rows],
                                   totals=[(f"{next(c['en'] for c in columns if c['key'] == k)} {cur}", f"{v:,.2f}") for cur, x in row.result["totals"].items() for k, v in x.items()], footer_note=spec.code)
    name = f"reports/{row.report_code}-{uuid.uuid4().hex}.{body.format}"
    row.storage, row.artifact_ref = await store_object(name, data, "application/octet-stream"), name
    ctx.touch(row)
    await reports.log(ctx, "EXPORT", row, new={"format": body.format, "rows": len(rows)})
    return {**await reports.show(ctx, row), "url": f"/reports/{row.id}/file"}


def _show(value: Any, kind: str) -> str:
    if value is None:
        return ""
    if kind == "money":
        return f"{value:,.2f}"
    if kind == "datetime":
        return str(value)[:16].replace("T", " ")
    return f"{value}%" if kind == "percent" else str(value)


@reports.router.get("/{record_id}/file", summary="Download the export")
async def report_file(record_id: uuid.UUID, ctx: Ctx = Depends(need("gov", "manage"))):
    row = await ctx.get(ReportRun, record_id, "Report", scoped=False)
    await _allowed(ctx, row)
    data = await load_object(row.artifact_ref, row.storage) if row.artifact_ref and row.expires_at > ctx.now else None
    if data is None:
        raise AppException(410, "EXPORT_EXPIRED", "This file is no longer available. Run the report again.", "ឯកសារនេះលែងមានទៀតហើយ។ សូមដំណើរការរបាយការណ៍ម្តងទៀត។")
    kind = row.artifact_ref.rsplit(".", 1)[1]
    return Response(data, media_type="application/pdf" if kind == "pdf" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{row.report_code}_{row.result["date_from"]}_{row.result["date_to"]}.{kind}"', "Cache-Control": "no-store"})


# ------------------------------------------------------------------------------------------------ messages
class MessageIn(Body):
    customer_id: uuid.UUID
    branch_id: Optional[uuid.UUID] = None
    channel: str = Field("sms", pattern="^(sms|chat|email)$")
    purpose: str = Field("service_updates", pattern="^(service_updates|marketing)$")
    body: str = Field(..., min_length=3, max_length=1000)


class MessageEdit(Edit):
    body: str = Field(..., min_length=3, max_length=1000)


messages = Resource("messages", Message, "Message", "gov", search=("event_ref", "body", "channel"), search_in={"customer_id": (Customer, ("name", "phone"))})
messages.reads("API-GOV-006/008/012")


@messages.create("API-GOV-007")
async def create_message(ctx: Ctx, body: MessageIn):
    """Write to one customer. Offers need a consent for marketing."""
    branch = await ctx.pick_branch(body.branch_id)
    customer = await ctx.db.get(Customer, body.customer_id)
    if customer is None:
        raise not_found("Customer")
    row = await queue_message(ctx.db, branch_id=branch.id, customer=customer, event_ref=f"manual:{ctx.operation.id}", payload_ref=f"customers/{customer.id}", en=body.body, km=body.body, now=ctx.now, purpose=body.purpose,
                              channel=body.channel)
    await messages.log(ctx, "CREATE", row, new={"purpose": body.purpose, "status": row.status})
    return row


@messages.edit("API-GOV-009")
async def edit_message(ctx: Ctx, row: Message, body: MessageEdit):
    """Correct the text before it is sent."""
    must_be(row, "queued", "failed")
    return await messages.change(ctx, row, edits(body))


async def _send(ctx: Ctx, row: Message, action: str) -> Message:
    await deliver(ctx.db, row, ctx.now)
    ctx.touch(row)
    await messages.log(ctx, action, row, new={"status": row.status, "attempts": row.attempts, "error": row.last_error})
    return row


@messages.action("dispatch", "API-GOV-010")
async def dispatch_message(ctx: Ctx, row: Message):
    """Send it now."""
    must_be(row, "queued")
    return await _send(ctx, row, "DISPATCH")


@messages.action("retry", "API-GOV-011")
async def retry_message(ctx: Ctx, row: Message):
    """Try a failed message again. The work it speaks about is not touched (FR-124)."""
    must_be(row, "failed")
    return await _send(ctx, row, "RETRY")


# ------------------------------------------------------------------------------------------------ provider events
class Ingest(Body):
    provider: str = Field(..., pattern=r"^[A-Za-z0-9_\-]{2,40}$")
    event_ref: str = Field(..., min_length=2, max_length=100)
    kind: str = Field("payment", pattern="^(payment|refund)$")
    reference: str = Field(..., min_length=2, max_length=100)
    amount: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2)
    currency: str = Field(..., pattern="^(USD|KHR)$")
    status: str = Field("success", pattern="^(success|failed|uncertain)$")


class ReconcileEvent(Body):
    payment_id: Optional[uuid.UUID] = None
    note: str = Field(..., min_length=5, max_length=300)


async def _seen_events(ctx: Ctx, stmt: Select) -> Select:
    ids = ctx.branch_ids()
    return stmt if ids is None else stmt.where(or_(ProviderEvent.branch_id.in_(ids), ProviderEvent.branch_id.is_(None)))


events = Resource("events", ProviderEvent, "Provider event", "gov", search=("provider", "event_ref", "outcome"), order="-received_at", dated="received_at", limit=_seen_events)
events.branch_column = None
events.reads("API-GOV-013/014")


async def _home(ctx: Ctx) -> Optional[uuid.UUID]:
    ids = ctx.branch_ids()
    return ids[0] if ids else (await ctx.db.execute(select(Branch.id).order_by(Branch.code).limit(1))).scalar()


@events.command("ingest", "API-GOV-016")
async def ingest_event(ctx: Ctx, body: Ingest):
    """A message of a payment provider. Only a signed one that fits a payment exactly changes anything (FR-125, FR-126)."""
    raw = await ctx.request.body()
    secret, given = get_settings().PROVIDER_EVENT_SECRET, ctx.request.headers.get("X-Provider-Signature", "")
    genuine = bool(secret) and hmac.compare_digest(hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest(), given.lower())
    payload = body.model_dump(mode="json")
    digest = hashlib.sha256(repr(sorted(payload.items())).encode() + (b"" if genuine else b"|unsigned")).hexdigest()
    earlier = await ctx.all(select(ProviderEvent).where(ProviderEvent.provider == body.provider, ProviderEvent.event_ref == body.event_ref))
    same = next((e for e in earlier if e.payload_hash == digest), None)
    if same:
        return same
    row = await ctx.add(ProviderEvent(provider=body.provider, event_ref=body.event_ref, payload_hash=digest, payload={**payload, "signed": genuine}, received_at=ctx.now, outcome="unverified", branch_id=None))
    model = Payment if body.kind == "payment" else Refund
    column = Payment.reference if body.kind == "payment" else Refund.provider_ref
    target = await ctx.one(select(model).where(column == body.reference, Payment.method != "cash") if model is Payment else select(model).where(column == body.reference))
    if target is not None:
        await ctx.scope(target.branch_id, f"{model.__tablename__}/{target.id}")
        target = await ctx.get(model, target.id, body.kind, lock=True)
        row.branch_id = target.branch_id
        setattr(row, "payment_id" if body.kind == "payment" else "refund_id", target.id)
    problem = None
    if not genuine:
        row.outcome, problem = "unverified", "is not signed"
    elif any(e.payload.get("signed") and e.payload.get("status") == body.status for e in earlier):
        row.outcome, problem = "conflict", "came twice with different contents"
    elif target is None:
        row.outcome, problem = "unmatched", "fits no payment"
    elif target.amount != body.amount or target.currency != body.currency:
        row.outcome, problem = "mismatch", f"says {body.currency} {body.amount:,.2f} instead of {target.currency} {target.amount:,.2f}"
    elif body.status == "success":
        row.outcome = "matched"
        await _confirmed(ctx, target, row)
    else:
        row.outcome = body.status
        if target.status in ("submitted", "uncertain") and target.status != body.status:
            if body.status == "failed" and isinstance(target, Refund) and target.status == "submitted":
                move(target, "uncertain")
            move(target, body.status)
            ctx.touch(target)
        problem = f"reports: {body.status}" if body.status == "uncertain" else None
    if problem:
        await ctx.review("provider_event", f"{body.provider} {body.event_ref} {problem}", "events", row.id, row.branch_id or await _home(ctx), f"/gov/events?id={row.id}")
    await ctx.db.flush()
    await ctx.audit("INGEST", "Provider event", row.id, new={"event": body.event_ref, "outcome": row.outcome}, branch_id=row.branch_id)
    return row


async def _confirmed(ctx: Ctx, target: Any, event: ProviderEvent) -> None:
    if isinstance(target, Refund):
        from app.api.v1.payments import _paid_back

        if target.status in ("submitted", "uncertain"):
            await _paid_back(ctx, target, target.provider_ref)
        return
    if target.status in ("submitted", "uncertain"):
        await mark_verified(ctx, target, f"Provider event {event.event_ref}")
        if target.invoice_id:
            invoice = await ctx.get(Invoice, target.invoice_id, "Invoice", lock=True)
            if invoice.status == "issued":
                await apply_to(ctx, target, invoice)
    elif target.status in ("draft", "failed"):  # money came for a payment that nobody is waiting for
        await ctx.review("provider_event", f"{event.provider} {event.event_ref} confirms {target.doc_no}, which is {target.status}", "events", event.id, target.branch_id, f"/gov/events?id={event.id}")


@events.action("reconcile", "API-GOV-015")
async def reconcile_event(ctx: Ctx, row: ProviderEvent, body: ReconcileEvent):
    """A person explains an event that did not fit. This alone moves no money."""
    if not ctx.user.is_super and not any("FINANCE_OFFICER" in r or "BRANCH_MANAGER" in r for r in ctx.user.roles.values()):
        raise forbidden("Finance or a manager decides about provider events")
    if row.outcome in ("matched", "reconciled"):
        raise conflict("INVALID_STATE", "This event is settled", "ព្រឹត្តិការណ៍នេះត្រូវបានដោះស្រាយរួចហើយ")
    old = row.outcome
    if body.payment_id:
        if not row.payload.get("signed"):
            raise unprocessable("EVENT_UNVERIFIED", "An event without a valid signature proves nothing. Confirm the payment from the bank statement.", "ព្រឹត្តិការណ៍គ្មានហត្ថលេខាត្រឹមត្រូវមិនអាចជាភស្តុតាងបានទេ។")
        payment = await ctx.get(Payment, body.payment_id, "Payment")
        if payment.amount != Decimal(str(row.payload["amount"])) or payment.currency != row.payload["currency"]:
            raise unprocessable("AMOUNT_DIFFERS", "The amounts are different", "ចំនួនទឹកប្រាក់ខុសគ្នា")
        row.payment_id, row.branch_id = payment.id, payment.branch_id
    row.outcome = "reconciled"
    for t in await ctx.all(select(ReviewTask).where(ReviewTask.ref_id == str(row.id), ReviewTask.status == "open")):
        t.status, t.decision, t.closed_by = "closed", body.note, ctx.user.id
    await ctx.audit("RECONCILE", "Provider event", row.id, old={"outcome": old}, new={"payment_id": body.payment_id}, reason=body.note, branch_id=row.branch_id)
    return row


# ------------------------------------------------------------------------------------------------ audits
class AuditIn(Body):
    action: str = Field(..., pattern=r"^[A-Z][A-Z_]{2,59}$")
    target_ref: str = Field(..., min_length=2, max_length=64)
    reason: str = Field(..., min_length=5, max_length=500)
    branch_id: Optional[uuid.UUID] = None


APPROVED = ("at_time", "branch", "actor", "role", "action", "target_ref", "outcome", "reason")  # FR-128: no contents, no phone numbers, no photos


async def _audit_view(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o |= {"actor_label": o.get("user_label") or "System", "target_ref": f"{r.entity_type} {r.entity_id or ''}".strip(), "at_time": r.created_at.isoformat(), "status": r.outcome}


async def _seen_audits(ctx: Ctx, stmt: Select) -> Select:
    ids = ctx.branch_ids()
    if ids is None or any("SYSTEM_ADMINISTRATOR" in r for r in ctx.user.roles.values()):
        return stmt
    return stmt.where(AuditLog.branch_id.in_(ids))


audits = Resource("audits", AuditLog, "Audit entry", "gov", search=("action", "entity_type", "entity_id", "reason"), search_in={"user_id": (User, ("full_name_en", "username"))}, hide=("client_ip",), extra=_audit_view, limit=_seen_audits)
audits.branch_column = None


async def _approved(ctx: Ctx, rows: list[AuditLog]) -> list[dict[str, Any]]:
    people, branches = {}, {b.id: b for b in await ctx.all(select(Branch))}
    for part in in_parts({r.user_id for r in rows if r.user_id}):
        people |= {u.id: u.full_name_en for u in await ctx.all(select(User).where(User.id.in_(part)))}
    return [{"at_time": (local(branches[r.branch_id], r.created_at) if r.branch_id in branches else r.created_at).strftime("%Y-%m-%d %H:%M:%S"), "branch": branches[r.branch_id].code if r.branch_id in branches else None,
             "actor": people.get(r.user_id, "System"), "role": r.role_code, "action": r.action, "target_ref": f"{r.entity_type} {r.entity_id or ''}".strip(), "outcome": r.outcome, "reason": r.reason} for r in rows]


@audits.router.get("/file", summary="The audit log of a period as a workbook, with the approved fields only")
async def audit_file(date_from: datetime = Query(...), date_to: datetime = Query(...), ctx: Ctx = Depends(need("gov", "manage"))):
    stmt = await _seen_audits(ctx, select(AuditLog).where(AuditLog.created_at >= date_from, AuditLog.created_at < date_to))
    rows = await _approved(ctx, await ctx.all(stmt.order_by(AuditLog.created_at).limit(50000)))
    await ctx.audit("EXPORT", "Audit entry", f"{date_from:%Y-%m-%d}/{date_to:%Y-%m-%d}", new={"rows": len(rows)})
    await ctx.db.commit()
    data = await asyncio.to_thread(render_excel_workbook, sheet_title="Audit", headers=list(APPROVED), rows=[[r[k] for k in APPROVED] for r in rows])
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f'attachment; filename="audit_{date_from:%Y-%m-%d}_{date_to:%Y-%m-%d}.xlsx"'})


audits.reads("API-GOV-017/018")


@audits.command("record", "API-GOV-020")
async def record_audit(ctx: Ctx, body: AuditIn):
    """Write down a decision that was made outside the system, such as opening a door with the spare key (FR-127)."""
    branch = await ctx.pick_branch(body.branch_id)
    await ctx.audit(body.action, "Manual entry", body.target_ref, reason=body.reason, branch_id=branch.id)
    await ctx.db.flush()
    return await ctx.one(select(AuditLog).where(AuditLog.user_id == ctx.user.id, AuditLog.action == body.action, AuditLog.entity_id == body.target_ref).order_by(AuditLog.created_at.desc()))


@audits.action("export", "API-GOV-019")
async def export_audit(ctx: Ctx, row: AuditLog):
    """Everything that happened to the same record, for a reviewer (FR-128)."""
    rows = await ctx.all((await _seen_audits(ctx, select(AuditLog))).where(AuditLog.entity_type == row.entity_type, AuditLog.entity_id == row.entity_id).order_by(AuditLog.created_at))
    await ctx.audit("EXPORT", "Audit entry", row.id, new={"rows": len(rows)}, branch_id=row.branch_id)
    return {"fields": list(APPROVED), "rows": await _approved(ctx, rows)}


# ------------------------------------------------------------------------------------------------ tasks for a decision
class Decide(Version):
    decision: str = Field(..., min_length=3, max_length=500)


DECIDERS = ("BRANCH_MANAGER", "PRODUCTION_LEAD", "FINANCE_OFFICER", "SERVICE_ADVISER")
tasks = Resource("review-tasks", ReviewTask, "Task", "dashboard", search=("title", "kind"))
tasks.reads("Review list")


@tasks.action("close", "Review list", action="view")
async def close_task(ctx: Ctx, row: ReviewTask, body: Decide):
    """Write down what was decided."""
    must_be(row, "open")
    allowed = DECIDERS if row.kind in ("affected_allocation", "late_bay", "late_promise") else ("BRANCH_MANAGER", "FINANCE_OFFICER")
    if not ctx.user.has_role(row.branch_id, *allowed):
        raise forbidden("A manager or finance officer has to decide this")
    return await tasks.change(ctx, row, {"status": "closed", "decision": body.decision, "closed_by": ctx.user.id}, "CLOSE", body.decision)


routers = [reports.router, messages.router, events.router, audits.router, tasks.router]
