"""M09 Consumables and purchasing."""
from decimal import Decimal
from typing import Any, Optional
import uuid

from fastapi import Depends
from pydantic import Field
from sqlalchemy import Select, func, select

from app.api.v1.crm import CLASS
from app.api.v1.notifications import notify
from app.api.v1.production import my_stage_ids
from app.core.context import Ctx, need
from app.core.exceptions import conflict, forbidden, not_found, unprocessable
from app.core.states import move
from app.models.auth import Branch
from app.models.catalogue import Service
from app.models.operations import Job, Stage
from app.models.platform import Grant
from app.models.stock import Movement, Product, Receipt, Standard
from app.schemas.common import ok
from app.services.policy import branch_number
from app.services.resource import Body, Edit, Reason, Resource, edits, must_be, other_person

ZERO = Decimal("0")
MICRO = Decimal("0.000001")


async def on_hand(ctx: Ctx, branch_id: Optional[uuid.UUID], product_ids: Optional[list[uuid.UUID]] = None) -> dict[uuid.UUID, tuple[Decimal, Decimal]]:
    """Quantity and value per product: always the sum of the movements."""
    stmt = select(Movement.product_id, func.sum(Movement.delta), func.sum(Movement.cost)).group_by(Movement.product_id)
    if branch_id:
        stmt = stmt.where(Movement.branch_id == branch_id)
    if product_ids is not None:
        stmt = stmt.where(Movement.product_id.in_(product_ids))
    return {p: (Decimal(str(q or 0)), Decimal(str(v or 0))) for p, q, v in (await ctx.db.execute(stmt)).all()}


# ------------------------------------------------------------------------------------------------ products
class ProductIn(Body):
    sku: str = Field(..., pattern=r"^[A-Z0-9][A-Z0-9\-]{1,39}$")
    label: str = Field(..., min_length=2, max_length=150)
    label_km: Optional[str] = Field(None, max_length=150)
    base_unit: str = Field(..., pattern="^(mL|g|piece)$")
    pack_qty: Decimal = Field(..., gt=0, max_digits=18, decimal_places=6)
    reorder_at: Decimal = Field(ZERO, ge=0, max_digits=18, decimal_places=6)
    standard_cost: Decimal = Field(ZERO, ge=0, max_digits=18, decimal_places=6)
    currency: str = Field("USD", pattern="^(USD|KHR)$")
    category: str = Field(..., min_length=2, max_length=40)


class ProductEdit(Edit):
    label: Optional[str] = Field(None, min_length=2, max_length=150)
    label_km: Optional[str] = Field(None, max_length=150)
    pack_qty: Optional[Decimal] = Field(None, gt=0, max_digits=18, decimal_places=6)
    reorder_at: Optional[Decimal] = Field(None, ge=0, max_digits=18, decimal_places=6)
    standard_cost: Optional[Decimal] = Field(None, ge=0, max_digits=18, decimal_places=6)
    category: Optional[str] = Field(None, min_length=2, max_length=40)


async def _levels(ctx: Ctx, rows, out):
    chosen = ctx.request.headers.get("X-Branch-Id")
    branch_id = uuid.UUID(chosen) if chosen else None
    if branch_id is None and not ctx.user.is_super:
        ids = ctx.branch_ids()
        branch_id = ids[0] if ids else None
    levels = await on_hand(ctx, branch_id, [r.id for r in rows]) if rows else {}
    for r, o in zip(rows, out):
        quantity, value = levels.get(r.id, (ZERO, ZERO))
        o["on_hand"], o["stock_value"] = float(quantity), round(float(value), 2)
        o["low"] = r.status == "active" and quantity <= r.reorder_at  # FR-071: also when it is exactly the level
        if ctx.floor_only:
            o.pop("stock_value")


products = Resource("products", Product, "Product", "inv", search=("sku", "label", "label_km", "category"), order="label", extra=_levels)
products.reads("API-INV-001/003/007")


@products.create("API-INV-002")
async def create_product(ctx: Ctx, body: ProductIn):
    """Describe a product with one base unit (FR-070)."""
    if await ctx.one(select(Product).where(Product.sku == body.sku)):
        raise conflict("DUPLICATE_SKU", f"The product {body.sku} exists already", f"ផលិតផល {body.sku} មានរួចហើយ")
    row = await ctx.add(Product(**body.model_dump()))
    await products.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@products.edit("API-INV-004")
async def edit_product(ctx: Ctx, row: Product, body: ProductEdit):
    """Change a product. Deliveries that are booked keep their pack size and cost."""
    return await products.change(ctx, row, edits(body))


@products.action("activate", "API-INV-005")
async def activate_product(ctx: Ctx, row: Product):
    """Use it again."""
    return await products.change(ctx, row, {"status": "active"}, "ACTIVATE")


@products.action("retire", "API-INV-006")
async def retire_product(ctx: Ctx, row: Product, body: Reason):
    """No new deliveries."""
    must_be(row, "active")
    return await products.change(ctx, row, {"status": "retired"}, "RETIRE", body.reason)


# ------------------------------------------------------------------------------------------------ movements
class MovementIn(Body):
    product_id: uuid.UUID
    branch_id: Optional[uuid.UUID] = None
    stage_id: Optional[uuid.UUID] = None
    quantity: Decimal = Field(..., gt=0, max_digits=18, decimal_places=6)
    reason: str = Field(..., pattern="^(consumption|rework|waste|return|count)$")
    direction: str = Field("out", pattern="^(in|out)$")
    receipt_id: Optional[uuid.UUID] = None
    note: Optional[str] = Field(None, max_length=300)
    operation_key: Optional[str] = Field(None, min_length=3, max_length=120)


async def _mine(ctx: Ctx, stmt: Select) -> Select:
    return stmt.where(Movement.stage_id.in_(my_stage_ids(ctx))) if ctx.floor_only else stmt


async def _moved(ctx: Ctx, rows, out):
    names = {p.id: p.base_unit for p in await ctx.all(select(Product).where(Product.id.in_([r.product_id for r in rows])))} if rows else {}
    back = set((await ctx.db.execute(select(Movement.reversed_id).where(Movement.reversed_id.in_([r.id for r in rows])))).scalars()) if rows else set()
    for r, o in zip(rows, out):
        o["base_unit"], o["is_reversed"] = names[r.product_id], r.id in back


movements = Resource("movements", Movement, "Movement", "inv", search=("reason", "note"), search_in={"product_id": (Product, ("sku", "label", "label_km")), "stage_id": (Stage, ("doc_no",))},
                     order="-event_at", dated="event_at", limit=_mine, extra=_moved)
movements.reads("API-INV-022/023")


async def _batches(ctx: Ctx, product_id: uuid.UUID, branch_id: uuid.UUID) -> list[tuple[Receipt, Decimal]]:
    """What is left of each delivery, the oldest first."""
    left = dict((await ctx.db.execute(select(Movement.receipt_id, func.sum(Movement.delta)).where(Movement.product_id == product_id, Movement.branch_id == branch_id).group_by(Movement.receipt_id))).all())
    rows = await ctx.all(select(Receipt).where(Receipt.id.in_([i for i in left if i])).order_by(Receipt.posted_at, Receipt.id)) if any(left) else []
    return [(r, Decimal(str(left[r.id]))) for r in rows if Decimal(str(left[r.id])) > 0]


async def _lock(ctx: Ctx, product_id: uuid.UUID) -> Product:
    p = (await ctx.db.execute(select(Product).where(Product.id == product_id).with_for_update())).scalar_one_or_none()
    if p is None:
        raise not_found("Product")
    return p


async def low_stock(ctx: Ctx, p: Product, branch: Branch, before: Decimal, after: Decimal) -> None:
    """One alert when the level is crossed, not one per bottle."""
    if after <= p.reorder_at < before:
        people = {g.user_id for g in await ctx.all(select(Grant).where(Grant.branch_id == branch.id, Grant.role_code.in_(("INVENTORY_CONTROLLER", "BRANCH_MANAGER")), Grant.status == "active"))}
        for user_id in people:
            await notify(ctx.db, title=f"Low stock at {branch.code}: {p.label}", message=f"{after.normalize():f} {p.base_unit} left, reorder level {p.reorder_at.normalize():f}", severity="WARNING",
                         href="/inv/products", user_id=user_id, entity_type="Product", entity_id=str(p.id), category="stock")


async def take_out(ctx: Ctx, p: Product, branch: Branch, quantity: Decimal, reason: str, key: str, stage_id: Optional[uuid.UUID] = None, note: Optional[str] = None,
                   receipt_id: Optional[uuid.UUID] = None) -> Movement:
    """Take from the oldest delivery first, at the cost of that delivery."""
    batches = [(r, q) for r, q in await _batches(ctx, p.id, branch.id) if receipt_id is None or r.id == receipt_id]
    available = sum((q for _, q in batches), ZERO)
    if available < quantity:
        raise conflict("INSUFFICIENT_STOCK", f"Only {available.normalize():f} {p.base_unit} of {p.label} left", f"{p.label_km or p.label} នៅសល់តែ {available.normalize():f} {p.base_unit}", {"available": float(available)})
    left, first = quantity, None
    for n, (r, q) in enumerate(batches):
        part = min(left, q)
        if part <= 0:
            break
        row = await ctx.add(Movement(product_id=p.id, branch_id=branch.id, receipt_id=r.id, stage_id=stage_id, delta=-part, cost=-(part * r.unit_cost / r.pack_qty).quantize(MICRO), reason=reason,
                                     note=note, event_at=ctx.now, operation_key=key if n == 0 else f"{key}/{n + 1}"))
        first, left = first or row, left - part
    whole = (await on_hand(ctx, branch.id, [p.id])).get(p.id, (ZERO, ZERO))[0]
    await low_stock(ctx, p, branch, whole + quantity, whole)
    return first


@movements.command("record", "API-INV-025")
async def record_movement(ctx: Ctx, body: MovementIn):
    """Book what was really used, wasted, returned or counted. One operation key books once (FR-076)."""
    stage = await ctx.get(Stage, body.stage_id, "Stage") if body.stage_id else None
    branch = ctx.branch if stage else await ctx.pick_branch(body.branch_id)
    if body.reason in ("consumption", "rework") and stage is None:
        raise unprocessable("STAGE_REQUIRED", "Material is used for a stage", "សម្ភារៈត្រូវប្រើសម្រាប់ជំហានមួយ")
    if ctx.floor_only:
        if body.reason not in ("consumption", "rework", "waste") or body.direction == "in":
            raise forbidden("Only inventory staff can return or count stock")
        if stage and (await ctx.db.execute(my_stage_ids(ctx).where(_assigned(stage.id)))).first() is None:
            await ctx.deny(f"stages/{stage.id}")
    if stage and stage.status == "planned":
        raise conflict("INVALID_STATE", "The stage has not begun", "ជំហាននេះមិនទាន់បានចាប់ផ្តើមទេ")
    if stage and (await ctx.db.get(Job, stage.job_id)).status in ("collected", "cancelled") and ctx.floor_only:
        raise conflict("INVALID_STATE", "This job is closed", "ការងារនេះបានបិទហើយ")
    reason = "rework" if stage and stage.is_rework and body.reason == "consumption" else body.reason
    p = await _lock(ctx, body.product_id)
    key = f"{branch.code}:{body.operation_key}" if body.operation_key else f"op:{ctx.operation.id}"
    have = await ctx.one(select(Movement).where(Movement.operation_key == key))
    if have:
        if have.product_id != p.id or have.stage_id != body.stage_id:
            raise conflict("OPERATION_KEY_REUSED", "This operation key was used for something else", "លេខប្រតិបត្តិការនេះត្រូវបានប្រើរួចហើយ")
        return have
    incoming = body.reason == "return" or (body.reason == "count" and body.direction == "in")
    if incoming:
        receipt = await ctx.get(Receipt, body.receipt_id, "Receipt") if body.receipt_id else await ctx.one(
            select(Receipt).where(Receipt.product_id == p.id, Receipt.branch_id == branch.id, Receipt.status == "posted").order_by(Receipt.posted_at.desc()))
        if receipt is None or receipt.product_id != p.id:
            raise unprocessable("BATCH_REQUIRED", "Choose the delivery this belongs to", "សូមជ្រើសរើសការដឹកជញ្ជូនដែលពាក់ព័ន្ធ")
        if stage and body.reason == "return":
            used = -Decimal(str((await ctx.db.execute(select(func.coalesce(func.sum(Movement.delta), 0)).where(Movement.stage_id == stage.id, Movement.product_id == p.id))).scalar()))
            if body.quantity > used:
                raise unprocessable("RETURN_TOO_LARGE", "More than was used on this stage", "ច្រើនជាងបរិមាណដែលបានប្រើក្នុងជំហាននេះ")
        row = await ctx.add(Movement(product_id=p.id, branch_id=branch.id, receipt_id=receipt.id, stage_id=body.stage_id, delta=body.quantity, cost=(body.quantity * receipt.unit_cost / receipt.pack_qty).quantize(MICRO),
                                     reason=body.reason, note=body.note, event_at=ctx.now, operation_key=key))
    else:
        if body.reason in ("count", "waste") and not body.note:
            raise unprocessable("REASON_REQUIRED", "Write a note", "សូមសរសេរកំណត់ចំណាំ")
        row = await take_out(ctx, p, branch, body.quantity, reason, key, body.stage_id, body.note, body.receipt_id)
    await movements.log(ctx, "RECORD", row, new={"product": p.sku, "quantity": body.quantity, "reason": reason})
    return row


def _assigned(stage_id: uuid.UUID) -> Any:
    from app.models.people import Assignment

    return Assignment.stage_id == stage_id


@movements.action("reverse", "API-INV-024")
async def reverse_movement(ctx: Ctx, row: Movement, body: Reason):
    """Book the opposite. The first entry stays."""
    if row.reason in ("receipt", "reversal"):
        raise conflict("INVALID_STATE", "Reverse the delivery instead", "សូមបញ្ច្រាសការដឹកជញ្ជូនជំនួសវិញ")
    if ctx.floor_only:
        raise forbidden("Only inventory staff can reverse a movement")
    p = await _lock(ctx, row.product_id)
    if await ctx.one(select(Movement).where(Movement.reversed_id == row.id)):
        raise conflict("ALREADY_REVERSED", "This movement was reversed already", "ចលនានេះត្រូវបានបញ្ច្រាសរួចហើយ")
    if row.delta > 0:
        left = next((q for r, q in await _batches(ctx, p.id, row.branch_id) if r.id == row.receipt_id), ZERO)
        if left < row.delta:
            raise conflict("INSUFFICIENT_STOCK", "This quantity was used in the meantime", "បរិមាណនេះត្រូវបានប្រើរួចហើយ")
    back = await ctx.add(Movement(product_id=row.product_id, branch_id=row.branch_id, receipt_id=row.receipt_id, stage_id=row.stage_id, delta=-row.delta, cost=-row.cost, reason="reversal", note=body.reason,
                                  reversed_id=row.id, event_at=ctx.now, operation_key=f"rev:{row.id}"))
    await movements.log(ctx, "REVERSE", back, new={"of": str(row.id)}, reason=body.reason)
    return back


# ------------------------------------------------------------------------------------------------ receipts
class ReceiptIn(Body):
    branch_id: Optional[uuid.UUID] = None
    product_id: uuid.UUID
    supplier_ref: str = Field(..., min_length=1, max_length=100)
    delivery_ref: str = Field(..., min_length=1, max_length=60)
    line_ref: str = Field("1", min_length=1, max_length=60)
    pack_count: Decimal = Field(..., gt=0, max_digits=18, decimal_places=6)
    batch: str = Field(..., min_length=1, max_length=60)
    unit_cost: Decimal = Field(..., ge=0, max_digits=18, decimal_places=6)


class ReceiptEdit(Edit):
    pack_count: Optional[Decimal] = Field(None, gt=0, max_digits=18, decimal_places=6)
    batch: Optional[str] = Field(None, min_length=1, max_length=60)
    unit_cost: Optional[Decimal] = Field(None, ge=0, max_digits=18, decimal_places=6)


async def _quantity(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["quantity"], o["value"] = float(r.pack_count * r.pack_qty), round(float(r.pack_count * r.unit_cost), 2)


receipts = Resource("receipts", Receipt, "Delivery", "inv", search=("doc_no", "supplier_ref", "delivery_ref", "batch"), search_in={"product_id": (Product, ("sku", "label", "label_km"))}, extra=_quantity)
receipts.reads("API-INV-008/010/014")


@receipts.create("API-INV-009")
async def create_receipt(ctx: Ctx, body: ReceiptIn):
    """Write down a delivery. The same line of the same delivery cannot come twice (FR-072)."""
    branch = await ctx.pick_branch(body.branch_id)
    p = await ctx.db.get(Product, body.product_id)
    if p is None or p.status != "active":
        raise not_found("Active product")
    if await ctx.one(select(Receipt).where(Receipt.branch_id == branch.id, func.lower(Receipt.supplier_ref) == body.supplier_ref.lower(), Receipt.delivery_ref == body.delivery_ref, Receipt.line_ref == body.line_ref)):
        raise conflict("DUPLICATE_DELIVERY", f"The delivery {body.delivery_ref}, line {body.line_ref} is recorded already", f"ការដឹកជញ្ជូន {body.delivery_ref} ជួរ {body.line_ref} ត្រូវបានកត់ត្រារួចហើយ")
    row = await ctx.add(Receipt(**body.model_dump(exclude={"branch_id"}), branch_id=branch.id, pack_qty=p.pack_qty, currency=p.currency, status="draft", doc_no=await branch_number(ctx.db, branch, "GRN", ctx.now)))
    await receipts.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@receipts.edit("API-INV-011")
async def edit_receipt(ctx: Ctx, row: Receipt, body: ReceiptEdit):
    """Correct a draft."""
    must_be(row, "draft")
    return await receipts.change(ctx, row, edits(body))


@receipts.action("post", "API-INV-012")
async def post_receipt(ctx: Ctx, row: Receipt):
    """Put it into stock."""
    must_be(row, "draft")
    await _lock(ctx, row.product_id)
    move(row, "posted")
    row.posted_at = ctx.now
    ctx.touch(row)
    await ctx.add(Movement(product_id=row.product_id, branch_id=row.branch_id, receipt_id=row.id, delta=row.pack_count * row.pack_qty, cost=(row.pack_count * row.unit_cost).quantize(MICRO), reason="receipt",
                           event_at=ctx.now, operation_key=f"receipt:{row.id}"))
    await receipts.log(ctx, "POST", row, new={"quantity": row.pack_count * row.pack_qty})
    return row


@receipts.action("reverse", "API-INV-013")
async def reverse_receipt(ctx: Ctx, row: Receipt, body: Reason):
    """Take a delivery out again, by another person and only while nothing of it was used (FR-073)."""
    must_be(row, "posted")
    other_person(row.created_by, ctx, "the reversal")
    p = await _lock(ctx, row.product_id)
    whole = row.pack_count * row.pack_qty
    left = next((q for r, q in await _batches(ctx, p.id, row.branch_id) if r.id == row.id), ZERO)
    if left < whole:
        await ctx.review("receipt_reversal", f"{row.doc_no}: {(whole - left).normalize():f} {p.base_unit} were used, the delivery cannot be reversed completely", "receipts", row.id, row.branch_id, f"/inv/receipts?id={row.id}")
        await ctx.refuse_and_keep(conflict("REVERSAL_NEEDS_REVIEW", "Part of this delivery was used. A manager has to look at it.", "ផ្នែកមួយនៃការដឹកជញ្ជូននេះត្រូវបានប្រើ។ អ្នកគ្រប់គ្រងត្រូវពិនិត្យ។", {"left": float(left)}))
    first = await ctx.one(select(Movement).where(Movement.receipt_id == row.id, Movement.reason == "receipt"))
    await ctx.add(Movement(product_id=row.product_id, branch_id=row.branch_id, receipt_id=row.id, delta=-whole, cost=-first.cost, reason="reversal", note=body.reason, reversed_id=first.id, event_at=ctx.now,
                           operation_key=f"receipt:{row.id}:rev"))
    move(row, "reversed")
    row.reversed_at = ctx.now
    ctx.touch(row)
    await receipts.log(ctx, "REVERSE", row, reason=body.reason)
    return row


# ------------------------------------------------------------------------------------------------ standards
class StandardIn(Body):
    product_id: uuid.UUID
    service_id: uuid.UUID
    class_code: str = Field(..., pattern=CLASS)
    expected: Decimal = Field(..., gt=0, max_digits=18, decimal_places=6)


class StandardEdit(Edit):
    expected: Decimal = Field(..., gt=0, max_digits=18, decimal_places=6)


standards = Resource("standards", Standard, "Material standard", "inv", search=("class_code",), search_in={"product_id": (Product, ("sku", "label", "label_km")), "service_id": (Service, ("code", "name_en", "name_km"))})
standards.reads("API-INV-015/017/021")


@standards.create("API-INV-016")
async def create_standard(ctx: Ctx, body: StandardIn):
    """How much one service should need for one vehicle class. Each change is a new revision (FR-074)."""
    if not await ctx.db.get(Product, body.product_id) or not await ctx.db.get(Service, body.service_id):
        raise not_found("Product or service")
    last = (await ctx.db.execute(select(func.max(Standard.revision)).where(Standard.product_id == body.product_id, Standard.service_id == body.service_id, Standard.class_code == body.class_code))).scalar() or 0
    row = await ctx.add(Standard(**body.model_dump(), revision=last + 1))
    await standards.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@standards.edit("API-INV-018")
async def edit_standard(ctx: Ctx, row: Standard, body: StandardEdit):
    """Correct a draft."""
    must_be(row, "draft")
    return await standards.change(ctx, row, edits(body))


@standards.action("publish", "API-INV-019")
async def publish_standard(ctx: Ctx, row: Standard):
    """Use it for new jobs. Jobs that are open keep the older one (FR-078)."""
    must_be(row, "draft")
    for old in await ctx.all(select(Standard).where(Standard.product_id == row.product_id, Standard.service_id == row.service_id, Standard.class_code == row.class_code, Standard.status == "published")):
        await standards.change(ctx, old, {"status": "retired"}, "REPLACE")
    return await standards.change(ctx, row, {"status": "published"}, "PUBLISH")


@standards.action("retire", "API-INV-020")
async def retire_standard(ctx: Ctx, row: Standard, body: Reason):
    """No longer expect this material."""
    must_be(row, "published")
    return await standards.change(ctx, row, {"status": "retired"}, "RETIRE", body.reason)


@products.router.get("/levels/{branch_id}", summary="Stock of one branch with the value per product")
async def levels(branch_id: uuid.UUID, ctx: Ctx = Depends(need("inv", "view"))):
    await ctx.scope(branch_id)
    have = await on_hand(ctx, branch_id)
    rows = await ctx.all(select(Product).where(Product.status == "active").order_by(Product.label))
    return ok([{"id": str(p.id), "sku": p.sku, "label": p.label, "label_km": p.label_km, "base_unit": p.base_unit, "on_hand": float(have.get(p.id, (ZERO, ZERO))[0]), "reorder_at": float(p.reorder_at)} for p in rows])


routers = [products.router, receipts.router, standards.router, movements.router]
