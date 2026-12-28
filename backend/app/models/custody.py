"""M06 Intake and key custody, M08 Quality and collection."""
from sqlalchemy import UniqueConstraint

from app.core.database import Base
from app.models._types import *  # noqa: F403
from sqlalchemy import ForeignKey
from app.models.base import DocMixin, UTCDateTime, UUIDMixin, VersionMixin

ZONES = ["front", "hood", "roof", "rear", "left_front_door", "left_rear_door", "right_front_door", "right_rear_door", "wheels", "glass", "interior", "boot"]


class Inspection(Base, UUIDMixin, VersionMixin):
    __tablename__ = "inspections"

    doc_no: Mapped[str] = text(40, unique=True)
    branch_id: Mapped[uuid.UUID] = ref("branches")
    ticket_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tickets.id", ondelete="RESTRICT"), unique=True, nullable=False)
    vehicle_id: Mapped[uuid.UUID] = ref("vehicles")
    customer_id: Mapped[uuid.UUID] = ref("customers")
    inspector_id: Mapped[uuid.UUID] = ref("users")
    condition_map: Mapped[dict[str, Any]] = json_()  # {"left_front_door": [{"kind": "scratch", "note": ""}]}
    belongings: Mapped[list[str]] = json_(list)
    acknowledged_at: Mapped[Optional[datetime]] = instant(null=True)
    acknowledged_by: Mapped[Optional[str]] = text(150, null=True)
    exception_reason: Mapped[Optional[str]] = text(500, null=True)
    photo_decision: Mapped[str] = text(20, default="declined")
    registration: Mapped[dict[str, Any]] = json_()  # the vehicle as it was registered on this day
    status: Mapped[str] = text(20, default="recorded")  # recorded | acknowledged | exception


class Photo(Base, UUIDMixin, VersionMixin):
    __tablename__ = "photos"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    inspection_id: Mapped[uuid.UUID] = ref("inspections")
    stage_id: Mapped[Optional[uuid.UUID]] = ref("stages", null=True)
    purpose: Mapped[str] = text(30)
    zone: Mapped[str] = text(30)
    object_ref: Mapped[str] = text(255, unique=True)
    storage: Mapped[str] = text(10, default="LOCAL")
    content_type: Mapped[str] = text(40)
    checksum: Mapped[str] = text(64)
    consent_id: Mapped[uuid.UUID] = ref("consents")
    captured_at: Mapped[datetime] = instant(default=utc_now)
    expires_at: Mapped[Optional[datetime]] = instant(null=True)
    redacted_at: Mapped[Optional[datetime]] = instant(null=True)
    redaction_reason: Mapped[Optional[str]] = text(300, null=True)
    status: Mapped[str] = text(20, default="stored")  # stored | redacted | deleted


class KeyEvent(Base, UUIDMixin):
    """Ledger of who took which key. Rows are never changed."""

    __tablename__ = "key_events"
    # One successor per event: two people cannot both take the key from the same holder (FR-048)
    __table_args__ = (UniqueConstraint("previous_id", name="uq_key_event_successor"),)

    inspection_id: Mapped[uuid.UUID] = ref("inspections")
    tag: Mapped[str] = text(20, index=True)
    actor_id: Mapped[uuid.UUID] = ref("users")
    recipient_ref: Mapped[str] = text(150)
    action: Mapped[str] = text(20)  # checkin | transfer | reconcile | return
    event_at: Mapped[datetime] = instant(default=utc_now)
    previous_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("key_events.id", ondelete="RESTRICT"), nullable=True)
    branch_id: Mapped[uuid.UUID] = ref("branches")
    reason: Mapped[Optional[str]] = text(300, null=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now, nullable=False)


class KeyCustody(Base, UUIDMixin):
    """The tags in use now. The unique constraints make a second holder impossible (FR-047, NFR-28); the row goes when the key goes back."""

    __tablename__ = "key_custody"
    __table_args__ = (UniqueConstraint("branch_id", "tag", name="uq_active_tag"), UniqueConstraint("inspection_id", name="uq_active_key"))

    branch_id: Mapped[uuid.UUID] = ref("branches")
    tag: Mapped[str] = text(20)
    inspection_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("inspections.id", ondelete="RESTRICT"), nullable=False)
    holder_ref: Mapped[str] = text(150)
    last_event_id: Mapped[uuid.UUID] = ref("key_events")
    since: Mapped[datetime] = instant(default=utc_now)


class Estimate(Base, UUIDMixin, DocMixin):
    __tablename__ = "estimates"
    __table_args__ = (UniqueConstraint("inspection_id", "revision", name="uq_estimate_revision"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    inspection_id: Mapped[uuid.UUID] = ref("inspections")
    revision: Mapped[int] = number()
    lines: Mapped[list[dict[str, Any]]] = json_(list)
    stages: Mapped[list[dict[str, Any]]] = json_(list)
    promotions: Mapped[list[str]] = json_(list)
    gross: Mapped[Decimal] = money()
    discount: Mapped[Decimal] = money()
    tax: Mapped[Decimal] = money()
    total: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3, default="USD")
    evidence_ref: Mapped[Optional[str]] = text(200, null=True)
    accepted_at: Mapped[Optional[datetime]] = instant(null=True)
    accepted_by: Mapped[Optional[str]] = text(150, null=True)
    expires_at: Mapped[datetime] = instant()
    supersedes_id: Mapped[Optional[uuid.UUID]] = ref("estimates", null=True)
    promised_at: Mapped[datetime] = instant()


class Check(Base, UUIDMixin, VersionMixin):
    __tablename__ = "checks"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    job_id: Mapped[uuid.UUID] = ref("jobs")
    stage_id: Mapped[Optional[uuid.UUID]] = ref("stages", null=True)
    template_revision: Mapped[int] = number(1)
    results: Mapped[list[dict[str, Any]]] = json_(list)  # [{"key", "label", "passed", "mandatory", "zone", "note"}]
    reviewer_id: Mapped[uuid.UUID] = ref("users")
    checked_at: Mapped[datetime] = instant(default=utc_now)
    passed: Mapped[bool] = flag()
    status: Mapped[str] = text(20)  # passed | failed | approved
    approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)


class Rework(Base, UUIDMixin, DocMixin):
    __tablename__ = "reworks"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    job_id: Mapped[uuid.UUID] = ref("jobs")
    check_id: Mapped[uuid.UUID] = ref("checks")
    stage_id: Mapped[uuid.UUID] = ref("stages")
    reason: Mapped[str] = text(500)
    owner_id: Mapped[uuid.UUID] = ref("users")
    opened_at: Mapped[datetime] = instant(default=utc_now)
    closed_at: Mapped[Optional[datetime]] = instant(null=True)
    recheck_id: Mapped[Optional[uuid.UUID]] = ref("checks", null=True)


class Handover(Base, UUIDMixin, DocMixin):
    __tablename__ = "handovers"
    __table_args__ = (UniqueConstraint("job_id", name="uq_handover_job"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id", ondelete="RESTRICT"), nullable=False)
    custodian_id: Mapped[uuid.UUID] = ref("custodians")
    collector_ref: Mapped[str] = text(150)
    verification_ref: Mapped[Optional[str]] = text(200, null=True)
    key_event_id: Mapped[Optional[uuid.UUID]] = ref("key_events", null=True)
    released_at: Mapped[Optional[datetime]] = instant(null=True)
    approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    exception_reason: Mapped[Optional[str]] = text(500, null=True)


class Incident(Base, UUIDMixin, DocMixin):
    __tablename__ = "incidents"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    job_id: Mapped[uuid.UUID] = ref("jobs")
    zone: Mapped[str] = text(30)
    description: Mapped[str] = text(1000)
    evidence_refs: Mapped[list[str]] = json_(list)
    owner_id: Mapped[uuid.UUID] = ref("users")
    decision: Mapped[Optional[str]] = text(1000, null=True)
    hold: Mapped[bool] = flag(True)
