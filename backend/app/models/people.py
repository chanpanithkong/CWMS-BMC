"""M14 Staff scheduling and incentives, M15 Reporting and integrations."""
from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import DocMixin, UTCDateTime, UUIDMixin, VersionMixin


class Roster(Base, UUIDMixin, VersionMixin):
    __tablename__ = "rosters"
    __table_args__ = (CheckConstraint("ends_at > starts_at", name="ck_roster_interval"),)

    user_id: Mapped[uuid.UUID] = ref("users")
    branch_id: Mapped[uuid.UUID] = ref("branches")
    starts_at: Mapped[datetime] = instant()
    ends_at: Mapped[datetime] = instant()
    skills: Mapped[list[str]] = json_(list)
    status: Mapped[str] = text(20, default="draft")  # draft | published | withdrawn


class Assignment(Base, UUIDMixin, VersionMixin):
    __tablename__ = "assignments"
    __table_args__ = (CheckConstraint("share > 0 AND share <= 100", name="ck_assignment_share"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    roster_id: Mapped[uuid.UUID] = ref("rosters")
    user_id: Mapped[uuid.UUID] = ref("users")  # of the roster, kept here for the "my work" lists
    stage_id: Mapped[uuid.UUID] = ref("stages")
    starts_at: Mapped[datetime] = instant()
    ends_at: Mapped[datetime] = instant()
    share: Mapped[Decimal] = mapped_column(Rate, nullable=False, default=Decimal("100"))  # percent of the work on the stage
    exclusive: Mapped[bool] = flag(True)
    status: Mapped[str] = text(20, default="planned")  # planned | assigned | released


class TimeEntry(Base, UUIDMixin, VersionMixin):
    __tablename__ = "time_entries"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    assignment_id: Mapped[uuid.UUID] = ref("assignments")
    user_id: Mapped[uuid.UUID] = ref("users")
    clock_in: Mapped[Optional[datetime]] = instant(null=True)
    clock_out: Mapped[Optional[datetime]] = instant(null=True)
    paused_min: Mapped[int] = number(0)
    approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    edited_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)  # typed by hand: not counted before approval (FR-118)
    status: Mapped[str] = text(20, default="ready")  # ready | running | recorded | pending | approved


class Incentive(Base, UUIDMixin, DocMixin):
    __tablename__ = "incentives"
    __table_args__ = (Index("ix_incentive_invoice_user", "invoice_id", "user_id"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    invoice_id: Mapped[uuid.UUID] = ref("invoices")
    user_id: Mapped[uuid.UUID] = ref("users")
    eligible: Mapped[Decimal] = money()
    rate: Mapped[Decimal] = mapped_column(Rate, nullable=False)  # percent
    share: Mapped[Decimal] = mapped_column(Rate, nullable=False)  # percent
    accrued: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3, default="USD")
    reversal_id: Mapped[Optional[uuid.UUID]] = ref("incentives", null=True)  # the entry that this one takes back
    credit_id: Mapped[Optional[uuid.UUID]] = ref("credits", null=True)  # the credit that caused the adjustment


class ReportRun(Base, UUIDMixin, VersionMixin):
    __tablename__ = "reports"

    owner_id: Mapped[uuid.UUID] = ref("users")
    branch_id: Mapped[Optional[uuid.UUID]] = ref("branches", null=True)
    filters: Mapped[dict[str, Any]] = json_()
    report_code: Mapped[str] = text(20, index=True)
    result: Mapped[dict[str, Any]] = json_()
    artifact_ref: Mapped[Optional[str]] = text(255, null=True)
    storage: Mapped[Optional[str]] = text(10, null=True)
    expires_at: Mapped[datetime] = instant()


class Message(Base, UUIDMixin, VersionMixin):
    __tablename__ = "messages"
    __table_args__ = (UniqueConstraint("channel", "event_ref", name="uq_message_event"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    customer_id: Mapped[Optional[uuid.UUID]] = ref("customers", null=True)
    channel: Mapped[str] = text(20)
    purpose: Mapped[str] = text(30, default="service_updates")
    event_ref: Mapped[str] = text(150, index=True)
    payload_ref: Mapped[str] = text(150)
    body: Mapped[str] = text(1000)
    attempts: Mapped[int] = number(0)
    next_at: Mapped[Optional[datetime]] = instant(null=True)
    acknowledged_at: Mapped[Optional[datetime]] = instant(null=True)
    status: Mapped[str] = text(20, default="queued")  # queued | sent | failed | suppressed
    last_error: Mapped[Optional[str]] = text(300, null=True)


class ProviderEvent(Base, UUIDMixin):
    """Ledger of what payment providers told us, also the messages we did not believe."""

    __tablename__ = "events"
    __table_args__ = (UniqueConstraint("provider", "event_ref", "payload_hash", name="uq_provider_event"),)

    branch_id: Mapped[Optional[uuid.UUID]] = ref("branches", null=True)
    provider: Mapped[str] = text(40)
    event_ref: Mapped[str] = text(100, index=True)
    payload_hash: Mapped[str] = text(64)
    payload: Mapped[dict[str, Any]] = json_()
    received_at: Mapped[datetime] = instant(default=utc_now)
    outcome: Mapped[str] = text(20)  # matched | unverified | mismatch | unmatched | conflict | uncertain | failed | reconciled
    payment_id: Mapped[Optional[uuid.UUID]] = ref("payments", null=True)
    refund_id: Mapped[Optional[uuid.UUID]] = ref("refunds", null=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now, nullable=False)
