"""M09 Consumables and purchasing."""
from sqlalchemy import CheckConstraint, ForeignKey, Index, UniqueConstraint

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import DocMixin, UTCDateTime, UUIDMixin, VersionMixin


class Product(Base, UUIDMixin, VersionMixin):
    __tablename__ = "products"

    sku: Mapped[str] = text(40, unique=True)
    label: Mapped[str] = text(150, index=True)
    label_km: Mapped[Optional[str]] = text(150, null=True)
    base_unit: Mapped[str] = text(10)  # mL, g, piece
    pack_qty: Mapped[Decimal] = mapped_column(Quantity, nullable=False)
    reorder_at: Mapped[Decimal] = mapped_column(Quantity, nullable=False, default=Decimal("0"))
    standard_cost: Mapped[Decimal] = mapped_column(Quantity, nullable=False, default=Decimal("0"))  # per pack
    currency: Mapped[str] = text(3, default="USD")
    category: Mapped[str] = text(40)
    status: Mapped[str] = text(20, default="active")  # active | retired


class Receipt(Base, UUIDMixin, DocMixin):
    __tablename__ = "receipts"
    __table_args__ = (UniqueConstraint("branch_id", "supplier_ref", "delivery_ref", "line_ref", name="uq_receipt_delivery"),
                      CheckConstraint("pack_count > 0", name="ck_receipt_count"))

    branch_id: Mapped[uuid.UUID] = ref("branches")
    product_id: Mapped[uuid.UUID] = ref("products")
    supplier_ref: Mapped[str] = text(100, index=True)
    delivery_ref: Mapped[str] = text(60, index=True)
    line_ref: Mapped[str] = text(60)
    pack_count: Mapped[Decimal] = mapped_column(Quantity, nullable=False)
    pack_qty: Mapped[Decimal] = mapped_column(Quantity, nullable=False)  # of the product on the day of the delivery
    batch: Mapped[str] = text(60)
    unit_cost: Mapped[Decimal] = mapped_column(Quantity, nullable=False)  # per pack
    currency: Mapped[str] = text(3, default="USD")
    posted_at: Mapped[Optional[datetime]] = instant(null=True)
    reversed_at: Mapped[Optional[datetime]] = instant(null=True)


class Standard(Base, UUIDMixin, VersionMixin):
    __tablename__ = "standards"
    __table_args__ = (UniqueConstraint("product_id", "service_id", "class_code", "revision", name="uq_standard_revision"),)

    product_id: Mapped[uuid.UUID] = ref("products")
    service_id: Mapped[uuid.UUID] = ref("services")
    class_code: Mapped[str] = text(20)
    expected: Mapped[Decimal] = mapped_column(Quantity, nullable=False)
    revision: Mapped[int] = number(1)
    status: Mapped[str] = text(20, default="draft")  # draft | published | retired


class Movement(Base, UUIDMixin):
    """Ledger. Stock on hand is the sum of these rows and nothing else."""

    __tablename__ = "movements"
    __table_args__ = (UniqueConstraint("operation_key", name="uq_movement_operation"), UniqueConstraint("reversed_id", name="uq_movement_reversal"),
                      Index("ix_movement_stock", "product_id", "branch_id"))

    product_id: Mapped[uuid.UUID] = ref("products")
    branch_id: Mapped[uuid.UUID] = ref("branches")
    receipt_id: Mapped[Optional[uuid.UUID]] = ref("receipts", null=True)
    stage_id: Mapped[Optional[uuid.UUID]] = ref("stages", null=True)
    delta: Mapped[Decimal] = mapped_column(Quantity, nullable=False)
    cost: Mapped[Decimal] = mapped_column(Quantity, nullable=False)  # value of the movement, same sign as delta
    reason: Mapped[str] = text(30)  # receipt | consumption | rework | waste | return | count | reversal
    note: Mapped[Optional[str]] = text(300, null=True)
    reversed_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("movements.id", ondelete="RESTRICT"), nullable=True)
    event_at: Mapped[datetime] = instant(default=utc_now)
    operation_key: Mapped[str] = text(120)
    created_by: Mapped[uuid.UUID] = ref("users")
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now, nullable=False)
