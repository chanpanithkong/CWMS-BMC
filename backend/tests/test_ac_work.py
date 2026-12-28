"""M06 Intake and keys, M07 Operations, M08 Quality and collection, M09 Stock: AC-043 … AC-078."""
import io
import uuid

from sqlalchemy import func, select, update
from PIL import Image

from app.core.database import AsyncSessionLocal
from app.models.catalogue import PriceRate
from app.models.custody import KeyEvent, Photo
from app.models.finance import Invoice
from app.models.people import Message
from app.models.stock import Movement
from app.services.housekeeping import run_housekeeping
from tests.conftest import refuse


async def arrived(d, *codes, **more):
    car = await d.customer()
    return car, await d.intake(car, await d.arrive(car), *(codes or ("PK-WASH",)), **more)


async def product(d, sku, pack="1000", reorder="0"):
    return await d.post("stock", "/products", {"sku": f"{sku}-{d.day:%m%d}", "label": sku, "base_unit": "mL", "pack_qty": pack, "reorder_at": reorder, "standard_cost": "10", "category": "Test"})


async def delivery(d, p, packs, ref="D17", post=True):
    r = await d.post("stock", "/receipts", {"product_id": p["id"], "supplier_ref": "Supplier", "delivery_ref": f"{ref}-{d.day:%m%d}", "pack_count": packs, "batch": "L17", "unit_cost": "10"})
    return await d.post("stock", f"/receipts/{r['id']}/post") if post else r


async def level(d, p):
    async with AsyncSessionLocal() as db:
        return float((await db.execute(select(func.sum(Movement.delta)).where(Movement.product_id == uuid.UUID(p["id"])))).scalar() or 0)


# ---------------------------------------------------------------- intake
async def test_ac043_and_ac067_condition_is_there_at_the_end(desk):
    a = await desk.ready("PK-WASH")
    h = (await desk.rows("advisor", "/handovers", search=a["job"]["doc_no"]))[0]
    assert (await desk.get("advisor", f"/handovers/{h['id']}"))["condition_map"]["left_front_door"][0]["kind"] == "scratch"
    i = await desk.post("inspector", "/incidents/open", {"job_id": a["job"]["id"], "zone": "left_front_door", "description": "The customer reports a mark on the left door"})
    i = await desk.get("inspector", f"/incidents/{i['id']}")
    assert i["intake"]["marks"][0]["kind"] == "scratch" and i["intake"]["recorded_at"] and i["intake"]["acknowledged_by"] == "Chan Lina"


async def test_ac044_no_start_without_a_signature_or_exception(desk):
    car = await desk.customer()
    t = await desk.arrive(car)
    v = await desk.post("advisor", "/inspections/record", {"ticket_id": t["id"], "vehicle_id": car["vehicle_id"], "condition_map": {}})
    await desk.accept(await desk.post("advisor", "/estimates", {"inspection_id": v["id"], "items": await desk.items("PK-WASH")}), "Chan Lina")
    await refuse("ACKNOWLEDGEMENT_REQUIRED", desk.post("lead", "/jobs/open", {"inspection_id": v["id"]}))
    await desk.post("advisor", f"/inspections/{v['id']}/acknowledge", {"exception_reason": "The driver left before signing"})
    assert (await desk.post("lead", "/jobs/open", {"inspection_id": v["id"]}))["status"] == "open"


def picture():
    out = io.BytesIO()
    Image.new("RGB", (40, 30), "navy").save(out, "JPEG")
    return out.getvalue()


async def upload(d, visit, zone="left_front_door", data=None, **form):
    return await d.do("advisor", "POST", "/photos/register", files={"file": ("a.jpg", data or picture(), "image/jpeg")}, data={"inspection_id": visit["id"], "zone": zone, **form})


async def test_ac045_photo_needs_the_consent_of_this_customer(desk):
    _, yes = await arrived(desk, photos="granted")
    _, no = await arrived(desk, photos="declined")
    async with AsyncSessionLocal() as db:
        p = await upload(desk, yes)
        consent = (await db.execute(select(Photo.consent_id).where(Photo.id == uuid.UUID(p["id"])))).scalar()
    await refuse("CONSENT_REQUIRED", upload(desk, no))
    await refuse("CONSENT_REQUIRED", upload(desk, no, consent_id=str(consent)))
    await refuse("FILE_TYPE", upload(desk, yes, data=b"<script>alert(1)</script>"))


async def test_ac046_hidden_photo_stays_hidden(desk):
    _, v = await arrived(desk, photos="granted")
    p = await upload(desk, v)
    assert (await desk.raw("inspector", "GET", p["url"])).content == picture()
    await desk.post("lead", f"/photos/{p['id']}/redact", {"reason": "A person is visible"})
    assert (await desk.raw("inspector", "GET", p["url"])).status_code == 410
    assert (await desk.raw(None, "GET", p["url"])).status_code == 401


async def test_ac047_one_tag_one_vehicle(desk):
    tag = f"T{desk.day:%m%d}"
    await arrived(desk, tag=tag)
    await refuse("KEY_CONFLICT", arrived(desk, tag=tag))


async def test_ac048_only_the_holder_can_pass_a_key_on(desk):
    _, v = await arrived(desk)
    move = {"inspection_id": v["id"], "action": "transfer"}
    await desk.post("advisor", "/key-events/record", {**move, "from_ref": "Key board", "recipient_ref": "Keo Visal"})
    await refuse("KEY_CONFLICT", desk.post("advisor", "/key-events/record", {**move, "from_ref": "Key board", "recipient_ref": "Mao Sovann"}))
    events = [e for e in await desk.rows("advisor", "/key-events", page_size=100) if e["inspection_id"] == v["id"]]
    assert [e["current"] for e in events].count(True) == 1 and len(events) == 2


async def test_ac049_to_ac051_offer_and_acceptance(desk):
    car, v = await arrived(desk, "PK-WASH", "INTERIOR", promotions=("WELCOME10",), accept=False)
    e = v["estimate"]
    assert (float(e["gross"]), float(e["discount"]), float(e["total"])) == (30, 3, 27) and len(e["lines"]) == 2
    e = await desk.post("advisor", f"/estimates/{e['id']}/submit")
    yes = {"accepted_by": car["name"], "evidence_ref": "Signature"}
    await refuse("STALE_SCOPE", desk.post("advisor", f"/estimates/{e['id']}/accept", {**yes, "revision": 1, "total": "35"}))
    await refuse("STALE_SCOPE", desk.post("advisor", f"/estimates/{e['id']}/accept", {**yes, "revision": 2, "total": "27"}))
    await desk.post("advisor", f"/estimates/{e['id']}/accept", {**yes, "revision": 1, "total": "27"})
    async with AsyncSessionLocal() as db:
        old = (await db.execute(select(PriceRate.id, PriceRate.price).where(PriceRate.class_code == "SUV"))).all()
        await db.execute(update(PriceRate).where(PriceRate.class_code == "SUV").values(price=PriceRate.price + 50))
        await db.commit()
    try:
        assert float((await desk.get("advisor", f"/estimates/{e['id']}"))["total"]) == 27
    finally:
        async with AsyncSessionLocal() as db:
            for rate_id, price in old:
                await db.execute(update(PriceRate).where(PriceRate.id == rate_id).values(price=price))
            await db.commit()


# ---------------------------------------------------------------- work
async def test_ac052_one_job_per_intake(desk):
    _, v = await arrived(desk)
    a, b = await desk.post("lead", "/jobs/open", {"inspection_id": v["id"]}), await desk.post("lead", "/jobs/open", {"inspection_id": v["id"]})
    assert a["id"] == b["id"]


async def test_ac053_start_needs_scope_and_key(desk):
    _, v = await arrived(desk, accept=False)
    await refuse("SCOPE_NOT_ACCEPTED", desk.post("lead", "/jobs/open", {"inspection_id": v["id"]}))
    car = await desk.customer()
    v = await desk.post("advisor", "/inspections/record", {"ticket_id": (await desk.arrive(car))["id"], "vehicle_id": car["vehicle_id"], "condition_map": {}})
    await desk.post("advisor", f"/inspections/{v['id']}/acknowledge", {"acknowledged_by": "Chan Lina"})
    await desk.accept(await desk.post("advisor", "/estimates", {"inspection_id": v["id"], "items": await desk.items("PK-WASH")}), "Chan Lina")
    job = await desk.post("lead", "/jobs/open", {"inspection_id": v["id"]})
    await refuse("KEY_REQUIRED", desk.post("lead", f"/jobs/{job['id']}/start"))
    assert (await desk.post("lead", f"/jobs/{job['id']}/start", {"key_exception": "The car has a keyless card, driver waits"}))["status"] == "active"


async def test_ac054_order_and_resting_time(desk):
    s = await desk.post("manager", "/services", {"code": f"R{desk.day:%m%d}", "name_en": "Resting", "name_km": "រង់ចាំ", "category": "Test", "duration_min": 30, "bay_type": "wash", "wait_min": 90, "checklist": [{"key": "ok", "label": "Ok"}]})
    await desk.post("manager", f"/services/{s['id']}/publish")
    r = await desk.post("manager", "/rates", {"service_id": s["id"], "class_code": "SUV", "price": "10", "starts_at": "2026-01-01T00:00:00Z"})
    await desk.post("manager", f"/rates/{r['id']}/publish")
    desk.ids.clear()
    desk.at("09:00")
    _, v = await arrived(desk, s["code"], "FINISH")
    job = await desk.open_job(v)
    first, last = job["stages"]
    await refuse("PREDECESSOR_OPEN", desk.post("lead", f"/stages/{last['id']}/start"))
    await desk.run(first, "09:00", "09:30")
    desk.at("10:59")
    await refuse("STAGE_WAITING", desk.post("lead", f"/stages/{last['id']}/start"))
    desk.at("11:00")
    assert (await desk.post("lead", f"/stages/{last['id']}/start"))["status"] == "active"


async def test_ac055_open_point_keeps_the_stage_open(desk):
    _, v = await arrived(desk)
    stage = (await desk.open_job(v))["stages"][0]
    await desk.post("lead", f"/stages/{stage['id']}/start")
    await refuse("CHECKLIST_INCOMPLETE", desk.post("lead", f"/stages/{stage['id']}/complete", {"checklist": [{"key": "body", "done": True}, {"key": "wheels", "done": True}]}))
    assert (await desk.finish(stage))["status"] == "completed"


async def change(d, job):
    c = await d.post("lead", "/changes", {"job_id": job["id"], "reason": "Pet hair on the back seat", "items": await d.items("PETHAIR")})
    return await d.post("lead", f"/changes/{c['id']}/submit")


async def test_ac056_extra_work_only_after_a_yes(desk):
    _, v = await arrived(desk, "PK-WASH", "INTERIOR", promotions=("WELCOME10",))
    job = await desk.open_job(v)
    c = await change(desk, job)
    assert (float(c["delta"]), float(c["total"])) == (8, 35)
    before = await desk.job(job["id"])
    assert len(before["stages"]) == 2 and float(before["estimate"]["total"]) == 27
    yes = {"approved_by_ref": "Chan Lina", "evidence_ref": "Phone call 09:40", "total": "35"}
    await refuse("SELF_APPROVAL", desk.post("lead", f"/changes/{c['id']}/approve", yes))
    await refuse("STALE_SCOPE", desk.post("manager", f"/changes/{c['id']}/approve", {**yes, "total": "27"}))
    await desk.post("manager", f"/changes/{c['id']}/approve", yes)
    after = await desk.job(job["id"])
    assert len(after["stages"]) == 3 and float(after["estimate"]["total"]) == 35 and after["promised_at"] > before["promised_at"] and after["original_promised_at"] == before["original_promised_at"]


async def test_ac057_a_no_changes_nothing(desk):
    _, v = await arrived(desk)
    job = await desk.open_job(v)
    c = await change(desk, job)
    await desk.post("advisor", f"/changes/{c['id']}/decline", {"reason": "Too expensive"})
    after = await desk.job(job["id"])
    assert len(after["stages"]) == 1 and float(after["estimate"]["total"]) == 18 and after["promised_at"] == job["promised_at"]


async def test_ac058_and_ac059_pause(desk):
    desk.at("09:00")
    _, v = await arrived(desk, "INTERIOR")
    stage = (await desk.open_job(v))["stages"][0]
    await desk.post("lead", f"/stages/{stage['id']}/start")
    desk.at("09:20")
    await desk.post("lead", f"/stages/{stage['id']}/pause", {"reason": "Waiting for a part"})
    bay = (await desk.get("lead", f"/stages/{stage['id']}"))["bay_id"]
    assert bay  # the vehicle still stands there
    await refuse("RESOURCE_BUSY", desk.post("manager", "/allocations", {"bay_id": bay, "starts_at": desk.when("09:25").isoformat(), "ends_at": desk.when("09:40").isoformat()}))
    desk.at("09:30")
    await desk.post("lead", f"/stages/{stage['id']}/resume")
    desk.at("09:45")
    await desk.finish(stage)
    out = await desk.get("lead", f"/stages/{stage['id']}")
    assert (out["active_min"], out["paused_min"]) == (35, 10)
    assert [e["kind"] for e in sorted(out["events"], key=lambda e: e["event_at"])] == ["start", "pause", "resume", "complete"]


async def test_ac060_early_end_keeps_the_material(desk):
    p = await product(desk, "KEEP", "2000")
    await delivery(desk, p, "1")
    _, v = await arrived(desk)
    job = await desk.open_job(v)
    s = job["stages"][0]
    await desk.post("lead", f"/stages/{s['id']}/start")
    await desk.post("stock", "/movements/record", {"product_id": p["id"], "stage_id": s["id"], "quantity": "120", "reason": "consumption"})
    desk.at("08:20")
    await desk.post("lead", f"/jobs/{job['id']}/cancel", {"reason": "The customer has to leave"})
    assert await level(desk, p) == 1880
    out = await desk.job(job["id"])
    assert out["status"] == "cancelled" and out["stages"][0]["snapshot"]["stopped_early"]


# ---------------------------------------------------------------- quality
async def finished(d, *codes, workers=None):
    _, v = await arrived(d, *(codes or ("PK-WASH",)))
    d.at("08:30")
    job = await d.open_job(v)
    clock = 9
    for s in job["stages"]:
        if workers:
            await d.assign(workers, s, f"{clock:02}:00", f"{clock + 1:02}:59")
        await d.run(s, f"{clock:02}:00", f"{clock + 1:02}:59")
        clock += 3
    await d.post("lead", f"/jobs/{job['id']}/complete")
    return job


async def test_ac061_063_064_failed_check_and_correction(desk):
    p = await product(desk, "REWORK", "2000")
    await delivery(desk, p, "1")
    job = await finished(desk, "PK-WASH")
    first = job["stages"][0]
    await desk.post("stock", "/movements/record", {"product_id": p["id"], "stage_id": first["id"], "quantity": "120", "reason": "consumption"})
    assert await level(desk, p) == 1880  # AC-076
    await refuse("CHECKLIST_INCOMPLETE", desk.post("inspector", "/checks/record", {"job_id": job["id"], "results": [{"key": "1:body", "passed": True}]}))
    c = await desk.check(job["id"], failed=("1:body",))
    assert c["status"] == "failed"
    await refuse("INVALID_STATE", desk.post("inspector", f"/checks/{c['id']}/approve"))
    r = await desk.post("inspector", "/reworks/open", {"check_id": c["id"], "reason": "Streaks on the glass"})
    assert (await desk.post("inspector", "/reworks/open", {"check_id": c["id"], "reason": "Streaks on the glass"}))["id"] == r["id"]
    await refuse("STAGES_OPEN", desk.post("inspector", f"/reworks/{r['id']}/close"))
    fix = {"id": r["stage_id"]}
    desk.at("12:00")
    await desk.post("lead", f"/stages/{fix['id']}/start")
    await desk.post("stock", "/movements/record", {"product_id": p["id"], "stage_id": fix["id"], "quantity": "20", "reason": "consumption"})
    assert await level(desk, p) == 1860  # AC-077
    desk.at("12:15")
    await desk.finish(fix)
    await desk.check(job["id"], failed=("1:body",))
    await refuse("QC_REQUIRED", desk.post("inspector", f"/reworks/{r['id']}/close"))
    desk.at("12:20")
    good = await desk.check(job["id"])
    await desk.post("inspector", f"/reworks/{r['id']}/close")
    await desk.post("inspector", f"/checks/{good['id']}/approve")
    bill = await desk.bill(job["id"], issue=False)
    assert float(bill["total"]) == 18  # the correction is free


async def test_ac062_premium_needs_another_reviewer(desk):
    job = await finished(desk, "POLISH", workers="lead")
    c = await desk.check(job["id"], user="lead")
    await refuse("INDEPENDENT_REVIEW", desk.post("lead", f"/checks/{c['id']}/approve"))
    assert (await desk.post("inspector", f"/checks/{c['id']}/approve"))["status"] == "approved"


async def test_ac065_and_ac066_release(desk):
    a = await desk.ready("PK-WASH")
    await desk.bill(a["job"]["id"])
    h = await desk.verified(a["job"], "Chan Lina")
    await refuse("PAYMENT_PENDING", desk.post("advisor", f"/handovers/{h['id']}/release"))
    assert (await desk.raw("advisor", "POST", f"/handovers/{h['id']}/release", {"exception_reason": "Pays tomorrow"})).status_code == 403
    done = await desk.post("manager", f"/handovers/{h['id']}/release", {"exception_reason": "Regular customer, pays tomorrow"})
    again = await desk.post("manager", f"/handovers/{h['id']}/release", {"exception_reason": "Regular customer, pays tomorrow"})
    assert done["status"] == again["status"] == "released" and done["approved_by"]
    async with AsyncSessionLocal() as db:
        n = (await db.execute(select(func.count(KeyEvent.id)).where(KeyEvent.inspection_id == uuid.UUID(a["visit"]["id"]), KeyEvent.action == "return"))).scalar()
    assert n == 1


async def test_ac068_cleaning_up_spares_held_evidence(desk):
    async def visit_with_photo():
        car, v = await arrived(desk, photos="granted")
        p = await upload(desk, v)
        job = await desk.open_job(v)
        return p, job

    kept, job = await visit_with_photo()
    gone, _ = await visit_with_photo()
    await desk.post("inspector", "/incidents/open", {"job_id": job["id"], "zone": "roof", "description": "Scratch on the roof", "evidence_refs": [kept["id"]]})
    from datetime import timedelta

    done = await run_housekeeping(AsyncSessionLocal, desk.when("08:00") + timedelta(days=181))
    assert done["old_photos"] >= 1
    assert (await desk.get("inspector", f"/photos/{kept['id']}"))["status"] == "stored"
    assert (await desk.get("inspector", f"/photos/{gone['id']}"))["status"] == "deleted"


async def test_ac123_one_message_per_event(desk):
    a = await desk.ready("PK-WASH")
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(Message).where(Message.event_ref == f"ready:{a['job']['id']}"))).scalars().all()
    assert len(rows) == 1 and "ready for collection" in rows[0].body


# ---------------------------------------------------------------- stock
async def test_ac070_071_072_units_level_and_duplicates(desk):
    p = await product(desk, "UNIT", "1000", reorder="200")
    await delivery(desk, p, "2")
    assert await level(desk, p) == 2000
    await refuse("DUPLICATE_DELIVERY", delivery(desk, p, "2"))
    row = next(x for x in await desk.rows("stock", "/products", page_size=100) if x["id"] == p["id"])
    assert not row["low"]
    await desk.post("stock", "/movements/record", {"product_id": p["id"], "quantity": "1800", "reason": "waste", "note": "Leaking canister"})
    row = next(x for x in await desk.rows("stock", "/products", page_size=100) if x["id"] == p["id"])
    assert row["low"] and await level(desk, p) == 200
    await refuse("INSUFFICIENT_STOCK", desk.post("stock", "/movements/record", {"product_id": p["id"], "quantity": "201", "reason": "waste", "note": "Too much"}))


async def test_ac073_reversal_only_when_unused(desk):
    p = await product(desk, "BACK")
    full, part = await delivery(desk, p, "1", "D1"), await delivery(desk, p, "1", "D2")
    await refuse("SELF_APPROVAL", desk.post("stock", f"/receipts/{full['id']}/reverse", {"reason": "Wrong product"}))
    await desk.post("manager", f"/receipts/{part['id']}/reverse", {"reason": "Wrong product"})
    assert await level(desk, p) == 1000
    await desk.post("stock", "/movements/record", {"product_id": p["id"], "quantity": "1", "reason": "waste", "note": "Test"})
    await refuse("REVERSAL_NEEDS_REVIEW", desk.post("manager", f"/receipts/{full['id']}/reverse", {"reason": "Wrong product"}))
    assert any(t["kind"] == "receipt_reversal" for t in await desk.rows("manager", "/review-tasks", page_size=100))


async def test_ac074_075_078_standard_and_real_use(desk):
    p = await product(desk, "NORM", "1000")
    wash = await desk.id("/services", "WASH")
    for size, ml in (("SUV", "100"), ("SEDAN", "70")):
        s = await desk.post("stock", "/standards", {"product_id": p["id"], "service_id": wash, "class_code": size, "expected": ml})
        await desk.post("stock", f"/standards/{s['id']}/publish")
    await delivery(desk, p, "1")
    _, v = await arrived(desk)
    stage = (await desk.open_job(v))["stages"][0]
    assert await level(desk, p) == 1000  # a plan takes nothing out
    await desk.post("lead", f"/stages/{stage['id']}/start")
    await desk.post("stock", "/movements/record", {"product_id": p["id"], "stage_id": stage["id"], "quantity": "140", "reason": "consumption"})
    use = next(m for m in (await desk.get("lead", f"/stages/{stage['id']}"))["materials"] if m["product_id"] == p["id"])
    assert (use["expected"], use["actual"], use["variance"]) == (100, 140, 40)
    for s in await desk.rows("stock", "/standards", page_size=100):
        if s["product_id"] == p["id"]:
            await desk.post("stock", f"/standards/{s['id']}/retire", {"reason": "End of the test"})


async def test_ac076_one_operation_books_once(desk):
    p = await product(desk, "ONCE")
    await delivery(desk, p, "2")
    _, v = await arrived(desk)
    stage = (await desk.open_job(v))["stages"][0]
    await desk.post("lead", f"/stages/{stage['id']}/start")
    body = {"product_id": p["id"], "stage_id": stage["id"], "quantity": "120", "reason": "consumption", "operation_key": f"wash-{stage['id']}"}
    await desk.post("stock", "/movements/record", body)
    await desk.post("stock", "/movements/record", body)
    assert await level(desk, p) == 1880


async def test_every_job_has_one_bill_at_most(desk):
    async with AsyncSessionLocal() as db:
        assert (await db.execute(select(Invoice.job_id).where(Invoice.status != "voided").group_by(Invoice.job_id).having(func.count() > 1))).first() is None
