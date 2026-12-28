"""M13 Fleet accounts: corporate credit accounts, enrolled vehicles, job authorizations and periodic statements."""
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any, Optional
import uuid

from pydantic import Field
from sqlalchemy import select

from app.api.v1.billing import settle
from app.core.context import Ctx
from app.core.exceptions import conflict, forbidden, unprocessable
from app.core.states import move
from app.models.crm import Vehicle
from app.models.custody import Estimate
from app.models.finance import Invoice
from app.models.fleet import Authorization, FleetAccount, FleetUnit, Statement
from app.models.operations import Job
from app.services.policy import branch_number, cents, local
from app.services.resource import Body, Edit, Reason, Resource, Version, edits, must_be, other_person

ZERO = Decimal("0")


# ------------------------------------------------------------------------------------------------ helpers
async def account_open_balance(ctx: Ctx, account_id: uuid.UUID) -> Decimal:
    """Sum of unpaid balances on all issued fleet invoices for this account (FR-105)."""
    unit_ids = [u.id for u in await ctx.all(select(FleetUnit).where(FleetUnit.account_id == account_id))]
    if not unit_ids:
        return ZERO
    auth_ids = [a.id for a in await ctx.all(select(Authorization).where(Authorization.fleet_unit_id.in_(unit_ids)))]
    if not auth_ids:
        return ZERO
    invoices = await ctx.all(select(Invoice).where(Invoice.authorization_id.in_(auth_ids), Invoice.status == "issued"))
    return sum((max(ZERO, i.balance) for i in invoices), ZERO)


async def check_fleet_credit(ctx: Ctx, account: FleetAccount, additional: Decimal) -> Decimal:
    """FR-105 / FR-106: reject deferred credit if account is suspended or open + additional exceeds credit_limit."""
    if not account.active or account.status != "active":
        raise conflict("ACCOUNT_SUSPENDED", f"Fleet account {account.name} is not active", f"គណនីក្រុមហ៊ុន {account.name} មិនសកម្មទេ")
    open_bal = await account_open_balance(ctx, account.id)
    if open_bal + additional > account.credit_limit:
        avail = max(ZERO, account.credit_limit - open_bal)
        raise conflict(
            "CREDIT_LIMIT_EXCEEDED",
            f"{account.currency} {open_bal:,.2f} open plus {account.currency} {additional:,.2f} exceeds credit limit {account.currency} {account.credit_limit:,.2f}",
            f"សមតុល្យជំពាក់បូកនឹងចំនួនថ្មីលើសដែនកំណត់ឥណទាន ({account.currency} {account.credit_limit:,.2f})",
            {"open": float(open_bal), "requested": float(additional), "limit": float(account.credit_limit), "available": float(avail)},
        )
    return open_bal


def check_unit_enrollment(unit: FleetUnit, service_date: date) -> None:
    """FR-107: vehicle must be enrolled on the service date."""
    if unit.status != "enrolled" or service_date < unit.valid_from or (unit.valid_to is not None and service_date > unit.valid_to):
        raise conflict(
            "VEHICLE_NOT_ENROLLED",
            "This vehicle is not enrolled in the fleet account for the service date",
            "រថយន្តនេះមិនបានចុះឈ្មោះក្នុងគណនីក្រុមហ៊ុនសម្រាប់កាលបរិច្ឆេទសេវាកម្មនេះទេ",
        )


async def active_job_authorization(ctx: Ctx, job_id: uuid.UUID) -> Optional[Authorization]:
    """Return the latest approved, non-expired fleet authorization for a job, if any."""
    return await ctx.one(
        select(Authorization)
        .where(Authorization.job_id == job_id, Authorization.status == "approved")
        .order_by(Authorization.created_at.desc())
    )


async def verify_fleet_release(ctx: Ctx, invoice: Invoice) -> Optional[Authorization]:
    """FR-069 / FR-105 / FR-109: return the valid fleet authorization that clears deferred payment for handover, or None."""
    if invoice.job_id is None:
        return None
    auth = await ctx.db.get(Authorization, invoice.authorization_id) if invoice.authorization_id else await active_job_authorization(ctx, invoice.job_id)
    if auth is None or auth.status != "approved" or auth.expires_at <= ctx.now:
        return None
    unit = await ctx.db.get(FleetUnit, auth.fleet_unit_id)
    account = await ctx.db.get(FleetAccount, unit.account_id) if unit else None
    if unit is None or account is None or not account.active or account.status != "active":
        return None
    if invoice.total > auth.ceiling:
        return None
    open_bal = await account_open_balance(ctx, account.id)
    # If this invoice is already counted in open_bal, check open_bal <= limit; otherwise open_bal + invoice.balance <= limit
    extra = ZERO if invoice.authorization_id == auth.id and invoice.status == "issued" else max(ZERO, invoice.balance)
    if open_bal + extra > account.credit_limit:
        return None
    return auth


async def revalidate_fleet_ceiling(ctx: Ctx, job: Job, new_total: Decimal) -> None:
    """FR-110: if a fleet job has an approved authorization, any scope increase must stay within its ceiling."""
    auth = await active_job_authorization(ctx, job.id)
    if auth is None:
        return
    if new_total > auth.ceiling:
        raise conflict(
            "CEILING_EXCEEDED",
            f"Revised job total ({auth.currency} {new_total:,.2f}) exceeds approved fleet ceiling ({auth.currency} {auth.ceiling:,.2f})",
            f"តម្លៃសរុបថ្មីលើសដែនកំណត់អនុម័តរបស់ក្រុមហ៊ុន ({auth.currency} {auth.ceiling:,.2f})",
            {"total": float(new_total), "ceiling": float(auth.ceiling)},
        )
    unit = await ctx.db.get(FleetUnit, auth.fleet_unit_id)
    account = await ctx.db.get(FleetAccount, unit.account_id)
    await check_fleet_credit(ctx, account, new_total)


# ------------------------------------------------------------------------------------------------ accounts
class AccountIn(Body):
    name: str = Field(..., min_length=2, max_length=160)
    credit_limit: Decimal = Field(..., ge=0, max_digits=14, decimal_places=2)
    currency: str = Field("USD", pattern="^(USD|KHR)$")
    terms_days: int = Field(30, ge=0, le=365)


class AccountEdit(Edit):
    name: Optional[str] = Field(None, min_length=2, max_length=160)
    credit_limit: Optional[Decimal] = Field(None, ge=0, max_digits=14, decimal_places=2)
    terms_days: Optional[int] = Field(None, ge=0, le=365)


async def _account_view(ctx: Ctx, rows: list[FleetAccount], out: list[dict[str, Any]]) -> None:
    for r, o in zip(rows, out):
        open_bal = await account_open_balance(ctx, r.id)
        o["open_balance"] = float(open_bal)
        o["available_credit"] = float(max(ZERO, r.credit_limit - open_bal)) if (r.active and r.status == "active") else 0.0


accounts = Resource("accounts", FleetAccount, "Fleet account", "flt", search=("name",), extra=_account_view)
accounts.reads("API-FLT-001/003/007")


@accounts.create("API-FLT-002")
async def create_account(ctx: Ctx, body: AccountIn):
    """Register a fleet credit account (pending finance approval)."""
    row = await ctx.add(FleetAccount(
        name=body.name,
        credit_limit=cents(body.credit_limit, body.currency),
        currency=body.currency,
        terms_days=body.terms_days,
        active=False,
        status="pending",
    ))
    await accounts.log(ctx, "CREATE", row, new={"name": row.name, "credit_limit": row.credit_limit})
    return row


@accounts.edit("API-FLT-004")
async def edit_account(ctx: Ctx, row: FleetAccount, body: AccountEdit):
    """Update fleet credit limit or payment terms."""
    values = {k: v for k, v in edits(body).items() if v is not None}
    if "credit_limit" in values:
        values["credit_limit"] = cents(values["credit_limit"], row.currency)
    return await accounts.change(ctx, row, values)


@accounts.action("approve", "API-FLT-005")
async def approve_account(ctx: Ctx, row: FleetAccount):
    """Approve and activate a fleet credit account with separation of duties (FR-105, SEC-04)."""
    must_be(row, "pending", "suspended")
    if row.status == "pending":
        other_person(row.created_by, ctx, "this fleet account")
    if not ctx.user.is_super and not any(ctx.user.has_role(b, "FINANCE_OFFICER", "BRANCH_MANAGER") for b in ctx.user.branches):
        raise forbidden("A finance officer or branch manager must approve fleet accounts")
    return await accounts.change(ctx, row, {"status": "active", "active": True, "approved_by": ctx.user.id, "approved_at": ctx.now, "suspended_reason": None}, "APPROVE")


@accounts.action("suspend", "API-FLT-006")
async def suspend_account(ctx: Ctx, row: FleetAccount, body: Reason):
    """Suspend a fleet account: stops new credit while preserving past receivables (FR-106)."""
    must_be(row, "active")
    return await accounts.change(ctx, row, {"status": "suspended", "active": False, "suspended_reason": body.reason}, "SUSPEND", body.reason)


# ------------------------------------------------------------------------------------------------ fleet units
class FleetUnitIn(Body):
    account_id: uuid.UUID
    vehicle_id: uuid.UUID
    valid_from: date
    valid_to: Optional[date] = None
    cost_centre: str = Field(..., min_length=1, max_length=80)


class FleetUnitEdit(Edit):
    valid_from: Optional[date] = None
    valid_to: Optional[date] = None
    cost_centre: Optional[str] = Field(None, min_length=1, max_length=80)


class RemoveUnit(Version):
    valid_to: Optional[date] = None
    reason: Optional[str] = Field(None, max_length=300)


fleet_units = Resource(
    "fleet-units",
    FleetUnit,
    "Fleet vehicle",
    "flt",
    search=("cost_centre",),
    search_in={"account_id": (FleetAccount, ("name",)), "vehicle_id": (Vehicle, ("plate", "normalized_plate", "make"))},
)
fleet_units.reads("API-FLT-008/010/014")


@fleet_units.create("API-FLT-009")
async def create_fleet_unit(ctx: Ctx, body: FleetUnitIn):
    """Register a vehicle under a fleet account with effective dates and cost centre (FR-107, FR-108)."""
    await ctx.get(FleetAccount, body.account_id, "Fleet account", scoped=False)
    await ctx.get(Vehicle, body.vehicle_id, "Vehicle", scoped=False)
    if body.valid_to is not None and body.valid_to < body.valid_from:
        raise unprocessable("INVALID_DATES", "valid_to cannot be before valid_from", "ថ្ងៃបញ្ចប់មិនអាចមុនថ្ងៃចាប់ផ្តើមទេ")
    row = await ctx.add(FleetUnit(**body.model_dump(), status="draft"))
    await fleet_units.log(ctx, "CREATE", row, new={"cost_centre": row.cost_centre})
    return row


@fleet_units.edit("API-FLT-011")
async def edit_fleet_unit(ctx: Ctx, row: FleetUnit, body: FleetUnitEdit):
    """Update fleet unit cost centre or dates. Historic authorizations and statements keep their original cost centre (FR-108)."""
    values = {k: v for k, v in edits(body).items() if v is not None}
    v_from = values.get("valid_from", row.valid_from)
    v_to = values.get("valid_to", row.valid_to)
    if v_to is not None and v_to < v_from:
        raise unprocessable("INVALID_DATES", "valid_to cannot be before valid_from", "ថ្ងៃបញ្ចប់មិនអាចមុនថ្ងៃចាប់ផ្តើមទេ")
    return await fleet_units.change(ctx, row, values)


@fleet_units.action("enroll", "API-FLT-012")
async def enroll_fleet_unit(ctx: Ctx, row: FleetUnit):
    """Enroll a vehicle in an active fleet account (FR-107)."""
    must_be(row, "draft")
    account = await ctx.get(FleetAccount, row.account_id, "Fleet account", scoped=False)
    if not account.active or account.status != "active":
        raise conflict("ACCOUNT_SUSPENDED", "Cannot enroll vehicles on an inactive or suspended fleet account", "មិនអាចចុះឈ្មោះរថយន្តលើគណនីក្រុមហ៊ុនដែលមិនសកម្មបានទេ")
    return await fleet_units.change(ctx, row, {"status": "enrolled"}, "ENROLL")


@fleet_units.action("remove", "API-FLT-013")
async def remove_fleet_unit(ctx: Ctx, row: FleetUnit, body: RemoveUnit):
    """Remove a vehicle from a fleet account: prevents new fleet jobs while preserving history (FR-107, FR-108)."""
    must_be(row, "enrolled")
    end_date = body.valid_to or ctx.now.date()
    return await fleet_units.change(ctx, row, {"status": "removed", "valid_to": end_date}, "REMOVE", body.reason)


# ------------------------------------------------------------------------------------------------ authorizations
class AuthorizationIn(Body):
    fleet_unit_id: uuid.UUID
    job_id: uuid.UUID
    ceiling: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2)
    reference: str = Field(..., min_length=2, max_length=120)
    expires_at: Optional[datetime] = None
    approved_scope: Optional[dict[str, Any]] = None


class AuthorizationEdit(Edit):
    ceiling: Optional[Decimal] = Field(None, gt=0, max_digits=14, decimal_places=2)
    reference: Optional[str] = Field(None, min_length=2, max_length=120)
    expires_at: Optional[datetime] = None
    approved_scope: Optional[dict[str, Any]] = None


authorizations = Resource(
    "authorizations",
    Authorization,
    "Fleet authorization",
    "flt",
    search=("reference", "cost_centre"),
    search_in={"job_id": (Job, ("doc_no",)), "fleet_unit_id": (FleetUnit, ("cost_centre",))},
)
authorizations.reads("API-FLT-015/017/021")


@authorizations.create("API-FLT-016")
async def create_authorization(ctx: Ctx, body: AuthorizationIn):
    """Request fleet approval for a specific job scope and spending ceiling (FR-105–FR-110)."""
    job = await ctx.get(Job, body.job_id, "Job", lock=True)
    unit = await ctx.get(FleetUnit, body.fleet_unit_id, "Fleet vehicle", scoped=False)
    account = await ctx.get(FleetAccount, unit.account_id, "Fleet account", lock=True, scoped=False)

    if unit.vehicle_id != job.vehicle_id:
        raise conflict("VEHICLE_MISMATCH", "Fleet vehicle does not match the job vehicle", "រថយន្តក្រុមហ៊ុនមិនត្រូវគ្នានឹងរថយន្តនៃការងារទេ")
    service_date = local(ctx.branch, job.created_at).date()
    check_unit_enrollment(unit, service_date)

    estimate = await ctx.db.get(Estimate, job.estimate_id)
    est_total = estimate.total if estimate else ZERO
    ceiling = cents(body.ceiling, account.currency)
    if est_total > ceiling:
        raise conflict(
            "CEILING_EXCEEDED",
            f"Job total ({account.currency} {est_total:,.2f}) exceeds ceiling ({account.currency} {ceiling:,.2f})",
            f"តម្លៃការងារលើសដែនកំណត់អនុម័ត ({account.currency} {ceiling:,.2f})",
        )
    await check_fleet_credit(ctx, account, max(est_total, ceiling))

    expires_at = body.expires_at or (ctx.now + timedelta(days=7))
    if expires_at <= ctx.now:
        raise unprocessable("AUTHORIZATION_EXPIRED", "Expiration must be in the future", "ពេលផុតកំណត់ត្រូវតែនៅពេលអនាគត")

    scope = body.approved_scope or {
        "estimate_id": str(estimate.id) if estimate else None,
        "total": str(est_total),
        "lines": estimate.lines if estimate else [],
    }
    row = await ctx.add(Authorization(
        branch_id=job.branch_id,
        fleet_unit_id=unit.id,
        job_id=job.id,
        ceiling=ceiling,
        currency=account.currency,
        approved_scope=scope,
        reference=body.reference,
        expires_at=expires_at,
        cost_centre=unit.cost_centre,
        status="draft",
    ))
    await authorizations.log(ctx, "CREATE", row, new={"reference": row.reference, "ceiling": row.ceiling, "cost_centre": row.cost_centre})
    return row


@authorizations.edit("API-FLT-018")
async def edit_authorization(ctx: Ctx, row: Authorization, body: AuthorizationEdit):
    """Edit a draft fleet authorization."""
    must_be(row, "draft")
    values = {k: v for k, v in edits(body).items() if v is not None}
    if "ceiling" in values:
        values["ceiling"] = cents(values["ceiling"], row.currency)
    return await authorizations.change(ctx, row, values)


@authorizations.action("approve", "API-FLT-019")
async def approve_authorization(ctx: Ctx, row: Authorization):
    """Approve a fleet authorization after verifying credit limit, enrollment and scope ceiling (FR-105, FR-109, FR-110)."""
    must_be(row, "draft")
    if row.expires_at <= ctx.now:
        raise conflict("AUTHORIZATION_EXPIRED", "This fleet authorization has expired", "ការអនុម័តក្រុមហ៊ុននេះបានផុតកំណត់ហើយ")
    job = await ctx.get(Job, row.job_id, "Job", lock=True)
    unit = await ctx.get(FleetUnit, row.fleet_unit_id, "Fleet vehicle", scoped=False)
    account = await ctx.get(FleetAccount, unit.account_id, "Fleet account", lock=True, scoped=False)

    service_date = local(ctx.branch, job.created_at).date()
    check_unit_enrollment(unit, service_date)
    estimate = await ctx.db.get(Estimate, job.estimate_id)
    est_total = estimate.total if estimate else ZERO
    if est_total > row.ceiling:
        raise conflict(
            "CEILING_EXCEEDED",
            f"Job total ({row.currency} {est_total:,.2f}) exceeds approved ceiling ({row.currency} {row.ceiling:,.2f})",
            f"តម្លៃការងារលើសដែនកំណត់អនុម័ត ({row.currency} {row.ceiling:,.2f})",
        )
    await check_fleet_credit(ctx, account, est_total)

    # Link to any existing non-voided invoice on this job
    inv = await ctx.one(select(Invoice).where(Invoice.job_id == job.id, Invoice.status != "voided"))
    if inv is not None and inv.authorization_id is None:
        inv.authorization_id = row.id

    return await authorizations.change(ctx, row, {"status": "approved", "approved_by": ctx.user.id}, "APPROVE")


@authorizations.action("revoke", "API-FLT-020")
async def revoke_authorization(ctx: Ctx, row: Authorization, body: Reason):
    """Revoke a fleet authorization."""
    must_be(row, "draft", "approved")
    return await authorizations.change(ctx, row, {"status": "revoked", "revoked_reason": body.reason}, "REVOKE", body.reason)


# ------------------------------------------------------------------------------------------------ statements
class StatementIn(Body):
    account_id: uuid.UUID
    period_start: date
    period_end: date
    branch_id: Optional[uuid.UUID] = None


class StatementEdit(Edit):
    period_start: Optional[date] = None
    period_end: Optional[date] = None


class ReconcileStatement(Version):
    amount: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2)
    reference: Optional[str] = Field(None, max_length=120)


statements = Resource(
    "statements",
    Statement,
    "Fleet statement",
    "flt",
    search=("doc_no",),
    search_in={"account_id": (FleetAccount, ("name",))},
    order="-period_end",
)
statements.reads("API-FLT-022/024/028")


async def _collect_statement_invoices(ctx: Ctx, account: FleetAccount, period_start: date, period_end: date, exclude_statement_id: Optional[uuid.UUID] = None) -> tuple[list[dict[str, Any]], Decimal]:
    """FR-111: group eligible fleet invoices once per billing cycle, preserving historic cost centres (FR-108)."""
    # Find invoices already billed on any other non-draft statement of this account
    prior_stmts = await ctx.all(select(Statement).where(Statement.account_id == account.id, Statement.status.in_(("issued", "partial", "settled"))))
    billed_ids: set[str] = set()
    for st in prior_stmts:
        if exclude_statement_id and st.id == exclude_statement_id:
            continue
        for item in st.allocations or []:
            billed_ids.add(str(item["invoice_id"]))

    unit_ids = [u.id for u in await ctx.all(select(FleetUnit).where(FleetUnit.account_id == account.id))]
    if not unit_ids:
        return [], ZERO
    auths = {a.id: a for a in await ctx.all(select(Authorization).where(Authorization.fleet_unit_id.in_(unit_ids)))}
    if not auths:
        return [], ZERO

    invs = await ctx.all(
        select(Invoice)
        .where(Invoice.authorization_id.in_(list(auths.keys())), Invoice.status.in_(("issued", "settled")), Invoice.issued_at.is_not(None))
        .order_by(Invoice.issued_at.asc(), Invoice.id.asc())
    )
    items: list[dict[str, Any]] = []
    total = ZERO
    for inv in invs:
        if str(inv.id) in billed_ids:
            continue
        inv_date = local(ctx.branch, inv.issued_at).date()
        if inv_date < period_start or inv_date > period_end:
            continue
        auth = auths[inv.authorization_id]
        net_due = cents(inv.total - inv.credited, inv.currency)
        already_paid = cents(inv.paid - inv.refunded, inv.currency)
        open_amt = max(ZERO, net_due - already_paid)
        items.append({
            "invoice_id": str(inv.id),
            "doc_no": inv.doc_no,
            "issued_at": inv.issued_at.isoformat(),
            "cost_centre": auth.cost_centre,
            "total": str(net_due),
            "allocated": str(already_paid),
            "open": str(open_amt),
        })
        total += net_due
    return items, cents(total, account.currency)


@statements.create("API-FLT-023")
async def create_statement(ctx: Ctx, body: StatementIn):
    """Build a draft periodic fleet statement grouping eligible fleet invoices once (FR-111)."""
    branch = await ctx.pick_branch(body.branch_id)
    account = await ctx.get(FleetAccount, body.account_id, "Fleet account", scoped=False)
    if body.period_end < body.period_start:
        raise unprocessable("INVALID_DATES", "period_end cannot be before period_start", "ថ្ងៃបញ្ចប់មិនអាចមុនថ្ងៃចាប់ផ្តើមទេ")
    existing = await ctx.one(select(Statement).where(Statement.account_id == account.id, Statement.period_start == body.period_start, Statement.period_end == body.period_end))
    if existing is not None:
        raise conflict("DUPLICATE_STATEMENT", "A statement already exists for this account and billing period", "របាយការណ៍វិក្កយបត្រសម្រាប់រយៈពេលនេះមានរួចហើយ")

    items, total = await _collect_statement_invoices(ctx, account, body.period_start, body.period_end)
    settled_so_far = sum((Decimal(x["allocated"]) for x in items), ZERO)
    row = await ctx.add(Statement(
        branch_id=branch.id,
        account_id=account.id,
        currency=account.currency,
        period_start=body.period_start,
        period_end=body.period_end,
        due_date=body.period_end + timedelta(days=account.terms_days),
        total=total,
        allocations=items,
        settled=cents(settled_so_far, account.currency),
        status="draft",
        doc_no=await branch_number(ctx.db, branch, "STM", ctx.now),
    ))
    await statements.log(ctx, "CREATE", row, new={"account": account.name, "invoices": len(items), "total": total})
    return row


@statements.edit("API-FLT-025")
async def edit_statement(ctx: Ctx, row: Statement, body: StatementEdit):
    """Adjust draft statement period and recalculate eligible invoices."""
    must_be(row, "draft")
    account = await ctx.get(FleetAccount, row.account_id, "Fleet account", scoped=False)
    values = {k: v for k, v in edits(body).items() if v is not None}
    p_start = values.get("period_start", row.period_start)
    p_end = values.get("period_end", row.period_end)
    if p_end < p_start:
        raise unprocessable("INVALID_DATES", "period_end cannot be before period_start", "ថ្ងៃបញ្ចប់មិនអាចមុនថ្ងៃចាប់ផ្តើមទេ")
    items, total = await _collect_statement_invoices(ctx, account, p_start, p_end, exclude_statement_id=row.id)
    values["allocations"] = items
    values["total"] = total
    values["settled"] = cents(sum((Decimal(x["allocated"]) for x in items), ZERO), account.currency)
    values["due_date"] = p_end + timedelta(days=account.terms_days)
    return await statements.change(ctx, row, values)


@statements.action("issue", "API-FLT-026")
async def issue_statement(ctx: Ctx, row: Statement):
    """Issue a fleet statement and lock its invoice list and historic cost centres (FR-108, FR-111)."""
    must_be(row, "draft")
    account = await ctx.get(FleetAccount, row.account_id, "Fleet account", scoped=False)
    items, total = await _collect_statement_invoices(ctx, account, row.period_start, row.period_end, exclude_statement_id=row.id)
    if not items:
        raise unprocessable("NO_INVOICES", "No eligible fleet invoices found for this billing period", "គ្មានវិក្កយបត្រក្រុមហ៊ុនសម្រាប់រយៈពេលនេះទេ")
    row.allocations = items
    row.total = total
    row.settled = cents(sum((Decimal(x["allocated"]) for x in items), ZERO), account.currency)
    row.issued_at = ctx.now
    move(row, "issued")
    if row.settled >= row.total:
        move(row, "settled")
    ctx.touch(row)
    await statements.log(ctx, "ISSUE", row, new={"invoices": len(items), "total": row.total})
    return row


@statements.action("reconcile", "API-FLT-027")
async def reconcile_statement(ctx: Ctx, row: Statement, body: ReconcileStatement):
    """Allocate a fleet receipt (partial or full) oldest-invoice-first by original invoice (FR-112, AC-112)."""
    must_be(row, "issued", "partial")
    remaining_open = cents(row.total - row.settled, row.currency)
    amount = cents(body.amount, row.currency)
    if amount > remaining_open:
        raise unprocessable(
            "OVERPAYMENT",
            f"Receipt ({row.currency} {amount:,.2f}) exceeds statement open balance ({row.currency} {remaining_open:,.2f})",
            f"ទឹកប្រាក់ទទួលលើសសមតុល្យនៅសល់ ({row.currency} {remaining_open:,.2f})",
        )

    left = amount
    updated_items: list[dict[str, Any]] = []
    for item in row.allocations:
        inv_open = Decimal(str(item["open"]))
        inv_alloc = Decimal(str(item["allocated"]))
        take = min(left, inv_open) if left > ZERO and inv_open > ZERO else ZERO
        if take > ZERO:
            inv = await ctx.get(Invoice, uuid.UUID(item["invoice_id"]), "Invoice", lock=True, scoped=False)
            inv.paid = cents(inv.paid + take, inv.currency)
            await settle(ctx, inv)
            inv_alloc = cents(inv_alloc + take, row.currency)
            inv_open = cents(inv_open - take, row.currency)
            left = cents(left - take, row.currency)
        updated_items.append({**item, "allocated": str(inv_alloc), "open": str(inv_open)})

    row.allocations = updated_items
    row.settled = cents(row.settled + amount, row.currency)
    target = "settled" if row.settled >= row.total else "partial"
    move(row, target)
    ctx.touch(row)
    await statements.log(ctx, "RECONCILE", row, new={"received": amount, "settled": row.settled, "open": row.total - row.settled, "reference": body.reference})
    return row


routers = [accounts.router, fleet_units.router, authorizations.router, statements.router]
