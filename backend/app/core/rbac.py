"""Role & permission catalogue — GENERATED from the SRS by srs-app-builder/scripts/gen_rbac.py.

Source:  Section 'Role and Permission Matrix'. Review, then edit freely.
Flags: V=view C=create U=update D=delete A=approve J=reject P=process(post/issue/start/deliver)
       R=reverse X=cancel/void E=export/print M=manage(activate/import/configure; implies all actions)
"""
import re
from typing import Dict, List, Tuple

CORE_MODULES: List[str] = ["dashboard", "users", "roles", "settings", "notifications", "reports"]

# SRS module code -> permission key(s):
#   M01 Branch administration -> settings
#   M02 Customers and vehicles -> customers_vehicles
#   M03 Services and pricing -> services_pricing
#   M04 Bays and equipment -> bays_equipment
#   M05 Bookings and walk-in queue -> bookings_walk_in
#   M06 Intake and key custody -> intake_key_custody
#   M07 Wash and detailing operations -> wash_detailing_operations
#   M08 Quality and collection -> quality_collection
#   M09 Consumables and purchasing -> consumables_purchasing
#   M10 Memberships and rewards -> memberships_rewards
#   M11 Billing and checkout -> billing_checkout
#   M12 Payments and reconciliation -> payments_reconciliation
#   M13 Fleet accounts -> fleet_accounts
#   M14 Staff scheduling and incentives -> staff_scheduling_incentives
#   M15 Reporting and integrations -> reports
BUSINESS_MODULES: List[str] = [
    "customers_vehicles",
    "services_pricing",
    "bays_equipment",
    "bookings_walk_in",
    "intake_key_custody",
    "wash_detailing_operations",
    "quality_collection",
    "consumables_purchasing",
    "memberships_rewards",
    "billing_checkout",
    "payments_reconciliation",
    "fleet_accounts",
    "staff_scheduling_incentives",
]

MODULES: List[str] = CORE_MODULES + [m for m in BUSINESS_MODULES if m not in CORE_MODULES]

# Role code -> (Name EN, Name KM, Description).  TODO: fill Khmer names if the SRS gives none.
ROLE_DEFINITIONS: Dict[str, Tuple[str, str, str]] = {
    "SUPER_ADMIN": ("Super Administrator", "អ្នកគ្រប់គ្រងប្រព័ន្ធជាន់ខ្ពស់", "Full system access"),
    "SYSTEM_ADMINISTRATOR": ("System administrator", "", "Assigned duties in branch administration, reporting and integrations."),
    "SERVICE_ADVISER": ("Service adviser", "", "Assigned duties in customers and vehicles, bookings and walk-in queue, intake and key custody, memberships and rewards, services and pricing, bays and equipment, wash and detailing operations, quality and collection, payments and reconciliation, fleet accounts."),
    "BRANCH_MANAGER": ("Branch manager", "", "Assigned duties in services and pricing, bays and equipment, branch administration, customers and vehicles, intake and key custody, bookings and walk-in queue, wash and detailing operations, quality and collection, consumables and purchasing, memberships and rewards, billing and checkout, payments and reconciliation, fleet accounts, staff scheduling and incentives, reporting and integrations."),
    "PRODUCTION_LEAD": ("Production lead", "", "Assigned duties in wash and detailing operations, staff scheduling and incentives, bays and equipment, intake and key custody, services and pricing, consumables and purchasing, quality and collection, bookings and walk-in queue."),
    "QUALITY_INSPECTOR": ("Quality inspector", "", "Assigned duties in quality and collection, wash and detailing operations, intake and key custody, customers and vehicles."),
    "INVENTORY_CONTROLLER": ("Inventory controller", "", "Assigned duties in consumables and purchasing, wash and detailing operations."),
    "CASHIER": ("Cashier", "", "Assigned duties in billing and checkout, payments and reconciliation, wash and detailing operations, quality and collection, bookings and walk-in queue, memberships and rewards, fleet accounts, customers and vehicles."),
    "FINANCE_OFFICER": ("Finance officer", "", "Assigned duties in fleet accounts, reporting and integrations, billing and checkout, payments and reconciliation, memberships and rewards, staff scheduling and incentives."),
    "SERVICE_WORKER": ("Service worker", "", "Assigned duties in reporting and integrations, payments and reconciliation, bookings and walk-in queue."),
    "WASH_AND_DETAILING_TECHNICIAN": ("Wash and detailing technician", "", "Assigned duties in wash and detailing operations, intake and key custody, staff scheduling and incentives, consumables and purchasing, quality and collection."),
}

DEFAULT_RBAC_MATRIX: Dict[str, Dict[str, str]] = {
    "SYSTEM_ADMINISTRATOR": {
        "settings": "V,C,U,M",
        "reports": "V",
    },
    "SERVICE_ADVISER": {
        "customers_vehicles": "V,C,U,M",
        "services_pricing": "V",
        "bays_equipment": "V,M",
        "bookings_walk_in": "V,C,U,M",
        "intake_key_custody": "V,C,U,M",
        "wash_detailing_operations": "V,C,M",
        "quality_collection": "V,M",
        "memberships_rewards": "V,C,U,M",
        "payments_reconciliation": "V,C,M",
        "fleet_accounts": "V",
    },
    "BRANCH_MANAGER": {
        "settings": "V",
        "customers_vehicles": "V,M",
        "services_pricing": "V,C,U,M",
        "bays_equipment": "V,C,U,M",
        "bookings_walk_in": "V,M",
        "intake_key_custody": "V,M",
        "wash_detailing_operations": "V,M",
        "quality_collection": "V,M",
        "consumables_purchasing": "V,M",
        "memberships_rewards": "V,M",
        "billing_checkout": "V,M",
        "payments_reconciliation": "V,M",
        "fleet_accounts": "V,M",
        "staff_scheduling_incentives": "V,M",
        "reports": "V,M",
    },
    "PRODUCTION_LEAD": {
        "services_pricing": "V",
        "bays_equipment": "V,M",
        "bookings_walk_in": "V",
        "intake_key_custody": "V,M",
        "wash_detailing_operations": "V,C,U,M",
        "quality_collection": "V,C,M",
        "consumables_purchasing": "V,M",
        "staff_scheduling_incentives": "V,C,U,M",
    },
    "QUALITY_INSPECTOR": {
        "customers_vehicles": "V",
        "intake_key_custody": "V,M",
        "wash_detailing_operations": "V,M",
        "quality_collection": "V,C,U,M",
    },
    "INVENTORY_CONTROLLER": {
        "wash_detailing_operations": "V",
        "consumables_purchasing": "V,C,U,M",
    },
    "CASHIER": {
        "customers_vehicles": "V",
        "bookings_walk_in": "V",
        "wash_detailing_operations": "V",
        "quality_collection": "V",
        "memberships_rewards": "V,M",
        "billing_checkout": "V,C,U,M",
        "payments_reconciliation": "V,C,U,M",
        "fleet_accounts": "V",
    },
    "FINANCE_OFFICER": {
        "memberships_rewards": "V",
        "billing_checkout": "V,M",
        "payments_reconciliation": "V,M",
        "fleet_accounts": "V,C,U,M",
        "staff_scheduling_incentives": "V,M",
        "reports": "V,C,U,M",
    },
    "SERVICE_WORKER": {
        "bookings_walk_in": "V,M",
        "payments_reconciliation": "V,M",
        "reports": "V,M",
    },
    "WASH_AND_DETAILING_TECHNICIAN": {
        "intake_key_custody": "V",
        "wash_detailing_operations": "V,M",
        "quality_collection": "V,C,M",
        "consumables_purchasing": "V,M",
        "staff_scheduling_incentives": "V,M",
    },
}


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
