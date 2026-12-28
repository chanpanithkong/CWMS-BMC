"""M13 Fleet accounts: accounts, fleet_units, authorizations, statements."""
from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import DocMixin, UUIDMixin, VersionMixin


class FleetAccount(Base, UUIDMixin, VersionMixin):
    """Corporate / fleet credit account (FR-105, FR-106)."""

    __tablename__ = "accounts"
    __table_args__ = (
        CheckConstraint("credit_limit >= 0", name="ck_account_credit_limit"),
        CheckConstraint("terms_days >= 0", name="ck_account_terms_days"),
    )

    name: Mapped[str] = text(160, unique=True, index=True)
    credit_limit: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3, default="USD")
    terms_days: Mapped[int] = number(30)
    active: Mapped[bool] = flag(False)
    status: Mapped[str] = text(20, default="pending")  # pending | active | suspended
    approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    approved_at: Mapped[Optional[datetime]] = instant(null=True)
    suspended_reason: Mapped[Optional[str]] = text(300, null=True)


class FleetUnit(Base, UUIDMixin, VersionMixin):
    """Vehicle enrolled under a fleet account with effective dates and cost centre (FR-107, FR-108)."""

    __tablename__ = "fleet_units"
    __table_args__ = (
        Index("ix_fleet_unit_vehicle_account", "vehicle_id", "account_id"),
    )

    account_id: Mapped[uuid.UUID] = ref("accounts")
    vehicle_id: Mapped[uuid.UUID] = ref("vehicles")
    valid_from: Mapped[date] = mapped_column(Date, nullable=False)
    valid_to: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    cost_centre: Mapped[str] = text(80)
    status: Mapped[str] = text(20, default="draft")  # draft | enrolled | removed


class Authorization(Base, UUIDMixin, VersionMixin):
    """Fleet approval for a specific job scope and spending ceiling (FR-109, FR-110)."""

    __tablename__ = "authorizations"
    __table_args__ = (
        CheckConstraint("ceiling > 0", name="ck_authorization_ceiling"),
        Index("ix_authorization_job_status", "job_id", "status"),
    )

    branch_id: Mapped[uuid.UUID] = ref("branches")
    fleet_unit_id: Mapped[uuid.UUID] = ref("fleet_units")
    job_id: Mapped[uuid.UUID] = ref("jobs")
    ceiling: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3, default="USD")
    approved_scope: Mapped[dict[str, Any]] = json_()  # {"estimate_id": ..., "lines": [...], "total": ...}
    reference: Mapped[str] = text(120, index=True)
    expires_at: Mapped[datetime] = instant()
    status: Mapped[str] = text(20, default="draft")  # draft | approved | revoked
    approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    revoked_reason: Mapped[Optional[str]] = text(300, null=True)
    cost_centre: Mapped[str] = text(80, default="")  # frozen historic cost centre from fleet_unit at approval (FR-108)


class Statement(Base, UUIDMixin, DocMixin):
    """Periodic fleet billing statement grouping eligible fleet invoices once per cycle (FR-111, FR-112)."""

    __tablename__ = "statements"
    __table_args__ = (
        UniqueConstraint("account_id", "period_start", "period_end", name="uq_statement_account_period"),
        CheckConstraint("total >= 0", name="ck_statement_total"),
        CheckConstraint("settled >= 0", name="ck_statement_settled"),
    )

    branch_id: Mapped[uuid.UUID] = ref("branches")
    account_id: Mapped[uuid.UUID] = ref("accounts")
    currency: Mapped[str] = text(3, default="USD")
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    total: Mapped[Decimal] = money()
    allocations: Mapped[list[dict[str, Any]]] = json_(list)  # [{invoice_id, doc_no, issued_at, cost_centre, total, allocated, open}]
    settled: Mapped[Decimal] = money()
    issued_at: Mapped[Optional[datetime]] = instant(null=True)
