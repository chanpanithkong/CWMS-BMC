"""M02 Customers and vehicles."""
from sqlalchemy import Index, UniqueConstraint

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import UUIDMixin, VersionMixin

# Smallest to largest; a bay takes its own size and everything smaller (FR-025)
VEHICLE_CLASSES = ["MOTO", "SEDAN", "SUV", "PICKUP", "VAN", "TRUCK"]


class Customer(Base, UUIDMixin, VersionMixin):
    __tablename__ = "customers"

    name: Mapped[str] = text(150, index=True)
    phone: Mapped[Optional[str]] = text(30, null=True, index=True)
    preferred_language: Mapped[str] = text(5, default="km")
    contact_token: Mapped[Optional[str]] = text(60, null=True, index=True)
    status: Mapped[str] = text(20, default="active")  # active | merged
    merged_into_id: Mapped[Optional[uuid.UUID]] = ref("customers", null=True)


class Vehicle(Base, UUIDMixin, VersionMixin):
    __tablename__ = "vehicles"
    __table_args__ = (UniqueConstraint("registration_region", "normalized_plate", name="uq_vehicle_region_plate"),)

    registration_region: Mapped[Optional[str]] = text(40, null=True)
    plate: Mapped[Optional[str]] = text(40, null=True)
    normalized_plate: Mapped[Optional[str]] = text(40, null=True, index=True)
    make: Mapped[str] = text(60)
    model: Mapped[Optional[str]] = text(60, null=True)
    colour: Mapped[str] = text(40)
    class_code: Mapped[str] = text(20, index=True)
    temporary_ref: Mapped[Optional[str]] = text(40, null=True, unique=True)
    distinguishing: Mapped[Optional[str]] = text(300, null=True)
    verified_at: Mapped[Optional[datetime]] = instant(null=True)


class Custodian(Base, UUIDMixin, VersionMixin):
    """Who has something to do with a vehicle. Only an owner or a collector may take it away (FR-013)."""

    __tablename__ = "custodians"

    vehicle_id: Mapped[uuid.UUID] = ref("vehicles")
    customer_id: Mapped[uuid.UUID] = ref("customers")
    authority: Mapped[str] = text(20)  # owner | collector | contact
    valid_until: Mapped[Optional[datetime]] = instant(null=True)
    proof_ref: Mapped[Optional[str]] = text(200, null=True)
    status: Mapped[str] = text(20, default="draft")  # draft | assigned | revoked


class Consent(Base, UUIDMixin, VersionMixin):
    __tablename__ = "consents"
    __table_args__ = (Index("ix_consent_customer_purpose", "customer_id", "purpose"),)

    customer_id: Mapped[uuid.UUID] = ref("customers")
    purpose: Mapped[str] = text(30)  # intake_photo | service_updates | marketing
    channel: Mapped[str] = text(20)
    decision: Mapped[str] = text(20)  # granted | declined | withdrawn
    at_time: Mapped[datetime] = instant(default=utc_now)
    evidence_ref: Mapped[Optional[str]] = text(200, null=True)
    withdrawn_at: Mapped[Optional[datetime]] = instant(null=True)
