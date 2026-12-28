// M01 Branches, M02 Customers and vehicles, M03 Services and prices, M04 Bays and equipment
import { Archive, Ban, BadgeCheck, Building2, CalendarOff, Car, CircleCheck, CircleSlash, Coins, Gift, IdCard, KeyRound, Link2, MessageSquareHeart, MonitorSmartphone, Package, PauseCircle, Send, Sparkles, Undo2, UserPlus, UserRoundCheck, Users, Warehouse, Wrench } from "lucide-react";
import { CLASSES, WORK } from "@/components/records/form";
import type { Field, Resource, Row } from "@/resources/types";

export const REASON: Field = { key: "reason", label: "Reason", kind: "area", required: true };
const is = (...states: string[]) => (r: Row) => states.includes(r.status);
const LANGS = ["en", "km"] as const;

export const FIRST: Resource[] = [
  {
    href: "/iam/branches", api: "/branches", module: "iam", title: "Branches", text: "Opening hours, currency and working rules of every branch", icon: Building2,
    name: (r) => `${r.code} · ${r.name_en}`, search: "Search code or name...",
    columns: [
      { key: "code", label: "Code", kind: "doc" }, { key: "name_en", label: "Name (English)" }, { key: "name_km", label: "Name (Khmer)", from: "md" }, { key: "phone", label: "Phone", from: "lg" },
      { key: "zone", label: "Time zone", from: "xl" }, { key: "currency", label: "Currency", from: "md" }, { key: "status", label: "Status", kind: "status" }, { key: "address", label: "Address", detail: true },
      { key: "hours", label: "Opening hours", detail: true, show: (r) => `${r.hours?.open ?? "07:30"} – ${r.hours?.close ?? "18:00"}` },
    ],
    create: {
      label: "New branch", perm: "create", fields: [
        { key: "code", label: "Code", required: true, help: "2 to 10 capital letters or digits, for example PP02" }, { key: "currency", label: "Currency", kind: "select", options: ["USD", "KHR"], required: true },
        { key: "name_en", label: "Name (English)", required: true }, { key: "name_km", label: "Name (Khmer)" }, { key: "phone", label: "Phone" }, { key: "address", label: "Address" },
        { key: "hours", label: "Opening hours", kind: "hours" }, { key: "policy", label: "Working rules", kind: "policy" },
      ],
    },
    edit: {
      when: () => true, fields: [
        { key: "name_en", label: "Name (English)", required: true }, { key: "name_km", label: "Name (Khmer)" }, { key: "phone", label: "Phone" }, { key: "address", label: "Address" },
        { key: "hours", label: "Opening hours", kind: "hours" }, { key: "policy", label: "Working rules", kind: "policy" },
      ],
    },
    actions: [
      { verb: "activate", label: "Activate", icon: CircleCheck, when: (r) => !r.is_active, text: "New work can be entered in this branch again." },
      { verb: "retire", label: "Close branch", icon: Archive, tone: "danger", when: (r) => r.is_active, fields: [REASON], text: "No new work can be entered after this. The old records stay." },
    ],
  },
  {
    href: "/iam/grants", api: "/grants", module: "iam", title: "Branch rights", text: "Who works in which branch, in which role and until when", icon: KeyRound,
    name: (r) => `${r.user_label} · ${r.branch_label}`, search: "Search person or branch...", status: { key: "status", options: ["draft", "active", "revoked"] },
    columns: [
      { key: "user_id", label: "Person", kind: "ref" }, { key: "branch_id", label: "Branch", kind: "ref" }, { key: "role_code", label: "Role", kind: "word" },
      { key: "starts_at", label: "From", kind: "datetime", from: "md" }, { key: "ends_at", label: "Until", kind: "datetime", from: "md" }, { key: "status", label: "Status", kind: "status" },
    ],
    create: {
      label: "New right", perm: "create", text: "The right works after somebody assigns it.", fields: [
        { key: "user_id", label: "Person", kind: "ref", ref: "users", required: true }, { key: "branch_id", label: "Branch", kind: "branch", required: true },
        { key: "role_code", label: "Role", kind: "select", required: true, options: ["SERVICE_ADVISER", "BRANCH_MANAGER", "PRODUCTION_LEAD", "QUALITY_INSPECTOR", "INVENTORY_CONTROLLER", "CASHIER", "FINANCE_OFFICER", "WASH_AND_DETAILING_TECHNICIAN", "SERVICE_WORKER"] },
        { key: "starts_at", label: "From", kind: "datetime", required: true, start: () => new Date() }, { key: "ends_at", label: "Until", kind: "datetime", help: "Empty = no end" },
      ],
    },
    edit: { when: is("draft", "active"), fields: [{ key: "starts_at", label: "From", kind: "datetime", required: true }, { key: "ends_at", label: "Until", kind: "datetime" }] },
    actions: [
      { verb: "assign", label: "Assign", icon: UserRoundCheck, when: is("draft"), text: "The person can work in this branch with this role." },
      { verb: "revoke", label: "Take away", icon: Ban, tone: "danger", when: is("draft", "active"), fields: [REASON], text: "The person loses this right at once." },
    ],
  },
  {
    href: "/iam/terminals", api: "/terminals", module: "iam", title: "Devices", text: "Counter computers and tablets, each bound to one branch", icon: MonitorSmartphone,
    name: (r) => r.device_ref, search: "Search device...", status: { key: "status", options: ["unpaired", "paired", "revoked"] },
    columns: [
      { key: "device_ref", label: "Device", kind: "doc" }, { key: "branch_id", label: "Branch", kind: "ref" }, { key: "printer_profile", label: "Paper", from: "md" },
      { key: "paired_at", label: "Paired", kind: "datetime", from: "md" }, { key: "status", label: "Status", kind: "status" },
    ],
    create: {
      label: "New device", perm: "create", fields: [
        { key: "device_ref", label: "Device", required: true, help: "A name you find again, for example PP01-FRONT" }, { key: "branch_id", label: "Branch", kind: "branch", required: true },
        { key: "printer_profile", label: "Paper", kind: "select", options: ["80MM", "A5", "A4"], required: true },
      ],
    },
    edit: { when: (r) => r.status !== "revoked", fields: [{ key: "printer_profile", label: "Paper", kind: "select", options: ["80MM", "A5", "A4"], required: true }] },
    actions: [
      { verb: "pair", label: "Pair", icon: Link2, when: is("unpaired", "paired"), text: "A new key is made and shown once. An older key of this device stops working." },
      { verb: "revoke", label: "Block device", icon: Ban, tone: "danger", when: is("unpaired", "paired"), fields: [REASON], text: "A lost or replaced device stops working at once." },
    ],
  },
  {
    href: "/crm/customers", api: "/customers", module: "crm", title: "Customers", text: "People who bring or own vehicles. A walk-in needs no phone number.", icon: Users,
    name: (r) => r.name, search: "Search name or phone...", status: { key: "status", options: ["active", "merged"] },
    columns: [
      { key: "name", label: "Name" }, { key: "phone", label: "Phone" }, { key: "preferred_language", label: "Language", kind: "word", from: "md" },
      { key: "contact_token", label: "Chat contact", from: "lg" }, { key: "status", label: "Status", kind: "status" }, { key: "merged_into_id", label: "Merged into", kind: "ref", detail: true },
    ],
    create: {
      label: "New customer", verb: "register", perm: "manage", fields: [
        { key: "name", label: "Name", help: "Empty = walk-in guest" }, { key: "phone", label: "Phone", help: "For example 012345678" },
        { key: "preferred_language", label: "Language", kind: "select", options: LANGS, required: true, start: "km" }, { key: "contact_token", label: "Chat contact", help: "Telegram name or another way to write to the customer" },
      ],
    },
    actions: [{
      verb: "merge", label: "Merge", icon: Users, when: is("active"), text: "Use this when one person was registered twice. Vehicles and visits move to the other record.", fields: [
        { key: "target_id", label: "Keep this customer", kind: "ref", ref: "customers", required: true, wide: true }, { key: "review_note", label: "How do you know it is the same person?", kind: "area", required: true }],
    }],
  },
  {
    href: "/crm/vehicles", api: "/vehicles", module: "crm", title: "Vehicles", text: "Plates are compared without spaces and dashes, within their region", icon: Car,
    name: (r) => r.label, search: "Search plate, make or colour...", filters: [{ key: "class_code", label: "All sizes", options: CLASSES }],
    columns: [
      { key: "plate", label: "Plate", kind: "doc", show: (r) => <span className="font-mono text-xs font-semibold">{r.plate || r.temporary_ref}</span> }, { key: "make", label: "Make" }, { key: "model", label: "Model", from: "md" },
      { key: "colour", label: "Colour" }, { key: "class_code", label: "Size", kind: "word" }, { key: "registration_region", label: "Region", from: "lg" }, { key: "status", label: "Status", kind: "status" },
      { key: "distinguishing", label: "Special marks", detail: true }, { key: "verified_at", label: "Checked", kind: "datetime", detail: true },
    ],
    create: {
      label: "New vehicle", verb: "register", perm: "manage", fields: [
        { key: "plate", label: "Plate", help: "Empty = new vehicle without a plate" }, { key: "registration_region", label: "Region", start: "Phnom Penh" },
        { key: "make", label: "Make", required: true }, { key: "model", label: "Model" }, { key: "colour", label: "Colour", required: true },
        { key: "class_code", label: "Size", kind: "select", options: CLASSES, required: true, start: "SEDAN" }, { key: "distinguishing", label: "Special marks", wide: true, help: "Needed when there is no plate" },
        { key: "customer_id", label: "Customer", kind: "ref", ref: "customers" }, { key: "authority", label: "The customer is", kind: "select", options: ["owner", "collector", "contact"], required: true, when: (f) => Boolean(f.customer_id) },
      ],
      send: (f) => (f.plate ? f : { ...f, registration_region: undefined }),
    },
    actions: [{
      verb: "verify", label: "Check plate", icon: BadgeCheck, when: () => true, fields: [
        { key: "plate", label: "Plate", start: (r?: Row) => r?.plate ?? "" }, { key: "registration_region", label: "Region", start: (r?: Row) => r?.registration_region ?? "Phnom Penh" },
        { key: "evidence", label: "What did you see?", required: true, wide: true, help: "For example: registration card" }],
    }],
  },
  {
    href: "/crm/custodians", api: "/custodians", module: "crm", title: "Collectors", text: "Who owns a vehicle, who may collect it and who is only informed", icon: IdCard,
    name: (r) => `${r.customer_label} · ${r.vehicle_label}`, search: "Search person or plate...", status: { key: "status", options: ["draft", "assigned", "revoked"] },
    filters: [{ key: "authority", label: "All kinds", options: ["owner", "collector", "contact"] }],
    columns: [
      { key: "vehicle_id", label: "Vehicle", kind: "ref" }, { key: "customer_id", label: "Person", kind: "ref" }, { key: "authority", label: "Right", kind: "word" },
      { key: "valid_until", label: "Until", kind: "datetime", from: "md" }, { key: "proof_ref", label: "Proof", from: "lg" }, { key: "status", label: "Status", kind: "status" },
    ],
    create: {
      label: "New collector", perm: "create", fields: [
        { key: "vehicle_id", label: "Vehicle", kind: "ref", ref: "vehicles", required: true }, { key: "customer_id", label: "Person", kind: "ref", ref: "customers", required: true },
        { key: "authority", label: "Right", kind: "select", options: ["collector", "owner", "contact"], required: true, help: "A contact is informed but may not take the vehicle" },
        { key: "valid_until", label: "Until", kind: "datetime", help: "Empty = no end" }, { key: "proof_ref", label: "Proof", wide: true, help: "For example: letter of the owner" },
      ],
    },
    edit: { when: is("draft"), fields: [{ key: "authority", label: "Right", kind: "select", options: ["collector", "owner", "contact"], required: true }, { key: "valid_until", label: "Until", kind: "datetime" }, { key: "proof_ref", label: "Proof" }] },
    actions: [
      { verb: "assign", label: "Assign", icon: UserPlus, when: is("draft"), text: "The person gets this right for the vehicle." },
      { verb: "revoke", label: "Take away", icon: Ban, tone: "danger", when: is("draft", "assigned"), fields: [REASON] },
    ],
  },
  {
    href: "/crm/consents", api: "/consents", module: "crm", title: "Consents", text: "What each customer allowed: photos, service messages, offers", icon: MessageSquareHeart, dated: true,
    name: (r) => r.customer_label, search: "Search customer...", status: { key: "decision", options: ["granted", "declined"] },
    filters: [{ key: "purpose", label: "All purposes", options: ["intake_photo", "service_updates", "marketing"] }],
    columns: [
      { key: "customer_id", label: "Customer", kind: "ref" }, { key: "purpose", label: "Purpose", kind: "word" }, { key: "channel", label: "Channel", kind: "word", from: "md" },
      { key: "at_time", label: "Time", kind: "datetime", from: "md" }, { key: "decision", label: "Decision", kind: "status" }, { key: "withdrawn_at", label: "Withdrawn", kind: "datetime", from: "lg" }, { key: "evidence_ref", label: "Proof", detail: true },
    ],
    create: {
      label: "Record consent", verb: "record", perm: "manage", fields: [
        { key: "customer_id", label: "Customer", kind: "ref", ref: "customers", required: true, wide: true }, { key: "purpose", label: "Purpose", kind: "select", options: ["intake_photo", "service_updates", "marketing"], required: true },
        { key: "decision", label: "Decision", kind: "select", options: ["granted", "declined"], required: true }, { key: "channel", label: "Channel", kind: "select", options: ["in_person", "phone", "sms", "chat", "email"], required: true },
        { key: "evidence_ref", label: "Proof" },
      ],
    },
    actions: [{ verb: "withdraw", label: "Withdraw", icon: Undo2, tone: "danger", when: (r) => r.decision === "granted" && !r.withdrawn_at, fields: [REASON], text: "From now on the consent does not count any more." }],
  },
  {
    href: "/cat/services", api: "/services", module: "cat", title: "Services", text: "Every kind of work with its time, bay and checklist", icon: Sparkles,
    name: (r) => `${r.code} · ${r.name_en}`, search: "Search code or name...", status: { key: "status", options: ["draft", "published", "retired"] }, filters: [{ key: "bay_type", label: "All bays", options: WORK }],
    columns: [
      { key: "code", label: "Code", kind: "doc" }, { key: "name_en", label: "Name", show: (r, km) => <span className="khmer-safe">{(km && r.name_km) || r.name_en}</span> }, { key: "category", label: "Group", from: "lg" },
      { key: "duration_min", label: "Work time", kind: "minutes" }, { key: "bay_type", label: "Bay", kind: "word", from: "md" }, { key: "revision", label: "Version", kind: "number", from: "lg" }, { key: "status", label: "Status", kind: "status" },
      { key: "cleanup_min", label: "Cleaning after it", kind: "minutes", detail: true }, { key: "wait_min", label: "Rest after it", kind: "minutes", detail: true }, { key: "equipment_kind", label: "Machine", detail: true },
      { key: "premium_review", label: "Second person checks", kind: "bool", detail: true },
      { key: "checklist", label: "Checklist", detail: true, show: (r, km) => (r.checklist ?? []).map((c: Row) => (km && c.label_km) || c.label).join(" · ") || null },
    ],
    create: { label: "New service", perm: "create", fields: serviceFields(true) },
    edit: { when: is("draft", "published"), fields: serviceFields(false) },
    actions: [
      { verb: "publish", label: "Publish", icon: Send, when: is("draft"), text: "The service can be sold from now on. An older version is retired." },
      { verb: "retire", label: "Retire", icon: Archive, tone: "danger", when: is("published"), fields: [REASON], text: "It cannot be sold any more. Accepted work goes on." },
    ],
  },
  {
    href: "/cat/packages", api: "/packages", module: "cat", title: "Packages", text: "Services that are sold together, in their working order", icon: Package,
    name: (r) => `${r.code} · ${r.title}`, search: "Search code or name...", status: { key: "status", options: ["draft", "published", "retired"] },
    columns: [
      { key: "code", label: "Code", kind: "doc" }, { key: "title", label: "Name", show: (r, km) => <span className="khmer-safe">{(km && r.title_km) || r.title}</span> },
      { key: "contents", label: "Services", show: (r, km) => <span className="khmer-safe">{(r.contents ?? []).map((c: Row) => (km && c.name_km) || c.name_en).join(" → ")}</span>, from: "md" },
      { key: "revision", label: "Version", kind: "number", from: "lg" }, { key: "valid_from", label: "From", kind: "datetime", from: "xl" }, { key: "valid_to", label: "Until", kind: "datetime", detail: true }, { key: "status", label: "Status", kind: "status" },
    ],
    create: {
      label: "New package", perm: "create", fields: [
        { key: "code", label: "Code", required: true, help: "Capital letters, digits and dashes" }, { key: "title", label: "Name (English)", required: true }, { key: "title_km", label: "Name (Khmer)" }, { key: "valid_to", label: "Until", kind: "datetime" },
        { key: "contents", label: "Services in working order", kind: "services", required: true },
      ],
    },
    edit: { when: is("draft", "published"), fields: [{ key: "title", label: "Name (English)", required: true }, { key: "title_km", label: "Name (Khmer)" }, { key: "valid_to", label: "Until", kind: "datetime" }, { key: "contents", label: "Services in working order", kind: "services" }] },
    actions: [
      { verb: "publish", label: "Publish", icon: Send, when: is("draft"), text: "The package can be sold from now on. An older version is retired." },
      { verb: "retire", label: "Retire", icon: Archive, tone: "danger", when: is("published"), fields: [REASON] },
    ],
  },
  {
    href: "/cat/rates", api: "/rates", module: "cat", title: "Prices", text: "One price per service or package, vehicle size and branch", icon: Coins,
    name: (r) => `${r.package_label ?? r.service_label} · ${r.class_code}`, search: "Search service or size...", status: { key: "status", options: ["draft", "published", "expired"] }, filters: [{ key: "class_code", label: "All sizes", options: CLASSES }],
    columns: [
      { key: "service_id", label: "Service", show: (r, km) => <span className="khmer-safe">{(km && (r.package_label_km || r.service_label_km)) || r.package_label || r.service_label}</span> }, { key: "class_code", label: "Size", kind: "word" },
      { key: "branch_id", label: "Branch", show: (r, km) => r.branch_label ?? (km ? "គ្រប់សាខា" : "All branches"), from: "md" }, { key: "price", label: "Price", kind: "money" }, { key: "tax_rate", label: "Tax", kind: "percent", from: "lg" },
      { key: "starts_at", label: "From", kind: "datetime", from: "lg" }, { key: "ends_at", label: "Until", kind: "datetime", from: "xl" }, { key: "status", label: "Status", kind: "status" },
    ],
    create: {
      label: "New price", perm: "create", fields: [
        { key: "package_id", label: "Package", kind: "ref", ref: "packages", when: (f) => !f.service_id }, { key: "service_id", label: "Service", kind: "ref", ref: "services", when: (f) => !f.package_id },
        { key: "class_code", label: "Size", kind: "select", options: CLASSES, required: true, start: "SEDAN" }, { key: "branch_id", label: "Only for this branch", kind: "ref", ref: "branches", help: "Empty = all branches" },
        { key: "price", label: "Price", kind: "money", required: true }, { key: "currency", label: "Currency", kind: "select", options: ["USD", "KHR"], required: true }, { key: "tax_rate", label: "Tax (%)", kind: "number", step: "0.01", start: "0" },
        { key: "starts_at", label: "From", kind: "datetime", required: true, start: () => new Date() }, { key: "ends_at", label: "Until", kind: "datetime" },
      ],
    },
    edit: { when: is("draft"), fields: [{ key: "price", label: "Price", kind: "money", required: true }, { key: "tax_rate", label: "Tax (%)", kind: "number", step: "0.01" }, { key: "starts_at", label: "From", kind: "datetime", required: true }, { key: "ends_at", label: "Until", kind: "datetime" }] },
    actions: [
      { verb: "publish", label: "Publish", icon: Send, when: is("draft"), text: "The price counts from its start. Accepted estimates keep their old price." },
      { verb: "expire", label: "End price", icon: Archive, tone: "danger", when: is("published"), fields: [REASON] },
    ],
  },
  {
    href: "/cat/promotions", api: "/promotions", module: "cat", title: "Promotions", text: "Discounts for chosen services within a time", icon: Gift,
    name: (r) => `${r.code} · ${r.title ?? ""}`, search: "Search code or name...", status: { key: "status", options: ["draft", "active", "suspended"] },
    columns: [
      { key: "code", label: "Code", kind: "doc" }, { key: "title", label: "Name" }, { key: "percent", label: "Discount", kind: "percent" }, { key: "maximum", label: "At most", kind: "money", from: "md", show: (r) => (r.maximum ? `$${r.maximum.toFixed(2)}` : null) },
      { key: "starts_at", label: "From", kind: "datetime", from: "lg" }, { key: "ends_at", label: "Until", kind: "datetime", from: "md" }, { key: "status", label: "Status", kind: "status" }, { key: "stackable", label: "Works with others", kind: "bool", detail: true },
    ],
    create: { label: "New promotion", perm: "create", fields: [{ key: "code", label: "Code", required: true, help: "Capital letters, digits and dashes" }, ...promotionFields()] },
    edit: { when: is("draft", "suspended"), fields: promotionFields() },
    actions: [
      { verb: "activate", label: "Activate", icon: CircleCheck, when: is("draft", "suspended"), text: "The code can be used in new estimates." },
      { verb: "suspend", label: "Stop", icon: PauseCircle, tone: "danger", when: is("active"), fields: [REASON] },
    ],
  },
  {
    href: "/bay/bays", api: "/bays", module: "bay", title: "Bays", text: "Places where vehicles are worked on, with their size limit", icon: Warehouse,
    name: (r) => `${r.code} · ${r.branch_label}`, search: "Search bay...", filters: [{ key: "capability", label: "All kinds", options: WORK }],
    columns: [
      { key: "code", label: "Code", kind: "doc" }, { key: "branch_id", label: "Branch", kind: "ref" }, { key: "capability", label: "Kind of work", kind: "word" }, { key: "max_class", label: "Largest vehicle", kind: "word", from: "md" },
      { key: "status", label: "Status", kind: "status" }, { key: "blocked_reason", label: "Reason", from: "lg" },
    ],
    create: {
      label: "New bay", perm: "create", fields: [
        { key: "branch_id", label: "Branch", kind: "branch" }, { key: "code", label: "Code", required: true, help: "For example W3" }, { key: "capability", label: "Kind of work", kind: "select", options: WORK, required: true },
        { key: "max_class", label: "Largest vehicle", kind: "select", options: CLASSES, required: true, start: "SUV" },
      ],
    },
    edit: { when: () => true, fields: [{ key: "capability", label: "Kind of work", kind: "select", options: WORK, required: true }, { key: "max_class", label: "Largest vehicle", kind: "select", options: CLASSES, required: true }] },
    actions: [
      { verb: "activate", label: "Activate", icon: CircleCheck, when: (r) => !r.active },
      { verb: "block", label: "Block", icon: CircleSlash, tone: "danger", when: (r) => r.active, fields: [REASON], text: "Nobody can plan this bay until it is activated again." },
    ],
  },
  {
    href: "/bay/allocations", api: "/allocations", module: "bay", title: "Bay plan", text: "Which bay is taken when. Two claims never share the same time.", icon: CalendarOff, dated: true,
    name: (r) => `${r.bay_label} · ${r.booking_label ?? r.stage_label ?? ""}`, search: "Search bay or booking...", status: { key: "status", options: ["held", "confirmed", "released", "expired"] },
    columns: [
      { key: "bay_id", label: "Bay", kind: "ref" }, { key: "booking_id", label: "Booking", kind: "ref" }, { key: "stage_id", label: "Stage", kind: "ref", from: "lg" }, { key: "starts_at", label: "Starts", kind: "datetime" },
      { key: "ends_at", label: "Ends", kind: "datetime", from: "md" }, { key: "buffer_min", label: "Cleaning after it", kind: "minutes", from: "xl" }, { key: "status", label: "Status", kind: "status" },
      { key: "hold_until", label: "Reserved until", kind: "datetime", detail: true }, { key: "service_id", label: "Service", kind: "ref", detail: true }, { key: "equipment_id", label: "Machine", kind: "ref", detail: true }, { key: "release_reason", label: "Reason", detail: true },
    ],
    create: { label: "Claim a bay", perm: "create", fields: [{ key: "bay_id", label: "Bay", kind: "ref", ref: "bays", required: true }, { key: "equipment_id", label: "Machine", kind: "ref", ref: "equipment" }, { key: "starts_at", label: "Starts", kind: "datetime", required: true }, { key: "ends_at", label: "Ends", kind: "datetime", required: true }, { key: "buffer_min", label: "Cleaning after it (min)", kind: "number", start: "0" }] },
    edit: { when: is("held", "confirmed"), fields: [{ key: "bay_id", label: "Bay", kind: "ref", ref: "bays", required: true }, { key: "equipment_id", label: "Machine", kind: "ref", ref: "equipment" }, { key: "starts_at", label: "Starts", kind: "datetime", required: true }, { key: "ends_at", label: "Ends", kind: "datetime", required: true }] },
    actions: [
      { verb: "reserve", label: "Reserve", icon: CircleCheck, when: is("held", "expired"), text: "The time is checked once more and then kept." },
      { verb: "release", label: "Release", icon: Undo2, tone: "danger", when: is("held", "confirmed"), fields: [REASON] },
    ],
  },
  {
    href: "/bay/equipment", api: "/equipment", module: "bay", title: "Machines", text: "Polishers, extractors and other machines that a stage needs", icon: Wrench,
    name: (r) => r.asset_tag, search: "Search tag or kind...",
    columns: [
      { key: "asset_tag", label: "Tag", kind: "doc" }, { key: "kind", label: "Kind" }, { key: "branch_id", label: "Branch", kind: "ref", from: "md" }, { key: "service_due", label: "Next service", kind: "date" }, { key: "status", label: "Status", kind: "status" },
      { key: "overdue", label: "Service overdue", kind: "bool", from: "lg" },
    ],
    create: { label: "New machine", perm: "create", fields: [{ key: "branch_id", label: "Branch", kind: "branch" }, { key: "asset_tag", label: "Tag", required: true }, { key: "kind", label: "Kind", required: true, help: "The same word as in the service, for example polisher" }, { key: "service_due", label: "Next service", kind: "date", required: true }] },
    edit: { when: () => true, fields: [{ key: "service_due", label: "Next service", kind: "date", required: true }] },
    actions: [
      { verb: "assign", label: "Bring into use", icon: CircleCheck, when: () => true, text: "Choose a claim to use the machine there, or leave it empty to make the machine available again.", fields: [{ key: "allocation_id", label: "Bay claim", kind: "ref", ref: "allocations", wide: true }] },
      { verb: "withdraw", label: "Out of service", icon: CircleSlash, tone: "danger", when: (r) => r.available, fields: [REASON] },
    ],
  },
  {
    href: "/bay/outages", api: "/outages", module: "bay", title: "Closures", text: "Planned and unexpected times when a bay or machine cannot be used", icon: CalendarOff, dated: true,
    name: (r) => `${r.bay_label ?? r.equipment_label}`, search: "Search bay, machine or reason...", status: { key: "status", options: ["open", "cleared"] },
    columns: [
      { key: "bay_id", label: "Bay", kind: "ref" }, { key: "equipment_id", label: "Machine", kind: "ref" }, { key: "start_at", label: "Starts", kind: "datetime" }, { key: "end_at", label: "Ends", kind: "datetime", from: "md" },
      { key: "reason", label: "Reason", from: "md" }, { key: "status", label: "Status", kind: "status" }, { key: "overdue", label: "Longer than planned", kind: "bool", from: "lg" }, { key: "cleared_at", label: "Closed at", kind: "datetime", detail: true },
    ],
    create: {
      label: "New closure", verb: "open", perm: "manage", fields: [
        { key: "bay_id", label: "Bay", kind: "ref", ref: "bays", when: (f) => !f.equipment_id }, { key: "equipment_id", label: "Machine", kind: "ref", ref: "equipment", when: (f) => !f.bay_id },
        { key: "start_at", label: "Starts", kind: "datetime", required: true, start: () => new Date() }, { key: "end_at", label: "Ends", kind: "datetime", required: true, start: () => new Date(Date.now() + 2 * 3600e3) }, REASON],
    },
    actions: [{ verb: "close", label: "Works again", icon: CircleCheck, when: is("open"), fields: [{ key: "reason", label: "What was done?", kind: "area", required: true }] }],
  },
];

function serviceFields(fresh: boolean): Field[] {
  return [
    ...(fresh ? [{ key: "code", label: "Code", required: true, help: "Capital letters, digits and dashes" } as Field] : []),
    { key: "category", label: "Group", required: true }, { key: "name_en", label: "Name (English)", required: true }, { key: "name_km", label: "Name (Khmer)", required: true },
    { key: "duration_min", label: "Work time (min)", kind: "number", required: true }, { key: "bay_type", label: "Bay", kind: "select", options: WORK, required: true },
    { key: "cleanup_min", label: "Cleaning after it (min)", kind: "number", start: "0" }, { key: "wait_min", label: "Rest after it (min)", kind: "number", start: "0", help: "For example curing time before the next stage" },
    { key: "equipment_kind", label: "Machine", help: "Empty = no machine needed" }, { key: "premium_review", label: "Second person checks", kind: "bool", help: "Somebody who did not do the work has to approve it" },
    { key: "checklist", label: "Checklist", kind: "checklist" },
  ];
}

function promotionFields(): Field[] {
  return [
    { key: "title", label: "Name" }, { key: "percent", label: "Discount (%)", kind: "number", step: "0.01", required: true }, { key: "maximum", label: "At most (0 = no limit)", kind: "money", start: "0" },
    { key: "starts_at", label: "From", kind: "datetime", required: true, start: () => new Date() }, { key: "ends_at", label: "Until", kind: "datetime", required: true, start: () => new Date(Date.now() + 30 * 86400e3) },
    { key: "stackable", label: "Works with others", kind: "bool" }, { key: "eligible", label: "For these packages and services", kind: "eligible" },
  ];
}
