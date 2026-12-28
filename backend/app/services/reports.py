"""The reports of SRS section 20 (RPT-01 through RPT-19, including Phase 2 RPT-13 prepaid plans and RPT-16 fleet aging).

Each report: which permission its source needs, its columns, and a function that returns the rows for some branches and local days.
"""
from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from statistics import median
from typing import Any, Optional
import uuid

from sqlalchemy import func, or_, select

from app.core.context import Ctx
from app.models.auth import Branch, User
from app.models.crm import Customer
from app.models.custody import Check, Handover, Incident, Inspection, KeyCustody, Rework
from app.models.finance import Credit, Invoice, InvoiceLine, Payment, Refund
from app.models.fleet import FleetAccount, Statement
from app.models.memberships import Membership, Plan, Redemption
from app.models.operations import Allocation, Bay, Booking, Job, Outage, Stage, Ticket
from app.models.people import Assignment, Incentive, Message, ProviderEvent, TimeEntry
from app.models.stock import Movement, Product, Receipt
from app.services.common import in_parts
from app.services.policy import day_range, local, opening
from app.services.schedule import utilisation

ZERO = Decimal("0")


@dataclass
class Scope:
    ctx: Ctx
    branches: list[Branch]
    first: date
    last: date

    def spans(self) -> list[tuple[Branch, datetime, datetime]]:
        return [(b, *day_range(b, self.first, self.last)) for b in self.branches]

    async def rows(self, model: type, stamp: Any, *where: Any) -> list[tuple[Branch, Any]]:
        out = []
        for b, start, end in self.spans():
            out += [(b, x) for x in await self.ctx.all(select(model).where(model.branch_id == b.id, stamp >= start, stamp < end, *where).order_by(stamp))]
        return out

    async def by_id(self, model: type, ids: Any) -> dict[uuid.UUID, Any]:
        return await self.group(model, model.id, ids, single=True)

    async def group(self, model: type, column: Any, ids: Any, *where: Any, single: bool = False) -> dict[uuid.UUID, Any]:
        out: dict[uuid.UUID, Any] = {} if single else defaultdict(list)
        for part in in_parts([i for i in set(ids) if i]):
            for x in await self.ctx.all(select(model).where(column.in_(part), *where)):
                if single:
                    out[getattr(x, column.key)] = x
                else:
                    out[getattr(x, column.key)].append(x)
        return out


Rows = list[dict[str, Any]]
C = tuple[str, str, str, str]  # key, English, Khmer, kind
BRANCH: C = ("branch", "Branch", "សាខា", "text")
CURRENCY: C = ("currency", "Currency", "រូបិយប័ណ្ណ", "text")


@dataclass
class Report:
    code: str
    name: str
    name_km: str
    module: str
    about: str
    about_km: str
    columns: list[C]
    run: Callable[[Scope], Awaitable[Rows]]


REPORTS: dict[str, Report] = {}


def report(code: str, name: str, name_km: str, module: str, about: str, about_km: str, columns: list[C]):
    def add(fn: Callable[[Scope], Awaitable[Rows]]) -> Callable[[Scope], Awaitable[Rows]]:
        REPORTS[code] = Report(code, name, name_km, module, about, about_km, columns, fn)
        return fn
    return add


def _minutes(a: datetime, b: datetime) -> float:
    return round((b - a).total_seconds() / 60, 1)


def _percent(part: float, whole: float) -> float:
    return round(part / whole * 100, 1) if whole else 0.0


async def _billed(s: Scope) -> list[tuple[Branch, Invoice]]:
    return await s.rows(Invoice, Invoice.issued_at, Invoice.status.in_(("issued", "settled")))


@report("RPT-01", "Daily sales", "ការលក់ប្រចាំថ្ងៃ", "bil", "Issued bills less credits, per day. Deposits that are not used yet are not sales.", "វិក្កយបត្រដែលបានចេញដកឥណទាន ក្នុងមួយថ្ងៃ។",
        [("day", "Day", "ថ្ងៃ", "date"), BRANCH, ("bills", "Bills", "វិក្កយបត្រ", "number"), ("services", "Services", "សេវា", "money"), ("discounts", "Discounts", "បញ្ចុះតម្លៃ", "money"),
         ("credits", "Credits", "ឥណទាន", "money"), ("net", "Net sales", "ការលក់សុទ្ធ", "money"), ("tax", "Tax", "ពន្ធ", "money"), CURRENCY])
async def daily_sales(s: Scope) -> Rows:
    out: dict[tuple, dict[str, Any]] = {}

    def line(day: date, b: Branch, cur: str) -> dict[str, Any]:
        return out.setdefault((day, b.code, cur), {"day": day.isoformat(), "branch": b.code, "currency": cur, "bills": 0, **dict.fromkeys(("services", "discounts", "credits", "net", "tax"), ZERO)})

    for b, i in await _billed(s):
        x = line(local(b, i.issued_at).date(), b, i.currency)
        x["bills"] += 1
        x["services"] += i.subtotal
        x["discounts"] += i.discount
        x["tax"] += i.tax
        x["net"] += i.subtotal - i.discount
    credits = await s.rows(Credit, Credit.posted_at, Credit.status == "posted")
    bills = await s.by_id(Invoice, [c.invoice_id for _, c in credits])
    for b, c in credits:
        x = line(local(b, c.posted_at).date(), b, bills[c.invoice_id].currency)
        x["credits"] += c.amount
        x["net"] -= c.amount
        x["tax"] -= c.tax
    return [out[k] for k in sorted(out)]


@report("RPT-02", "Package mix", "ចំណែកកញ្ចប់សេវា", "bil", "What was sold, per vehicle class. Extras are counted on their own.", "អ្វីដែលបានលក់ តាមប្រភេទរថយន្ត។",
        [BRANCH, ("item", "Package or service", "កញ្ចប់ ឬសេវា", "text"), ("class_code", "Vehicle class", "ប្រភេទរថយន្ត", "text"), ("units", "Units", "ចំនួន", "number"), ("net", "Net", "សុទ្ធ", "money"), CURRENCY])
async def package_mix(s: Scope) -> Rows:
    bills = {i.id: (b, i) for b, i in await _billed(s)}
    lines = await s.group(InvoiceLine, InvoiceLine.invoice_id, bills)
    out: dict[tuple, dict[str, Any]] = {}
    for bill_id, mine in lines.items():
        b, i = bills[bill_id]
        for x in mine:
            key = (b.code, x.description, i.snapshot.get("class_code", ""), i.currency)
            row = out.setdefault(key, {"branch": key[0], "item": key[1], "class_code": key[2], "currency": key[3], "units": 0, "net": ZERO})
            row["units"] += 1
            row["net"] += x.net
    return sorted(out.values(), key=lambda r: (r["branch"], -r["units"], r["item"]))


@report("RPT-03", "Bay utilization", "ការប្រើប្រាស់កន្លែងបម្រើ", "bay", "Minutes of work against opening hours less closures. Cleaning is shown on its own.", "នាទីធ្វើការធៀបនឹងម៉ោងបើក ដកពេលបិទ។",
        [BRANCH, ("bay", "Bay", "កន្លែង", "text"), ("available", "Available min", "នាទីមាន", "number"), ("occupied", "Occupied min", "នាទីប្រើ", "number"), ("cleanup", "Cleaning min", "នាទីសម្អាត", "number"),
         ("closed", "Closed min", "នាទីបិទ", "number"), ("percent", "Used", "បានប្រើ", "percent")])
async def bay_use(s: Scope) -> Rows:
    out = []
    for b, start, end in s.spans():
        bays = await s.ctx.all(select(Bay).where(Bay.branch_id == b.id).order_by(Bay.code))
        claims = [a for a in await s.ctx.all(select(Allocation).join(Stage, Stage.id == Allocation.stage_id).where(Allocation.branch_id == b.id, Allocation.starts_at < end, Allocation.blocked_until > start,
                                                                                                                   Stage.started_at.is_not(None)))]
        outages = await s.ctx.all(select(Outage).where(Outage.branch_id == b.id, Outage.start_at < end))
        sums = {x.id: defaultdict(float) for x in bays}
        by_day: dict[date, list[Allocation]] = defaultdict(list)
        for a in claims:
            by_day[local(b, a.starts_at).date()].append(a)
        day, stop = s.first, min(s.last, local(b, s.ctx.now).date())
        while day <= stop:
            hours = opening(b, day)
            if hours:
                for x in utilisation(bays, by_day[day], outages, hours[0], hours[1], s.ctx.now):
                    mine = sums[uuid.UUID(x["bay_id"])]
                    for to, key in (("available", "capacity_min"), ("occupied", "occupied_min"), ("cleanup", "cleanup_min"), ("closed", "closed_min")):
                        mine[to] += x[key]
            day += timedelta(days=1)
        out += [{"branch": b.code, "bay": x.code, **{k: round(sums[x.id][k], 1) for k in ("available", "occupied", "cleanup", "closed")}, "percent": _percent(sums[x.id]["occupied"], sums[x.id]["available"])} for x in bays]
    return out


@report("RPT-04", "Wait time", "ពេលរង់ចាំ", "bkg", "From arrival to the first call. Who was never called is counted on the side.", "ពីពេលមកដល់រហូតដល់ពេលហៅដំបូង។",
        [BRANCH, ("channel", "Arrival", "របៀបមក", "text"), ("called", "Called", "បានហៅ", "number"), ("median", "Median min", "មេដ្យាន (នាទី)", "number"), ("p95", "95% under min", "95% ក្រោម (នាទី)", "number"), ("waiting", "Not called", "មិនបានហៅ", "number")])
async def wait_time(s: Scope) -> Rows:
    groups: dict[tuple[str, str], list[Optional[float]]] = defaultdict(list)
    for b, t in await s.rows(Ticket, Ticket.arrival_at):
        groups[(b.code, "Booking" if t.booking_id else "Walk-in")].append(_minutes(t.arrival_at, t.called_at) if t.called_at else None)
    out = []
    for (code, channel), all_ in sorted(groups.items()):
        waits = sorted(w for w in all_ if w is not None)
        out.append({"branch": code, "channel": channel, "called": len(waits), "median": round(median(waits), 1) if waits else None, "p95": waits[max(0, -(-len(waits) * 95 // 100) - 1)] if waits else None,
                    "waiting": len(all_) - len(waits)})
    return out


@report("RPT-05", "Appointment outcome", "លទ្ធផលការណាត់", "bkg", "Bookings by the day of the visit and their last state.", "ការកក់តាមថ្ងៃមក និងស្ថានភាពចុងក្រោយ។",
        [BRANCH, ("total", "Bookings", "ការកក់", "number"), ("held", "Held", "កំពុងរក្សាទុក", "number"), ("confirmed", "Confirmed", "បានបញ្ជាក់", "number"), ("arrived", "Arrived", "បានមកដល់", "number"), ("missed", "Missed", "មិនបានមក", "number"),
         ("cancelled", "Cancelled", "បានលុប", "number"), ("expired", "Expired holds", "ផុតកំណត់", "number"), ("rate", "Arrival rate", "អត្រាមកដល់", "percent")])
async def appointment_outcome(s: Scope) -> Rows:
    out = {b.code: {"branch": b.code, "total": 0, **dict.fromkeys(("held", "confirmed", "arrived", "missed", "cancelled", "expired"), 0)} for b in s.branches}
    for b, x in await s.rows(Booking, Booking.requested_at):
        out[b.code]["total"] += 1
        out[b.code][x.status] += 1
    return [{**r, "rate": _percent(r["arrived"], r["arrived"] + r["missed"] + r["cancelled"])} for r in out.values()]


@report("RPT-06", "Collection punctuality", "ភាពទៀងទាត់នៃការប្រគល់", "job", "When the vehicle was ready, against the last promise and the first one.", "ពេលរថយន្តរួចរាល់ ធៀបនឹងពេលសន្យា។",
        [BRANCH, ("job", "Job", "ការងារ", "text"), ("original", "First promise", "ការសន្យាដំបូង", "datetime"), ("promised", "Last promise", "ការសន្យាចុងក្រោយ", "datetime"), ("ready", "Ready", "រួចរាល់", "datetime"),
         ("late", "Late min", "យឺត (នាទី)", "number"), ("collected", "Collected", "បានយក", "datetime")])
async def punctuality(s: Scope) -> Rows:
    rows = await s.rows(Job, Job.finished_at, Job.status.in_(("ready", "collected")))
    handed = await s.group(Handover, Handover.job_id, [j.id for _, j in rows], single=True)
    return [{"branch": b.code, "job": j.doc_no, "original": j.original_promised_at.isoformat(), "promised": j.promised_at.isoformat(), "ready": j.finished_at.isoformat(), "late": max(_minutes(j.promised_at, j.finished_at), 0),
             "collected": handed[j.id].released_at.isoformat() if j.id in handed and handed[j.id].released_at else None} for b, j in rows]


@report("RPT-07", "Production queue", "ជួរផលិតកម្ម", "job", "Work that is running or paused now.", "ការងារដែលកំពុងដំណើរការ ឬផ្អាកឥឡូវនេះ។",
        [BRANCH, ("job", "Job", "ការងារ", "text"), ("bay", "Bay", "កន្លែង", "text"), ("stage", "Stage", "ជំហាន", "text"), ("status", "State", "ស្ថានភាព", "status"), ("active", "Active min", "នាទីធ្វើការ", "number"),
         ("planned", "Planned min", "នាទីគ្រោង", "number"), ("delay", "Over plan min", "លើសផែនការ (នាទី)", "number")])
async def production_queue(s: Scope) -> Rows:
    from app.api.v1.production import active_minutes, events_of

    rows = await s.ctx.all(select(Stage).where(Stage.branch_id.in_([b.id for b in s.branches]), Stage.status.in_(("active", "paused"))).order_by(Stage.started_at))
    jobs, events = await s.by_id(Job, [r.job_id for r in rows]), await events_of(s.ctx, [r.id for r in rows])
    claims = await s.group(Allocation, Allocation.stage_id, [r.id for r in rows], Allocation.status == "confirmed", single=True)
    bays, codes = await s.by_id(Bay, [a.bay_id for a in claims.values()]), {b.id: b.code for b in s.branches}
    out = []
    for r in rows:
        active, _ = active_minutes(events[r.id], s.ctx.now)
        out.append({"branch": codes[r.branch_id], "job": jobs[r.job_id].doc_no, "bay": bays[claims[r.id].bay_id].code if r.id in claims else None, "stage": r.snapshot.get("name_en"), "status": r.status, "active": active,
                    "planned": r.planned_min, "delay": max(round(active - r.planned_min, 1), 0)})
    return out


@report("RPT-08", "First-pass quality", "គុណភាពជាប់លើកដំបូង", "qac", "Jobs that passed their first final check.", "ការងារដែលជាប់ការត្រួតពិនិត្យលើកដំបូង។",
        [BRANCH, ("package", "Package", "កញ្ចប់", "text"), ("passed", "Passed first", "ជាប់លើកដំបូង", "number"), ("inspected", "Checked", "បានត្រួតពិនិត្យ", "number"), ("percent", "First pass", "ជាប់លើកដំបូង %", "percent")])
async def first_pass(s: Scope) -> Rows:
    from app.models.custody import Estimate

    out: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    checks = await s.rows(Check, Check.checked_at)
    first: dict[uuid.UUID, tuple[Branch, Check]] = {}
    earlier = await s.group(Check, Check.job_id, [c.job_id for _, c in checks])
    for b, c in checks:
        if min(earlier[c.job_id], key=lambda x: (x.checked_at, x.created_at)).id == c.id:
            first[c.job_id] = (b, c)
    jobs = await s.by_id(Job, first)
    offers = await s.by_id(Estimate, [j.estimate_id for j in jobs.values()])
    for job_id, (b, c) in first.items():
        name = offers[jobs[job_id].estimate_id].lines[0]["name_en"]
        out[(b.code, name)][0] += c.passed
        out[(b.code, name)][1] += 1
    return [{"branch": k[0], "package": k[1], "passed": v[0], "inspected": v[1], "percent": _percent(v[0], v[1])} for k, v in sorted(out.items())]


async def _labour(s: Scope, stage_ids: list[uuid.UUID]) -> dict[uuid.UUID, tuple[float, Decimal]]:
    """Counted minutes and their cost per stage: clocked time, and typed time once it is approved."""
    given = await s.group(Assignment, Assignment.stage_id, stage_ids)
    flat = [a for v in given.values() for a in v]
    entries = await s.group(TimeEntry, TimeEntry.assignment_id, [a.id for a in flat], TimeEntry.status.in_(("recorded", "approved")))
    people = await s.by_id(User, [a.user_id for a in flat])
    out: dict[uuid.UUID, tuple[float, Decimal]] = {}
    for a in flat:
        for t in entries.get(a.id, []):
            minutes = max(_minutes(t.clock_in, t.clock_out) - t.paused_min, 0)
            m, c = out.get(a.stage_id, (0.0, ZERO))
            out[a.stage_id] = (m + minutes, c + Decimal(str(minutes)) / 60 * people[a.user_id].hourly_cost_usd)
    return out


async def _material(s: Scope, stage_ids: list[uuid.UUID]) -> dict[uuid.UUID, Decimal]:
    out: dict[uuid.UUID, Decimal] = {}
    for part in in_parts(stage_ids):
        for stage_id, cost in (await s.ctx.db.execute(select(Movement.stage_id, func.sum(Movement.cost)).where(Movement.stage_id.in_(part)).group_by(Movement.stage_id))).all():
            out[stage_id] = -Decimal(str(cost or 0))
    return out


@report("RPT-09", "Rework cost", "ថ្លៃការកែតម្រូវ", "qac", "Minutes and materials of corrections. The customer is not charged.", "នាទី និងសម្ភារៈនៃការកែតម្រូវ។ អតិថិជនមិនត្រូវបង់ទេ។",
        [BRANCH, ("job", "Job", "ការងារ", "text"), ("rework", "Correction", "ការកែតម្រូវ", "text"), ("reason", "Reason", "មូលហេតុ", "text"), ("minutes", "Minutes", "នាទី", "number"), ("materials", "Materials", "សម្ភារៈ", "money"), CURRENCY])
async def rework_cost(s: Scope) -> Rows:
    rows = await s.rows(Rework, Rework.opened_at)
    ids = [r.stage_id for _, r in rows]
    work, goods, jobs = await _labour(s, ids), await _material(s, ids), await s.by_id(Job, [r.job_id for _, r in rows])
    return [{"branch": b.code, "job": jobs[r.job_id].doc_no, "rework": r.doc_no, "reason": r.reason, "minutes": round(work.get(r.stage_id, (0, ZERO))[0], 1), "materials": goods.get(r.stage_id, ZERO), "currency": b.currency} for b, r in rows]


@report("RPT-10", "Unreturned keys", "សោមិនទាន់ប្រគល់", "int", "Keys that are in the house now.", "សោដែលនៅក្នុងកន្លែងឥឡូវនេះ។",
        [BRANCH, ("tag", "Tag", "ស្លាក", "text"), ("holder", "Holder", "អ្នកកាន់", "text"), ("intake", "Intake", "ការទទួល", "text"), ("since", "Since", "តាំងពី", "datetime"), ("hours", "Hours", "ម៉ោង", "number")])
async def unreturned_keys(s: Scope) -> Rows:
    codes = {b.id: b.code for b in s.branches}
    rows = await s.ctx.all(select(KeyCustody).where(KeyCustody.branch_id.in_(codes)).order_by(KeyCustody.since))
    visits = await s.by_id(Inspection, [r.inspection_id for r in rows])
    return [{"branch": codes[r.branch_id], "tag": r.tag, "holder": r.holder_ref, "intake": visits[r.inspection_id].doc_no, "since": r.since.isoformat(), "hours": round(_minutes(r.since, s.ctx.now) / 60, 1)} for r in rows]


@report("RPT-11", "Incident register", "បញ្ជីឧប្បត្តិហេតុ", "qac", "Incidents that are not solved.", "ឧប្បត្តិហេតុដែលមិនទាន់ដោះស្រាយ។",
        [BRANCH, ("incident", "Incident", "ឧប្បត្តិហេតុ", "text"), ("zone", "Zone", "ផ្នែក", "zone"), ("description", "Description", "ការពិពណ៌នា", "text"), ("owner", "Owner", "អ្នកទទួលខុសត្រូវ", "text"), ("days", "Age days", "អាយុ (ថ្ងៃ)", "number"),
         ("hold", "Evidence kept", "រក្សាភស្តុតាង", "bool")])
async def incident_register(s: Scope) -> Rows:
    codes = {b.id: b.code for b in s.branches}
    rows = await s.ctx.all(select(Incident).where(Incident.branch_id.in_(codes), Incident.status == "open").order_by(Incident.created_at))
    people = await s.by_id(User, [r.owner_id for r in rows])
    return [{"branch": codes[r.branch_id], "incident": r.doc_no, "zone": r.zone, "description": r.description, "owner": people[r.owner_id].full_name_en, "days": (s.ctx.now - r.created_at).days, "hold": r.hold} for r in rows]


@report("RPT-12", "Stock reconciliation", "ផ្ទៀងផ្ទាត់ស្តុក", "inv", "Opening plus movements is closing. Used material against the standard of the jobs.", "ដើមគ្រា បូកចលនា ស្មើចុងគ្រា។",
        [BRANCH, ("product", "Product", "ផលិតផល", "text"), ("batch", "Batch", "បាច់", "text"), ("base_unit", "Unit", "ឯកតា", "text"), ("opening", "Opening", "ដើមគ្រា", "quantity"), ("received", "Received", "បានទទួល", "quantity"),
         ("used", "Used", "បានប្រើ", "quantity"), ("other", "Other", "ផ្សេងៗ", "quantity"), ("closing", "Closing", "ចុងគ្រា", "quantity"), ("expected", "Standard use", "ការប្រើស្តង់ដារ", "quantity"), ("variance", "Over standard", "លើសស្តង់ដារ", "quantity")])
async def stock_reconciliation(s: Scope) -> Rows:
    out: Rows = []
    products = {p.id: p for p in await s.ctx.all(select(Product))}
    for b, start, end in s.spans():
        sums: dict[tuple, dict[str, Decimal]] = defaultdict(lambda: defaultdict(lambda: ZERO))
        stmt = select(Movement.product_id, Movement.receipt_id, Movement.reason, (Movement.event_at < start).label("old"), func.sum(Movement.delta)).where(Movement.branch_id == b.id, Movement.event_at < end)
        for pid, rid, reason, old, total in (await s.ctx.db.execute(stmt.group_by(Movement.product_id, Movement.receipt_id, Movement.reason, "old"))).all():
            row, total = sums[(pid, rid)], Decimal(str(total))
            row["closing"] += total
            row["opening" if old else {"receipt": "received", "consumption": "used", "rework": "used"}.get(reason, "other")] += total
        expected: dict[uuid.UUID, Decimal] = defaultdict(lambda: ZERO)
        for stage in await s.ctx.all(select(Stage).where(Stage.branch_id == b.id, Stage.status == "completed", Stage.ended_at >= start, Stage.ended_at < end)):
            for n in stage.standards:
                expected[uuid.UUID(n["product_id"])] += Decimal(str(n["expected"]))
        batches = await s.by_id(Receipt, [k[1] for k in sums])
        used_all: dict[uuid.UUID, Decimal] = defaultdict(lambda: ZERO)
        for (pid, _), row in sums.items():
            used_all[pid] -= row["used"]
        seen = set()
        for (pid, rid), row in sorted(sums.items(), key=lambda x: (products[x[0][0]].label, batches[x[0][1]].posted_at if x[0][1] in batches else start)):
            first = pid not in seen  # the standard is for the product: shown once, not for every batch
            seen.add(pid)
            out.append({"branch": b.code, "product": products[pid].label, "batch": batches[rid].batch if rid in batches else None, "base_unit": products[pid].base_unit, "opening": row["opening"], "received": row["received"],
                        "used": -row["used"], "other": row["other"], "closing": row["closing"], "expected": expected[pid] if first else None, "variance": used_all[pid] - expected[pid] if first else None})
    return out


@report("RPT-14", "Customer retention", "ការរក្សាអតិថិជន", "crm", "Known customers with collected jobs, and how many came again.", "អតិថិជនដែលស្គាល់ និងចំនួនដែលត្រឡប់មកវិញ។",
        [BRANCH, ("customers", "Customers", "អតិថិជន", "number"), ("repeat", "Came again", "មកម្តងទៀត", "number"), ("percent", "Repeat rate", "អត្រាត្រឡប់មក", "percent"), ("guests", "Guest visits", "ភ្ញៀវមិនស្គាល់", "number")])
async def retention(s: Scope) -> Rows:
    out = []
    for b, start, end in s.spans():
        stmt = (select(Customer.id, Customer.phone, func.count()).join(Job, Job.customer_id == Customer.id).join(Handover, Handover.job_id == Job.id)
                .where(Job.branch_id == b.id, Handover.released_at >= start, Handover.released_at < end).group_by(Customer.id, Customer.phone))
        rows = (await s.ctx.db.execute(stmt)).all()
        known = [n for _, phone, n in rows if phone]
        out.append({"branch": b.code, "customers": len(known), "repeat": sum(n > 1 for n in known), "percent": _percent(sum(n > 1 for n in known), len(known)), "guests": sum(n for _, phone, n in rows if not phone)})
    return out


@report("RPT-15", "Tender reconciliation", "ផ្ទៀងផ្ទាត់ការទូទាត់", "pay", "Money that came in and went out, per method and currency. A deposit counts on the day it came.", "ប្រាក់ចូល និងចេញ តាមវិធី និងរូបិយប័ណ្ណ។",
        [BRANCH, ("method", "Method", "វិធី", "status"), CURRENCY, ("count", "Payments", "ការទូទាត់", "number"), ("receipts", "Received", "បានទទួល", "money"), ("refunds", "Paid back", "បានសង", "money"), ("net", "Net", "សុទ្ធ", "money")])
async def tender(s: Scope) -> Rows:
    out: dict[tuple, dict[str, Any]] = {}

    def line(b: Branch, method: str, cur: str) -> dict[str, Any]:
        return out.setdefault((b.code, method, cur), {"branch": b.code, "method": method, "currency": cur, "count": 0, "receipts": ZERO, "refunds": ZERO, "net": ZERO})

    for b, p in await s.rows(Payment, Payment.confirmed_at, Payment.status.in_(("verified", "applied"))):
        x = line(b, p.method, p.currency)
        x["count"] += 1
        x["receipts"] += p.amount
        x["net"] += p.amount
    back = await s.rows(Refund, Refund.paid_at, Refund.status == "paid")
    source = await s.by_id(Payment, [r.payment_id for _, r in back])
    for b, r in back:
        x = line(b, source[r.payment_id].method, r.currency)
        x["refunds"] += r.amount
        x["net"] -= r.amount
    return [out[k] for k in sorted(out)]


@report("RPT-13", "Prepaid liability", "បំណុលគម្រោងបង់ប្រាក់ជាមុន", "mem", "Sold prepaid plans, committed uses, remaining uses and deferred liability.", "គម្រោងដែលបានលក់ ការប្រើប្រាស់ និងសមតុល្យបំណុលបង់ជាមុន។",
        [BRANCH, ("plan", "Plan", "គម្រោង", "text"), ("sold", "Sold", "បានលក់", "number"), ("used", "Used", "បានប្រើ", "number"), ("remaining", "Remaining", "នៅសល់", "number"),
         ("earned", "Earned", "ចំណូលសម្រេច", "money"), ("deferred", "Deferred", "បំណុលនៅសល់", "money"), CURRENCY])
async def prepaid_liability(s: Scope) -> Rows:
    mems = await s.rows(Membership, Membership.activated_at, Membership.status.in_(("active", "suspended", "expired")))
    reds = await s.group(Redemption, Redemption.membership_id, [m.id for _, m in mems], Redemption.status == "committed")
    out: dict[tuple, dict[str, Any]] = {}
    for b, m in mems:
        code = str(m.snapshot.get("code", "PLAN"))
        cur = str(m.snapshot.get("currency", "USD"))
        inc = int(m.snapshot.get("included_count", 0))
        price = Decimal(str(m.snapshot.get("price", "0")))
        used = sum((r.units for r in reds.get(m.id, [])), 0)
        rem = max(0, inc - used)
        earned = round(price * Decimal(used) / Decimal(inc), 2) if inc else ZERO
        deferred = max(ZERO, round(price - earned, 2))
        x = out.setdefault((b.code, code, cur), {"branch": b.code, "plan": code, "currency": cur, "sold": 0, "used": 0, "remaining": 0, "earned": ZERO, "deferred": ZERO})
        x["sold"] += inc
        x["used"] += used
        x["remaining"] += rem
        x["earned"] += earned
        x["deferred"] += deferred
    return [out[k] for k in sorted(out)]


@report("RPT-16", "Fleet aging", "អាយុកាលបំណុលក្រុមហ៊ុន", "flt", "Issued fleet statements with open balance and days past due date.", "របាយការណ៍ក្រុមហ៊ុនដែលនៅសល់សមតុល្យ និងចំនួនថ្ងៃហួសកំណត់។",
        [BRANCH, ("account", "Account", "គណនី", "text"), ("statement", "Statement", "របាយការណ៍", "text"), ("due_date", "Due date", "ថ្ងៃផុតកំណត់", "date"),
         ("total", "Total", "សរុប", "money"), ("settled", "Settled", "បានទូទាត់", "money"), ("open_amount", "Open", "នៅសល់", "money"), ("age_days", "Days past due", "ថ្ងៃហួសកំណត់", "number"), CURRENCY])
async def fleet_aging(s: Scope) -> Rows:
    rows = await s.rows(Statement, Statement.issued_at, Statement.status.in_(("issued", "partial")))
    accts = await s.by_id(FleetAccount, [st.account_id for _, st in rows])
    today = s.last
    out: Rows = []
    for b, st in rows:
        open_amt = max(ZERO, st.total - st.settled)
        age = max(0, (today - st.due_date).days) if st.due_date else 0
        out.append({
            "branch": b.code,
            "account": accts[st.account_id].name if st.account_id in accts else "—",
            "statement": st.doc_no,
            "due_date": st.due_date.isoformat() if st.due_date else None,
            "total": st.total,
            "settled": st.settled,
            "open_amount": open_amt,
            "age_days": age,
            "currency": st.currency,
        })
    return out


@report("RPT-17", "Incentive statement", "របាយការណ៍ប្រាក់លើកទឹកចិត្ត", "hr", "Approved incentives and what was taken back.", "ប្រាក់លើកទឹកចិត្តដែលបានអនុម័ត និងដែលបានដកវិញ។",
        [BRANCH, ("worker", "Person", "បុគ្គលិក", "text"), ("jobs", "Bills", "វិក្កយបត្រ", "number"), ("revenue", "Eligible revenue", "ចំណូលដែលមានសិទ្ធិ", "money"), ("accrued", "Accrued", "បានគណនា", "money"), ("reversed", "Taken back", "បានដកវិញ", "money"),
         ("incentive", "Incentive", "ប្រាក់លើកទឹកចិត្ត", "money"), CURRENCY])
async def incentive_statement(s: Scope) -> Rows:
    rows = await s.rows(Incentive, Incentive.created_at, Incentive.status.in_(("approved", "reversed")))
    people = await s.by_id(User, [r.user_id for _, r in rows])
    out: dict[tuple, dict[str, Any]] = {}
    for b, r in rows:
        x = out.setdefault((b.code, r.user_id, r.currency), {"branch": b.code, "worker": people[r.user_id].full_name_en, "currency": r.currency, "jobs": 0, "revenue": ZERO, "accrued": ZERO, "reversed": ZERO, "incentive": ZERO})
        x["jobs"] += r.reversal_id is None
        x["revenue"] += r.eligible * r.share / 100
        x["accrued" if r.reversal_id is None else "reversed"] += r.accrued
        x["incentive"] += r.accrued
    return sorted(out.values(), key=lambda r: (r["branch"], r["worker"]))


@report("RPT-18", "Job contribution", "ការរួមចំណែកនៃការងារ", "job", "Net revenue less materials, labour and incentives. Rent and other fixed costs are not in it.", "ចំណូលសុទ្ធ ដកសម្ភារៈ កម្លាំងពលកម្ម និងប្រាក់លើកទឹកចិត្ត។",
        [BRANCH, ("job", "Job", "ការងារ", "text"), ("invoice", "Bill", "វិក្កយបត្រ", "text"), ("revenue", "Net revenue", "ចំណូលសុទ្ធ", "money"), ("materials", "Materials", "សម្ភារៈ", "money"), ("labour", "Labour", "កម្លាំងពលកម្ម", "money"),
         ("incentives", "Incentives", "ប្រាក់លើកទឹកចិត្ត", "money"), ("contribution", "Contribution", "ការរួមចំណែក", "money"), CURRENCY])
async def contribution(s: Scope) -> Rows:
    bills = [(b, i) for b, i in await _billed(s) if i.job_id]
    jobs = await s.by_id(Job, [i.job_id for _, i in bills])
    stages = await s.group(Stage, Stage.job_id, jobs)
    ids = [x.id for v in stages.values() for x in v]
    goods, work = await _material(s, ids), await _labour(s, ids)
    credits = await s.group(Credit, Credit.invoice_id, [i.id for _, i in bills], Credit.status == "posted")
    extra = await s.group(Incentive, Incentive.invoice_id, [i.id for _, i in bills], Incentive.status.in_(("approved", "reversed")))
    out = []
    for b, i in bills:
        mine = [x.id for x in stages.get(i.job_id, [])]
        revenue = i.subtotal - i.discount - sum((c.amount for c in credits.get(i.id, [])), ZERO)
        m, w = sum((goods.get(x, ZERO) for x in mine), ZERO), sum((work.get(x, (0, ZERO))[1] for x in mine), ZERO)
        n = sum((x.accrued for x in extra.get(i.id, [])), ZERO)
        out.append({"branch": b.code, "job": jobs[i.job_id].doc_no, "invoice": i.doc_no, "revenue": revenue, "materials": round(m, 2), "labour": round(w, 2), "incentives": n, "contribution": round(revenue - m - w - n, 2), "currency": i.currency})
    return out


@report("RPT-19", "Integration exceptions", "បញ្ហាការតភ្ជាប់", "gov", "Messages and payment events that need a person.", "សារ និងព្រឹត្តិការណ៍ទូទាត់ដែលត្រូវការមនុស្សពិនិត្យ។",
        [BRANCH, ("channel", "Channel", "បណ្តាញ", "text"), ("ref", "Reference", "លេខយោង", "text"), ("since", "Since", "តាំងពី", "datetime"), ("attempts", "Attempts", "ចំនួនព្យាយាម", "number"), ("reason", "Reason", "មូលហេតុ", "text")])
async def integration_exceptions(s: Scope) -> Rows:
    codes = {b.id: b.code for b in s.branches}
    late = s.ctx.now - timedelta(minutes=15)
    out = [{"branch": codes[m.branch_id], "channel": m.channel, "ref": m.event_ref, "since": m.created_at.isoformat(), "attempts": m.attempts, "reason": m.last_error or "Waiting"}
           for m in await s.ctx.all(select(Message).where(Message.branch_id.in_(codes), or_(Message.status == "failed", (Message.status == "queued") & (Message.created_at < late))).order_by(Message.created_at))]
    events = select(ProviderEvent).where(or_(ProviderEvent.branch_id.in_(codes), ProviderEvent.branch_id.is_(None)), ProviderEvent.outcome.in_(("unverified", "mismatch", "unmatched", "conflict", "uncertain")))
    out += [{"branch": codes.get(e.branch_id), "channel": e.provider, "ref": e.event_ref, "since": e.received_at.isoformat(), "attempts": 1, "reason": e.outcome} for e in await s.ctx.all(events.order_by(ProviderEvent.received_at))]
    return out



def totals(spec: Report, rows: Rows) -> dict[str, dict[str, float]]:
    """Sums per currency. Different currencies are never added up."""
    money = [c[0] for c in spec.columns if c[3] == "money"]
    out: dict[str, dict[str, float]] = {}
    for r in rows if money else []:
        x = out.setdefault(r["currency"], dict.fromkeys(money, 0.0))
        for k in money:
            x[k] = round(x[k] + float(r[k] or 0), 2)
    return out
