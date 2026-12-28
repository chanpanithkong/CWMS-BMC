"""M10 Memberships and rewards: plans, memberships, redemptions, points."""
from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import DocMixin, UUIDMixin, VersionMixin


class Plan(Base, UUIDMixin, VersionMixin):
    """Prepaid wash/detailing plan template. Published edits bump revision; sold memberships keep their snapshot."""

    __tablename__ = "plans"
    __table_args__ = (
        UniqueConstraint("code", "revision", name="uq_plan_code_revision"),
        CheckConstraint("included_count > 0", name="ck_plan_included_count"),
        CheckConstraint("valid_days > 0", name="ck_plan_valid_days"),
        CheckConstraint("price >= 0", name="ck_plan_price"),
    )

    code: Mapped[str] = text(40, index=True)
    revision: Mapped[int] = number(1)
    name: Mapped[str] = text(150, index=True)
    name_km: Mapped[Optional[str]] = text(150, null=True)
    benefit_service_id: Mapped[uuid.UUID] = ref("services")
    included_count: Mapped[int] = number()
    valid_days: Mapped[int] = number()
    price: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3, default="USD")
    terms: Mapped[dict[str, Any]] = json_()  # e.g. {"vehicle_specific": bool, "notes": str}
    status: Mapped[str] = text(20, default="draft")  # draft | published | retired


class Membership(Base, UUIDMixin, DocMixin):
    """Sold prepaid membership contract. Retains sold terms in `snapshot` even if plan changes or retires (FR-080)."""

    __tablename__ = "memberships"
    __table_args__ = (
        Index("ix_membership_customer_status", "customer_id", "status"),
    )

    branch_id: Mapped[uuid.UUID] = ref("branches")
    plan_id: Mapped[uuid.UUID] = ref("plans")
    customer_id: Mapped[uuid.UUID] = ref("customers")
    vehicle_id: Mapped[Optional[uuid.UUID]] = ref("vehicles", null=True)
    starts_at: Mapped[datetime] = instant()
    ends_at: Mapped[datetime] = instant()
    sale_ref: Mapped[str] = text(120, index=True)
    payment_id: Mapped[Optional[uuid.UUID]] = ref("payments", null=True)
    activated_at: Mapped[Optional[datetime]] = instant(null=True)
    snapshot: Mapped[dict[str, Any]] = json_()  # frozen plan terms at sale: code, revision, benefit_service_id, included_count, valid_days, price, currency, terms


class Redemption(Base, UUIDMixin, DocMixin):
    """Reserved or committed use of a membership benefit (FR-083, FR-084, FR-087)."""

    __tablename__ = "redemptions"
    __table_args__ = (
        CheckConstraint("units > 0", name="ck_redemption_units"),
        Index("ix_redemption_membership_status", "membership_id", "status"),
    )

    branch_id: Mapped[uuid.UUID] = ref("branches")
    membership_id: Mapped[uuid.UUID] = ref("memberships")
    job_id: Mapped[Optional[uuid.UUID]] = ref("jobs", null=True)
    booking_id: Mapped[Optional[uuid.UUID]] = ref("bookings", null=True)
    vehicle_id: Mapped[Optional[uuid.UUID]] = ref("vehicles", null=True)
    units: Mapped[int] = number(1)
    held_until: Mapped[Optional[datetime]] = instant(null=True)
    committed_at: Mapped[Optional[datetime]] = instant(null=True)
    reversal_ref: Mapped[Optional[str]] = text(120, null=True, index=True)


class Point(Base, UUIDMixin):
    """Immutable loyalty points ledger (FR-085, FR-086)."""

    __tablename__ = "points"
    __table_args__ = (
        CheckConstraint("delta <> 0", name="ck_point_delta_nonzero"),
        Index("ix_points_customer_event", "customer_id", "event_at"),
    )

    branch_id: Mapped[uuid.UUID] = ref("branches")
    customer_id: Mapped[uuid.UUID] = ref("customers")
    invoice_id: Mapped[uuid.UUID] = ref("invoices")
    credit_id: Mapped[Optional[uuid.UUID]] = ref("credits", null=True)
    delta: Mapped[int] = number()
    reason: Mapped[str] = text(300)
    prior_id: Mapped[Optional[uuid.UUID]] = ref("points", null=True)
    event_at: Mapped[datetime] = instant(default=utc_now)
