"""M01 Organization and access, M02 Customers and vehicles: AC-001 … AC-016 and the security rules around them."""
import io
import uuid


from openpyxl import load_workbook
from sqlalchemy import select, update

from app.core.database import AsyncSessionLocal
from app.core.security import generate_totp_code
from app.models.auth import AuditLog
from app.models.platform import Grant
from tests.conftest import refuse


async def branch_id(d, code, user="finance"):
    return next(b["id"] for b in await d.rows(user, "/settings/branches") if b["code"] == code)


async def new_branch(d, code):
    return await d.post("sysadmin", "/branches", {"code": code, "name_en": f"Branch {code}"})


async def test_ac001_branch_codes_are_unique(admin):
    await refuse("DUPLICATE_BRANCH", new_branch(admin, "PP01"))


async def test_ac002_history_stays_readable_after_closure(admin):
    b = await new_branch(admin, "OLD1")
    await admin.post("sysadmin", f"/branches/{b['id']}/activate")
    await admin.post("sysadmin", f"/branches/{b['id']}/retire", {"reason": "The building was sold"})
    assert (await admin.get("sysadmin", f"/branches/{b['id']}"))["is_active"] is False
    history = await admin.rows("sysadmin", f"/branches/{b['id']}/history")
    assert any(h["action"] == "RETIRE" for h in history)


async def test_ac002_no_new_work_in_a_closed_branch(desk):
    from app.models.auth import Branch

    car = await desk.customer()
    async with AsyncSessionLocal() as db:
        await db.execute(update(Branch).where(Branch.code == "PP01").values(is_active=False))
        await db.commit()
    try:
        await refuse("BRANCH_CLOSED", desk.arrive(car))
        assert await desk.rows("cashier", "/invoices") is not None
    finally:
        async with AsyncSessionLocal() as db:
            await db.execute(update(Branch).where(Branch.code == "PP01").values(is_active=True))
            await db.commit()


async def person(d, name):
    role = next(r["id"] for r in await d.rows("sysadmin", "/roles") if r["code"] == "CASHIER")
    return await d.post("sysadmin", "/users", {"username": name, "email": f"{name}@example.com", "password": "Start#Pass2026", "full_name_en": name.title(), "phone": "012345678", "role_id": role})


async def test_ac003_disabled_account_ends_at_once(admin, client):
    u = await person(admin, "leaver")
    r = await client.post("/api/v1/auth/login", json={"username": "leaver", "password": "Start#Pass2026"})
    assert r.status_code == 200
    await admin.post("sysadmin", f"/users/{u['id']}/disable", {"reason": "Left the company"})
    r = await client.post("/api/v1/auth/login", json={"username": "leaver", "password": "Start#Pass2026"})
    assert r.status_code in (401, 403)


async def test_ac003_next_request_after_suspension_fails(admin):
    from app.models.auth import User

    await admin.get("tech2", "/jobs")
    async with AsyncSessionLocal() as db:
        await db.execute(update(User).where(User.username == "tech2").values(is_active=False))
        await db.commit()
    assert (await admin.raw("tech2", "GET", "/jobs")).status_code == 401
    async with AsyncSessionLocal() as db:
        await db.execute(update(User).where(User.username == "tech2").values(is_active=True))
        await db.commit()


async def test_ac004_password_alone_cannot_change_permissions(desk):
    body = {"user_id": await desk.user_id("cashier"), "branch_id": await branch_id(desk, "SR01"), "role_code": "CASHIER", "starts_at": desk.when("08:00").isoformat()}
    await refuse("MFA_REQUIRED", desk.post("sysadmin", "/grants", body))


async def test_ac004_second_factor_can_be_switched_on(admin):
    r = await admin.post("lead", "/auth/mfa/setup")
    assert (await admin.raw("lead", "POST", "/auth/mfa/enable", {"code": "000000"})).status_code >= 400
    await admin.post("lead", "/auth/mfa/enable", {"code": generate_totp_code(r["secret"])})
    login = await admin.client.post("/api/v1/auth/login", json={"username": "lead", "password": "Lead@2026!"})
    assert login.json()["data"].get("mfa_required") is True and "access_token" not in login.json()["data"]
    from app.models.auth import User

    async with AsyncSessionLocal() as db:
        await db.execute(update(User).where(User.username == "lead").values(mfa_enabled=False, mfa_secret=None))
        await db.commit()


async def test_ac005_cashier_cannot_open_the_drawer_of_another_branch(desk):
    other = (await desk.terminals("finance", "SR01"))[0]
    await refuse("SCOPE_DENIED", desk.post("cashier", "/shifts/open", {"terminal_id": other["id"], "opening": "50"}))
    async with AsyncSessionLocal() as db:  # TS-086: the attempt is written down
        row = (await db.execute(select(AuditLog).where(AuditLog.action == "SCOPE_DENIED").order_by(AuditLog.created_at.desc()).limit(1))).scalar_one()
        assert row.outcome == "denied" and row.user_id is not None


async def test_ac006_relief_access_ends(admin):
    from datetime import datetime, timedelta, timezone

    sr = await branch_id(admin, "SR01")
    g = await admin.post("sysadmin", "/grants", {"user_id": await admin.user_id("stock"), "branch_id": sr, "role_code": "INVENTORY_CONTROLLER", "starts_at": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
                                                 "ends_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()})
    await admin.post("sysadmin", f"/grants/{g['id']}/assign")
    assert "SR01" in {b["code"] for b in await admin.rows("stock", "/settings/branches")}
    async with AsyncSessionLocal() as db:
        await db.execute(update(Grant).where(Grant.id == uuid.UUID(g["id"])).values(ends_at=datetime.now(timezone.utc)))
        await db.commit()
    await refuse("SCOPE_DENIED", admin.get("stock", f"/products/levels/{sr}"))


async def test_ac007_and_ac008_terminal_is_bound_and_can_be_revoked(admin):
    sr, pp = await branch_id(admin, "SR01"), await branch_id(admin, "PP01")
    t = await admin.post("sysadmin", "/terminals", {"branch_id": pp, "device_ref": f"TAB-{uuid.uuid4().hex[:6]}"})
    paired = await admin.post("sysadmin", f"/terminals/{t['id']}/pair")
    token = {"X-Terminal-Token": paired["terminal_token"]}
    assert "token" not in await admin.get("sysadmin", f"/terminals/{t['id']}") and "token_hash" not in await admin.get("sysadmin", f"/terminals/{t['id']}")
    car = await admin.customer()
    ticket = {"customer_id": car["customer_id"], "vehicle_id": car["vehicle_id"], "branch_id": sr}
    await refuse("SCOPE_DENIED", admin.post("srmanager", "/tickets/register", ticket, headers=token))
    mine = await admin.post("advisor", "/tickets/register", {**ticket, "branch_id": pp}, headers=token)
    await admin.post("sysadmin", f"/terminals/{t['id']}/revoke", {"reason": "The tablet is broken"})
    await refuse("TERMINAL_REVOKED", admin.post("advisor", f"/tickets/{mine['id']}/call", headers=token))


async def test_ac009_walk_in_without_phone(desk):
    who = await desk.post("advisor", "/customers/register", {})
    v = await desk.post("advisor", "/vehicles/register", {"registration_region": "Kandal", "plate": "2B-7001", "make": "Kia", "colour": "Black", "class_code": "SEDAN", "customer_id": who["id"]})
    t = await desk.arrive({"customer_id": who["id"], "vehicle_id": v["id"]})
    assert t["token"].startswith("Q") and who["phone"] is None


async def test_ac010_shared_number_keeps_two_customers(desk):
    a = await desk.post("advisor", "/customers/register", {"name": "Srey Mom", "phone": "011222333"})
    b = await desk.post("advisor", "/customers/register", {"name": "Srey Pov", "phone": "011222333"})
    assert a["id"] != b["id"]
    assert (await desk.raw("advisor", "POST", f"/customers/{a['id']}/merge", {"target_id": b["id"]})).status_code == 422  # no review note
    merged = await desk.post("advisor", f"/customers/{a['id']}/merge", {"target_id": b["id"], "review_note": "Same person, compared the ID card"})
    assert merged["status"] == "merged"


async def test_ac011_plates_are_unique_within_a_region(desk):
    car = {"make": "Toyota", "colour": "White", "class_code": "SUV"}
    await desk.post("advisor", "/vehicles/register", {**car, "registration_region": "Phnom Penh", "plate": "2A-9001"})
    await desk.post("advisor", "/vehicles/register", {**car, "registration_region": "Siem Reap", "plate": "2A-9001"})
    await refuse("DUPLICATE_VEHICLE", desk.post("advisor", "/vehicles/register", {**car, "registration_region": "Phnom Penh", "plate": "2a 9001"}))


async def test_ac012_vehicle_without_plate(desk):
    car = {"make": "Honda", "colour": "Blue", "class_code": "MOTO"}
    assert (await desk.raw("advisor", "POST", "/vehicles/register", car)).status_code == 422  # nothing to recognise it by
    v = await desk.post("advisor", "/vehicles/register", {**car, "distinguishing": "Dent in the left mirror"})
    assert v["temporary_ref"] and v["verified_at"] is None
    assert (await desk.post("advisor", f"/vehicles/{v['id']}/verify", {"evidence": "Compared the frame number"}))["verified_at"]


async def test_ac013_and_ac014_contact_and_collector(desk):
    a = await desk.ready("PK-WASH")
    car, job = a["car"], a["job"]
    friend = await desk.post("advisor", "/customers/register", {"name": "Friend"})
    driver = await desk.post("advisor", "/customers/register", {"name": "Driver"})
    roles = {}
    for who, authority in ((friend, "contact"), (driver, "collector")):
        c = await desk.post("advisor", "/custodians", {"vehicle_id": car["vehicle_id"], "customer_id": who["id"], "authority": authority, "proof_ref": "Letter of the owner"})
        roles[authority] = await desk.post("advisor", f"/custodians/{c['id']}/assign")
    invoice = await desk.bill(job["id"])
    await desk.cash(invoice["id"], "18")
    h = (await desk.rows("advisor", "/handovers", search=job["doc_no"]))[0]
    await refuse("NOT_AUTHORIZED_COLLECTOR", desk.post("advisor", f"/handovers/{h['id']}/verify", {"verification_ref": "Old message", "custodian_id": roles["contact"]["id"]}))
    await desk.post("advisor", f"/handovers/{h['id']}/verify", {"verification_ref": "ID card", "custodian_id": roles["collector"]["id"], "collector_ref": "Driver"})
    await desk.post("advisor", f"/custodians/{roles['collector']['id']}/revoke", {"reason": "The owner called"})
    await refuse("NOT_AUTHORIZED_COLLECTOR", desk.post("advisor", f"/handovers/{h['id']}/release"))


async def test_ac015_photo_consent_is_not_a_consent_for_offers(desk):
    car = await desk.customer()
    await desk.post("advisor", "/consents/record", {"customer_id": car["customer_id"], "purpose": "intake_photo", "decision": "granted"})
    m = await desk.post("finance", "/messages", {"customer_id": car["customer_id"], "purpose": "marketing", "body": "Ten percent off"})
    assert m["status"] == "suppressed"


async def test_ac016_withdrawal_stops_queued_offers(desk):
    car = await desk.customer()
    c = await desk.post("advisor", "/consents/record", {"customer_id": car["customer_id"], "purpose": "marketing", "channel": "sms", "decision": "granted"})
    m = await desk.post("finance", "/messages", {"customer_id": car["customer_id"], "purpose": "marketing", "body": "Ten percent off"})
    assert m["status"] == "queued"
    await desk.post("advisor", f"/consents/{c['id']}/withdraw", {"reason": "Does not want offers"})
    assert (await desk.get("finance", f"/messages/{m['id']}"))["status"] == "suppressed"


# ---------------------------------------------------------------- the frame of every request
async def test_nobody_without_a_session(desk):
    for path in ("/customers", "/jobs", "/invoices", "/reports", "/dashboard/summary"):
        assert (await desk.raw(None, "GET", path)).status_code == 401


async def test_roles_are_limited(desk):
    for user, method, path in (("cashier", "POST", "/estimates"), ("stock", "GET", "/customers"), ("tech1", "GET", "/invoices"), ("advisor", "GET", "/reports"), ("cashier", "POST", "/jobs/open"), ("finance", "GET", "/customers")):
        r = await desk.raw(user, method, path, {} if method == "POST" else None)
        assert r.status_code == 403, (user, path, r.text)


async def test_same_key_same_answer(desk):
    key, body = uuid.uuid4().hex, {"name": "Once", "phone": "010100200"}
    first = (await desk.raw("advisor", "POST", "/customers/register", body, key=key)).json()["data"]["id"]
    assert (await desk.raw("advisor", "POST", "/customers/register", body, key=key)).json()["data"]["id"] == first
    r = await desk.raw("advisor", "POST", "/customers/register", {**body, "name": "Twice"}, key=key)
    assert (r.status_code, r.json()["error"]["code"]) == (409, "OPERATION_KEY_REUSED")
    r = await desk.client.post("/api/v1/customers/register", json=body, headers={"Authorization": f"Bearer {await desk.token('advisor')}"})
    assert (r.status_code, r.json()["error"]["code"]) == (422, "OPERATION_KEY_REQUIRED")


async def test_old_version_is_refused(desk):
    p = await desk.id("/products", "TOWEL", "stock")
    row = await desk.get("stock", f"/products/{p}")
    await desk.do("stock", "PATCH", f"/products/{p}", {"row_version": row["row_version"], "category": "Cloths"})
    await refuse("STALE_VERSION", desk.do("stock", "PATCH", f"/products/{p}", {"row_version": row["row_version"], "category": "Towels"}))


async def test_floor_staff_see_no_customers_or_money(desk):
    a = await desk.ready("PK-WASH", workers=True)
    job = await desk.get("tech1", f"/jobs/{a['job']['id']}")
    text = str(job)
    assert "estimate" not in job and "Chan Lina" not in text and "customer_label" not in job
    assert (await desk.raw("tech2", "GET", f"/jobs/{a['job']['id']}")).status_code in (403, 404)


async def test_ac127_and_ac128_audit(desk):
    row = await desk.post("finance", "/audits/record", {"action": "KEY_OVERRIDE", "target_ref": "K17", "reason": "Opened with the spare key"})
    assert row["actor_label"] and row["branch_id"]
    out = await desk.post("finance", f"/audits/{row['id']}/export")
    assert set(out["fields"]) == {"at_time", "branch", "actor", "role", "action", "target_ref", "outcome", "reason"}
    r = await desk.raw("finance", "GET", "/audits/file", params={"date_from": "2020-01-01T00:00:00Z", "date_to": "2030-01-01T00:00:00Z"})
    sheet = load_workbook(io.BytesIO(r.content)).active
    assert "photos/" not in str([[c.value for c in line] for line in sheet.iter_rows()])


async def test_audit_rows_never_change(desk):
    import pytest

    async with AsyncSessionLocal() as db:
        row = (await db.execute(select(AuditLog).limit(1))).scalar_one()
        row.reason = "Nothing happened"
        with pytest.raises(RuntimeError):
            await db.commit()


async def test_service_key_works_only_for_its_job_and_can_be_revoked(desk):
    from app.service_token import issue

    r = await desk.client.post("/api/v1/auth/login", json={"username": "gateway", "password": "Whatever@2026!"})
    assert r.status_code in (401, 403)
    async with AsyncSessionLocal() as db:
        desk.tokens["gateway"] = await issue(db, "gateway", 1)
    assert (await desk.raw("gateway", "GET", "/events")).status_code == 200
    assert (await desk.raw("gateway", "GET", "/customers")).status_code == 403
    async with AsyncSessionLocal() as db:
        await issue(db, "gateway", 1, revoke=True)
    assert (await desk.raw("gateway", "GET", "/events")).status_code == 401
