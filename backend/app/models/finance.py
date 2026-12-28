"""M11 Billing and checkout, M12 Payments and reconciliation."""
from sqlalchemy import CheckConstraint, ForeignKey, Index, UniqueConstraint, text as sql

from app.core.database import Base
from app.models._types import *  # noqa: F403
from app.models.base import DocMixin, UTCDateTime, UUIDMixin, VersionMixin


class Invoice(Base, UUIDMixin, DocMixin):
    __tablename__ = "invoices"
    # One live invoice per job; a voided one makes room for the next
    __table_args__ = (Index("uq_invoice_job", "job_id", unique=True, postgresql_where=sql("status <> 'voided'"), sqlite_where=sql("status <> 'voided'")),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    job_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("jobs.id", ondelete="RESTRICT"), nullable=True)
    membership_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True)  # phase 2
    authorization_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True)  # phase 2
    estimate_id: Mapped[Optional[uuid.UUID]] = ref("estimates", null=True)
    customer_id: Mapped[uuid.UUID] = ref("customers")
    currency: Mapped[str] = text(3, default="USD")
    subtotal: Mapped[Decimal] = money()
    discount: Mapped[Decimal] = money()
    tax: Mapped[Decimal] = money()
    total: Mapped[Decimal] = money()
    paid: Mapped[Decimal] = money()  # applied payments
    credited: Mapped[Decimal] = money()  # posted credits
    refunded: Mapped[Decimal] = money()  # paid refunds
    issued_at: Mapped[Optional[datetime]] = instant(null=True)
    settled_at: Mapped[Optional[datetime]] = instant(null=True)
    voided_at: Mapped[Optional[datetime]] = instant(null=True)
    void_reason: Mapped[Optional[str]] = text(300, null=True)
    snapshot: Mapped[dict[str, Any]] = json_()

    @property
    def balance(self) -> Decimal:
        return self.total - self.credited - self.paid + self.refunded


class InvoiceLine(Base, UUIDMixin, VersionMixin):
    __tablename__ = "lines"
    __table_args__ = (UniqueConstraint("invoice_id", "source_ref", name="uq_line_source"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    invoice_id: Mapped[uuid.UUID] = ref("invoices", ondelete="CASCADE")
    service_id: Mapped[Optional[uuid.UUID]] = ref("services", null=True)
    package_id: Mapped[Optional[uuid.UUID]] = ref("packages", null=True)
    source_ref: Mapped[str] = text(100)  # the line of the accepted estimate it bills
    description: Mapped[str] = text(200)
    description_km: Mapped[Optional[str]] = text(200, null=True)
    gross: Mapped[Decimal] = money()
    discount: Mapped[Decimal] = money()
    tax: Mapped[Decimal] = money()
    net: Mapped[Decimal] = money()  # gross - discount, before tax
    verified_at: Mapped[Optional[datetime]] = instant(null=True)


class Credit(Base, UUIDMixin, DocMixin):
    __tablename__ = "credits"
    __table_args__ = (CheckConstraint("amount > 0", name="ck_credit_amount"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    invoice_id: Mapped[uuid.UUID] = ref("invoices")
    line_id: Mapped[uuid.UUID] = ref("lines")
    amount: Mapped[Decimal] = money()  # before tax, never more than the net line
    tax: Mapped[Decimal] = money()
    reason: Mapped[str] = text(500)
    approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    requested_by: Mapped[uuid.UUID] = ref("users")
    posted_at: Mapped[Optional[datetime]] = instant(null=True)


class Document(Base, UUIDMixin, VersionMixin):
    __tablename__ = "documents"
    __table_args__ = (UniqueConstraint("invoice_id", "locale", "copy_no", name="uq_document_copy"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    invoice_id: Mapped[uuid.UUID] = ref("invoices")
    locale: Mapped[str] = text(5)
    artifact_ref: Mapped[str] = text(255, unique=True)
    storage: Mapped[str] = text(10, default="LOCAL")
    template_version: Mapped[int] = number(1)
    copy_no: Mapped[int] = number(1)
    payload: Mapped[dict[str, Any]] = json_()  # what the first print showed; every copy prints the same


class Shift(Base, UUIDMixin, DocMixin):
    __tablename__ = "shifts"
    __table_args__ = (
        Index("uq_shift_cashier", "cashier_id", unique=True, postgresql_where=sql("status = 'open'"), sqlite_where=sql("status = 'open'")),
        Index("uq_shift_terminal", "terminal_id", unique=True, postgresql_where=sql("status = 'open'"), sqlite_where=sql("status = 'open'")),
    )

    branch_id: Mapped[uuid.UUID] = ref("branches")
    terminal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("terminals.id", ondelete="RESTRICT"), nullable=False)
    cashier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    opening: Mapped[Decimal] = money()
    counted: Mapped[Optional[Decimal]] = money(null=True)
    expected: Mapped[Optional[Decimal]] = money(null=True)
    currency: Mapped[str] = text(3, default="USD")
    # Drawers in Cambodia hold riel too: counted separately, never added up with dollars
    opening_khr: Mapped[Decimal] = money()
    counted_khr: Mapped[Optional[Decimal]] = money(null=True)
    expected_khr: Mapped[Optional[Decimal]] = money(null=True)
    closed_at: Mapped[Optional[datetime]] = instant(null=True)
    variance_reason: Mapped[Optional[str]] = text(500, null=True)
    variance_approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)


class Payment(Base, UUIDMixin, DocMixin):
    __tablename__ = "payments"
    __table_args__ = (UniqueConstraint("operation_key", name="uq_payment_operation"), CheckConstraint("amount > 0", name="ck_payment_amount"),
                      UniqueConstraint("method", "reference", name="uq_payment_reference"))

    branch_id: Mapped[uuid.UUID] = ref("branches")
    invoice_id: Mapped[Optional[uuid.UUID]] = ref("invoices", null=True)
    booking_id: Mapped[Optional[uuid.UUID]] = ref("bookings", null=True)
    method: Mapped[str] = text(20)  # cash | qr | card | bank
    amount: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3)
    fx: Mapped[Decimal] = mapped_column(Rate, nullable=False, default=Decimal("1"))  # units of `currency` for one unit of the invoice currency
    applied: Mapped[Decimal] = money()  # value in the invoice currency
    rounding: Mapped[Decimal] = money()
    refunded: Mapped[Decimal] = money()  # in `currency`
    reference: Mapped[Optional[str]] = text(100, null=True)
    shift_id: Mapped[Optional[uuid.UUID]] = ref("shifts", null=True)
    confirmed_at: Mapped[Optional[datetime]] = instant(null=True)
    applied_at: Mapped[Optional[datetime]] = instant(null=True)
    confirmation: Mapped[Optional[str]] = text(200, null=True)  # how we know that the money arrived
    operation_key: Mapped[str] = text(120)
    rate_version: Mapped[Optional[str]] = text(60, null=True)

    @property
    def is_deposit(self) -> bool:
        return self.booking_id is not None


class Refund(Base, UUIDMixin, DocMixin):
    __tablename__ = "refunds"
    __table_args__ = (CheckConstraint("amount > 0", name="ck_refund_amount"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    payment_id: Mapped[uuid.UUID] = ref("payments")
    credit_id: Mapped[Optional[uuid.UUID]] = ref("credits", null=True)
    amount: Mapped[Decimal] = money()  # in the currency of the payment
    currency: Mapped[str] = text(3)
    reason: Mapped[str] = text(500)
    provider_ref: Mapped[Optional[str]] = text(100, null=True, index=True)
    approved_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    shift_id: Mapped[Optional[uuid.UUID]] = ref("shifts", null=True)
    paid_at: Mapped[Optional[datetime]] = instant(null=True)


class Journal(Base, UUIDMixin):
    """Ledger for the accounting export. Every event has equal debits and credits per currency."""

    __tablename__ = "journals"
    __table_args__ = (UniqueConstraint("event_ref", "account", "side", "currency", name="uq_journal_event"),)

    branch_id: Mapped[uuid.UUID] = ref("branches")
    event_ref: Mapped[str] = text(120, index=True)
    batch_ref: Mapped[str] = text(60, index=True)
    account: Mapped[str] = text(10)
    side: Mapped[str] = text(2)  # DR | CR
    amount: Mapped[Decimal] = money()
    currency: Mapped[str] = text(3)
    posted_at: Mapped[datetime] = instant(default=utc_now)
    reversal_of: Mapped[Optional[str]] = text(120, null=True, index=True)
    created_by: Mapped[Optional[uuid.UUID]] = ref("users", null=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now, nullable=False)
