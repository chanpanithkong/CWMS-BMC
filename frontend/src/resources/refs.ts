// How to look for a record of another list, and where it is shown.
import type { Row } from "@/resources/types";

export interface Ref {
  api: string;
  label: (r: Row, km: boolean) => string;
  hint?: (r: Row, km: boolean) => string;
  /** Page of the record and the permission that is needed to see it */
  href?: string;
  module: string;
  /** false = the list is short and comes at once */
  search?: boolean;
  params?: Record<string, string>;
}

const named = (r: Row, km: boolean) => (km && r.name_km) || r.name_en || r.name;

export const REFS: Record<string, Ref> = {
  users: { api: "/users", label: (r, km) => (km && r.full_name_km) || r.full_name_en, hint: (r) => r.username, href: "/iam/users", module: "iam", search: false },
  staff: { api: "/rosters/staff", label: named, hint: (r) => (r.skills ?? []).join(", "), module: "hr", search: false },
  branches: { api: "/settings/branches", label: (r, km) => `${r.code} · ${named(r, km)}`, href: "/iam/branches", module: "iam", search: false },
  customers: { api: "/customers", label: (r) => r.name, hint: (r) => r.phone ?? "", href: "/crm/customers", module: "crm", params: { status: "active" } },
  vehicles: { api: "/vehicles", label: (r) => r.label, hint: (r) => r.class_code, href: "/crm/vehicles", module: "crm" },
  services: { api: "/services", label: named, hint: (r) => r.code, href: "/cat/services", module: "cat", params: { status: "published" } },
  packages: { api: "/packages", label: (r, km) => (km && r.title_km) || r.title, hint: (r) => r.code, href: "/cat/packages", module: "cat", params: { status: "published" } },
  bays: { api: "/bays", label: (r) => r.code, hint: (r) => r.capability, href: "/bay/bays", module: "bay" },
  equipment: { api: "/equipment", label: (r) => `${r.asset_tag} · ${r.kind}`, href: "/bay/equipment", module: "bay" },
  allocations: { api: "/allocations", label: (r) => `${r.bay_label} · ${new Date(r.starts_at).toLocaleString("en-GB", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}`, hint: (r) => r.booking_label ?? "", href: "/bay/allocations", module: "bay", params: { status: "held,confirmed" } },
  bookings: { api: "/bookings", label: (r) => r.doc_no, hint: (r) => r.customer_label ?? "", href: "/bkg/bookings", module: "bkg" },
  tickets: { api: "/tickets", label: (r) => `${r.token} · ${r.vehicle_label}`, hint: (r) => r.customer_label ?? "", href: "/bkg/tickets", module: "bkg", params: { status: "waiting,called" } },
  inspections: { api: "/inspections", label: (r) => r.doc_no, hint: (r) => r.vehicle_label ?? "", href: "/int/inspections", module: "int" },
  estimates: { api: "/estimates", label: (r) => r.doc_no, href: "/int/estimates", module: "int" },
  photos: { api: "/photos", label: (r) => `${r.inspection_label} · ${r.zone}`, href: "/int/photos", module: "int" },
  jobs: { api: "/jobs", label: (r) => r.doc_no, hint: (r) => r.vehicle_label ?? "", href: "/job/jobs", module: "job" },
  stages: { api: "/stages", label: (r, km) => `${(km && r.service_label_km) || r.service_label} · ${r.doc_no}`, hint: (r) => r.job_label ?? "", href: "/job/stages", module: "job" },
  checks: { api: "/checks", label: (r) => `${r.job_label} · ${new Date(r.checked_at).toLocaleDateString("en-GB")}`, hint: (r) => r.status, href: "/qac/checks", module: "qac" },
  products: { api: "/products", label: (r, km) => (km && r.label_km) || r.label, hint: (r) => `${r.sku} · ${r.base_unit}`, href: "/inv/products", module: "inv", params: { status: "active" } },
  receipts: { api: "/receipts", label: (r) => r.doc_no, hint: (r) => r.product_label ?? "", href: "/inv/receipts", module: "inv", params: { status: "posted" } },
  invoices: { api: "/invoices", label: (r) => r.doc_no, hint: (r) => r.customer_label ?? "", href: "/bil/invoices", module: "bil" },
  lines: { api: "/lines", label: (r, km) => (km && r.description_km) || r.description, hint: (r) => String(r.net), href: "/bil/lines", module: "bil" },
  credits: { api: "/credits", label: (r) => r.doc_no, hint: (r) => `${r.amount} · ${r.invoice_label}`, href: "/bil/credits", module: "bil", params: { status: "posted" } },
  payments: { api: "/payments", label: (r) => r.doc_no, hint: (r) => `${r.amount} ${r.currency} · ${r.method}`, href: "/pay/payments", module: "pay" },
  shifts: { api: "/shifts", label: (r) => r.doc_no, href: "/pay/shifts", module: "pay" },
  terminals: { api: "/terminals", label: (r) => r.device_ref, href: "/iam/terminals", module: "iam" },
  rosters: { api: "/rosters", label: (r, km) => `${(km && r.user_label_km) || r.user_label} · ${new Date(r.starts_at).toLocaleDateString("en-GB")}`, hint: (r) => (r.skills ?? []).join(", "), href: "/hr/rosters", module: "hr", params: { status: "published" } },
  assignments: { api: "/assignments", label: (r) => `${r.user_label} · ${r.stage_label}`, href: "/hr/assignments", module: "hr", params: { status: "assigned" } },
  plans: { api: "/plans", label: (r, km) => `${r.code} v${r.revision} · ${(km && r.name_km) || r.name}`, hint: (r) => `${r.included_count} uses`, href: "/mem/plans", module: "mem", search: false },
  memberships: { api: "/memberships", label: (r) => r.doc_no, hint: (r) => `${r.customer_label ?? ""} · ${r.remaining_units ?? 0} left`, href: "/mem/memberships", module: "mem" },
  redemptions: { api: "/redemptions", label: (r) => r.doc_no, hint: (r) => r.membership_label ?? "", href: "/mem/redemptions", module: "mem" },
  points: { api: "/points", label: (r) => `${r.delta > 0 ? `+${r.delta}` : r.delta} pts`, hint: (r) => r.invoice_label ?? "", href: "/mem/points", module: "mem" },
  accounts: { api: "/accounts", label: (r) => r.name, hint: (r) => `${r.currency} ${r.credit_limit}`, href: "/flt/accounts", module: "flt", search: false },
  fleet_units: { api: "/fleet-units", label: (r) => `${r.account_label ?? ""} · ${r.vehicle_label ?? r.cost_centre}`, hint: (r) => r.cost_centre, href: "/flt/fleet-units", module: "flt" },
  authorizations: { api: "/authorizations", label: (r) => r.reference, hint: (r) => `${r.currency} ${r.ceiling}`, href: "/flt/authorizations", module: "flt" },
  statements: { api: "/statements", label: (r) => r.doc_no, hint: (r) => r.account_label ?? "", href: "/flt/statements", module: "flt" },
};

/** The list behind a field like "customer_id". */
export const REF_OF: Record<string, string> = {
  customer_id: "customers", vehicle_id: "vehicles", branch_id: "branches", service_id: "services", package_id: "packages", bay_id: "bays", equipment_id: "equipment",
  booking_id: "bookings", ticket_id: "tickets", inspection_id: "inspections", estimate_id: "estimates", job_id: "jobs", stage_id: "stages", predecessor_id: "stages", check_id: "checks",
  product_id: "products", receipt_id: "receipts", invoice_id: "invoices", line_id: "lines", credit_id: "credits", payment_id: "payments", shift_id: "shifts", terminal_id: "terminals",
  roster_id: "rosters", assignment_id: "assignments", merged_into_id: "customers", target_id: "customers", user_id: "users", lead_id: "users", inspector_id: "users", reviewer_id: "users",
  actor_id: "users", owner_id: "users", cashier_id: "users", approved_by: "users", requested_by: "users",
  plan_id: "plans", benefit_service_id: "services", membership_id: "memberships", prior_id: "points",
  account_id: "accounts", fleet_unit_id: "fleet_units", authorization_id: "authorizations",
};
