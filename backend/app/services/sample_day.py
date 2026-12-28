"""One believable day, worked through the same endpoints the people use. Test systems only.

    python -m app.services.sample_day            # today
    python -m app.services.sample_day 2026-12-14 # the day of SRS Appendix I
"""
import asyncio
from datetime import date, datetime, time, timedelta, timezone
from itertools import count
import sys
from typing import Any, Optional
import uuid
from zoneinfo import ZoneInfo

from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.core import context
from app.core.config import get_settings

ZONE = ZoneInfo("Asia/Phnom_Penh")
_plates = count(1001)


class Refused(Exception):
    def __init__(self, status: int, body: Any):
        error = body.get("error", {}) if isinstance(body, dict) else {}
        self.status, self.code, self.body = status, error.get("code"), body
        super().__init__(f"{status} {body}")


class Desk:
    """People at work on one day. `at("09:00")` moves the clock."""

    def __init__(self, client: AsyncClient, day: date):
        self.client, self.day, self.tokens, self.ids = client, day, {}, {}
        self.headers: dict[str, str] = {}
        self.at("08:00")

    # ---------------------------------------------------------------- clock and people
    def when(self, hhmm: str, days: int = 0) -> datetime:
        return datetime.combine(self.day + timedelta(days=days), time.fromisoformat(hhmm), ZONE).astimezone(timezone.utc)

    def at(self, hhmm: str, days: int = 0) -> "Desk":
        now = self.when(hhmm, days)
        context.clock = lambda: now
        return self

    @staticmethod
    def real_time() -> None:
        context.clock = lambda: datetime.now(timezone.utc)

    async def token(self, user: str) -> str:
        if user not in self.tokens:
            from app.services.seed import SEED_USERS

            password = next(u[1] for u in SEED_USERS if u[0] == user)
            r = await self.client.post("/api/v1/auth/login", json={"username": user, "password": password})
            self.tokens[user] = r.json()["data"]["access_token"]
        return self.tokens[user]

    async def raw(self, user: Optional[str], method: str, path: str, body: Any = None, key: Optional[str] = None, **more: Any):
        headers = {**self.headers, "Idempotency-Key": key or uuid.uuid4().hex, **more.pop("headers", {})}
        if user:
            headers["Authorization"] = f"Bearer {await self.token(user)}"
        if body is not None:
            more["json"] = body
        return await self.client.request(method, f"/api/v1{path}", headers=headers, **more)

    async def do(self, user: str, method: str, path: str, body: Any = None, **more: Any) -> Any:
        r = await self.raw(user, method, path, body, **more)
        if r.status_code >= 400:
            raise Refused(r.status_code, r.json())
        return r.json()["data"]

    async def get(self, user: str, path: str, **params: Any) -> Any:
        return await self.do(user, "GET", path, params=params)

    async def rows(self, user: str, path: str, **params: Any) -> list[dict[str, Any]]:
        out = await self.get(user, path, **params)
        return out["items"] if isinstance(out, dict) and "items" in out else out

    async def post(self, user: str, path: str, body: Any = None, **more: Any) -> Any:
        return await self.do(user, "POST", path, body or {}, **more)

    async def id(self, path: str, code: str, user: str = "manager") -> str:
        """The id of a master record by its code."""
        if (path, code) not in self.ids:
            for r in await self.rows(user, path, page_size=100):
                for k in ("code", "sku", "asset_tag", "device_ref", "username"):
                    if r.get(k):
                        self.ids[(path, r[k])] = r["id"]
        return self.ids[(path, code)]

    async def user_id(self, name: str) -> str:
        return (await self.get(name, "/auth/me"))["id"]

    async def items(self, *codes: str) -> list[dict[str, str]]:
        return [{"package_id": await self.id("/packages", c)} if c.startswith("PK-") else {"service_id": await self.id("/services", c)} for c in codes]

    # ---------------------------------------------------------------- the steps of a visit
    async def customer(self, name: str = "Chan Lina", phone: Optional[str] = None, **car: Any) -> dict[str, Any]:
        """A customer with a vehicle. Service messages are allowed."""
        who = await self.post("advisor", "/customers/register", {"name": name, "phone": phone or f"012{next(_plates) + 600000}", "preferred_language": "en"})
        what = {"registration_region": "Phnom Penh", "plate": f"2A-{next(_plates)}", "make": "Toyota", "model": "Highlander", "colour": "Silver", "class_code": "SUV", **car}
        vehicle = await self.post("advisor", "/vehicles/register", {**what, "customer_id": who["id"]})
        await self.post("advisor", "/consents/record", {"customer_id": who["id"], "purpose": "service_updates", "channel": "in_person", "decision": "granted"})
        return {"customer_id": who["id"], "vehicle_id": vehicle["id"], "name": name}

    async def book(self, car: dict[str, Any], hhmm: str, *codes: str, days: int = 0, deposit: Optional[str] = None) -> dict[str, Any]:
        b = await self.post("advisor", "/bookings", {"customer_id": car["customer_id"], "vehicle_id": car["vehicle_id"], "requested_at": self.when(hhmm, days).isoformat(), "items": await self.items(*codes)})
        b = await self.post("advisor", f"/bookings/{b['id']}/reserve")
        b = await self.post("advisor", f"/bookings/{b['id']}/confirm")
        if deposit:
            b["deposit"] = await self.electronic("qr", deposit, booking_id=b["id"])
        return b

    async def electronic(self, method: str, amount: str, **target: Any) -> dict[str, Any]:
        """QR, card or bank: finance sees it on the bank statement."""
        p = await self.post("cashier", "/payments", {"method": method, "amount": amount, "reference": f"TX{uuid.uuid4().hex[:10]}", **target})
        await self.post("cashier", f"/payments/{p['id']}/submit")
        return await self.post("finance", f"/payments/{p['id']}/verify", {"confirmation": "Seen on the bank statement"})

    async def shift(self, opening: str = "50") -> dict[str, Any]:
        for s in await self.rows("cashier", "/shifts", status="open"):
            return s
        return await self.post("cashier", "/shifts/open", {"terminal_id": (await self.terminals())[0]["id"], "opening": opening})

    async def terminals(self, user: str = "cashier", branch: str = "PP01") -> list[dict[str, Any]]:
        branches = {b["code"]: b["id"] for b in await self.rows(user, "/settings/branches")}
        return await self.get(user, f"/terminals/options/{branches[branch]}")

    async def cash(self, invoice_id: str, amount: str, currency: str = "USD") -> dict[str, Any]:
        await self.shift()
        p = await self.post("cashier", "/payments", {"method": "cash", "amount": amount, "currency": currency, "invoice_id": invoice_id})
        for step in ("submit", "verify", "apply"):
            p = await self.post("cashier", f"/payments/{p['id']}/{step}")
        return p

    async def arrive(self, car: dict[str, Any], booking: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return await self.post("advisor", "/tickets/register", {"booking_id": booking["id"]} if booking else {"customer_id": car["customer_id"], "vehicle_id": car["vehicle_id"]})

    async def intake(self, car: dict[str, Any], ticket: dict[str, Any], *codes: str, tag: Optional[str] = None, promotions: tuple[str, ...] = (), marks: Any = None, photos: str = "declined", accept: bool = True) -> dict[str, Any]:
        """Condition, signature, key and accepted estimate."""
        visit = await self.post("advisor", "/inspections/record", {"ticket_id": ticket["id"], "vehicle_id": car["vehicle_id"], "condition_map": marks or {"left_front_door": [{"kind": "scratch", "note": "5 cm below the handle"}]},
                                                                  "belongings": ["Umbrella"], "photo_decision": photos})
        await self.post("advisor", f"/inspections/{visit['id']}/acknowledge", {"acknowledged_by": car["name"]})
        await self.post("advisor", "/key-events/record", {"inspection_id": visit["id"], "action": "checkin", "tag": tag or f"K{next(_plates)}", "recipient_ref": "Key board"})
        body = {"inspection_id": visit["id"], "promotion_codes": list(promotions)}
        if codes:
            body["items"] = await self.items(*codes)
        visit["estimate"] = e = await self.post("advisor", "/estimates", body)
        if accept:
            visit["estimate"] = await self.accept(e, car["name"])
        return visit

    async def accept(self, e: dict[str, Any], name: str) -> dict[str, Any]:
        e = await self.post("advisor", f"/estimates/{e['id']}/submit")
        return await self.post("advisor", f"/estimates/{e['id']}/accept", {"revision": e["revision"], "total": e["total"], "accepted_by": name, "evidence_ref": "Signature on the tablet"})

    async def open_job(self, visit: dict[str, Any], start: bool = True) -> dict[str, Any]:
        job = await self.post("lead", "/jobs/open", {"inspection_id": visit["id"]})
        if start:
            job = await self.post("lead", f"/jobs/{job['id']}/start")
        return await self.job(job["id"])

    async def job(self, job_id: str) -> dict[str, Any]:
        job = await self.get("lead", f"/jobs/{job_id}")
        job["stages"] = sorted(job["stages"], key=lambda s: s["sequence_no"])
        return job

    async def roster(self, user: str, start: str = "07:30", end: str = "18:00", publish: bool = True) -> dict[str, Any]:
        me = await self.user_id(user)
        for r in await self.rows("lead", "/rosters", page_size=100):
            if r["user_id"] == me and r["status"] == "published" and datetime.fromisoformat(r["starts_at"]) == self.when(start):
                return r
        skills = next(p["skills"] for p in await self.get("lead", "/rosters/staff") if p["id"] == me)
        r = await self.post("lead", "/rosters", {"user_id": me, "starts_at": self.when(start).isoformat(), "ends_at": self.when(end).isoformat(), "skills": skills})
        return await self.post("lead", f"/rosters/{r['id']}/publish") if publish else r

    async def assign(self, user: str, stage: dict[str, Any], start: Optional[str] = None, end: Optional[str] = None, share: str = "100", **more: Any) -> dict[str, Any]:
        duty = await self.roster(user)
        body = {"roster_id": duty["id"], "stage_id": stage["id"], "share": share, **more}
        if start and end:
            body |= {"starts_at": self.when(start).isoformat(), "ends_at": self.when(end).isoformat()}
        a = await self.post("lead", "/assignments", body)
        return await self.post("lead", f"/assignments/{a['id']}/assign")

    async def finish(self, stage: dict[str, Any], who: str = "lead") -> dict[str, Any]:
        full = await self.get(who, f"/stages/{stage['id']}")
        return await self.post(who, f"/stages/{stage['id']}/complete", {"checklist": [{"key": c["key"], "done": True} for c in full["checklist"]]})

    async def run(self, stage: dict[str, Any], start: str, end: str, who: str = "lead") -> dict[str, Any]:
        self.at(start)
        await self.post(who, f"/stages/{stage['id']}/start")
        self.at(end)
        return await self.finish(stage, who)

    async def check(self, job_id: str, failed: tuple[str, ...] = (), user: str = "inspector") -> dict[str, Any]:
        points = await self.get(user, f"/checks/template/{job_id}")
        return await self.post(user, "/checks/record", {"job_id": job_id, "results": [{"key": p["key"], "passed": p["key"] not in failed} for p in points]})

    async def approve(self, job_id: str) -> dict[str, Any]:
        await self.post("lead", f"/jobs/{job_id}/complete")
        c = await self.check(job_id)
        return await self.post("inspector", f"/checks/{c['id']}/approve")

    async def bill(self, job_id: str, issue: bool = True) -> dict[str, Any]:
        i = await self.post("cashier", "/invoices", {"job_id": job_id})
        return await self.post("cashier", f"/invoices/{i['id']}/issue") if issue else i

    async def collect(self, job: dict[str, Any], name: str) -> dict[str, Any]:
        h = await self.verified(job, name)
        return await self.post("advisor", f"/handovers/{h['id']}/release")

    async def verified(self, job: dict[str, Any], name: str) -> dict[str, Any]:
        h = (await self.rows("advisor", "/handovers", search=job["doc_no"]))[0]
        return await self.post("advisor", f"/handovers/{h['id']}/verify", {"verification_ref": "Collection ticket shown", "collector_ref": name})

    async def ready(self, *codes: str, promotions: tuple[str, ...] = (), start: str = "09:00", booking: bool = False, workers: bool = False, name: str = "Chan Lina") -> dict[str, Any]:
        """A walk-in whose work is finished and approved."""
        self.at(start)
        car = await self.customer(name)
        visit = await self.intake(car, await self.arrive(car), *codes, promotions=promotions)
        job = await self.open_job(visit)
        clock = self.when(start)
        for s in job["stages"]:
            begin, end = clock, clock + timedelta(minutes=s["planned_min"])
            if workers:
                await self.assign("tech1" if s["snapshot"]["bay_type"] == "wash" else "tech2", s, *(x.astimezone(ZONE).strftime("%H:%M") for x in (begin, end)))
            await self.run(s, *(x.astimezone(ZONE).strftime("%H:%M") for x in (begin, end)))
            clock = end + timedelta(minutes=s["snapshot"].get("wait_min") or 0)
        self.at(clock.astimezone(ZONE).strftime("%H:%M"))
        await self.approve(job["id"])
        return {"car": car, "visit": visit, "job": await self.job(job["id"])}

    async def deliver(self, sku: str, packs: str, batch: str, cost: str = "14.00") -> dict[str, Any]:
        r = await self.post("stock", "/receipts", {"product_id": await self.id("/products", sku, "stock"), "supplier_ref": "Angkor Car Care", "delivery_ref": f"D-{batch}", "pack_count": packs, "batch": batch, "unit_cost": cost})
        return await self.post("stock", f"/receipts/{r['id']}/post")


async def write_day(d: Desk) -> None:
    """Appendix I and what else happens on such a day, until a quarter to eleven."""
    tag = d.day.strftime("%y%m%d")
    d.at("16:00", -1)
    lina = await d.customer("Chan Lina")
    dara = await d.customer("Sok Dara", make="Lexus", model="RX 350", colour="White")
    booked = await d.book(lina, "09:00", "PK-WASH", "INTERIOR", days=0, deposit="5")
    later = await d.customer("Heng Sophal", make="Ford", model="Ranger", colour="Blue", class_code="PICKUP")
    await d.book(later, "13:00", "PK-SHINE")
    d.at("07:45")
    for sku, cost in (("SHAMPOO", "14.00"), ("INTCLEAN", "9.50"), ("TYRESHINE", "11.00"), ("COMPOUND", "28.00"), ("CERAMIC", "42.00"), ("TOWEL", "12.00")):
        await d.deliver(sku, "4" if sku == "CERAMIC" else "1", f"{sku[:3]}-{tag}", cost)
    for who in ("tech1", "tech2"):
        await d.roster(who)
    await d.shift()

    d.at("08:50")
    visit = await d.intake(lina, await d.arrive(lina, booked), promotions=("WELCOME10",))
    job = await d.open_job(visit)
    wash, inside = job["stages"]
    await d.assign("tech1", wash, "09:00", "09:30")
    await d.assign("tech2", inside, "09:30", "10:15")
    d.at("09:00")
    await d.post("tech1", f"/stages/{wash['id']}/start")
    clocked = (await d.rows("tech1", "/time-entries", status="ready"))[0]
    await d.post("tech1", f"/time-entries/{clocked['id']}/start")
    d.at("09:10")
    other = await d.intake(dara, await d.arrive(dara), "PK-FULL")
    second = await d.open_job(other)
    await d.post("lead", f"/stages/{second['stages'][0]['id']}/start")
    d.at("09:30")
    shampoo = await d.id("/products", "SHAMPOO", "stock")
    await d.post("tech1", "/movements/record", {"product_id": shampoo, "stage_id": wash["id"], "quantity": "120", "reason": "consumption"})
    await d.post("tech1", f"/time-entries/{clocked['id']}/stop")
    await d.finish(wash, "tech1")
    await d.post("tech2", f"/stages/{inside['id']}/start")
    d.at("09:40")
    await d.finish(second["stages"][0])
    await d.post("lead", f"/stages/{second['stages'][1]['id']}/start")
    d.at("10:15")
    await d.finish(inside, "tech2")
    await d.approve(job["id"])
    d.at("10:20")
    invoice = await d.bill(job["id"])
    await d.post("cashier", f"/payments/{booked['deposit']['id']}/apply", {"invoice_id": invoice["id"]})
    await d.cash(invoice["id"], "10")
    qr = await d.electronic("qr", "12", invoice_id=invoice["id"])
    await d.post("cashier", f"/payments/{qr['id']}/apply")
    await d.post("cashier", "/documents/generate", {"invoice_id": invoice["id"]})
    await d.post("lead", "/incentives", {"invoice_id": invoice["id"]})
    d.at("10:30")
    await d.collect(job, "Chan Lina")
    d.at("10:35")
    for name, make, colour in (("Lim Pisey", "Honda", "Red"), ("Chhay Borey", "Mazda", "Grey")):
        await d.arrive(await d.customer(name, make=make, model="CR-V", colour=colour))


async def main() -> None:
    from app.core.database import AsyncSessionLocal
    from app.main import app, lifespan
    from app.models.operations import Job

    if not get_settings().ALLOW_DEMO_LOGINS:
        sys.exit("Sample records are for test systems only (ALLOW_DEMO_LOGINS=true).")
    day = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(ZONE).date()
    async with lifespan(app):
        async with AsyncSessionLocal() as db:
            if (await db.execute(select(Job.id).limit(1))).scalar():
                sys.exit("There are jobs in this database already. Nothing was written.")
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://sample") as client:
            await write_day(Desk(client, day))
    print(f"Sample day {day} written.")


if __name__ == "__main__":
    asyncio.run(main())
