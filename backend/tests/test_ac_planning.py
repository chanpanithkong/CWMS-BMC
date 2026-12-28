"""M03 Services and pricing, M04 Bays, M05 Bookings: AC-017 … AC-042."""

from sqlalchemy import func, select, update

from app.core.database import AsyncSessionLocal
from app.models.operations import Allocation, Booking, Reminder
from app.models.people import Message
from app.models.platform import ReviewTask
from app.services.housekeeping import run_housekeeping
from tests.conftest import refuse

CHECK = [{"key": "clean", "label": "Clean"}]


async def service(d, code, minutes=30, bay="wash", publish=True, **more):
    s = await d.post("manager", "/services", {"code": code, "name_en": code.title(), "name_km": "សេវា", "category": "Test", "duration_min": minutes, "bay_type": bay, "checklist": CHECK, **more})
    return await d.post("manager", f"/services/{s['id']}/publish") if publish else s


async def rate(d, price, publish=True, start="2026-01-01T00:00:00+07:00", **item):
    r = await d.post("manager", "/rates", {"class_code": "SUV", "price": price, "starts_at": start, **item})
    return await d.post("manager", f"/rates/{r['id']}/publish") if publish else r


async def book(d, car, start, items):
    b = await d.post("advisor", "/bookings", {"customer_id": car["customer_id"], "vehicle_id": car["vehicle_id"], "requested_at": d.when(start).isoformat(), "items": items})
    return b


async def test_ac017_new_duration_leaves_bookings_alone(desk):
    s = await service(desk, "T17")
    b = await book(desk, await desk.customer(), "10:00", [{"service_id": s["id"]}])
    s = await desk.do("manager", "PATCH", f"/services/{s['id']}", {"row_version": s["row_version"], "duration_min": 50})
    s = await desk.post("manager", f"/services/{s['id']}/publish") if s["status"] == "draft" else s
    assert s["revision"] == 2 and s["duration_min"] == 50
    assert (await desk.get("advisor", f"/bookings/{b['id']}"))["scope"]["stages"][0]["duration_min"] == 30


async def test_ac018_retired_service_takes_no_new_bookings(desk):
    s = await service(desk, "T18")
    car = await desk.customer()
    b = await book(desk, car, "10:00", [{"service_id": s["id"]}])
    await desk.post("manager", f"/services/{s['id']}/retire", {"reason": "No longer offered"})
    await refuse("NOT_FOR_SALE", book(desk, await desk.customer(), "11:00", [{"service_id": s["id"]}]))
    assert (await desk.post("advisor", f"/bookings/{b['id']}/confirm"))["status"] == "confirmed"


async def test_ac019_and_ac020_package_stages_and_no_double_charge(desk):
    car = await desk.customer()
    visit = await desk.intake(car, await desk.arrive(car), "PK-FULL", "INTERIOR")
    e = visit["estimate"]
    assert [s["bay_type"] for s in e["stages"]] == ["wash", "interior", "finishing"]
    assert len(e["lines"]) == 1 and float(e["total"]) == 32
    job = await desk.open_job(visit)
    assert [s["sequence_no"] for s in job["stages"]] == [1, 2, 3]


async def test_ac021_exactly_one_price(desk):
    q = await desk.post("advisor", "/rates/quote", {"class_code": "SUV", "items": await desk.items("PK-WASH")})
    assert float(q["total"]) == 18
    s = await service(desk, "T21")
    await refuse("NO_PRICE", desk.post("advisor", "/rates/quote", {"class_code": "SUV", "items": [{"service_id": s["id"]}]}))


async def test_ac022_overlapping_prices(desk):
    s = await service(desk, "T22")
    await rate(desk, "10", service_id=s["id"])
    second = await rate(desk, "11", publish=False, service_id=s["id"])
    await refuse("RATE_OVERLAP", desk.post("manager", f"/rates/{second['id']}/publish"))


async def test_ac023_discount_only_on_eligible_lines(desk):
    q = await desk.post("advisor", "/rates/quote", {"class_code": "SUV", "items": await desk.items("PK-WASH", "INTERIOR"), "promotion_codes": ["WELCOME10"]})
    assert (float(q["gross"]), float(q["discount"]), float(q["total"])) == (30, 3, 27)
    assert [float(x["discount"]) for x in q["lines"]] == [1.8, 1.2]
    q = await desk.post("advisor", "/rates/quote", {"class_code": "SUV", "items": await desk.items("PK-WASH", "PETHAIR"), "promotion_codes": ["WELCOME10"]})
    assert float(q["discount"]) == 1.8


async def test_ac024_offers_that_do_not_fit_together(desk):
    p = await desk.post("manager", "/promotions", {"code": f"X{desk.day:%m%d}", "starts_at": "2026-01-01T00:00:00Z", "ends_at": "2028-01-01T00:00:00Z", "percent": "5"})
    await desk.post("manager", f"/promotions/{p['id']}/activate")
    await refuse("PROMOTION_CONFLICT", desk.post("advisor", "/rates/quote", {"class_code": "SUV", "items": await desk.items("PK-WASH"), "promotion_codes": ["WELCOME10", p["code"]]}))


async def test_ac025_bay_has_to_fit(desk):
    out = await desk.post("advisor", "/bookings/availability", {"class_code": "SUV", "items": await desk.items("WASH"), "day": desk.day.isoformat()})
    assert out and {s["bay"] if "bay" in s else s["bay_code"] for x in out for s in x["stages"]} <= {"W1", "W2"}
    big = await desk.post("advisor", "/bookings/availability", {"class_code": "VAN", "items": await desk.items("WASH"), "day": desk.day.isoformat()})
    assert {s.get("bay") or s.get("bay_code") for x in big for s in x["stages"]} == {"W1"}


async def test_ac026_blocking_a_bay_shows_who_is_affected(desk):
    code = f"X{desk.day:%m%d}"
    s = await service(desk, f"T26{desk.day:%d}", bay="coating")
    bay = await desk.id("/bays", "C1")
    for t in ("09:00", "11:00"):
        b = await book(desk, await desk.customer(), t, [{"service_id": s["id"]}])
        await desk.post("advisor", f"/bookings/{b['id']}/confirm")
    async with AsyncSessionLocal() as db:
        before = (await db.execute(select(func.count(ReviewTask.id)).where(ReviewTask.kind == "affected_allocation"))).scalar()
    await desk.post("manager", f"/bays/{bay}/block", {"reason": f"Water pipe broken {code}"})
    async with AsyncSessionLocal() as db:
        after = (await db.execute(select(func.count(ReviewTask.id)).where(ReviewTask.kind == "affected_allocation"))).scalar()
    assert after - before == 2
    await desk.post("manager", f"/bays/{bay}/activate")


async def test_ac027_cleaning_blocks_the_bay(desk):
    bay = await desk.id("/bays", "W1")

    async def take(a, b):
        return await desk.post("manager", "/allocations", {"bay_id": bay, "starts_at": desk.when(a).isoformat(), "ends_at": desk.when(b).isoformat(), "buffer_min": 10})

    await take("09:00", "09:30")
    await refuse("RESOURCE_BUSY", take("09:35", "10:00"))
    await take("09:40", "10:00")  # half open: it may begin when the cleaning ends


async def test_ac028_and_ac035_expired_hold(desk):
    desk.at("08:00")
    b = await book(desk, await desk.customer(), "09:00", await desk.items("POLISH"))
    await refuse("RESOURCE_BUSY", book(desk, await desk.customer(), "09:00", await desk.items("POLISH")))
    desk.at("08:16")
    out = await refuse("HOLD_EXPIRED", desk.post("advisor", f"/bookings/{b['id']}/confirm"))
    assert out.body["error"]["details"]["alternatives"]
    assert (await desk.get("advisor", f"/bookings/{b['id']}"))["status"] == "expired"
    await book(desk, await desk.customer(), "09:00", await desk.items("POLISH"))


async def test_ac029_and_ac030_equipment(desk):
    s = await service(desk, f"T29{desk.day:%m%d}", equipment_kind="extractor", bay="interior")
    item = [{"service_id": s["id"]}]
    await book(desk, await desk.customer(), "10:00", item)
    await refuse("RESOURCE_BUSY", book(desk, await desk.customer(), "10:15", item))  # two interior bays, one extractor
    machine = await desk.id("/equipment", "EXT-01")
    await desk.post("manager", f"/equipment/{machine}/withdraw", {"reason": "The motor is broken"})
    await refuse("RESOURCE_BUSY", book(desk, await desk.customer(), "14:00", item))
    from app.models.operations import Equipment

    async with AsyncSessionLocal() as db:
        await db.execute(update(Equipment).values(available=True))
        await db.commit()


async def test_ac031_and_ac032_outage(desk):
    bay = await desk.id("/bays", "F1")
    before = next(x for x in (await use(desk)) if x["bay"] == "F1")["capacity_min"]
    o = await desk.post("manager", "/outages/open", {"bay_id": bay, "start_at": desk.when("11:00").isoformat(), "end_at": desk.when("12:00").isoformat(), "reason": "Light is broken"})
    desk.at("11:30")
    assert before - next(x for x in (await use(desk)) if x["bay"] == "F1")["capacity_min"] >= 60
    desk.at("13:00")  # the planned end is over, but nobody has cleared it
    s = await service(desk, f"T32{desk.day:%m%d}", bay="finishing")
    await refuse("RESOURCE_BUSY", book(desk, await desk.customer(), "14:00", [{"service_id": s["id"]}]))
    done = await desk.post("manager", f"/outages/{o['id']}/close", {"reason": "New lamp installed"})
    assert done["cleared_by"]
    await book(desk, await desk.customer(), "14:00", [{"service_id": s["id"]}])


async def use(d):
    out = await d.get("manager", "/bays/utilisation", day=d.day.isoformat())
    return out["bays"] if isinstance(out, dict) else out


async def test_ac033_work_and_cleaning_are_counted_apart(desk):
    await desk.ready("PK-WASH")
    desk.at("12:00")
    w1 = next(x for x in await use(desk) if x["occupied_min"])
    assert (w1["occupied_min"], w1["cleanup_min"]) == (30, 10)


async def test_ac034_all_stages_or_none(desk):
    bay = [await desk.id("/bays", c) for c in ("D1", "D2")]
    for b in bay:
        await desk.post("manager", "/allocations", {"bay_id": b, "starts_at": desk.when("09:00").isoformat(), "ends_at": desk.when("17:59").isoformat()})
    car = await desk.customer()
    async with AsyncSessionLocal() as db:
        before = [(await db.execute(select(func.count(m.id)))).scalar() for m in (Booking, Allocation)]
    await refuse("RESOURCE_BUSY", book(desk, car, "09:00", await desk.items("PK-WASH", "INTERIOR")))
    async with AsyncSessionLocal() as db:
        assert before == [(await db.execute(select(func.count(m.id)))).scalar() for m in (Booking, Allocation)]


async def test_ac036_and_ac037_ticket(desk):
    car = await desk.customer("Secret Person", plate="2X-5555")
    b = await desk.book(car, "10:00", "PK-WASH")
    desk.at("09:50")
    a, again = await desk.arrive(car, b), await desk.arrive(car, b)
    assert a["id"] == again["id"]
    screen = (await desk.raw(None, "GET", "/public/queue/PP01")).json()["data"]
    assert a["token"] in screen["waiting"] and not {"Secret", "2X-5555", "2X5555"} & set(str(screen).split("'"))
    await desk.post("advisor", f"/tickets/{a['id']}/call", {"counter": "1"})
    assert (await desk.raw(None, "GET", "/public/queue/PP01")).json()["data"]["called"][0] == {"token": a["token"], "counter": "1"}


async def wait(d, start, end, *codes):
    car = await d.customer()
    return await d.post("advisor", "/waitlist", {"customer_id": car["customer_id"], "vehicle_id": car["vehicle_id"], "earliest": d.when(start).isoformat(), "latest": d.when(end).isoformat(), "items": await d.items(*codes)})


async def test_ac038_offer_only_what_fits_all_stages(desk):
    for c in ("D1", "D2"):
        await desk.post("manager", "/allocations", {"bay_id": await desk.id("/bays", c), "starts_at": desk.when("09:00").isoformat(), "ends_at": desk.when("17:59").isoformat()})
    full = await wait(desk, "09:00", "10:00", "PK-WASH", "INTERIOR")
    await refuse("RESOURCE_BUSY", desk.post("advisor", f"/waitlist/{full['id']}/offer"))
    wash = await wait(desk, "09:00", "10:00", "PK-WASH")
    assert (await desk.post("advisor", f"/waitlist/{wash['id']}/offer"))["status"] == "offered"


async def test_ac039_old_offer_takes_nothing_away(desk):
    w = await wait(desk, "09:00", "09:10", "POLISH")
    await desk.post("advisor", f"/waitlist/{w['id']}/offer")
    b = await book(desk, await desk.customer(), "09:00", await desk.items("POLISH"))
    await desk.post("advisor", f"/bookings/{b['id']}/confirm")
    await refuse("RESOURCE_BUSY", desk.post("advisor", f"/waitlist/{w['id']}/accept"))
    desk.at("08:20")
    await refuse("OFFER_EXPIRED", desk.post("advisor", f"/waitlist/{w['id']}/accept"))
    assert (await desk.get("advisor", f"/bookings/{b['id']}"))["status"] == "confirmed"


async def test_ac040_reminder_follows_the_latest_time(desk):
    b = await desk.book(await desk.customer(), "13:00", "PK-WASH")
    await desk.post("advisor", f"/bookings/{b['id']}/reschedule", {"requested_at": desk.when("14:00").isoformat()})
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(Reminder).where(Reminder.booking_id == __import__("uuid").UUID(b["id"])).order_by(Reminder.revision))).scalars().all()
    assert [(r.status, r.revision) for r in rows] == [("suppressed", 1), ("scheduled", 2)]
    assert rows[1].scheduled_at == desk.when("12:00")
    await run_housekeeping(AsyncSessionLocal, desk.when("12:01"))
    async with AsyncSessionLocal() as db:
        sent = (await db.execute(select(Message).where(Message.event_ref.like(f"reminder:{b['id']}:%")))).scalars().all()
    assert [m.event_ref[-1] for m in sent] == ["2"] and "14:00" in sent[0].body
    await run_housekeeping(AsyncSessionLocal, desk.when("12:02"))


async def test_ac041_no_reminder_for_a_cancelled_booking(desk):
    b = await desk.book(await desk.customer(), "13:00", "PK-WASH")
    await desk.post("advisor", f"/bookings/{b['id']}/cancel", {"reason": "The customer is ill"})
    await run_housekeeping(AsyncSessionLocal, desk.when("12:30"))
    async with AsyncSessionLocal() as db:
        assert (await db.execute(select(func.count(Message.id)).where(Message.event_ref.like(f"reminder:{b['id']}:%")))).scalar() == 0


async def test_ac042_deposit_of_a_missed_visit_waits_for_a_decision(desk):
    b = await desk.book(await desk.customer(), "09:00", "PK-WASH", deposit="5")
    desk.at("09:10")
    await refuse("TOO_EARLY", desk.post("advisor", f"/bookings/{b['id']}/cancel", {"reason": "Nobody came", "outcome": "missed"}))
    desk.at("09:25")
    out = await desk.post("advisor", f"/bookings/{b['id']}/cancel", {"reason": "Nobody came", "outcome": "missed"})
    assert (out["status"], out["deposit_decision"]) == ("missed", "review")
    assert (await desk.get("cashier", f"/payments/{b['deposit']['id']}"))["status"] == "verified"
    assert any(t["ref_id"] == b["id"] for t in await desk.rows("manager", "/review-tasks", status="open", page_size=100))


async def test_no_vehicle_has_two_overlapping_claims_of_one_bay(desk):
    """NFR-28 over everything the other tests have written."""
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(Allocation).where(Allocation.status == "confirmed").order_by(Allocation.bay_id, Allocation.starts_at))).scalars().all()
    for a, b in zip(rows, rows[1:]):
        assert a.bay_id != b.bay_id or a.blocked_until <= b.starts_at
