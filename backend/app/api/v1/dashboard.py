"""The first page after sign-in. Every figure needs the permission of its source at the branch it counts (SEC-02)."""
from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from app.api.v1.stock import on_hand
from app.core.context import Ctx, need
from app.models.auth import AuditLog, Branch, User
from app.models.finance import Credit, Invoice, Payment
from app.models.operations import Booking, Job, Stage, Ticket
from app.models.people import Assignment
from app.models.platform import ReviewTask
from app.models.stock import Product
from app.schemas.common import ok
from app.services.common import get_system_settings
from app.services.periods import Period, period_report
from app.services.policy import business_date, day_range

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


async def _count(ctx: Ctx, *where: Any) -> int:
    return int((await ctx.db.execute(select(func.count()).where(*where))).scalar() or 0)


@router.get("/summary")
async def dashboard_summary(period: Period = "30d", ctx: Ctx = Depends(need("dashboard", "view"))):
    chosen = await ctx.active_branch()
    branches = {b.id: b for b in await ctx.all(select(Branch).where(Branch.is_active.is_(True)).order_by(Branch.code))}

    def at(module: str) -> list:
        return [b for b in branches if (chosen in (None, b)) and ctx.user.allowed_at(b, module, "view")]

    first = next(iter(branches.values()))
    start, end = day_range(first, business_date(first, ctx.now), business_date(first, ctx.now))
    kpis: list[dict[str, Any]] = []

    def card(key: str, label: str, value: Any, href: str, form: str = "number", tone: str = "blue") -> None:
        kpis.append({"key": key, "label": label, "value": value, "format": form, "href": href, "tone": tone})

    if ctx.floor_only:
        mine = select(Assignment.stage_id).where(Assignment.user_id == ctx.user.id, Assignment.status == "assigned")
        card("my_stages", "My open stages", await _count(ctx, Stage.id.in_(mine), Stage.status.in_(("planned", "active", "paused"))), "/job/workspace")
        card("my_done", "Finished today", await _count(ctx, Stage.id.in_(mine), Stage.status == "completed", Stage.ended_at >= start), "/job/stages", tone="green")
    else:
        if ids := at("bkg"):
            card("bookings_today", "Bookings today", await _count(ctx, Booking.branch_id.in_(ids), Booking.requested_at >= start, Booking.requested_at < end, Booking.status.in_(("held", "confirmed", "arrived"))), "/bkg/bookings")
            card("waiting", "Waiting at the counter", await _count(ctx, Ticket.branch_id.in_(ids), Ticket.status.in_(("waiting", "called")), Ticket.arrival_at >= start), "/bkg/workspace", tone="amber")
        if ids := at("job"):
            card("in_work", "Vehicles in work", await _count(ctx, Job.branch_id.in_(ids), Job.status.in_(("open", "active", "checking", "rework"))), "/job/workspace")
            card("ready", "Ready for collection", await _count(ctx, Job.branch_id.in_(ids), Job.status == "ready"), "/qac/workspace" if ctx.user.has_permission("qac", "view") else "/job/jobs?status=ready", tone="green")
        if ids := at("bil"):
            sold = (await ctx.db.execute(select(func.sum(Invoice.subtotal - Invoice.discount)).where(Invoice.branch_id.in_(ids), Invoice.status.in_(("issued", "settled")), Invoice.issued_at >= start, Invoice.currency == "USD"))).scalar() or 0
            back = (await ctx.db.execute(select(func.sum(Credit.amount)).join(Invoice, Invoice.id == Credit.invoice_id).where(Credit.branch_id.in_(ids), Credit.status == "posted", Credit.posted_at >= start, Invoice.currency == "USD"))).scalar() or 0
            card("sales_today", "Sales today", float(sold - back), "/bil/invoices", "money", "green")
            card("open_bills", "Bills not paid", await _count(ctx, Invoice.branch_id.in_(ids), Invoice.status == "issued"), "/bil/invoices?status=issued", tone="amber")
        if ids := at("pay"):
            card("uncertain", "Payments to check", await _count(ctx, Payment.branch_id.in_(ids), Payment.status.in_(("submitted", "uncertain"))), "/pay/payments?status=submitted,uncertain", tone="amber")
        if ids := at("inv"):
            low = set()
            for b in ids:
                have = await on_hand(ctx, b)
                low |= {p.id for p in await ctx.all(select(Product).where(Product.status == "active")) if have.get(p.id, (0, 0))[0] <= p.reorder_at}
            card("low_stock", "Products to order", len(low), "/inv/products", tone="red")
    if ctx.user.has_permission("iam", "manage"):
        card("active_users", "Active users", await _count(ctx, User.is_active.is_(True)), "/iam/users")
    # __DASHBOARD_KPIS__

    money = at("bil") if not ctx.floor_only else []
    if money:
        what, stamp = {"revenue": func.sum(Invoice.subtotal - Invoice.discount)}, Invoice.issued_at
        where = [Invoice.branch_id.in_(money), Invoice.status.in_(("issued", "settled")), Invoice.currency == "USD"]
    else:
        what, stamp, where = {"jobs": func.count(Job.id)}, Job.finished_at, [Job.branch_id.in_(at("job")), Job.status.in_(("ready", "collected"))]
        if ctx.floor_only:
            where.append(Job.id.in_(select(Stage.job_id).join(Assignment, Assignment.stage_id == Stage.id).where(Assignment.user_id == ctx.user.id)))
    performance = await period_report(ctx.db, period=period, timezone_name=(await get_system_settings(ctx.db)).timezone, stamp=stamp, measures=what, where=where, now=ctx.now)

    deciders = [b for b in branches if chosen in (None, b) and ctx.user.has_role(b, "BRANCH_MANAGER", "PRODUCTION_LEAD", "FINANCE_OFFICER", "SERVICE_ADVISER")]
    tasks = await ctx.all(select(ReviewTask).where(ReviewTask.branch_id.in_(deciders), ReviewTask.status == "open").order_by(ReviewTask.created_at.desc()).limit(8)) if deciders else []
    recent = await ctx.all(select(AuditLog).where(AuditLog.user_id == ctx.user.id, AuditLog.created_at >= ctx.now - timedelta(days=30)).order_by(AuditLog.created_at.desc()).limit(8))
    return ok({"kpis": kpis, "performance": performance, "tasks": [{"id": str(t.id), "title": t.title, "kind": t.kind, "href": t.href, "branch": branches[t.branch_id].code, "created_at": t.created_at.isoformat()} for t in tasks],
               "recent_activity": [{"action": a.action, "entity_type": a.entity_type, "entity_id": a.entity_id, "created_at": a.created_at.isoformat()} for a in recent]})
