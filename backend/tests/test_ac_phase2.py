"""Phase 2 acceptance tests: M10 Memberships & rewards (AC-079..AC-087), M13 Fleet accounts (AC-105..AC-112), FR-069, RPT-13, RPT-16."""
from datetime import date, timedelta
import uuid

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.finance import Invoice, Journal
from tests.conftest import refuse
from tests.test_ac_money import billed, credit, invoice_of


async def _wash_service_id(desk) -> str:
    rows = await desk.rows("advisor", "/services", q="WASH")
    return next(r["id"] for r in rows if r["code"] == "WASH")


async def _verified_sale_payment(desk, amount: str) -> dict:
    """Create and verify an electronic payment that can settle a prepaid plan sale."""
    a = await billed(desk, "PK-SHINE", promotions=(), pay=False)
    p = await desk.electronic("qr", amount, invoice_id=a["invoice"]["id"])
    return p


# ---------------------------------------------------------------- M10 Memberships and rewards
async def test_ac079_080_plan_version_and_retire(desk):
    svc_id = await _wash_service_id(desk)
    code = f"PL5-{uuid.uuid4().hex[:5].upper()}"
    plan = await desk.post("advisor", "/plans", {
        "code": code,
        "name": "Five Wash Pack",
        "name_km": "កញ្ចប់លាង ៥ ដង",
        "benefit_service_id": svc_id,
        "included_count": 5,
        "valid_days": 90,
        "price": "40.00",
        "currency": "USD",
    })
    assert (plan["revision"], plan["included_count"], plan["status"]) == (1, 5, "draft")
    plan = await desk.post("manager", f"/plans/{plan['id']}/publish")
    assert plan["status"] == "published"

    car = await desk.customer()
    pay = await _verified_sale_payment(desk, "40.00")
    mem = await desk.post("advisor", "/memberships", {
        "plan_id": plan["id"],
        "customer_id": car["customer_id"],
        "sale_ref": pay["doc_no"],
        "payment_id": pay["id"],
    })
    mem = await desk.post("advisor", f"/memberships/{mem['id']}/activate", {"payment_id": pay["id"]})
    assert (mem["status"], mem["included_count"], mem["remaining_units"]) == ("active", 5, 5)

    # AC-080: retiring the plan blocks new enrollments, while existing contract keeps its sold terms
    retired = await desk.post("manager", f"/plans/{plan['id']}/retire")
    assert retired["status"] == "retired"
    await refuse("PLAN_RETIRED", desk.post("advisor", "/memberships", {
        "plan_id": plan["id"],
        "customer_id": car["customer_id"],
        "sale_ref": f"SALE-{uuid.uuid4().hex[:6]}",
    }))
    still = await desk.get("advisor", f"/memberships/{mem['id']}")
    assert (still["status"], still["remaining_units"]) == ("active", 5)


async def test_ac081_082_payment_gate_and_vehicle_restriction(desk):
    svc_id = await _wash_service_id(desk)
    code = f"VPL-{uuid.uuid4().hex[:5].upper()}"
    plan = await desk.post("advisor", "/plans", {
        "code": code,
        "name": "Vehicle Bound Plan",
        "benefit_service_id": svc_id,
        "included_count": 5,
        "valid_days": 90,
        "price": "40.00",
        "currency": "USD",
        "terms": {"vehicle_specific": True},
    })
    plan = await desk.post("manager", f"/plans/{plan['id']}/publish")

    car1 = await desk.customer()
    car2 = await desk.customer()
    # Unconfirmed payment grants 0 available uses and blocks activation (AC-081)
    mem = await desk.post("advisor", "/memberships", {
        "plan_id": plan["id"],
        "customer_id": car1["customer_id"],
        "vehicle_id": car1["vehicle_id"],
        "sale_ref": f"UNPAID-{uuid.uuid4().hex[:6]}",
    })
    assert (mem["status"], mem["remaining_units"]) == ("pending", 0)
    await refuse("PAYMENT_PENDING", desk.post("advisor", f"/memberships/{mem['id']}/activate"))

    # Verified payment activates membership
    pay = await _verified_sale_payment(desk, "40.00")
    mem = await desk.post("advisor", f"/memberships/{mem['id']}/activate", {"payment_id": pay["id"]})
    assert (mem["status"], mem["remaining_units"]) == ("active", 5)

    # AC-082: vehicle-specific plan rejects another vehicle at redemption
    await refuse("VEHICLE_MISMATCH", desk.post("advisor", "/redemptions", {
        "membership_id": mem["id"],
        "vehicle_id": car2["vehicle_id"],
        "units": 1,
    }))
    ok_red = await desk.post("advisor", "/redemptions", {
        "membership_id": mem["id"],
        "vehicle_id": car1["vehicle_id"],
        "units": 1,
    })
    assert ok_red["status"] == "reserved"


async def test_ac083_084_087_reserve_commit_and_release(desk):
    svc_id = await _wash_service_id(desk)
    code = f"LOK-{uuid.uuid4().hex[:5].upper()}"
    plan = await desk.post("advisor", "/plans", {
        "code": code,
        "name": "Five Wash Standard",
        "benefit_service_id": svc_id,
        "included_count": 5,
        "valid_days": 120,
        "price": "40.00",
        "currency": "USD",
    })
    plan = await desk.post("manager", f"/plans/{plan['id']}/publish")
    car = await desk.customer()
    pay = await _verified_sale_payment(desk, "40.00")
    mem = await desk.post("advisor", "/memberships", {
        "plan_id": plan["id"],
        "customer_id": car["customer_id"],
        "sale_ref": pay["doc_no"],
        "payment_id": pay["id"],
    })
    mem = await desk.post("advisor", f"/memberships/{mem['id']}/activate", {"payment_id": pay["id"]})

    # AC-087: reserving 1 wash drops remaining from 5 to 4; releasing restores 4 to 5
    r_hold = await desk.post("advisor", "/redemptions", {"membership_id": mem["id"], "units": 1})
    assert (await desk.get("advisor", f"/memberships/{mem['id']}"))["remaining_units"] == 4
    r_hold = await desk.post("advisor", f"/redemptions/{r_hold['id']}/release", {"reason": "Customer cancelled appointment"})
    assert r_hold["status"] == "released"
    assert (await desk.get("advisor", f"/memberships/{mem['id']}"))["remaining_units"] == 5

    # AC-084: commit once at completion reduces 5 to 4, second commit fails
    ready = await desk.ready("PK-WASH")
    r_use = await desk.post("advisor", "/redemptions", {"membership_id": mem["id"], "job_id": ready["job"]["id"], "units": 1})
    r_use = await desk.post("advisor", f"/redemptions/{r_use['id']}/commit", {"job_id": ready["job"]["id"]})
    assert r_use["status"] == "committed"
    await refuse("INVALID_STATE", desk.post("advisor", f"/redemptions/{r_use['id']}/commit"))
    assert (await desk.get("advisor", f"/memberships/{mem['id']}"))["remaining_units"] == 4

    # AC-083: lock final remaining balance so two competing reservations produce only one hold
    await desk.post("advisor", "/redemptions", {"membership_id": mem["id"], "units": 3})
    last_win = await desk.post("advisor", "/redemptions", {"membership_id": mem["id"], "units": 1})
    assert last_win["status"] == "reserved"
    await refuse("NO_REMAINING_USES", desk.post("srmanager", "/redemptions", {"membership_id": mem["id"], "units": 1}))

    # EX-06 & EX-07 journal + RPT-13 prepaid liability
    jrn = await desk.post("finance", "/journals/generate", {})
    assert jrn["events"] >= 1
    today = desk.day.isoformat()
    rpt = await desk.post("finance", "/reports/run", {"report_code": "RPT-13", "date_from": today, "date_to": today})
    rpt = await desk.get("finance", f"/reports/{rpt['id']}")
    matched = [row for row in rpt["result"]["rows"] if row["plan"] == code]
    assert len(matched) == 1
    assert (matched[0]["sold"], matched[0]["used"], matched[0]["remaining"], float(matched[0]["earned"]), float(matched[0]["deferred"])) == (5, 1, 4, 8.0, 32.0)


async def test_ac085_086_points_award_and_credit_reversal(desk):
    a = await billed(desk)  # USD 27 settled
    pts = await desk.post("advisor", "/points/award", {"invoice_id": a["invoice"]["id"]})
    assert pts["delta"] == 27  # AC-085: 1 point per whole USD

    # AC-086: USD 5 posted credit reduces 27 to 22
    c = await credit(desk, await invoice_of(desk, a), "5", line=1)
    rev = await desk.post("advisor", f"/points/{pts['id']}/reverse", {"credit_id": c["id"], "reason": "Credit note reversal"})
    assert rev["delta"] == -5
    entries = await desk.rows("advisor", "/points", customer_id=a["invoice"]["customer_id"])
    total_pts = sum(e["delta"] for e in entries if e["invoice_id"] == a["invoice"]["id"])
    assert total_pts == 22


# ---------------------------------------------------------------- M13 Fleet accounts
async def _active_fleet(desk, limit: str = "100.00"):
    acct = await desk.post("finance", "/accounts", {"name": f"Fleet-{uuid.uuid4().hex[:6]}", "credit_limit": limit, "currency": "USD", "terms_days": 30})
    acct = await desk.post("manager", f"/accounts/{acct['id']}/approve")
    car = await desk.customer()
    unit = await desk.post("finance", "/fleet-units", {
        "account_id": acct["id"],
        "vehicle_id": car["vehicle_id"],
        "valid_from": (desk.day - timedelta(days=30)).isoformat(),
        "cost_centre": "CC-OPS-01",
    })
    unit = await desk.post("finance", f"/fleet-units/{unit['id']}/enroll")
    return acct, unit, car


async def _fleet_job(desk, car, *codes, promotions=("WELCOME10",), slot: int = 0):
    h = 9 + slot * 2
    desk.at(f"{h:02d}:00")
    t = await desk.arrive(car)
    est = await desk.intake(car, t, *(codes or ("PK-WASH", "INTERIOR")), promotions=promotions)
    job = await desk.open_job(est)
    await desk.run(job["stages"][0], f"{h:02d}:00", f"{h:02d}:30")
    await desk.run(job["stages"][1], f"{h:02d}:30", f"{h + 1:02d}:15")
    await desk.approve(job["id"])
    return job


async def test_ac105_106_107_fleet_credit_suspend_and_enrollment(desk):
    acct, unit, car = await _active_fleet(desk, limit="100.00")

    # Create 3 fleet jobs of USD 27 each (total USD 81 open) + 1 more of USD 27 -> exceeds USD 100 limit (AC-105)
    for idx in range(3):
        job = await _fleet_job(desk, car, slot=idx)
        auth = await desk.post("finance", "/authorizations", {"fleet_unit_id": unit["id"], "job_id": job["id"], "ceiling": "30.00", "reference": f"PO-{idx+1}"})
        await desk.post("finance", f"/authorizations/{auth['id']}/approve")
        inv = await desk.bill(job["id"])
        assert inv["authorization_id"] == auth["id"]

    job4 = await _fleet_job(desk, car, slot=3)
    await refuse("CREDIT_LIMIT_EXCEEDED", desk.post("finance", "/authorizations", {
        "fleet_unit_id": unit["id"],
        "job_id": job4["id"],
        "ceiling": "30.00",
        "reference": "PO-OVER",
    }))

    # AC-106: suspended account stops new credit while past receivables remain visible
    await desk.post("finance", f"/accounts/{acct['id']}/suspend", {"reason": "Overdue balance"})
    acct_view = await desk.get("finance", f"/accounts/{acct['id']}")
    assert (acct_view["status"], float(acct_view["open_balance"]), float(acct_view["available_credit"])) == ("suspended", 81.0, 0.0)
    await refuse("ACCOUNT_SUSPENDED", desk.post("finance", "/authorizations", {
        "fleet_unit_id": unit["id"],
        "job_id": job4["id"],
        "ceiling": "27.00",
        "reference": "PO-SUSP",
    }))

    # AC-107: removed vehicle cannot start a new fleet job
    acct2, unit2, car2 = await _active_fleet(desk, limit="200.00")
    await desk.post("finance", f"/fleet-units/{unit2['id']}/remove", {"reason": "Vehicle sold"})
    job_removed = await _fleet_job(desk, car2, slot=4)
    await refuse("VEHICLE_NOT_ENROLLED", desk.post("finance", "/authorizations", {
        "fleet_unit_id": unit2["id"],
        "job_id": job_removed["id"],
        "ceiling": "30.00",
        "reference": "PO-REM",
    }))


async def test_ac108_109_110_111_112_ceiling_handover_statement_and_reconcile(desk):
    acct, unit, car = await _active_fleet(desk, limit="300.00")

    # AC-109 & AC-110: USD 30 ceiling covers USD 27 job, but USD 8 extra (total USD 35) exceeds ceiling
    desk.at("09:00")
    t = await desk.arrive(car)
    est = await desk.intake(car, t, "PK-WASH", "INTERIOR", promotions=("WELCOME10",))
    job = await desk.open_job(est)
    auth = await desk.post("finance", "/authorizations", {"fleet_unit_id": unit["id"], "job_id": job["id"], "ceiling": "30.00", "reference": "PO-CEIL"})
    auth = await desk.post("finance", f"/authorizations/{auth['id']}/approve")
    assert auth["status"] == "approved"

    # Attempt USD 8 extra work (PETHAIR) -> USD 35 > USD 30 ceiling (FR-110 / AC-110)
    chg = await desk.post("lead", "/changes", {
        "job_id": job["id"],
        "items": await desk.items("PETHAIR"),
        "reason": "Heavy pet hair",
    })
    await desk.post("lead", f"/changes/{chg['id']}/submit")
    await refuse("CEILING_EXCEEDED", desk.post("advisor", f"/changes/{chg['id']}/approve", {
        "total": "35.00",
        "approved_by_ref": "Fleet manager",
        "evidence_ref": "CALL-1",
    }))
    await desk.post("advisor", f"/changes/{chg['id']}/decline", {"reason": "Over fleet ceiling"})

    await desk.run(job["stages"][0], "09:00", "09:30")
    await desk.run(job["stages"][1], "09:30", "10:15")
    await desk.approve(job["id"])
    inv1 = await desk.bill(job["id"])

    # FR-069: fleet authorization allows deferred payment clearance at handover without cash!
    h = (await desk.rows("advisor", "/handovers", job_id=job["id"]))[0]
    await desk.post("advisor", f"/handovers/{h['id']}/verify", {"verification_ref": "Fleet driver ID"})
    rel = await desk.post("advisor", f"/handovers/{h['id']}/release")
    assert rel["status"] == "released"

    # Create 2 more USD 27 fleet invoices (3 x USD 27 = USD 81)
    for idx in range(2):
        j = await _fleet_job(desk, car, slot=idx + 1)
        a = await desk.post("finance", "/authorizations", {"fleet_unit_id": unit["id"], "job_id": j["id"], "ceiling": "30.00", "reference": f"PO-ST-{idx}"})
        await desk.post("finance", f"/authorizations/{a['id']}/approve")
        await desk.bill(j["id"])

    # AC-111: group eligible fleet invoices once per billing cycle -> USD 81
    p_start = (desk.day - timedelta(days=5)).isoformat()
    p_end = (desk.day + timedelta(days=10)).isoformat()
    stm = await desk.post("finance", "/statements", {"account_id": acct["id"], "period_start": p_start, "period_end": p_end})
    stm = await desk.post("finance", f"/statements/{stm['id']}/issue")
    assert (stm["status"], float(stm["total"]), len(stm["allocations"])) == ("issued", 81.0, 3)

    # AC-108: changing cost centre on fleet_unit leaves issued statement's historic cost centre unchanged
    await desk.do("finance", "PATCH", f"/fleet-units/{unit['id']}", {"row_version": unit["row_version"], "cost_centre": "CC-NEW-99"})
    stm_check = await desk.get("finance", f"/statements/{stm['id']}")
    assert all(item["cost_centre"] == "CC-OPS-01" for item in stm_check["allocations"])

    # AC-112: partial USD 60 receipt allocates oldest-first -> 2 invoices settled, USD 6 on 3rd, USD 21 open
    stm = await desk.post("finance", f"/statements/{stm['id']}/reconcile", {"amount": "60.00", "reference": "BANK-FLT-60"})
    assert (stm["status"], float(stm["settled"])) == ("partial", 60.0)
    assert [(float(x["allocated"]), float(x["open"])) for x in stm["allocations"]] == [(27.0, 0.0), (27.0, 0.0), (6.0, 21.0)]
    inv1_now = await desk.get("cashier", f"/invoices/{inv1['id']}")
    assert inv1_now["status"] == "settled"

    # RPT-16 Fleet aging shows USD 21 open
    today = date.today().isoformat()
    rpt = await desk.post("finance", "/reports/run", {"report_code": "RPT-16", "date_from": p_start, "date_to": p_end})
    rpt = await desk.get("finance", f"/reports/{rpt['id']}")
    found = [r for r in rpt["result"]["rows"] if r["statement"] == stm["doc_no"]]
    assert len(found) == 1
    assert (float(found[0]["total"]), float(found[0]["settled"]), float(found[0]["open_amount"])) == (81.0, 60.0, 21.0)
