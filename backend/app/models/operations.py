"""M04 Bays and equipment, M05 Bookings and walk-in queue, M07 Wash and detailing operations."""
from sqlalchemy import DDL, CheckConstraint, Index, UniqueConstraint, event

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import DocMixin, UTCDateTime, UUIDMixin, VersionMixin


class Bay(Base, UUIDMixin, VersionMixin):
    __tablename__ = "bays"
    __table_args__ = (UniqueConstraint("branch_id", "code", name="uq_bay_code"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    code: Mapped[str] = text(20)
    capability: Mapped[str] = text(20)
    max_class: Mapped[str] = text(20)
    active: Mapped[bool] = flag(True)
    blocked_reason: Mapped[Optional[str]] = text(300, null=True)


class Equipment(Base, UUIDMixin, VersionMixin):
    __tablename__ = "equipment"
    __table_args__ = (UniqueConstraint("branch_id", "asset_tag", name="uq_equipment_tag"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    asset_tag: Mapped[str] = text(40)
    kind: Mapped[str] = text(40)
    service_due: Mapped[date] = mapped_column(Date, nullable=False)
    available: Mapped[bool] = flag(True)


class Booking(Base, UUIDMixin, DocMixin):
    __tablename__ = "bookings"

    customer_id: Mapped[uuid.UUID] = ref("customers")
    vehicle_id: Mapped[uuid.UUID] = ref("vehicles")
    branch_id: Mapped[uuid.UUID] = ref("branches")
    requested_at: Mapped[datetime] = instant()
    channel: Mapped[str] = text(20)
    scope: Mapped[dict[str, Any]] = json_()  # {"class_code", "items": [...], "stages": [...]} as they were when booked
    promised_at: Mapped[Optional[datetime]] = instant(null=True)
    hold_until: Mapped[Optional[datetime]] = instant(null=True)
    cancellation_policy: Mapped[dict[str, Any]] = json_()
    revision: Mapped[int] = number(1)  # of the schedule: reminders for an older one are not sent
    closing_reason: Mapped[Optional[str]] = text(300, null=True)
    deposit_decision: Mapped[Optional[str]] = text(20, null=True)  # none | review | forfeit


class Ticket(Base, UUIDMixin, DocMixin):
    __tablename__ = "tickets"
    __table_args__ = (UniqueConstraint("branch_id", "business_date", "token", name="uq_ticket_token"),
                      Index("uq_ticket_booking", "booking_id", unique=True))

    booking_id: Mapped[Optional[uuid.UUID]] = ref("bookings", null=True)
    vehicle_id: Mapped[uuid.UUID] = ref("vehicles")
    customer_id: Mapped[uuid.UUID] = ref("customers")
    branch_id: Mapped[uuid.UUID] = ref("branches")
    token: Mapped[str] = text(10)
    business_date: Mapped[date] = mapped_column(Date, nullable=False)
    arrival_at: Mapped[datetime] = instant(default=utc_now)
    priority_reason: Mapped[Optional[str]] = text(200, null=True)
    called_at: Mapped[Optional[datetime]] = instant(null=True)
    counter: Mapped[Optional[str]] = text(30, null=True)


class Waitlist(Base, UUIDMixin, VersionMixin):
    __tablename__ = "waitlist"

    customer_id: Mapped[uuid.UUID] = ref("customers")
    vehicle_id: Mapped[uuid.UUID] = ref("vehicles")
    branch_id: Mapped[uuid.UUID] = ref("branches")
    earliest: Mapped[datetime] = instant()
    latest: Mapped[datetime] = instant()
    requirements: Mapped[dict[str, Any]] = json_()
    offer_until: Mapped[Optional[datetime]] = instant(null=True)
    offered_start: Mapped[Optional[datetime]] = instant(null=True)
    booking_id: Mapped[Optional[uuid.UUID]] = ref("bookings", null=True)
    status: Mapped[str] = text(20, default="waiting")  # waiting | offered | accepted


class Reminder(Base, UUIDMixin, VersionMixin):
    __tablename__ = "reminders"

    booking_id: Mapped[uuid.UUID] = ref("bookings")
    branch_id: Mapped[uuid.UUID] = ref("branches")
    channel: Mapped[str] = text(20)
    scheduled_at: Mapped[datetime] = instant()
    revision: Mapped[int] = number()
    delivery_ref: Mapped[Optional[str]] = text(64, null=True, index=True)
    status: Mapped[str] = text(20, default="scheduled")  # scheduled | sent | suppressed


class Job(Base, UUIDMixin, DocMixin):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("inspection_id", name="uq_job_inspection"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    inspection_id: Mapped[uuid.UUID] = ref("inspections")
    estimate_id: Mapped[uuid.UUID] = ref("estimates")
    opened_at: Mapped[datetime] = instant(default=utc_now)
    promised_at: Mapped[datetime] = instant()
    original_promised_at: Mapped[datetime] = instant()
    finished_at: Mapped[Optional[datetime]] = instant(null=True)
    lead_id: Mapped[uuid.UUID] = ref("users")
    customer_id: Mapped[uuid.UUID] = ref("customers")
    vehicle_id: Mapped[uuid.UUID] = ref("vehicles")
    cancel_reason: Mapped[Optional[str]] = text(300, null=True)


class Stage(Base, UUIDMixin, DocMixin):
    __tablename__ = "stages"
    __table_args__ = (UniqueConstraint("job_id", "sequence_no", name="uq_stage_sequence"), CheckConstraint("planned_min > 0", name="ck_stage_minutes"))

    branch_id: Mapped[uuid.UUID] = ref("branches")
    job_id: Mapped[uuid.UUID] = ref("jobs")
    service_id: Mapped[uuid.UUID] = ref("services")
    sequence_no: Mapped[int] = number()
    predecessor_id: Mapped[Optional[uuid.UUID]] = ref("stages", null=True)
    planned_min: Mapped[int] = number()
    started_at: Mapped[Optional[datetime]] = instant(null=True)
    ended_at: Mapped[Optional[datetime]] = instant(null=True)
    ready_after: Mapped[Optional[datetime]] = instant(null=True)
    checklist: Mapped[list[dict[str, Any]]] = json_(list)
    # Copies of the service as it was sold, and the material standard that was valid when the job was opened (FR-078)
    snapshot: Mapped[dict[str, Any]] = json_()
    standards: Mapped[list[dict[str, Any]]] = json_(list)
    is_rework: Mapped[bool] = flag()


class Allocation(Base, UUIDMixin, DocMixin):
    __tablename__ = "allocations"
    __table_args__ = (CheckConstraint("ends_at > starts_at", name="ck_allocation_interval"), Index("ix_allocation_bay_time", "bay_id", "starts_at"))

    branch_id: Mapped[uuid.UUID] = ref("branches")
    bay_id: Mapped[uuid.UUID] = ref("bays")
    booking_id: Mapped[Optional[uuid.UUID]] = ref("bookings", null=True)
    stage_id: Mapped[Optional[uuid.UUID]] = ref("stages", null=True)
    starts_at: Mapped[datetime] = instant()
    ends_at: Mapped[datetime] = instant()
    hold_until: Mapped[Optional[datetime]] = instant(null=True)
    buffer_min: Mapped[int] = number(0)
    equipment_id: Mapped[Optional[uuid.UUID]] = ref("equipment", null=True)
    blocked_until: Mapped[datetime] = instant()  # ends_at + buffer_min: cleaning keeps the bay closed (FR-033)
    sequence_no: Mapped[int] = number(1)
    service_id: Mapped[Optional[uuid.UUID]] = ref("services", null=True)
    release_reason: Mapped[Optional[str]] = text(300, null=True)


# FR-027/029: whatever the application does, PostgreSQL refuses two active claims on one bay or one machine
for _column, _name in (("bay_id", "ex_allocation_bay"), ("equipment_id", "ex_allocation_equipment")):
    event.listen(
        Allocation.__table__, "after_create",
        DDL(f"ALTER TABLE allocations ADD CONSTRAINT {_name} EXCLUDE USING gist ({_column} WITH =, tstzrange(starts_at, blocked_until) WITH &&) "
            f"WHERE (status IN ('held', 'confirmed'){' AND equipment_id IS NOT NULL' if _column == 'equipment_id' else ''})").execute_if(dialect="postgresql"),
    )
event.listen(Allocation.__table__, "before_create", DDL("CREATE EXTENSION IF NOT EXISTS btree_gist").execute_if(dialect="postgresql"))


class Outage(Base, UUIDMixin, VersionMixin):
    __tablename__ = "outages"
    __table_args__ = (CheckConstraint("(bay_id IS NULL) <> (equipment_id IS NULL)", name="ck_outage_one_resource"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    bay_id: Mapped[Optional[uuid.UUID]] = ref("bays", null=True)
    equipment_id: Mapped[Optional[uuid.UUID]] = ref("equipment", null=True)
    start_at: Mapped[datetime] = instant()
    end_at: Mapped[datetime] = instant()
    reason: Mapped[str] = text(300)
    cleared_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    cleared_at: Mapped[Optional[datetime]] = instant(null=True)
    status: Mapped[str] = text(20, default="open")  # open | cleared


class Change(Base, UUIDMixin, DocMixin):
    __tablename__ = "changes"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    job_id: Mapped[uuid.UUID] = ref("jobs")
    estimate_id: Mapped[uuid.UUID] = ref("estimates")
    reason: Mapped[str] = text(500)
    requested_by: Mapped[uuid.UUID] = ref("users")
    decision_at: Mapped[Optional[datetime]] = instant(null=True)
    evidence_ref: Mapped[Optional[str]] = text(200, null=True)
    approved_by_ref: Mapped[Optional[str]] = text(150, null=True)
    delta: Mapped[Decimal] = money()


class StageEvent(Base, UUIDMixin):
    """Ledger: rows are added, never changed. A correction is a new row that names the old one."""

    __tablename__ = "stage_events"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    stage_id: Mapped[uuid.UUID] = ref("stages")
    actor_id: Mapped[uuid.UUID] = ref("users")
    kind: Mapped[str] = text(20)  # start | pause | resume | complete | stop | note | correction
    event_at: Mapped[datetime] = instant(default=utc_now)
    reason: Mapped[Optional[str]] = text(500, null=True)
    evidence: Mapped[dict[str, Any]] = json_()
    corrects_id: Mapped[Optional[uuid.UUID]] = ref("stage_events", null=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now, nullable=False)
