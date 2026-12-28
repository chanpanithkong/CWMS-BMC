"""Records the platform keeps beside the SRS tables: grants and terminals (M01), operation keys and review tasks."""
from sqlalchemy import Index, UniqueConstraint

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import JSONType, TimestampMixin, UUIDMixin, VersionMixin


class Grant(Base, UUIDMixin, VersionMixin):
    """FR-005/006: a role in one branch, from one moment to another. Without an active grant there is no access to a branch."""

    __tablename__ = "grants"

    user_id: Mapped[uuid.UUID] = ref("users")
    branch_id: Mapped[uuid.UUID] = ref("branches")
    role_code: Mapped[str] = text(40, index=True)
    starts_at: Mapped[datetime] = instant()
    ends_at: Mapped[Optional[datetime]] = instant(null=True)
    status: Mapped[str] = text(20, default="draft")  # draft | active | revoked


class Terminal(Base, UUIDMixin, VersionMixin):
    __tablename__ = "terminals"

    branch_id: Mapped[uuid.UUID] = ref("branches")
    device_ref: Mapped[str] = text(80, unique=True)
    printer_profile: Mapped[str] = text(40, default="80MM")
    paired_at: Mapped[Optional[datetime]] = instant(null=True)
    status: Mapped[str] = text(20, default="unpaired")  # unpaired | paired | revoked
    token_hash: Mapped[Optional[str]] = text(64, null=True, unique=True)


class OperationKey(Base, UUIDMixin, TimestampMixin):
    """SRS 15.1: the same key with the same body returns the first answer, with another body a conflict."""

    __tablename__ = "operation_keys"
    __table_args__ = (UniqueConstraint("user_id", "key", name="uq_operation_key"),)

    user_id: Mapped[uuid.UUID] = ref("users", ondelete="CASCADE")
    key: Mapped[str] = text(100)
    digest: Mapped[str] = text(64)
    branch_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True)
    response: Mapped[Optional[dict[str, Any]]] = mapped_column(JSONType, nullable=True)


class ReviewTask(Base, UUIDMixin, VersionMixin):
    """Something a person has to look at: an affected reservation, an unclear deposit, a payment that does not match."""

    __tablename__ = "review_tasks"
    __table_args__ = (Index("ix_review_open", "branch_id", "status"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    kind: Mapped[str] = text(40, index=True)
    title: Mapped[str] = text(300)
    ref_type: Mapped[str] = text(40)
    ref_id: Mapped[str] = text(64, index=True)
    href: Mapped[Optional[str]] = text(200, null=True)
    status: Mapped[str] = text(20, default="open")  # open | closed
    decision: Mapped[Optional[str]] = text(null=True)
    closed_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
