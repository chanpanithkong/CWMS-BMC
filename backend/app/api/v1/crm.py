"""M02 Customers and vehicles."""
from datetime import datetime
import re
from typing import Optional
import unicodedata
import uuid

from pydantic import Field, model_validator
from sqlalchemy import or_, select, update

from app.core.context import Ctx
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.crm import VEHICLE_CLASSES, Consent, Custodian, Customer, Vehicle
from app.models.people import Message
from app.services.common import next_document_number
from app.services.resource import Body, Edit, Reason, Resource, Version, dump, edits, must_be, vehicle_name

PHONE = r"^(\+855|0)[1-9][0-9]{7,8}$"
CLASS = "^(" + "|".join(VEHICLE_CLASSES) + ")$"
AUTHORITY = "^(owner|collector|contact)$"
PURPOSE = "^(intake_photo|service_updates|marketing)$"


def normalize_plate(plate: str) -> str:
    """LOC-04: one spelling for the search. Zeroes at the front and Khmer letters stay."""
    return re.sub(r"[\s\-·.]+", "", unicodedata.normalize("NFKC", plate)).upper()


# ------------------------------------------------------------------------------------------------ customers
class CustomerIn(Body):
    name: Optional[str] = Field(None, max_length=150)
    phone: Optional[str] = Field(None, pattern=PHONE)
    preferred_language: str = Field("km", pattern="^(en|km)$")
    contact_token: Optional[str] = Field(None, max_length=60)


class Merge(Version):
    target_id: uuid.UUID
    review_note: str = Field(..., min_length=5, max_length=300)


async def _vehicles(ctx: Ctx, row: Customer, out: dict) -> None:
    pairs = (await ctx.db.execute(select(Custodian, Vehicle).join(Vehicle, Vehicle.id == Custodian.vehicle_id).where(Custodian.customer_id == row.id, Custodian.status == "assigned"))).all()
    out["vehicles"] = [{"id": str(v.id), "label": vehicle_name(v), "class_code": v.class_code, "authority": c.authority} for c, v in pairs]


customers = Resource("customers", Customer, "Customer", "crm", search=("name", "phone", "contact_token"), detail=_vehicles)
customers.reads("API-CRM-001/002/005")


@customers.command("register", "API-CRM-004")
async def register_customer(ctx: Ctx, body: CustomerIn):
    """Register a customer. A guest needs no name and no phone (FR-009)."""
    values = body.model_dump()
    if not body.name:
        values["name"] = await next_document_number(ctx.db, "GUEST", with_year=False)
    row = await ctx.add(Customer(**values))
    await customers.log(ctx, "REGISTER", row, new={"name": row.name})
    out = await customers.show(ctx, row)
    # FR-010: the same phone does not make two people one. Staff see the others and decide.
    out["similar"] = [{"id": str(c.id), "name": c.name} for c in await ctx.all(
        select(Customer).where(Customer.phone == body.phone, Customer.id != row.id, Customer.status == "active").limit(5))] if body.phone else []
    return out


@customers.action("merge", "API-CRM-003")
async def merge_customer(ctx: Ctx, row: Customer, body: Merge):
    """Put a double profile together after a person compared both (FR-010)."""
    must_be(row, "active")
    target = await ctx.get(Customer, body.target_id, "Customer", lock=True)
    if target.id == row.id or target.status != "active":
        raise unprocessable("MERGE_INVALID", "Choose another active customer", "សូមជ្រើសរើសអតិថិជនសកម្មផ្សេងទៀត")
    have = {c.vehicle_id for c in await ctx.all(select(Custodian).where(Custodian.customer_id == target.id, Custodian.status == "assigned"))}
    for c in await ctx.all(select(Custodian).where(Custodian.customer_id == row.id, Custodian.status == "assigned")):
        c.status = "revoked"
        if c.vehicle_id not in have:
            await ctx.add(Custodian(vehicle_id=c.vehicle_id, customer_id=target.id, authority=c.authority, valid_until=c.valid_until, proof_ref=c.proof_ref, status="assigned"))
    return await customers.change(ctx, row, {"status": "merged", "merged_into_id": target.id}, "MERGE", body.review_note)


# ------------------------------------------------------------------------------------------------ vehicles
class VehicleIn(Body):
    registration_region: Optional[str] = Field(None, max_length=40)
    plate: Optional[str] = Field(None, max_length=40)
    make: str = Field(..., min_length=1, max_length=60)
    model: Optional[str] = Field(None, max_length=60)
    colour: str = Field(..., min_length=2, max_length=40)
    class_code: str = Field(..., pattern=CLASS)
    distinguishing: Optional[str] = Field(None, max_length=300)
    customer_id: Optional[uuid.UUID] = None
    authority: str = Field("owner", pattern=AUTHORITY)

    @model_validator(mode="after")
    def _identity(self):
        if self.plate and not self.registration_region:
            raise ValueError("Give the region of the plate")
        if not self.plate and not self.distinguishing:
            raise ValueError("Describe what makes this vehicle different when it has no plate")
        return self


class VerifyVehicle(Version):
    evidence: str = Field(..., min_length=3, max_length=200)
    registration_region: Optional[str] = Field(None, max_length=40)
    plate: Optional[str] = Field(None, max_length=40)


async def _contacts(ctx: Ctx, row: Vehicle, out: dict) -> None:
    pairs = (await ctx.db.execute(select(Custodian, Customer).join(Customer, Customer.id == Custodian.customer_id).where(Custodian.vehicle_id == row.id, Custodian.status == "assigned"))).all()
    out["custodians"] = [{"id": str(c.id), "customer_id": str(p.id), "name": p.name, "phone": p.phone, "authority": c.authority} for c, p in pairs]


async def _label(ctx: Ctx, rows, out) -> None:
    for v, o in zip(rows, out):
        o["label"] = vehicle_name(v)
        o["status"] = "verified" if v.verified_at else "unverified"


vehicles = Resource("vehicles", Vehicle, "Vehicle", "crm", search=("plate", "normalized_plate", "temporary_ref", "make", "colour"), detail=_contacts, extra=_label)
_matches = vehicles._matches
vehicles._matches = lambda q: or_(_matches(q), Vehicle.normalized_plate.like(f"%{normalize_plate(q)}%")) if normalize_plate(q) else _matches(q)  # "2a 1234" finds 2A-1234
vehicles.reads("API-CRM-006/007/010")


async def _unique(ctx: Ctx, region: str, plate: str, but: Optional[uuid.UUID] = None) -> str:
    normal = normalize_plate(plate)
    if not normal:
        raise unprocessable("PLATE_INVALID", "This plate has no letters or numbers")
    other = await ctx.one(select(Vehicle).where(Vehicle.registration_region == region, Vehicle.normalized_plate == normal))
    if other and other.id != but:
        raise conflict("DUPLICATE_VEHICLE", f"{plate} ({region}) is registered already", f"ស្លាកលេខ {plate} ({region}) បានចុះឈ្មោះរួចហើយ", {"vehicle_id": str(other.id)})
    return normal


async def make_custodian(ctx: Ctx, vehicle_id: uuid.UUID, customer_id: uuid.UUID, authority: str = "owner") -> None:
    if not await ctx.one(select(Custodian).where(Custodian.vehicle_id == vehicle_id, Custodian.customer_id == customer_id, Custodian.status == "assigned")):
        await ctx.add(Custodian(vehicle_id=vehicle_id, customer_id=customer_id, authority=authority, status="assigned"))


@vehicles.command("register", "API-CRM-009")
async def register_vehicle(ctx: Ctx, body: VehicleIn):
    """Register a vehicle. Without a plate it gets a visit reference and has to be verified by a person (FR-011, FR-012)."""
    values = body.model_dump(exclude={"customer_id", "authority"})
    if body.plate:
        values["normalized_plate"] = await _unique(ctx, body.registration_region, body.plate)
        values["verified_at"] = ctx.now
    else:
        values |= {"registration_region": None, "plate": None, "temporary_ref": await next_document_number(ctx.db, "VISIT", with_year=False)}
    row = await ctx.add(Vehicle(**values))
    if body.customer_id:
        if not await ctx.db.get(Customer, body.customer_id):
            raise not_found("Customer")
        await make_custodian(ctx, row.id, body.customer_id, body.authority)
    await vehicles.log(ctx, "REGISTER", row, new={k: v for k, v in values.items() if k != "verified_at"})
    return row


@vehicles.action("verify", "API-CRM-008")
async def verify_vehicle(ctx: Ctx, row: Vehicle, body: VerifyVehicle):
    """Confirm the identity by hand, and add the plate if there is one now."""
    values = {"verified_at": ctx.now}
    if body.plate:
        region = body.registration_region or row.registration_region
        if not region:
            raise unprocessable("REGION_REQUIRED", "Give the region of the plate", "សូមបញ្ជាក់តំបន់នៃស្លាកលេខ")
        values |= {"plate": body.plate, "registration_region": region, "normalized_plate": await _unique(ctx, region, body.plate, row.id)}
    return await vehicles.change(ctx, row, values, "VERIFY", body.evidence)


# ------------------------------------------------------------------------------------------------ custodians
class CustodianIn(Body):
    vehicle_id: uuid.UUID
    customer_id: uuid.UUID
    authority: str = Field(..., pattern=AUTHORITY)
    valid_until: Optional[datetime] = None
    proof_ref: Optional[str] = Field(None, max_length=200)


class CustodianEdit(Edit):
    authority: Optional[str] = Field(None, pattern=AUTHORITY)
    valid_until: Optional[datetime] = None
    proof_ref: Optional[str] = Field(None, max_length=200)


custodians = Resource("custodians", Custodian, "Custodian", "crm", search=("authority", "proof_ref"),
                      search_in={"vehicle_id": (Vehicle, ("plate", "normalized_plate", "temporary_ref")), "customer_id": (Customer, ("name", "phone"))})
custodians.reads("API-CRM-011/013/017")


@custodians.create("API-CRM-012")
async def create_custodian(ctx: Ctx, body: CustodianIn):
    """Name a person for a vehicle. A contact is informed; only an owner or a collector may take the vehicle (FR-013)."""
    if not await ctx.db.get(Vehicle, body.vehicle_id) or not await ctx.db.get(Customer, body.customer_id):
        raise not_found("Vehicle or customer")
    if await ctx.one(select(Custodian).where(Custodian.vehicle_id == body.vehicle_id, Custodian.customer_id == body.customer_id, Custodian.status != "revoked")):
        raise conflict("DUPLICATE_CUSTODIAN", "This person is on the list of this vehicle already", "បុគ្គលនេះមានក្នុងបញ្ជីរថយន្តនេះរួចហើយ")
    row = await ctx.add(Custodian(**body.model_dump()))
    await custodians.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@custodians.edit("API-CRM-014")
async def edit_custodian(ctx: Ctx, row: Custodian, body: CustodianEdit):
    """Change a prepared entry."""
    must_be(row, "draft")
    return await custodians.change(ctx, row, edits(body))


@custodians.action("assign", "API-CRM-015")
async def assign_custodian(ctx: Ctx, row: Custodian):
    """Give the right. A collector needs a proof."""
    must_be(row, "draft")
    if row.authority == "collector" and not row.proof_ref:
        raise unprocessable("PROOF_REQUIRED", "A collector needs a proof, such as a letter of the owner", "អ្នកមកយករថយន្តត្រូវមានភស្តុតាង")
    return await custodians.change(ctx, row, {"status": "assigned"}, "ASSIGN")


@custodians.action("revoke", "API-CRM-016")
async def revoke_custodian(ctx: Ctx, row: Custodian, body: Reason):
    """Take the right away. It is checked again when the vehicle is collected (FR-014)."""
    must_be(row, "draft", "assigned")
    return await custodians.change(ctx, row, {"status": "revoked"}, "REVOKE", body.reason)


# ------------------------------------------------------------------------------------------------ consents
class ConsentIn(Body):
    customer_id: uuid.UUID
    purpose: str = Field(..., pattern=PURPOSE)
    channel: str = Field("in_person", pattern="^(in_person|phone|sms|chat|email)$")
    decision: str = Field(..., pattern="^(granted|declined)$")
    evidence_ref: Optional[str] = Field(None, max_length=200)


consents = Resource("consents", Consent, "Consent", "crm", search=("purpose", "decision"), search_in={"customer_id": (Customer, ("name", "phone"))}, order="-at_time", dated="at_time")
consents.reads("API-CRM-018/019/022")


async def has_consent(ctx: Ctx, customer_id: uuid.UUID, purpose: str, channel: Optional[str] = None) -> bool:
    """The last decision counts, and only for exactly this purpose (FR-015, SEC-20)."""
    stmt = select(Consent).where(Consent.customer_id == customer_id, Consent.purpose == purpose).order_by(Consent.at_time.desc(), Consent.created_at.desc())
    last = await ctx.one(stmt.where(Consent.channel == channel) if channel else stmt)
    return bool(last and last.decision == "granted")


async def record_consent(ctx: Ctx, values: dict) -> Consent:
    row = await ctx.add(Consent(**values, at_time=ctx.now))
    await consents.log(ctx, "RECORD", row, new=dump(row, ("id", "created_at", "updated_at")))
    return row


@consents.command("record", "API-CRM-021")
async def record(ctx: Ctx, body: ConsentIn):
    """Write down what the customer decided for one purpose."""
    if not await ctx.db.get(Customer, body.customer_id):
        raise not_found("Customer")
    return await record_consent(ctx, body.model_dump())


@consents.action("withdraw", "API-CRM-020")
async def withdraw_consent(ctx: Ctx, row: Consent, body: Reason):
    """Withdraw. Messages that wait in the outbox for this purpose are stopped at once (FR-016)."""
    if row.decision != "granted":
        raise conflict("INVALID_STATE", "Only a given consent can be withdrawn", "អាចដកហូតបានតែការយល់ព្រមដែលបានផ្តល់ប៉ុណ្ណោះ")
    await consents.change(ctx, row, {"decision": "withdrawn", "withdrawn_at": ctx.now}, "WITHDRAW", body.reason)
    await ctx.db.execute(update(Message).where(Message.customer_id == row.customer_id, Message.purpose == row.purpose, Message.status.in_(("queued", "failed")))
                         .values(status="suppressed", last_error="Consent withdrawn", next_at=None).execution_options(synchronize_session=False))
    return row


routers = [customers.router, vehicles.router, custodians.router, consents.router]
