"""M03 Services and pricing."""
from datetime import datetime
from decimal import Decimal
from typing import Any, Optional
import uuid

from fastapi import Depends
from pydantic import Field, field_validator, model_validator
from sqlalchemy import or_, select

from app.api.v1.crm import CLASS
from app.core.context import Ctx, need
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.auth import Branch
from app.models.catalogue import BAY_TYPES, Package, PriceRate, Promotion, Service
from app.schemas.common import ok
from app.services.pricing import Item, Items, make_scope, price_scope
from app.services.resource import Body, Edit, Reason, Resource, edits, must_be

CODE = r"^[A-Z0-9][A-Z0-9\-]{1,29}$"
BAY = "^(" + "|".join(BAY_TYPES) + ")$"


async def _new_code(ctx: Ctx, model: type, code: str) -> None:
    if await ctx.one(select(model).where(model.code == code)):
        raise conflict("DUPLICATE_CODE", f"The code {code} exists already", f"លេខកូដ {code} មានរួចហើយ")


# ------------------------------------------------------------------------------------------------ services
class ChecklistItem(Body):
    key: str = Field(..., pattern=r"^[a-z0-9_]{2,40}$")
    label: str = Field(..., min_length=2, max_length=120)
    label_km: Optional[str] = Field(None, max_length=120)
    mandatory: bool = True


class ServiceEdit(Edit):
    name_en: Optional[str] = Field(None, min_length=2, max_length=150)
    name_km: Optional[str] = Field(None, min_length=1, max_length=150)
    category: Optional[str] = Field(None, min_length=2, max_length=40)
    duration_min: Optional[int] = Field(None, ge=5, le=1440)
    bay_type: Optional[str] = Field(None, pattern=BAY)
    cleanup_min: Optional[int] = Field(None, ge=0, le=240)
    wait_min: Optional[int] = Field(None, ge=0, le=2880)
    equipment_kind: Optional[str] = Field(None, max_length=40)
    premium_review: Optional[bool] = None
    checklist: Optional[list[ChecklistItem]] = Field(None, max_length=30)


class ServiceIn(Body):
    code: str = Field(..., pattern=CODE)
    name_en: str = Field(..., min_length=2, max_length=150)
    name_km: str = Field(..., min_length=1, max_length=150)
    category: str = Field(..., min_length=2, max_length=40)
    duration_min: int = Field(..., ge=5, le=1440)
    bay_type: str = Field(..., pattern=BAY)
    cleanup_min: int = Field(10, ge=0, le=240)
    wait_min: int = Field(0, ge=0, le=2880)
    equipment_kind: Optional[str] = Field(None, max_length=40)
    premium_review: bool = False
    checklist: list[ChecklistItem] = Field(default_factory=list, max_length=30)


services = Resource("services", Service, "Service", "cat", search=("code", "name_en", "name_km", "category"), order="code")
services.reads("API-CAT-001/003/007")


@services.create("API-CAT-002")
async def create_service(ctx: Ctx, body: ServiceIn):
    """Describe a service."""
    await _new_code(ctx, Service, body.code)
    row = await ctx.add(Service(**body.model_dump()))
    await services.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@services.edit("API-CAT-004")
async def edit_service(ctx: Ctx, row: Service, body: ServiceEdit):
    """Change a service. After publishing, each change is a new revision; bookings keep the old one (FR-017)."""
    must_be(row, "draft", "published")
    values = {k: v for k, v in edits(body).items() if v is not None or k == "equipment_kind"}
    if row.status == "published":
        values["revision"] = row.revision + 1
    return await services.change(ctx, row, values)


@services.action("publish", "API-CAT-005")
async def publish_service(ctx: Ctx, row: Service):
    """Offer the service."""
    must_be(row, "draft")
    if not any(c.get("mandatory") for c in row.checklist):
        raise unprocessable("CHECKLIST_REQUIRED", "Add at least one mandatory check first", "សូមបន្ថែមចំណុចត្រួតពិនិត្យចាំបាច់យ៉ាងតិចមួយជាមុនសិន")
    return await services.change(ctx, row, {"status": "published"}, "PUBLISH")


@services.action("retire", "API-CAT-006")
async def retire_service(ctx: Ctx, row: Service, body: Reason):
    """Stop new bookings. Orders that are signed keep it (FR-018)."""
    must_be(row, "published")
    return await services.change(ctx, row, {"status": "retired"}, "RETIRE", body.reason)


# ------------------------------------------------------------------------------------------------ packages
class Part(Body):
    service_id: uuid.UUID


class PackageIn(Body):
    code: str = Field(..., pattern=CODE)
    title: str = Field(..., min_length=2, max_length=150)
    title_km: Optional[str] = Field(None, max_length=150)
    contents: list[Part] = Field(..., min_length=1, max_length=20)
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None


class PackageEdit(Edit):
    title: Optional[str] = Field(None, min_length=2, max_length=150)
    title_km: Optional[str] = Field(None, max_length=150)
    contents: Optional[list[Part]] = Field(None, min_length=1, max_length=20)
    valid_to: Optional[datetime] = None


async def _contents(ctx: Ctx, rows, out) -> None:
    ids = {uuid.UUID(p["service_id"]) for r in rows for p in r.contents}
    names = {str(s.id): s for s in await ctx.all(select(Service).where(Service.id.in_(ids)))} if ids else {}
    for o in out:
        o["contents"] = [{**p, "name_en": names[p["service_id"]].name_en, "name_km": names[p["service_id"]].name_km, "duration_min": names[p["service_id"]].duration_min}
                         for p in o["contents"] if p["service_id"] in names]


packages = Resource("packages", Package, "Package", "cat", search=("code", "title", "title_km"), order="code", extra=_contents)
packages.reads("API-CAT-008/010/014")


async def _parts(ctx: Ctx, parts: list[Part]) -> list[dict[str, str]]:
    ids = [p.service_id for p in parts]
    known = {s.id: s for s in await ctx.all(select(Service).where(Service.id.in_(ids)))}
    if len(set(ids)) != len(ids) or any(i not in known or known[i].status == "retired" for i in ids):
        raise unprocessable("CONTENTS_INVALID", "Each part must be a different service that is still offered", "ផ្នែកនីមួយៗត្រូវតែជាសេវាផ្សេងគ្នាដែលនៅមានលក់")
    return [{"service_id": str(i)} for i in ids]


@packages.create("API-CAT-009")
async def create_package(ctx: Ctx, body: PackageIn):
    """Put services together. Each one becomes a stage, in this order (FR-019)."""
    await _new_code(ctx, Package, body.code)
    row = await ctx.add(Package(**body.model_dump(exclude={"contents", "valid_from"}), contents=await _parts(ctx, body.contents), valid_from=body.valid_from or ctx.now))
    await packages.log(ctx, "CREATE", row, new=body.model_dump(mode="json"))
    return row


@packages.edit("API-CAT-011")
async def edit_package(ctx: Ctx, row: Package, body: PackageEdit):
    """Change a package; after publishing this makes a new revision."""
    must_be(row, "draft", "published")
    values: dict[str, Any] = edits(body)
    if body.contents:
        values["contents"] = await _parts(ctx, body.contents)
    if row.status == "published":
        values["revision"] = row.revision + 1
    return await packages.change(ctx, row, values)


@packages.action("publish", "API-CAT-012")
async def publish_package(ctx: Ctx, row: Package):
    """Offer the package."""
    must_be(row, "draft")
    ids = [uuid.UUID(p["service_id"]) for p in row.contents]
    if any(s.status != "published" for s in await ctx.all(select(Service).where(Service.id.in_(ids)))):
        raise conflict("SERVICE_NOT_PUBLISHED", "Publish all its services first", "សូមផ្សព្វផ្សាយសេវាទាំងអស់របស់វាជាមុនសិន")
    return await packages.change(ctx, row, {"status": "published"}, "PUBLISH")


@packages.action("retire", "API-CAT-013")
async def retire_package(ctx: Ctx, row: Package, body: Reason):
    """Stop selling the package."""
    must_be(row, "published")
    return await packages.change(ctx, row, {"status": "retired"}, "RETIRE", body.reason)


# ------------------------------------------------------------------------------------------------ rates
class RateIn(Body):
    service_id: Optional[uuid.UUID] = None
    package_id: Optional[uuid.UUID] = None
    class_code: str = Field(..., pattern=CLASS)
    branch_id: Optional[uuid.UUID] = None
    price: Decimal = Field(..., ge=0, max_digits=14, decimal_places=2)
    currency: str = Field("USD", pattern="^(USD|KHR)$")
    tax_rate: Decimal = Field(Decimal("0"), ge=0, le=100, decimal_places=4)
    starts_at: datetime
    ends_at: Optional[datetime] = None

    @model_validator(mode="after")
    def _rules(self):
        if (self.service_id is None) == (self.package_id is None):
            raise ValueError("A price is for one service or one package")
        if self.ends_at and self.ends_at <= self.starts_at:
            raise ValueError("The end must be after the start")
        return self


class RateEdit(Edit):
    price: Optional[Decimal] = Field(None, ge=0, max_digits=14, decimal_places=2)
    tax_rate: Optional[Decimal] = Field(None, ge=0, le=100, decimal_places=4)
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None


rates = Resource("rates", PriceRate, "Rate", "cat", search=("class_code",),
                 search_in={"service_id": (Service, ("code", "name_en", "name_km")), "package_id": (Package, ("code", "title", "title_km"))}, order="-starts_at")
rates.reads("API-CAT-015/017/021")


@rates.create("API-CAT-016")
async def create_rate(ctx: Ctx, body: RateIn):
    """Prepare a price for one service or package, vehicle class and branch."""
    branch = await ctx.pick_branch(body.branch_id)
    subject = await ctx.db.get(Service, body.service_id) if body.service_id else await ctx.db.get(Package, body.package_id)
    if subject is None:
        raise not_found("Service or package")
    row = await ctx.add(PriceRate(**body.model_dump(exclude={"branch_id"}), branch_id=branch.id))
    await rates.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@rates.edit("API-CAT-018")
async def edit_rate(ctx: Ctx, row: PriceRate, body: RateEdit):
    """Change a price that is not published yet. A published one is ended and followed by a new one."""
    must_be(row, "draft")
    return await rates.change(ctx, row, edits(body))


@rates.action("publish", "API-CAT-019")
async def publish_rate(ctx: Ctx, row: PriceRate):
    """Make the price valid, unless another one is valid at the same time (FR-022)."""
    must_be(row, "draft")
    await ctx.db.execute(select(Branch.id).where(Branch.id == row.branch_id).with_for_update())
    same = PriceRate.service_id == row.service_id if row.service_id else PriceRate.package_id == row.package_id
    stmt = select(PriceRate).where(PriceRate.status == "published", PriceRate.branch_id == row.branch_id, PriceRate.class_code == row.class_code, same,
                                   or_(PriceRate.ends_at.is_(None), PriceRate.ends_at > row.starts_at))
    if row.ends_at:
        stmt = stmt.where(PriceRate.starts_at < row.ends_at)
    other = await ctx.one(stmt)
    if other:
        raise unprocessable("RATE_OVERLAP", "Another price is valid in the same time. End it first.", "មានតម្លៃមួយទៀតមានសុពលភាពក្នុងពេលតែមួយ។ សូមបញ្ចប់វាជាមុនសិន។")
    return await rates.change(ctx, row, {"status": "published"}, "PUBLISH")


@rates.action("expire", "API-CAT-020")
async def expire_rate(ctx: Ctx, row: PriceRate, body: Reason):
    """End a price now. Estimates and receipts that used it stay as they are."""
    must_be(row, "published")
    ends = max(ctx.now, row.starts_at)
    return await rates.change(ctx, row, {"status": "expired", "ends_at": min(row.ends_at, ends) if row.ends_at else ends}, "EXPIRE", body.reason)


class Quote(Body):
    branch_id: Optional[uuid.UUID] = None
    class_code: str = Field(..., pattern=CLASS)
    items: list[Item] = Items
    promotion_codes: list[str] = Field(default_factory=list, max_length=5)


@rates.router.post("/quote", summary="What these services cost now, without saving anything")
async def quote(body: Quote, ctx: Ctx = Depends(need("cat", "view"))):
    branch = await ctx.pick_branch(body.branch_id)
    scope = await make_scope(ctx, body.items, body.class_code)
    priced = await price_scope(ctx, branch, scope, body.promotion_codes, ctx.now)
    lines = [{k: float(v) if isinstance(v, Decimal) else v for k, v in x.items()} for x in priced["lines"]]
    return ok({**{k: float(priced[k]) for k in ("gross", "discount", "tax", "total")}, "currency": priced["currency"], "lines": lines, "stages": scope["stages"],
               "minutes": sum(s["duration_min"] + s["wait_min"] for s in scope["stages"])})


# ------------------------------------------------------------------------------------------------ promotions
class Eligible(Body):
    service_ids: list[uuid.UUID] = Field(default_factory=list, max_length=100)
    package_ids: list[uuid.UUID] = Field(default_factory=list, max_length=100)


class PromotionIn(Body):
    code: str = Field(..., pattern=CODE)
    title: Optional[str] = Field(None, max_length=150)
    starts_at: datetime
    ends_at: datetime
    eligible: Eligible = Field(default_factory=Eligible)
    percent: Decimal = Field(..., gt=0, le=100, decimal_places=4)
    maximum: Decimal = Field(Decimal("0"), ge=0, max_digits=14, decimal_places=2)
    stackable: bool = False

    @field_validator("ends_at")
    @classmethod
    def _after(cls, v, info):
        if "starts_at" in info.data and v <= info.data["starts_at"]:
            raise ValueError("The end must be after the start")
        return v


class PromotionEdit(Edit):
    title: Optional[str] = Field(None, max_length=150)
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
    eligible: Optional[Eligible] = None
    percent: Optional[Decimal] = Field(None, gt=0, le=100, decimal_places=4)
    maximum: Optional[Decimal] = Field(None, ge=0, max_digits=14, decimal_places=2)
    stackable: Optional[bool] = None


promotions = Resource("promotions", Promotion, "Promotion", "cat", search=("code", "title"), order="-starts_at")
promotions.reads("API-CAT-022/024/028")


@promotions.create("API-CAT-023")
async def create_promotion(ctx: Ctx, body: PromotionIn):
    """Prepare a discount."""
    await _new_code(ctx, Promotion, body.code)
    values = body.model_dump() | {"eligible": body.eligible.model_dump(mode="json")}
    row = await ctx.add(Promotion(**values))
    await promotions.log(ctx, "CREATE", row, new=values)
    return row


@promotions.edit("API-CAT-025")
async def edit_promotion(ctx: Ctx, row: Promotion, body: PromotionEdit):
    """Change a discount while it is not active."""
    must_be(row, "draft", "suspended")
    values = edits(body)
    if body.eligible:
        values["eligible"] = body.eligible.model_dump(mode="json")
    if (values.get("ends_at") or row.ends_at) <= (values.get("starts_at") or row.starts_at):
        raise unprocessable("INTERVAL_INVALID", "The end must be after the start", "ពេលបញ្ចប់ត្រូវនៅក្រោយពេលចាប់ផ្តើម")
    return await promotions.change(ctx, row, values)


@promotions.action("activate", "API-CAT-026")
async def activate_promotion(ctx: Ctx, row: Promotion):
    """Switch the discount on for its dates."""
    must_be(row, "draft", "suspended")
    return await promotions.change(ctx, row, {"status": "active"}, "ACTIVATE")


@promotions.action("suspend", "API-CAT-027")
async def suspend_promotion(ctx: Ctx, row: Promotion, body: Reason):
    """Stop the discount."""
    must_be(row, "active")
    return await promotions.change(ctx, row, {"status": "suspended"}, "SUSPEND", body.reason)


routers = [services.router, packages.router, rates.router, promotions.router]
