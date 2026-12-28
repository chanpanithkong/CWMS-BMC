"""M11 Billing, M12 Payments, M14 Staff, M15 Reports and integrations: AC-088 … AC-104 and AC-113 … AC-126."""
from decimal import Decimal
import hashlib
import hmac
import json
import uuid

from sqlalchemy import func, select, update

from app.core.config import get_settings
from app.core.database import AsyncSessionLocal
from app.models.catalogue import PriceRate
from app.models.finance import Journal
from app.models.people import Incentive, ProviderEvent, ReportRun
from tests.conftest import refuse


async def billed(d, *codes, promotions=("WELCOME10",), workers=False, pay=True):
    """The invoice I17 of Appendix I: 18 + 12 less 10% = 27."""
    a = await d.ready(*(codes or ("PK-WASH", "INTERIOR")), promotions=promotions, workers=workers)
    a["invoice"] = await d.bill(a["job"]["id"])
    if pay:
        a["payment"] = await d.cash(a["invoice"]["id"], a["invoice"]["total"])
        a["invoice"] = await d.get("cashier", f"/invoices/{a['invoice']['id']}")
    return a


async def credit(d, invoice, amount, line=0, post=True):
    c = await d.post("cashier", "/credits", {"invoice_id": invoice["id"], "line_id": invoice["lines"][line]["id"], "amount": amount, "reason": "The seat was still wet"})
    if post:
        await d.post("finance", f"/credits/{c['id']}/approve")
        c = await d.post("finance", f"/credits/{c['id']}/post")
    return c


async def invoice_of(d, a):
    return await d.get("cashier", f"/invoices/{a['invoice']['id']}")


# ---------------------------------------------------------------- billing
async def test_ac088_090_091_amounts(desk):
    a = await billed(desk, pay=False)
    i = await invoice_of(desk, a)
    assert (float(i["subtotal"]), float(i["discount"]), float(i["tax"]), float(i["total"])) == (30, 3, 0, 27)
    assert [(float(x["discount"]), float(x["net"])) for x in i["lines"]] == [(1.8, 16.2), (1.2, 10.8)]
    assert sum(float(x["net"]) for x in i["lines"]) == 27


async def test_ac089_092_093_credit_instead_of_edit(desk):
    a = await billed(desk)
    i = await invoice_of(desk, a)
    assert i["status"] == "settled"
    await refuse("INVALID_STATE", desk.do("cashier", "PATCH", f"/invoices/{i['id']}", {"row_version": i["row_version"], "customer_id": i["customer_id"]}))
    await refuse("CREDIT_LIMIT", credit(desk, i, "11", line=1))
    c = await credit(desk, i, "5", line=1, post=False)
    r = await desk.raw("cashier", "POST", f"/credits/{c['id']}/approve", {})
    assert r.status_code == 403
    await refuse("CREDIT_LIMIT", credit(desk, i, "5.81", line=1))  # together more than 10.80
    await refuse("INVALID_STATE", desk.post("finance", f"/credits/{c['id']}/post"))


async def test_ac094_and_ac095_receipt_and_copies(desk):
    a = await billed(desk)
    doc = await desk.post("cashier", "/documents/generate", {"invoice_id": a["invoice"]["id"]})
    first = (await desk.raw("cashier", "GET", doc["url"])).content
    assert first.startswith(b"%PDF")
    async with AsyncSessionLocal() as db:
        await db.execute(update(PriceRate).values(price=PriceRate.price + 1))
        await db.commit()
    assert (await desk.raw("cashier", "GET", doc["url"])).content == first
    async with AsyncSessionLocal() as db:
        await db.execute(update(PriceRate).values(price=PriceRate.price - 1))
        await db.commit()
    copy = await desk.post("cashier", f"/documents/{doc['id']}/reprint")
    assert (doc["copy_no"], copy["copy_no"]) == (1, 2)
    assert len([i for i in await desk.rows("cashier", "/invoices", page_size=100) if i["job_id"] == a["job"]["id"]]) == 1


# ---------------------------------------------------------------- payments
async def test_ac096_and_ac097_deposit_and_split_payment(desk):
    desk.at("16:00", -1)
    car = await desk.customer()
    b = await desk.book(car, "09:00", "PK-WASH", "INTERIOR", deposit="5")
    desk.at("08:50")
    job = await desk.open_job(await desk.intake(car, await desk.arrive(car, b), promotions=("WELCOME10",)))
    await desk.run(job["stages"][0], "09:00", "09:30")
    await desk.run(job["stages"][1], "09:30", "10:15")
    await desk.approve(job["id"])
    i = await desk.bill(job["id"])
    other = await billed(desk, "PK-WASH", promotions=(), pay=False)
    offered = [[d["id"] for d in (await desk.get("cashier", f"/invoices/{x}"))["deposits"]] for x in (i["id"], other["invoice"]["id"])]
    assert offered == [[b["deposit"]["id"]], []]  # the checkout offers a deposit to its own visit only
    await refuse("OTHER_VISIT", desk.post("cashier", f"/payments/{b['deposit']['id']}/apply", {"invoice_id": other["invoice"]["id"]}))
    await desk.post("cashier", f"/payments/{b['deposit']['id']}/apply", {"invoice_id": i["id"]})
    await refuse("INVALID_STATE", desk.post("cashier", f"/payments/{b['deposit']['id']}/apply", {"invoice_id": other["invoice"]["id"]}))
    assert float((await desk.get("cashier", f"/invoices/{i['id']}"))["balance"]) == 22
    await desk.cash(i["id"], "10")
    qr = await desk.post("cashier", "/payments", {"method": "qr", "amount": "12", "reference": uuid.uuid4().hex[:10], "invoice_id": i["id"]})
    await desk.post("cashier", f"/payments/{qr['id']}/submit")
    await refuse("PAYMENT_PENDING", desk.post("cashier", f"/payments/{qr['id']}/verify", {"confirmation": "The customer showed the phone"}))
    assert float((await desk.get("cashier", f"/invoices/{i['id']}"))["balance"]) == 12
    await desk.post("finance", f"/payments/{qr['id']}/verify", {"confirmation": "Bank statement line 7"})
    await desk.post("cashier", f"/payments/{qr['id']}/apply")
    i = await desk.get("cashier", f"/invoices/{i['id']}")
    assert (float(i["balance"]), i["status"]) == (0, "settled")


async def test_ac098_and_ac099_refund(desk):
    a = await billed(desk, pay=False)
    p = await desk.electronic("qr", "27", invoice_id=a["invoice"]["id"])
    await desk.post("cashier", f"/payments/{p['id']}/apply")
    c = await credit(desk, await invoice_of(desk, a), "5")
    body = {"payment_id": p["id"], "credit_id": c["id"], "reason": "The seat was still wet"}
    await refuse("REFUND_LIMIT", desk.post("cashier", "/refunds", {**body, "amount": "6"}))
    r = await desk.post("cashier", "/refunds", {**body, "amount": "5"})
    assert (await desk.raw("cashier", "POST", f"/refunds/{r['id']}/approve", {})).status_code == 403
    await desk.post("finance", f"/refunds/{r['id']}/approve")
    await desk.post("cashier", f"/refunds/{r['id']}/submit")
    await desk.post("finance", f"/refunds/{r['id']}/reconcile", {"outcome": "uncertain", "evidence": "The provider did not answer"})
    await refuse("REFUND_LIMIT", desk.post("cashier", "/refunds", {**body, "amount": "5"}))  # the unknown one still counts
    await desk.post("finance", f"/refunds/{r['id']}/reconcile", {"outcome": "paid", "evidence": "Bank statement", "provider_ref": "RF-1"})
    await desk.post("finance", f"/refunds/{r['id']}/reconcile", {"outcome": "paid", "evidence": "Bank statement", "provider_ref": "RF-1"})
    i = await invoice_of(desk, a)
    assert float(i["paid"]) - float(i["refunded"]) == 22 and float(i["balance"]) == 0


async def close_open_shift(d):
    for s in await d.rows("cashier", "/shifts", status="open"):
        s = await d.get("cashier", f"/shifts/{s['id']}")
        await d.post("cashier", f"/shifts/{s['id']}/close", {"counted": str(s["expected"]), "counted_khr": str(s["expected_khr"])})


async def test_ac100_and_ac101_drawer(desk):
    await close_open_shift(desk)
    s = await desk.shift("50")
    a = await billed(desk, "PK-WASH", promotions=(), pay=False)
    await desk.cash(a["invoice"]["id"], "10")
    qr = await desk.electronic("qr", "8", invoice_id=a["invoice"]["id"])
    await desk.post("cashier", f"/payments/{qr['id']}/apply")
    out = await refuse("VARIANCE_REASON", desk.post("cashier", f"/shifts/{s['id']}/close", {"counted": "59"}))
    assert out.body["error"]["details"]["variance"] == -1
    s = await desk.post("cashier", f"/shifts/{s['id']}/close", {"counted": "59", "variance_reason": "One dollar is missing"})
    assert (float(s["expected"]), float(s["counted"]), s["variance"]) == (60, 59, -1)
    assert (await desk.raw("cashier", "POST", f"/shifts/{s['id']}/approve-variance", {})).status_code == 403
    await desk.post("manager", f"/shifts/{s['id']}/approve-variance")


async def test_ac102_and_ac103_journal(desk):
    await desk.cash((await billed(desk, pay=False))["invoice"]["id"], "88000", "KHR")
    batch = await desk.post("finance", "/journals/generate", {"date_from": desk.when("00:00").isoformat(), "date_to": desk.when("23:00").isoformat()})
    ref = batch["batch_ref"]
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(Journal).where(Journal.batch_ref == ref))).scalars().all()
        sums = {}
        for r in rows:
            k = (r.event_ref, r.currency)
            sums[k] = sums.get(k, Decimal(0)) + (r.amount if r.side == "DR" else -r.amount)
        assert rows and not any(sums.values())
    again = await desk.raw("finance", "POST", "/journals/generate", {"date_from": desk.when("00:00").isoformat(), "date_to": desk.when("23:00").isoformat()})
    assert again.status_code == 409 or not again.json()["data"].get("lines"), again.text
    await desk.post("finance", f"/journals/{rows[0].id}/reverse", {"reason": "Wrong period"})
    async with AsyncSessionLocal() as db:
        assert (await db.execute(select(func.count(Journal.id)).where(Journal.batch_ref == ref))).scalar() == len(rows)


async def test_ac104_riel(desk):
    a = await billed(desk, pay=False)
    await desk.cash(a["invoice"]["id"], "5")
    p = await desk.cash(a["invoice"]["id"], "88000", "KHR")
    assert (float(p["fx"]), float(p["applied"]), p["currency"]) == (4000, 22, "KHR")
    assert (await invoice_of(desk, a))["status"] == "settled"


async def test_more_than_the_bill_is_refused(desk):
    a = await billed(desk, "PK-WASH", promotions=(), pay=False)
    await refuse("OVERPAYMENT", desk.cash(a["invoice"]["id"], "18.01"))


# ---------------------------------------------------------------- provider events
SECRET = "only-for-this-test"


async def event(d, monkeypatch, signed=True, **body):
    monkeypatch.setattr(get_settings(), "PROVIDER_EVENT_SECRET", SECRET)
    raw = json.dumps({"provider": "BANK", "event_ref": "E1", "currency": "USD", **body}).encode()
    head = {"X-Provider-Signature": hmac.new(SECRET.encode(), raw, hashlib.sha256).hexdigest() if signed else "0" * 64, "Content-Type": "application/json"}
    return await d.do("finance", "POST", "/events/ingest", content=raw, headers=head)


async def test_ac125_and_ac126_provider_events(desk, monkeypatch):
    a = await billed(desk, "PK-WASH", promotions=(), pay=False)
    ref = uuid.uuid4().hex[:10]
    p = await desk.post("cashier", "/payments", {"method": "qr", "amount": "18", "reference": ref, "invoice_id": a["invoice"]["id"]})
    await desk.post("cashier", f"/payments/{p['id']}/submit")
    assert (await event(desk, monkeypatch, False, event_ref=f"U{ref}", reference=ref, amount="18"))["outcome"] == "unverified"
    assert (await event(desk, monkeypatch, event_ref=f"M{ref}", reference=ref, amount="17"))["outcome"] == "mismatch"
    assert float((await invoice_of(desk, a))["balance"]) == 18
    good = {"event_ref": f"G{ref}", "reference": ref, "amount": "18"}
    assert (await event(desk, monkeypatch, **good))["outcome"] == "matched"
    assert float((await invoice_of(desk, a))["balance"]) == 0
    assert (await event(desk, monkeypatch, **good))["outcome"] == "matched"  # the same news again
    assert (await event(desk, monkeypatch, **{**good, "amount": "19"}))["outcome"] == "conflict"
    assert float((await invoice_of(desk, a))["balance"]) == 0
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(ProviderEvent).where(ProviderEvent.event_ref == f"G{ref}"))).scalars().all()
    assert len(rows) == 2
    tasks = [t for t in await desk.rows("finance", "/review-tasks", page_size=100) if t["kind"] == "provider_event"]
    assert {str(r.id) for r in rows if r.outcome == "conflict"} <= {t["ref_id"] for t in tasks}


# ---------------------------------------------------------------- staff
async def stage_for(d, *codes):
    d.at("08:00")
    car = await d.customer()
    return await d.open_job(await d.intake(car, await d.arrive(car), *codes))


async def test_ac113_skill(desk):
    polish = (await stage_for(desk, "POLISH"))["stages"][0]
    await refuse("SKILL_MISSING", desk.assign("tech1", polish, "09:00", "10:30"))
    await desk.assign("tech2", polish, "09:00", "10:30")


async def test_ac114_no_duty_in_two_branches(desk):
    await desk.roster("lead")
    sr = next(b["id"] for b in await desk.rows("srmanager", "/settings/branches") if b["code"] == "SR01")
    async with AsyncSessionLocal() as db:
        from app.models.auth import User
        from app.services.seed_demo import SKILLS

        await db.execute(update(User).where(User.username == "lead").values(specializations=SKILLS["lead"][0]))
        await db.commit()
    body = {"user_id": await desk.user_id("lead"), "branch_id": sr, "starts_at": desk.when("12:00").isoformat(), "ends_at": desk.when("20:00").isoformat(), "skills": ["wash"]}
    r = await desk.raw("srmanager", "POST", "/rosters", body)
    assert r.status_code == 403  # a branch manager looks at rosters, a lead writes them
    from app.models.platform import Grant

    async with AsyncSessionLocal() as db:
        from app.services.seed_demo import START

        g = Grant(user_id=uuid.UUID(await desk.user_id("srmanager")), branch_id=uuid.UUID(sr), role_code="PRODUCTION_LEAD", starts_at=START, status="active")
        db.add(g)
        await db.commit()
    await refuse("ROSTER_OVERLAP", desk.post("srmanager", "/rosters", body))


async def test_ac115_one_exclusive_task_at_a_time(desk):
    a, b = (await stage_for(desk, "PK-WASH"))["stages"][0], (await stage_for(desk, "PK-WASH"))["stages"][0]
    await desk.assign("tech1", a, "09:00", "10:00")
    await refuse("ASSIGNMENT_OVERLAP", desk.assign("tech1", b, "09:45", "10:15"))
    await desk.assign("tech1", b, "10:00", "10:15")


async def test_ac116_shares(desk):
    s = (await stage_for(desk, "FINISH"))["stages"][0]
    await desk.assign("tech1", s, "09:00", "09:30", share="60")
    await refuse("SHARE_LIMIT", desk.assign("tech2", s, "09:00", "09:30", share="50"))
    await desk.assign("tech2", s, "09:00", "09:30", share="40")


async def test_ac117_and_ac118_minutes(desk):
    s = (await stage_for(desk, "FINISH"))["stages"][0]
    await desk.assign("tech1", s, "09:00", "09:30", share="60")
    await desk.assign("tech2", s, "09:00", "09:30", share="40")
    desk.at("09:00")
    await desk.post("lead", f"/stages/{s['id']}/start")
    mine = {}
    for who in ("tech1", "tech2"):
        mine[who] = next(t for t in await desk.rows(who, "/time-entries", status="ready") if t["stage_id"] == s["id"])
        await desk.post(who, f"/time-entries/{mine[who]['id']}/start")
    desk.at("09:30")
    for who, t in mine.items():
        mine[who] = await desk.post(who, f"/time-entries/{t['id']}/stop")
    assert sum(t["minutes"] for t in mine.values()) == 60
    t = mine["tech1"]
    t = await desk.do("lead", "PATCH", f"/time-entries/{t['id']}", {"row_version": t["row_version"], "clock_out": desk.when("09:20").isoformat(), "reason": "Forgot to stop in time"})
    assert (t["status"], t["counted"], t["minutes"]) == ("pending", False, 20)
    await refuse("SELF_APPROVAL", desk.post("lead", f"/time-entries/{t['id']}/approve"))
    assert (await desk.post("manager", f"/time-entries/{t['id']}/approve"))["counted"] is True


async def test_ac119_and_ac120_incentive(desk):
    a = await billed(desk, workers=True)
    pool = await desk.post("lead", "/incentives", {"invoice_id": a["invoice"]["id"]})
    assert pool["pool"] == 2.7 and len(pool["items"]) == 2
    for x in pool["items"]:
        assert (await desk.raw("lead", "POST", f"/incentives/{x['id']}/approve", {})).status_code == 403
        await desk.post("finance", f"/incentives/{x['id']}/approve")
    await credit(desk, a["invoice"], "5")
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(Incentive).where(Incentive.invoice_id == uuid.UUID(a["invoice"]["id"])))).scalars().all()
    assert sum(r.accrued for r in rows if r.credit_id) == Decimal("-0.50") and sum(r.accrued for r in rows) == Decimal("2.20")
    own = await desk.rows("tech1", "/incentives", page_size=100)
    assert own and {r["user_id"] for r in own} == {await desk.user_id("tech1")}


# ---------------------------------------------------------------- reports
async def run_report(d, code, user="finance", **more):
    return await d.post(user, "/reports/run", {"report_code": code, "date_from": d.day.isoformat(), "date_to": d.day.isoformat(), **more})


async def test_ac121_reports_stay_in_the_branch(desk):
    await billed(desk, "PK-WASH", promotions=())
    out = await desk.get("manager", f"/reports/{(await run_report(desk, 'RPT-01', 'manager'))['id']}")
    assert {r["branch"] for r in out["result"]["rows"]} == {"PP01"} and out["result"]["totals"]["USD"]["net"] == 18
    sr = next(b["id"] for b in await desk.rows("finance", "/settings/branches") if b["code"] == "SR01")
    await refuse("SCOPE_DENIED", run_report(desk, "RPT-01", "manager", branch_id=sr))
    assert (await desk.get("srmanager", f"/reports/{(await run_report(desk, 'RPT-01', 'srmanager'))['id']}"))["result"]["rows"] == []
    assert (await desk.raw("finance", "POST", "/reports/run", {"report_code": "RPT-14"})).status_code == 403  # finance does not see customers


async def test_ac122_download_is_checked_again(desk):
    r = await run_report(desk, "RPT-15")
    out = await desk.post("finance", f"/reports/{r['id']}/export", {"format": "xlsx"})
    assert (await desk.raw("finance", "GET", out["url"])).content[:2] == b"PK"
    pdf = await desk.post("finance", f"/reports/{r['id']}/export", {"format": "pdf"})
    assert (await desk.raw("finance", "GET", pdf["url"])).content.startswith(b"%PDF")
    assert (await desk.raw("manager", "GET", out["url"])).status_code == 403
    async with AsyncSessionLocal() as db:
        await db.execute(update(ReportRun).where(ReportRun.id == uuid.UUID(r["id"])).values(expires_at=desk.when("00:00")))
        await db.commit()
    assert (await desk.raw("finance", "GET", out["url"])).status_code == 410


async def test_every_report_runs(desk):
    a = await billed(desk, workers=True)
    await desk.collect(a["job"], "Chan Lina")
    for user in ("finance", "manager"):
        codes = [r["code"] for r in await desk.get(user, "/reports/catalogue")]
        assert "RPT-01" in codes and "RPT-13" not in codes and "RPT-16" not in codes
        for code in codes:
            r = await run_report(desk, code, user)
            full = await desk.get(user, f"/reports/{r['id']}")
            keys = {c["key"] for c in full["result"]["columns"]}
            assert all(set(x) <= keys for x in full["result"]["rows"]), code
            await desk.post(user, f"/reports/{r['id']}/export", {"format": "pdf"})
    row = (await desk.get("manager", f"/reports/{(await run_report(desk, 'RPT-18', 'manager'))['id']}"))["result"]["rows"][0]
    assert row["revenue"] == 27
    first = (await desk.get("manager", f"/reports/{(await run_report(desk, 'RPT-08', 'manager'))['id']}"))["result"]["rows"]
    assert first[0]["percent"] == 100


async def test_ac124_failed_message_changes_nothing_else(desk):
    a = await desk.ready("PK-WASH")
    m = next(m for m in await desk.rows("finance", "/messages", page_size=100) if m["event_ref"] == f"ready:{a['job']['id']}")
    m = await desk.post("finance", f"/messages/{m['id']}/dispatch")
    assert m["status"] == "failed" and m["last_error"]
    assert (await desk.job(a["job"]["id"]))["status"] == "ready"
    assert (await desk.post("finance", f"/messages/{m['id']}/retry"))["attempts"] == 2


async def test_dashboard_for_every_role(desk):
    await billed(desk, "PK-WASH", promotions=())
    for user in ("sysadmin", "advisor", "manager", "lead", "inspector", "stock", "cashier", "finance", "tech1"):
        out = await desk.get(user, "/dashboard/summary")
        keys = {k["key"] for k in out["kpis"]}
        assert ("sales_today" in keys) == (user in ("manager", "cashier", "finance")), user
