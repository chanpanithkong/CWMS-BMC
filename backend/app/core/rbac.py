"""Role & permission catalogue — GENERATED from the SRS by srs-app-builder/scripts/gen_rbac.py.

Source:  Section 'Role and Permission Matrix'. Review, then edit freely.
Flags: V=view C=create U=update D=delete A=approve J=reject P=process(post/issue/start/deliver)
       R=reverse X=cancel/void E=export/print M=manage: the workflow actions of the SRS (confirm, issue, release...). It does NOT imply C or U.
"""
import re
from typing import Dict, List, Tuple

CORE_MODULES: List[str] = ["dashboard", "users", "roles", "settings", "notifications"]

# SRS module code -> permission key(s):
#   M01 Branch administration -> iam (also decides users, roles and settings)
#   M02 Customers and vehicles -> crm
#   M03 Services and pricing -> cat
#   M04 Bays and equipment -> bay
#   M05 Bookings and walk-in queue -> bkg
#   M06 Intake and key custody -> int
#   M07 Wash and detailing operations -> job
#   M08 Quality and collection -> qac
#   M09 Consumables and purchasing -> inv
#   M10 Memberships and rewards -> mem
#   M11 Billing and checkout -> bil
#   M12 Payments and reconciliation -> pay
#   M13 Fleet accounts -> flt
#   M14 Staff scheduling and incentives -> hr
#   M15 Reporting and integrations -> gov
BUSINESS_MODULES: List[str] = [
    "iam",
    "crm",
    "cat",
    "bay",
    "bkg",
    "int",
    "job",
    "qac",
    "inv",
    "mem",
    "bil",
    "pay",
    "flt",
    "hr",
    "gov",
]

MODULES: List[str] = CORE_MODULES + [m for m in BUSINESS_MODULES if m not in CORE_MODULES]

# Role code -> (Name EN, Name KM, Description).
ROLE_DEFINITIONS: Dict[str, Tuple[str, str, str]] = {
    "SUPER_ADMIN": ("Super Administrator", "អ្នកគ្រប់គ្រងប្រព័ន្ធជាន់ខ្ពស់", "Full system access"),
    "SYSTEM_ADMINISTRATOR": ("System administrator", "អ្នកគ្រប់គ្រងប្រព័ន្ធ", "Assigned duties in branch administration, reporting and integrations."),
    "SERVICE_ADVISER": ("Service adviser", "អ្នកប្រឹក្សាសេវាកម្ម", "Assigned duties in customers and vehicles, bookings and walk-in queue, intake and key custody, memberships and rewards, services and pricing, bays and equipment, wash and detailing operations, quality and collection, payments and reconciliation, fleet accounts."),
    "BRANCH_MANAGER": ("Branch manager", "អ្នកគ្រប់គ្រងសាខា", "Assigned duties in services and pricing, bays and equipment, branch administration, customers and vehicles, intake and key custody, bookings and walk-in queue, wash and detailing operations, quality and collection, consumables and purchasing, memberships and rewards, billing and checkout, payments and reconciliation, fleet accounts, staff scheduling and incentives, reporting and integrations."),
    "PRODUCTION_LEAD": ("Production lead", "ប្រធានផលិតកម្ម", "Assigned duties in wash and detailing operations, staff scheduling and incentives, bays and equipment, intake and key custody, services and pricing, consumables and purchasing, quality and collection, bookings and walk-in queue."),
    "QUALITY_INSPECTOR": ("Quality inspector", "អ្នកត្រួតពិនិត្យគុណភាព", "Assigned duties in quality and collection, wash and detailing operations, intake and key custody, customers and vehicles."),
    "INVENTORY_CONTROLLER": ("Inventory controller", "អ្នកគ្រប់គ្រងស្តុក", "Assigned duties in consumables and purchasing, wash and detailing operations."),
    "CASHIER": ("Cashier", "បេឡាករ", "Assigned duties in billing and checkout, payments and reconciliation, wash and detailing operations, quality and collection, bookings and walk-in queue, memberships and rewards, fleet accounts, customers and vehicles."),
    "FINANCE_OFFICER": ("Finance officer", "មន្ត្រីហិរញ្ញវត្ថុ", "Assigned duties in fleet accounts, reporting and integrations, billing and checkout, payments and reconciliation, memberships and rewards, staff scheduling and incentives."),
    "SERVICE_WORKER": ("Service worker", "គណនីសេវាប្រព័ន្ធ", "Assigned duties in reporting and integrations, payments and reconciliation, bookings and walk-in queue."),
    "WASH_AND_DETAILING_TECHNICIAN": ("Wash and detailing technician", "អ្នកបច្ចេកទេសលាង និងថែទាំរថយន្ត", "Assigned duties in wash and detailing operations, intake and key custody, staff scheduling and incentives, consumables and purchasing, quality and collection."),
}

DEFAULT_RBAC_MATRIX: Dict[str, Dict[str, str]] = {
    "SYSTEM_ADMINISTRATOR": {
        "iam": "V,C,U,M",
        "gov": "V",
    },
    "SERVICE_ADVISER": {
        "crm": "V,C,U,M",
        "cat": "V",
        "bay": "V,M",
        "bkg": "V,C,U,M",
        "int": "V,C,U,M",
        "job": "V,C,M",
        "qac": "V,M",
        "mem": "V,C,U,M",
        "pay": "V,C,M",
        "flt": "V",
    },
    "BRANCH_MANAGER": {
        "iam": "V",
        "crm": "V,M",
        "cat": "V,C,U,M",
        "bay": "V,C,U,M",
        "bkg": "V,M",
        "int": "V,M",
        "job": "V,M",
        "qac": "V,M",
        "inv": "V,M",
        "mem": "V,M",
        "bil": "V,M",
        "pay": "V,M",
        "flt": "V,M",
        "hr": "V,M",
        "gov": "V,M",
    },
    "PRODUCTION_LEAD": {
        "cat": "V",
        "bay": "V,M",
        "bkg": "V",
        "int": "V,M",
        "job": "V,C,U,M",
        "qac": "V,C,M",
        "inv": "V,M",
        "hr": "V,C,U,M",
    },
    "QUALITY_INSPECTOR": {
        "crm": "V",
        "int": "V,M",
        "job": "V,M",
        "qac": "V,C,U,M",
    },
    "INVENTORY_CONTROLLER": {
        "job": "V",
        "inv": "V,C,U,M",
    },
    "CASHIER": {
        "crm": "V",
        "bkg": "V",
        "job": "V",
        "qac": "V",
        "mem": "V,M",
        "bil": "V,C,U,M",
        "pay": "V,C,U,M",
        "flt": "V",
    },
    "FINANCE_OFFICER": {
        "mem": "V",
        "bil": "V,M",
        "pay": "V,M",
        "flt": "V,C,U,M",
        "hr": "V,M",
        "gov": "V,C,U,M",
    },
    "SERVICE_WORKER": {
        "bkg": "V,M",
        "pay": "V,M",
        "gov": "V,M",
    },
    "WASH_AND_DETAILING_TECHNICIAN": {
        "int": "V",
        "job": "V,M",
        "qac": "V,C,M",
        "inv": "V,M",
        "hr": "V,M",
    },
}

# Platform modules are not in the SRS matrix. Users, roles and settings follow the IAM column; everybody sees their alerts and
# a dashboard whose figures depend on the other permissions. The service worker is not a person (SRS 16.5).
for _role, _grants in DEFAULT_RBAC_MATRIX.items():
    if "iam" in _grants:
        _grants.update({m: _grants["iam"] for m in ("users", "roles", "settings")})
    if _role != "SERVICE_WORKER":
        _grants.update({"dashboard": "V", "notifications": "V"})

# These follow the person's own role. All other modules need a branch grant that is active now (FR-005, FR-006).
NETWORK_MODULES = {*CORE_MODULES, "iam"}

# Phase 2 (SRS section 24) is now enabled: plans, points and fleet credit
LATER_MODULES: set[str] = set()

# SEC-07: these roles sign in with a second factor
PRIVILEGED_ROLES = {"SUPER_ADMIN", "SYSTEM_ADMINISTRATOR", "BRANCH_MANAGER", "FINANCE_OFFICER"}
SERVICE_ROLE = "SERVICE_WORKER"


def parse_flags(flag_str: str) -> dict[str, bool]:
    """Accepts "V,C,U" or compact SRS form "VCUDAJPXE"; dashes/blank mean no access."""
    flags = set(re.sub(r"[^VCUDAJPRXEM]", "", (flag_str or "").upper()))
    return {
        "can_view": "V" in flags,
        "can_create": "C" in flags,
        "can_update": "U" in flags,
        "can_delete": "D" in flags,
        "can_approve": "A" in flags,
        "can_reject": "J" in flags,
        "can_process": "P" in flags,
        "can_reverse": "R" in flags,
        "can_cancel": "X" in flags,
        "can_export": "E" in flags,
        "can_manage": "M" in flags,
    }
