"""M03 Services and pricing."""
from sqlalchemy import CheckConstraint, Index

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import UUIDMixin, VersionMixin

BAY_TYPES = ["wash", "interior", "polish", "coating", "finishing"]


class Service(Base, UUIDMixin, VersionMixin):
    """One row per service. Every published change raises `revision`; bookings and estimates keep a copy of what they used."""

    __tablename__ = "services"

    code: Mapped[str] = text(30, unique=True)
    name_en: Mapped[str] = text(150, index=True)
    name_km: Mapped[str] = text(150)
    category: Mapped[str] = text(40)
    duration_min: Mapped[int] = number()
    bay_type: Mapped[str] = text(20)
    revision: Mapped[int] = number(1)
    status: Mapped[str] = text(20, default="draft")  # draft | published | retired
    cleanup_min: Mapped[int] = number(10)
    wait_min: Mapped[int] = number(0)  # resting time after this stage before the next one may start
    equipment_kind: Mapped[Optional[str]] = text(40, null=True)
    premium_review: Mapped[bool] = flag()  # FR-062: the final review needs somebody who did not work on it
    checklist: Mapped[list[dict[str, Any]]] = json_(list)  # [{"key", "label", "label_km", "mandatory"}]


class Package(Base, UUIDMixin, VersionMixin):
    __tablename__ = "packages"

    code: Mapped[str] = text(30, unique=True)
    title: Mapped[str] = text(150, index=True)
    title_km: Mapped[Optional[str]] = text(150, null=True)
    revision: Mapped[int] = number(1)
    contents: Mapped[list[dict[str, Any]]] = json_(list)  # stages in order: [{"service_id"}]
    valid_from: Mapped[datetime] = instant(default=utc_now)
    valid_to: Mapped[Optional[datetime]] = instant(null=True)
    status: Mapped[str] = text(20, default="draft")  # draft | published | retired


class PriceRate(Base, UUIDMixin, VersionMixin):
    __tablename__ = "rates"
    __table_args__ = (
        CheckConstraint("(service_id IS NULL) <> (package_id IS NULL)", name="ck_rate_one_subject"),
        CheckConstraint("price >= 0", name="ck_rate_price"),
        Index("ix_rate_key", "branch_id", "class_code", "status"),
    )

    service_id: Mapped[Optional[uuid.UUID]] = ref("services", null=True)
    package_id: Mapped[Optional[uuid.UUID]] = ref("packages", null=True)
    class_code: Mapped[str] = text(20)
    branch_id: Mapped[uuid.UUID] = ref("branches")
    price: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3, default="USD")
    tax_rate: Mapped[Decimal] = mapped_column(Rate, default=Decimal("0"), nullable=False)
    starts_at: Mapped[datetime] = instant()
    ends_at: Mapped[Optional[datetime]] = instant(null=True)
    status: Mapped[str] = text(20, default="draft")  # draft | published | expired


class Promotion(Base, UUIDMixin, VersionMixin):
    __tablename__ = "promotions"

    code: Mapped[str] = text(30, unique=True)
    title: Mapped[Optional[str]] = text(150, null=True)
    starts_at: Mapped[datetime] = instant()
    ends_at: Mapped[datetime] = instant()
    eligible: Mapped[dict[str, Any]] = json_()  # {"service_ids": [], "package_ids": []}; both empty = everything
    percent: Mapped[Decimal] = mapped_column(Rate, nullable=False)
    maximum: Mapped[Decimal] = money()
    stackable: Mapped[bool] = flag()
    status: Mapped[str] = text(20, default="draft")  # draft | active | suspended
