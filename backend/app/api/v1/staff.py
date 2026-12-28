"""M14 Staff scheduling and incentives."""
from datetime import datetime
from decimal import Decimal
from typing import Any, Optional
import uuid

from fastapi import Depends
from pydantic import Field, model_validator
from sqlalchemy import Select, select

from app.api.v1.production import events_of
from app.core.context import Ctx, need
from app.core.exceptions import conflict, forbidden, not_found, unprocessable
from app.core.states import move
from app.models.auth import User
from app.models.catalogue import BAY_TYPES
from app.models.finance import Credit, Invoice
from app.models.operations import Allocation, Stage, StageEvent
from app.models.people import Assignment, Incentive, Roster, TimeEntry
from app.models.platform import Grant
from app.schemas.common import ok
from app.services.policy import branch_number, rule, split
from app.services.resource import Body, Edit, Reason, Resource, edits, must_be, other_person
from app.services.schedule import ACTIVE, merged_minutes

HUNDRED, ZERO = Decimal("100"), Decimal("0")


def lead_only(ctx: Ctx, what: str) -> None:
    if ctx.floor_only:
        raise forbidden(f"A lead or manager {what}")


def own(model: type):
    """People on the floor see their own rows."""
    async def _limit(ctx: Ctx, stmt: Select) -> Select:
        return stmt.where(model.user_id == ctx.user.id) if ctx.floor_only else stmt
    return _limit


# ------------------------------------------------------------------------------------------------ rosters
class RosterIn(Body):
    user_id: uuid.UUID
    branch_id: Optional[uuid.UUID] = None
    starts_at: datetime
    ends_at: datetime
    skills: list[str] = Field(..., min_length=1, max_length=10)

    @model_validator(mode="after")
    def _rules(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("The end must be after the start")
        return self


class RosterEdit(Edit):
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    skills: Optional[list[str]] = Field(None, min_length=1, max_length=10)


rosters = Resource("rosters", Roster, "Roster", "hr", search_in={"user_id": (User, ("full_name_en", "full_name_km", "username"))}, order="-starts_at", dated="starts_at", limit=own(Roster))


@rosters.router.get("/staff", summary="People who can be planned in this branch, with their skills")
async def staff(branch_id: Optional[uuid.UUID] = None, ctx: Ctx = Depends(need("hr", "view"))):
    branch = await ctx.pick_branch(branch_id)
    lead_only(ctx, "plans the staff")
    rows = await ctx.all(select(User).where(User.is_active.is_(True), User.id.in_(select(Grant.user_id).where(Grant.branch_id == branch.id, Grant.status == "active"))).order_by(User.full_name_en))
    return ok([{"id": str(u.id), "name": u.full_name_en, "name_km": u.full_name_km, "skills": u.specializations or [], "job_title": u.job_title} for u in rows if u.specializations])


rosters.reads("API-HR-001/003/007")


async def _check_roster(ctx: Ctx, row: Roster) -> None:
    person = (await ctx.db.execute(select(User).where(User.id == row.user_id).with_for_update())).scalar_one_or_none()
    if person is None or not person.is_active:
        raise not_found("Active user")
    unknown = set(row.skills) - set(person.specializations or [])
    if unknown or set(row.skills) - set(BAY_TYPES):  # FR-113
        raise unprocessable("SKILL_MISSING", f"{person.full_name_en} has no qualification for: {', '.join(sorted(unknown or row.skills))}", f"{person.full_name_km or person.full_name_en} មិនមានជំនាញនេះទេ")
    other = await ctx.one(select(Roster).where(Roster.user_id == row.user_id, Roster.id != row.id, Roster.status != "withdrawn", Roster.starts_at < row.ends_at, Roster.ends_at > row.starts_at))
    if other:  # FR-114: in any branch
        raise conflict("ROSTER_OVERLAP", f"{person.full_name_en} is on duty somewhere in this time already", f"{person.full_name_km or person.full_name_en} មានវេនក្នុងពេលនេះរួចហើយ")


@rosters.create("API-HR-002")
async def create_roster(ctx: Ctx, body: RosterIn):
    """Plan a duty for one person."""
    branch = await ctx.pick_branch(body.branch_id)
    lead_only(ctx, "plans the staff")
    row = Roster(**body.model_dump(exclude={"branch_id"}), id=uuid.uuid4(), branch_id=branch.id)
    await _check_roster(ctx, row)
    await ctx.add(row)
    await rosters.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@rosters.edit("API-HR-004")
async def edit_roster(ctx: Ctx, row: Roster, body: RosterEdit):
    """Change a duty that is not published."""
    must_be(row, "draft")
    lead_only(ctx, "plans the staff")
    await rosters.change(ctx, row, {k: v for k, v in edits(body).items() if v})
    if row.ends_at <= row.starts_at:
        raise unprocessable("INTERVAL_INVALID", "The end must be after the start", "ពេលបញ្ចប់ត្រូវនៅក្រោយពេលចាប់ផ្តើម")
    await _check_roster(ctx, row)
    return row


@rosters.action("publish", "API-HR-005")
async def publish_roster(ctx: Ctx, row: Roster):
    """Make it valid."""
    must_be(row, "draft")
    lead_only(ctx, "publishes the roster")
    await _check_roster(ctx, row)
    return await rosters.change(ctx, row, {"status": "published"}, "PUBLISH")


@rosters.action("withdraw", "API-HR-006")
async def withdraw_roster(ctx: Ctx, row: Roster, body: Reason):
    """Take it back, if no work is assigned to it."""
    must_be(row, "draft", "published")
    lead_only(ctx, "withdraws the roster")
    if await ctx.one(select(Assignment).where(Assignment.roster_id == row.id, Assignment.status == "assigned", Assignment.ends_at > ctx.now)):
        raise conflict("ASSIGNMENTS_OPEN", "Give the work of this person to somebody else first", "សូមប្រគល់ការងាររបស់បុគ្គលនេះទៅអ្នកផ្សេងជាមុនសិន")
    return await rosters.change(ctx, row, {"status": "withdrawn"}, "WITHDRAW", body.reason)


# ------------------------------------------------------------------------------------------------ assignments
class AssignmentIn(Body):
    roster_id: uuid.UUID
    stage_id: uuid.UUID
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    share: Decimal = Field(HUNDRED, gt=0, le=100, decimal_places=4)
    exclusive: bool = True


class AssignmentEdit(Edit):
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    share: Optional[Decimal] = Field(None, gt=0, le=100, decimal_places=4)
    exclusive: Optional[bool] = None


assignments = Resource("assignments", Assignment, "Assignment", "hr", search_in={"user_id": (User, ("full_name_en", "full_name_km")), "stage_id": (Stage, ("doc_no",))}, order="-starts_at", dated="starts_at",
                       limit=own(Assignment))
assignments.reads("API-HR-008/010/014")


async def _check_assignment(ctx: Ctx, row: Assignment) -> None:
    roster, stage = await ctx.db.get(Roster, row.roster_id), await ctx.db.get(Stage, row.stage_id)
    if roster.status != "published":
        raise conflict("ROSTER_NOT_PUBLISHED", "The duty of this person is not published", "វេនរបស់បុគ្គលនេះមិនទាន់បានផ្សព្វផ្សាយទេ")
    if roster.branch_id != stage.branch_id:
        raise unprocessable("OTHER_BRANCH", "This person works in another branch at this time", "បុគ្គលនេះធ្វើការនៅសាខាផ្សេងនៅពេលនេះ")
    if stage.status in ("completed", "cancelled"):
        raise conflict("INVALID_STATE", "This stage is over", "ជំហាននេះបានចប់ហើយ")
    if stage.snapshot["bay_type"] not in roster.skills:  # FR-113
        raise unprocessable("SKILL_MISSING", f"This person is not planned for {stage.snapshot['bay_type']} work", "បុគ្គលនេះមិនមានជំនាញសម្រាប់ការងារនេះទេ")
    if row.ends_at <= row.starts_at or row.starts_at < roster.starts_at or row.ends_at > roster.ends_at:
        raise unprocessable("OUTSIDE_DUTY", "The work is outside the duty of this person", "ការងារស្ថិតនៅក្រៅវេនរបស់បុគ្គលនេះ")
    await ctx.db.execute(select(User.id).where(User.id == row.user_id).with_for_update())
    others = await ctx.all(select(Assignment).where(Assignment.user_id == row.user_id, Assignment.id != row.id, Assignment.status == "assigned", Assignment.starts_at < row.ends_at, Assignment.ends_at > row.starts_at))
    if any(o.exclusive or row.exclusive for o in others):  # FR-115
        raise conflict("ASSIGNMENT_OVERLAP", "This person has other work in this time", "បុគ្គលនេះមានការងារផ្សេងក្នុងពេលនេះ")
    team = await ctx.all(select(Assignment).where(Assignment.stage_id == stage.id, Assignment.id != row.id, Assignment.status != "released"))
    whole = sum((t.share for t in team), ZERO) + row.share
    if whole > HUNDRED:  # FR-116
        raise unprocessable("SHARE_LIMIT", f"The shares of the team would be {whole.normalize():f}%", f"ចំណែករបស់ក្រុមនឹងស្មើ {whole.normalize():f}%")
    if any(t.user_id == row.user_id for t in team):
        raise conflict("DUPLICATE_ASSIGNMENT", "This person has this stage already", "បុគ្គលនេះមានជំហាននេះរួចហើយ")


@assignments.create("API-HR-009")
async def create_assignment(ctx: Ctx, body: AssignmentIn):
    """Plan a person for a stage."""
    roster = await ctx.get(Roster, body.roster_id, "Roster")
    lead_only(ctx, "gives out the work")
    stage = await ctx.get(Stage, body.stage_id, "Stage")
    values = body.model_dump()
    if not (body.starts_at and body.ends_at):
        a = await ctx.one(select(Allocation).where(Allocation.stage_id == stage.id, Allocation.status.in_(ACTIVE)))
        if a is None:
            raise unprocessable("TIME_REQUIRED", "This stage has no reserved time. Give start and end.", "ជំហាននេះមិនមានពេលកក់ទុកទេ។ សូមបញ្ជាក់ពេលចាប់ផ្តើម និងបញ្ចប់។")
        values["starts_at"], values["ends_at"] = max(a.starts_at, roster.starts_at), a.ends_at
    row = Assignment(**values, id=uuid.uuid4(), branch_id=stage.branch_id, user_id=roster.user_id)
    await _check_assignment(ctx, row)
    await ctx.add(row)
    await assignments.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@assignments.edit("API-HR-011")
async def edit_assignment(ctx: Ctx, row: Assignment, body: AssignmentEdit):
    """Change time or share."""
    must_be(row, "planned", "assigned")
    lead_only(ctx, "gives out the work")
    if await ctx.one(select(Incentive).join(Invoice, Invoice.id == Incentive.invoice_id).where(Invoice.job_id == (await ctx.db.get(Stage, row.stage_id)).job_id)):
        raise conflict("INCENTIVE_EXISTS", "The incentive of this job is calculated already", "ប្រាក់លើកទឹកចិត្តនៃការងារនេះត្រូវបានគណនារួចហើយ")
    await assignments.change(ctx, row, {k: v for k, v in edits(body).items() if v is not None})
    await _check_assignment(ctx, row)
    return row


@assignments.action("assign", "API-HR-012")
async def assign_work(ctx: Ctx, row: Assignment):
    """Give the work to this person. It appears on the own list of this person."""
    must_be(row, "planned")
    lead_only(ctx, "gives out the work")
    await _check_assignment(ctx, row)
    await assignments.change(ctx, row, {"status": "assigned"}, "ASSIGN")
    await ctx.add(TimeEntry(branch_id=row.branch_id, assignment_id=row.id, user_id=row.user_id))
    return row


@assignments.action("release", "API-HR-013")
async def release_work(ctx: Ctx, row: Assignment, body: Reason):
    """Take the work away again."""
    must_be(row, "planned", "assigned")
    lead_only(ctx, "gives out the work")
    if await ctx.one(select(TimeEntry).where(TimeEntry.assignment_id == row.id, TimeEntry.status == "running")):
        raise conflict("TIME_RUNNING", "Stop the time of this person first", "សូមបញ្ឈប់ម៉ោងរបស់បុគ្គលនេះជាមុនសិន")
    for t in await ctx.all(select(TimeEntry).where(TimeEntry.assignment_id == row.id, TimeEntry.status == "ready")):
        await ctx.db.delete(t)
    return await assignments.change(ctx, row, {"status": "released"}, "RELEASE", body.reason)


# ------------------------------------------------------------------------------------------------ time entries
class TimeIn(Body):
    assignment_id: uuid.UUID
    clock_in: datetime
    clock_out: datetime
    paused_min: int = Field(0, ge=0, le=1440)
    reason: str = Field(..., min_length=5, max_length=300)


class TimeEdit(Edit):
    clock_in: Optional[datetime] = None
    clock_out: Optional[datetime] = None
    paused_min: Optional[int] = Field(None, ge=0, le=1440)
    reason: str = Field(..., min_length=5, max_length=300)


def labour(row: TimeEntry, now: datetime) -> Optional[float]:
    """FR-117: minutes of one person. What was typed by hand counts only after approval (FR-118)."""
    if row.clock_in is None:
        return 0.0
    return round(max(((row.clock_out or now) - row.clock_in).total_seconds() / 60 - row.paused_min, 0), 1)


async def _time_view(ctx: Ctx, rows, out):
    found = {a.id: a for a in await ctx.all(select(Assignment).where(Assignment.id.in_([r.assignment_id for r in rows])))} if rows else {}
    stages = {s.id: s for s in await ctx.all(select(Stage).where(Stage.id.in_([a.stage_id for a in found.values()])))} if found else {}
    for r, o in zip(rows, out):
        s = stages[found[r.assignment_id].stage_id]
        o |= {"minutes": labour(r, ctx.now), "counted": r.status in ("recorded", "approved"), "stage_id": str(s.id), "stage_label": f"{s.snapshot.get('name_en')} · {s.doc_no}"}


time_entries = Resource("time-entries", TimeEntry, "Time entry", "hr", search_in={"user_id": (User, ("full_name_en", "full_name_km"))}, extra=_time_view, limit=own(TimeEntry))
time_entries.reads("API-HR-015/017/022")


def _times(clock_in: Optional[datetime], clock_out: Optional[datetime], paused: int, now: datetime) -> None:
    if clock_in is None or clock_out is None or clock_out <= clock_in or clock_out > now or (clock_out - clock_in).total_seconds() / 60 < paused:
        raise unprocessable("INTERVAL_INVALID", "These times are not possible", "ពេលវេលាទាំងនេះមិនត្រឹមត្រូវទេ")


@time_entries.create("API-HR-016")
async def create_time(ctx: Ctx, body: TimeIn):
    """Write down work that nobody clocked. It waits for approval (FR-118)."""
    a = await ctx.get(Assignment, body.assignment_id, "Assignment")
    if ctx.floor_only and a.user_id != ctx.user.id:
        await ctx.deny(f"assignments/{a.id}")
    _times(body.clock_in, body.clock_out, body.paused_min, ctx.now)
    row = await ctx.add(TimeEntry(branch_id=a.branch_id, assignment_id=a.id, user_id=a.user_id, clock_in=body.clock_in, clock_out=body.clock_out, paused_min=body.paused_min, edited_by=ctx.user.id, status="pending"))
    await time_entries.log(ctx, "CREATE", row, new=body.model_dump(), reason=body.reason)
    return row


@time_entries.edit("API-HR-018")
async def edit_time(ctx: Ctx, row: TimeEntry, body: TimeEdit):
    """Correct a time by hand. Until somebody else approves it, it is not counted."""
    must_be(row, "recorded", "pending", "approved")
    values: dict[str, Any] = {k: v for k, v in edits(body).items() if v is not None and k != "reason"}
    _times(values.get("clock_in", row.clock_in), values.get("clock_out", row.clock_out), values.get("paused_min", row.paused_min), ctx.now)
    return await time_entries.change(ctx, row, values | {"status": "pending", "edited_by": ctx.user.id, "approved_by": None}, "EDIT", body.reason)


@time_entries.action("start", "API-HR-019")
async def start_time(ctx: Ctx, row: TimeEntry):
    """Begin the own work."""
    must_be(row, "ready")
    if await ctx.one(select(TimeEntry).join(Assignment, Assignment.id == TimeEntry.assignment_id).where(TimeEntry.user_id == row.user_id, TimeEntry.status == "running", Assignment.exclusive.is_(True))):
        raise conflict("TIME_RUNNING", "Stop the other work first", "សូមបញ្ឈប់ការងារផ្សេងជាមុនសិន")
    return await time_entries.change(ctx, row, {"clock_in": ctx.now, "status": "running"}, "START")


@time_entries.action("stop", "API-HR-020")
async def stop_time(ctx: Ctx, row: TimeEntry):
    """End the own work. Pauses of the stage are taken off."""
    must_be(row, "running")
    a = await ctx.db.get(Assignment, row.assignment_id)
    events = (await events_of(ctx, [a.stage_id]))[a.stage_id]
    paused = merged_minutes(_pauses(events, ctx.now), row.clock_in, ctx.now)
    return await time_entries.change(ctx, row, {"clock_out": ctx.now, "paused_min": int(round(paused)), "status": "recorded"}, "STOP")


def _pauses(events: list[StageEvent], now: datetime) -> list[tuple[datetime, datetime]]:
    out, since = [], None
    for e in events:
        if e.kind == "pause":
            since = e.event_at
        elif since and e.kind in ("resume", "stop"):
            out.append((since, e.event_at))
            since = None
    return out + ([(since, now)] if since else [])


@time_entries.action("approve", "API-HR-021")
async def approve_time(ctx: Ctx, row: TimeEntry):
    """Somebody else accepts a time that was typed by hand (FR-118)."""
    must_be(row, "pending")
    lead_only(ctx, "approves times")
    other_person(row.edited_by, ctx, "this time")
    other_person(row.user_id, ctx, "this time")
    return await time_entries.change(ctx, row, {"status": "approved", "approved_by": ctx.user.id}, "APPROVE")


# ------------------------------------------------------------------------------------------------ incentives
class IncentiveIn(Body):
    invoice_id: uuid.UUID
    rate: Optional[Decimal] = Field(None, gt=0, le=100, decimal_places=4)


class IncentiveEdit(Edit):
    rate: Decimal = Field(..., gt=0, le=100, decimal_places=4)


incentives = Resource("incentives", Incentive, "Incentive", "hr", search=("doc_no",), search_in={"user_id": (User, ("full_name_en", "full_name_km")), "invoice_id": (Invoice, ("doc_no",))}, limit=own(Incentive))
incentives.reads("API-HR-023/025/030")


async def _shares(ctx: Ctx, invoice: Invoice) -> dict[uuid.UUID, Decimal]:
    """The part of each person, weighted with the planned minutes of the stages."""
    done = await ctx.all(select(Stage).where(Stage.job_id == invoice.job_id, Stage.status == "completed", Stage.is_rework.is_(False)))
    minutes = Decimal(sum(s.planned_min for s in done))
    out: dict[uuid.UUID, Decimal] = {}
    for s in done:
        team = await ctx.all(select(Assignment).where(Assignment.stage_id == s.id, Assignment.status == "assigned"))
        if sum((t.share for t in team), ZERO) != HUNDRED:  # FR-116
            raise unprocessable("SHARES_INCOMPLETE", f"The shares of {s.snapshot['name_en']} do not add up to 100%", f"ចំណែកនៃ {s.snapshot['name_km']} មិនស្មើ 100% ទេ")
        for t in team:
            out[t.user_id] = out.get(t.user_id, ZERO) + t.share * s.planned_min / minutes
    if not out:
        raise unprocessable("SHARES_INCOMPLETE", "Nobody was assigned to this job", "គ្មាននរណាត្រូវបានចាត់តាំងសម្រាប់ការងារនេះទេ")
    return out


async def _posted(ctx: Ctx, invoice: Invoice) -> Decimal:
    return sum((c.amount for c in await ctx.all(select(Credit).where(Credit.invoice_id == invoice.id, Credit.status == "posted"))), ZERO)


async def _calculate(ctx: Ctx, invoice: Invoice, rate: Decimal) -> list[Incentive]:
    """FR-119: a percentage of the settled net revenue, before tax and after credits."""
    if invoice.status != "settled":
        raise conflict("PAYMENT_PENDING", "The bill is not settled", "វិក្កយបត្រមិនទាន់ទូទាត់អស់ទេ")
    eligible = invoice.subtotal - invoice.discount - await _posted(ctx, invoice)
    shares = await _shares(ctx, invoice)
    people = sorted(shares, key=str)
    parts = split((eligible * rate / HUNDRED).quantize(Decimal("0.01")), [shares[p] for p in people], invoice.currency)
    for old in await ctx.all(select(Incentive).where(Incentive.invoice_id == invoice.id, Incentive.status == "draft")):
        if old.user_id not in shares:
            await ctx.db.delete(old)
    rows = []
    for person, part in zip(people, parts):
        row = await ctx.one(select(Incentive).where(Incentive.invoice_id == invoice.id, Incentive.user_id == person, Incentive.status == "draft"))
        if row is None:
            row = await ctx.add(Incentive(branch_id=invoice.branch_id, invoice_id=invoice.id, user_id=person, rate=rate, share=shares[person], status="draft", doc_no=await branch_number(ctx.db, ctx.branch, "INS", ctx.now)))
        row.eligible, row.rate, row.share, row.accrued, row.currency = eligible, rate, shares[person], part, invoice.currency
        ctx.touch(row)
        rows.append(row)
    await ctx.db.flush()
    return rows


async def _summary(ctx: Ctx, rows: list[Incentive]) -> dict[str, Any]:
    out = await incentives.show(ctx, rows[0])
    return {**out, "pool": float(sum((r.accrued for r in rows), ZERO)), "items": await incentives.present(ctx, rows)}


async def _none_approved(ctx: Ctx, invoice_id: uuid.UUID) -> None:
    if await ctx.one(select(Incentive).where(Incentive.invoice_id == invoice_id, Incentive.status == "approved", Incentive.credit_id.is_(None), Incentive.reversal_id.is_(None))):
        raise conflict("INCENTIVE_EXISTS", "The incentive of this bill is approved already", "ប្រាក់លើកទឹកចិត្តនៃវិក្កយបត្រនេះត្រូវបានអនុម័តរួចហើយ")


@incentives.create("API-HR-024")
async def create_incentive(ctx: Ctx, body: IncentiveIn):
    """Calculate the incentive of a settled bill for everybody who worked on it."""
    invoice = await ctx.get(Invoice, body.invoice_id, "Invoice", lock=True)
    lead_only(ctx, "calculates incentives")
    await _none_approved(ctx, invoice.id)
    rows = await _calculate(ctx, invoice, body.rate or Decimal(str(rule(ctx.branch, "incentive_percent"))))
    for row in rows:
        await incentives.log(ctx, "CREATE", row, new={"accrued": row.accrued, "eligible": row.eligible})
    return await _summary(ctx, rows)


@incentives.edit("API-HR-026")
async def edit_incentive(ctx: Ctx, row: Incentive, body: IncentiveEdit):
    """Use another percentage, for everybody on this bill."""
    must_be(row, "draft")
    lead_only(ctx, "calculates incentives")
    if row.credit_id:
        raise conflict("INVALID_STATE", "This adjustment follows from a credit", "ការកែតម្រូវនេះមកពីឥណទាន")
    rows = await _calculate(ctx, await ctx.get(Invoice, row.invoice_id, "Invoice", lock=True), body.rate)
    await incentives.log(ctx, "UPDATE", row, new={"rate": body.rate})
    return next((r for r in rows if r.id == row.id), rows[0])


@incentives.action("calculate", "API-HR-027")
async def calculate_incentive(ctx: Ctx, row: Incentive):
    """Work it out again, for example after a share was corrected."""
    must_be(row, "draft")
    lead_only(ctx, "calculates incentives")
    if row.credit_id:
        return row
    return await _summary(ctx, await _calculate(ctx, await ctx.get(Invoice, row.invoice_id, "Invoice", lock=True), row.rate))


@incentives.action("approve", "API-HR-028")
async def approve_incentive(ctx: Ctx, row: Incentive):
    """Another person agrees."""
    must_be(row, "draft")
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
        raise forbidden("A manager or finance officer has to approve incentives")
    other_person(row.created_by, ctx, "this incentive")
    other_person(row.user_id, ctx, "this incentive")
    return await incentives.change(ctx, row, {"status": "approved"}, "APPROVE")


async def _counter(ctx: Ctx, row: Incentive, amount: Decimal, status: str, credit: Optional[Credit] = None, eligible: Decimal = ZERO) -> Incentive:
    return await ctx.add(Incentive(branch_id=row.branch_id, invoice_id=row.invoice_id, user_id=row.user_id, eligible=eligible, rate=row.rate, share=row.share, accrued=amount, currency=row.currency, status=status,
                                   reversal_id=row.id, credit_id=credit.id if credit else None, doc_no=await branch_number(ctx.db, ctx.branch, "INS", ctx.now)))


@incentives.action("reverse", "API-HR-029")
async def reverse_incentive(ctx: Ctx, row: Incentive, body: Reason):
    """Take it back with an opposite entry."""
    must_be(row, "approved")
    if not ctx.user.has_role(row.branch_id, "BRANCH_MANAGER", "FINANCE_OFFICER"):
        raise forbidden("A manager or finance officer has to reverse incentives")
    if row.reversal_id:
        raise conflict("INVALID_STATE", "This is a reversal already", "នេះជាការបញ្ច្រាសរួចហើយ")
    move(row, "reversed")
    ctx.touch(row)
    back = await _counter(ctx, row, -row.accrued, "approved", eligible=-row.eligible)
    await incentives.log(ctx, "REVERSE", row, new={"by": back.doc_no}, reason=body.reason)
    return row


async def adjust_incentives(ctx: Ctx, invoice: Invoice, credit: Credit) -> None:
    """FR-120: a credit on a bill takes back the same part of what was accrued. Drafts are calculated again, approved ones get an adjustment."""
    drafts = await ctx.all(select(Incentive).where(Incentive.invoice_id == invoice.id, Incentive.status == "draft", Incentive.credit_id.is_(None)))
    if drafts:
        await _calculate(ctx, invoice, drafts[0].rate)
    rows = await ctx.all(select(Incentive).where(Incentive.invoice_id == invoice.id, Incentive.status == "approved", Incentive.reversal_id.is_(None)).order_by(Incentive.user_id))
    if rows:
        parts = split((credit.amount * rows[0].rate / HUNDRED).quantize(Decimal("0.01")), [r.share for r in rows], invoice.currency)
        for row, part in zip(rows, parts):
            entry = await _counter(ctx, row, -part, "draft", credit, -credit.amount)
            await incentives.log(ctx, "ADJUST", entry, new={"accrued": entry.accrued, "credit": credit.doc_no})


routers = [rosters.router, assignments.router, time_entries.router, incentives.router]
