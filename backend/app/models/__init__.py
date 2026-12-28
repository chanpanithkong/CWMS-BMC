"""Import every model module here so Base.metadata sees all tables (used by create_all and Alembic)."""
from app.models.auth import (
    Attachment,
    AuditLog,
    BackgroundJobRun,
    Branch,
    DocumentSequence,
    LoginHistory,
    Notification,
    RefreshToken,
    Role,
    RolePermission,
    SystemSetting,
    TaxCode,
    Tenant,
    User,
)
from app.models.messaging import MessageChannel, MessageDelivery

from app.models.platform import Grant, OperationKey, ReviewTask, Terminal  # noqa: F401
from app.models.crm import Consent, Custodian, Customer, Vehicle  # noqa: F401
from app.models.catalogue import Package, PriceRate, Promotion, Service  # noqa: F401
from app.models.operations import (  # noqa: F401
    Allocation, Bay, Booking, Change, Equipment, Job, Outage, Reminder, Stage, StageEvent, Ticket, Waitlist,
)
from app.models.custody import (  # noqa: F401
    Check, Estimate, Handover, Incident, Inspection, KeyCustody, KeyEvent, Photo, Rework,
)
from app.models.stock import Movement, Product, Receipt, Standard  # noqa: F401
from app.models.memberships import Membership, Plan, Point, Redemption  # noqa: F401
from app.models.finance import Credit, Document, Invoice, InvoiceLine, Journal, Payment, Refund, Shift  # noqa: F401
from app.models.fleet import Authorization, FleetAccount, FleetUnit, Statement  # noqa: F401
from app.models.people import Assignment, Incentive, Message, ProviderEvent, ReportRun, Roster, TimeEntry  # noqa: F401
# __MODULE_MODEL_IMPORTS__
from sqlalchemy import CheckConstraint as _Check

from app.core.database import Base as _Base
from app.core.states import TRANSITIONS as _TRANSITIONS

# Appendix H: the CHECK constraint of each document table lists exactly its states
for _table, _states in _TRANSITIONS.items():
    _Base.metadata.tables[_table].append_constraint(_Check("status IN (%s)" % ", ".join(f"'{s}'" for s in _states), name=f"ck_{_table}_status"))

__all__ = [
    "Attachment",
    "AuditLog",
    "BackgroundJobRun",
    "Branch",
    "DocumentSequence",
    "LoginHistory",
    "MessageChannel",
    "MessageDelivery",
    "Notification",
    "RefreshToken",
    "Role",
    "RolePermission",
    "SystemSetting",
    "TaxCode",
    "Tenant",
    "User",
]
