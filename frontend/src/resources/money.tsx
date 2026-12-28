// M11 Billing, M12 Payments, M14 Staff, M15 Reports and integrations
import { AlarmClock, BadgeCheck, BadgePercent, BookOpenText, Calculator, CalendarRange, CircleCheck, CircleDollarSign, FileBarChart, FileClock, FileMinus2, FileText, Link2, ListOrdered, MessageSquareText, Pause, Play, Printer, Radio, ReceiptText, RotateCw, ScrollText, Send, Undo2, UserCheck, Wallet, X } from "lucide-react";
import { WORK } from "@/components/records/form";
import { DocumentExtra, InvoiceExtra, ReportExtra, ShiftExtra } from "@/resources/extras";
import { REASON } from "@/resources/people-and-prices";
import type { Resource, Row } from "@/resources/types";

const is = (...states: string[]) => (r: Row) => states.includes(r.status);
const METHODS = ["cash", "qr", "card", "bank"] as const;

export const THIRD: Resource[] = [
  {
    href: "/bil/invoices", api: "/invoices", module: "bil", title: "Invoices", text: "Bills from accepted work. After issue only a credit can change them.", icon: ReceiptText, dated: true,
    name: (r) => r.doc_no ?? "Draft", search: "Search number, customer or job...", status: { key: "status", options: ["draft", "issued", "settled", "voided"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "customer_id", label: "Customer", kind: "ref" }, { key: "job_id", label: "Job", kind: "ref", from: "lg" }, { key: "issued_at", label: "Issued", kind: "datetime", from: "md" }, { key: "total", label: "Total", kind: "money" }, { key: "balance", label: "Still open", kind: "money" }, { key: "status", label: "Status", kind: "status" },
      { key: "subtotal", label: "Price", kind: "money", detail: true }, { key: "discount", label: "Discount", kind: "money", detail: true }, { key: "tax", label: "Tax", kind: "money", detail: true }, { key: "paid", label: "Paid", kind: "money", detail: true }, { key: "credited", label: "Credited", kind: "money", detail: true }, { key: "refunded", label: "Paid back", kind: "money", detail: true }, { key: "void_reason", label: "Reason", detail: true },
    ],
    create: { label: "New bill", perm: "create", fields: [{ key: "job_id", label: "Job", kind: "ref", ref: "jobs", query: () => ({ status: "checking,rework,ready" }), required: true, wide: true }] },
    actions: [
      { verb: "issue", label: "Issue", icon: Send, when: is("draft"), text: "The bill gets its final content and can be paid." },
      { verb: "void", label: "Void", icon: X, tone: "danger", when: is("issued"), fields: [REASON], text: "Only a bill without payments. A manager or finance officer does this." },
    ],
    extra: InvoiceExtra,
  },
  {
    href: "/bil/lines", api: "/lines", module: "bil", title: "Bill lines", text: "Discounts are shared over the lines so that every cent fits", icon: ListOrdered,
    name: (r) => `${r.invoice_label} · ${r.description}`, search: "Search text or bill...",
    columns: [
      { key: "invoice_id", label: "Bill", kind: "ref" }, { key: "description", label: "Text", show: (r, km) => <span className="khmer-safe">{(km && r.description_km) || r.description}</span> }, { key: "gross", label: "Price", kind: "money", from: "md" }, { key: "discount", label: "Discount", kind: "money", from: "md" }, { key: "tax", label: "Tax", kind: "money", from: "lg" }, { key: "net", label: "Net", kind: "money" }, { key: "verified_at", label: "Checked", kind: "datetime", from: "lg" },
    ],
    actions: [
      { verb: "verify", label: "Mark as checked", icon: BadgeCheck, when: (r) => !r.verified_at, text: "The line is compared with the accepted estimate." },
    ],
  },
  {
    href: "/bil/credits", api: "/credits", module: "bil", title: "Credits", text: "Money taken off a bill, never more than the line", icon: FileMinus2, dated: true,
    name: (r) => r.doc_no, search: "Search number, bill or reason...", status: { key: "status", options: ["draft", "approved", "posted"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "invoice_id", label: "Bill", kind: "ref" }, { key: "line_id", label: "Line", kind: "ref", from: "lg" }, { key: "amount", label: "Amount", kind: "money" }, { key: "reason", label: "Reason", from: "md" }, { key: "status", label: "Status", kind: "status" },
      { key: "tax", label: "Tax", kind: "money", detail: true }, { key: "requested_by", label: "Asked by", kind: "ref", detail: true }, { key: "approved_by", label: "Approved by", kind: "ref", detail: true }, { key: "posted_at", label: "Posted", kind: "datetime", detail: true },
    ],
    create: {
      label: "New credit", perm: "create", fields: [
        { key: "invoice_id", label: "Bill", kind: "ref", ref: "invoices", query: () => ({ status: "issued,settled" }), required: true }, { key: "line_id", label: "Line", kind: "ref", ref: "lines", query: (f) => ({ invoice_id: String(f.invoice_id) }), when: (f) => Boolean(f.invoice_id), required: true },
        { key: "amount", label: "Amount", kind: "money", required: true }, REASON],
    },
    edit: { when: is("draft"), fields: [{ key: "amount", label: "Amount", kind: "money", required: true }, REASON] },
    actions: [
      { verb: "approve", label: "Approve", icon: BadgeCheck, when: is("draft"), text: "A manager or finance officer who did not ask for it." },
      { verb: "post", label: "Post", icon: CircleCheck, when: is("approved"), text: "The bill becomes smaller by this amount." },
    ],
  },
  {
    href: "/bil/documents", api: "/documents", module: "bil", title: "Receipts", text: "Every printed receipt is kept exactly as it was", icon: Printer,
    name: (r) => `${r.invoice_label} · ${r.copy_no}`, search: "Search bill...",
    columns: [{ key: "invoice_id", label: "Bill", kind: "ref" }, { key: "locale", label: "Language", kind: "word" }, { key: "copy_no", label: "Print no.", kind: "number" }, { key: "created_at", label: "Time", kind: "datetime", from: "md" }, { key: "copy", label: "Marked as copy", kind: "bool", from: "md" }],
    create: {
      label: "Print receipt", verb: "generate", perm: "manage", fields: [
        { key: "invoice_id", label: "Bill", kind: "ref", ref: "invoices", query: () => ({ status: "issued,settled" }), required: true, wide: true }, { key: "locale", label: "Language", kind: "select", options: ["both", "km", "en", "zh"], required: true }, { key: "paper", label: "Paper", kind: "select", options: ["80MM", "A5", "A4"], required: true }],
    },
    actions: [{ verb: "reprint", label: "Print copy", icon: Printer, when: () => true, text: "The copy shows the old values and says that it is a copy." }],
    extra: DocumentExtra,
  },
  {
    href: "/pay/payments", api: "/payments", module: "pay", title: "Payments", text: "Money counts for a bill only after it is confirmed", icon: CircleDollarSign, dated: true,
    name: (r) => r.doc_no, search: "Search number, reference or bill...", status: { key: "status", options: ["draft", "submitted", "verified", "applied", "uncertain", "failed"] }, filters: [{ key: "method", label: "All kinds", options: METHODS }],
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "method", label: "Kind", kind: "word" }, { key: "amount", label: "Amount", kind: "money" }, { key: "invoice_id", label: "Bill", kind: "ref", from: "md" }, { key: "booking_id", label: "Booking", kind: "ref", from: "lg" }, { key: "created_at", label: "Time", kind: "datetime", from: "lg" }, { key: "status", label: "Status", kind: "status" },
      { key: "reference", label: "Reference", detail: true }, { key: "fx", label: "Exchange rate", kind: "number", detail: true }, { key: "applied", label: "Counted for the bill", detail: true, show: (r) => plain(r.applied) }, { key: "refunded", label: "Paid back", kind: "money", detail: true }, { key: "shift_id", label: "Shift", kind: "ref", detail: true }, { key: "confirmation", label: "Confirmed with", detail: true }, { key: "confirmed_at", label: "Confirmed", kind: "datetime", detail: true },
    ],
    create: {
      label: "New payment", perm: "create", text: "Cash needs your open shift. QR, card and bank need the number of the transfer.", fields: [
        { key: "invoice_id", label: "Bill", kind: "ref", ref: "invoices", query: () => ({ status: "issued" }), when: (f) => !f.booking_id }, { key: "booking_id", label: "Deposit for booking", kind: "ref", ref: "bookings", query: () => ({ status: "held,confirmed,arrived" }), when: (f) => !f.invoice_id },
        { key: "method", label: "Kind", kind: "select", options: METHODS, required: true }, { key: "currency", label: "Currency", kind: "select", options: ["USD", "KHR"], required: true }, { key: "amount", label: "Amount", kind: "money", required: true }, { key: "reference", label: "Reference", when: (f) => f.method !== "cash", required: true }],
    },
    edit: { when: is("draft"), fields: [{ key: "amount", label: "Amount", kind: "money", required: true }, { key: "reference", label: "Reference" }] },
    actions: [
      { verb: "submit", label: "Submit", icon: Send, when: is("draft") },
      {
        verb: "verify", label: "Confirm", icon: BadgeCheck, when: is("submitted", "uncertain"), text: "QR, card and bank payments are confirmed by a manager or finance officer who saw them on the bank statement.",
        fields: [{ key: "outcome", label: "Result", kind: "select", options: ["verified", "uncertain", "failed"], required: true }, { key: "confirmation", label: "Where did you see it?", required: true }],
      },
      { verb: "apply", label: "Use for bill", icon: Link2, when: is("verified"), fields: [{ key: "invoice_id", label: "Bill", kind: "ref", ref: "invoices", query: () => ({ status: "issued" }), required: true, wide: true, start: (r?: Row) => r?.invoice_id ?? "" }] },
    ],
  },
  {
    href: "/pay/refunds", api: "/refunds", module: "pay", title: "Refunds", text: "Money back to the customer, never more than was paid and credited", icon: Undo2, dated: true,
    name: (r) => r.doc_no, search: "Search number, payment or reason...", status: { key: "status", options: ["draft", "approved", "submitted", "uncertain", "paid", "failed"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "payment_id", label: "Payment", kind: "ref" }, { key: "credit_id", label: "Credit", kind: "ref", from: "md" }, { key: "amount", label: "Amount", kind: "money" }, { key: "reason", label: "Reason", from: "lg" }, { key: "status", label: "Status", kind: "status" },
      { key: "provider_ref", label: "Number at the bank", detail: true }, { key: "approved_by", label: "Approved by", kind: "ref", detail: true },
    ],
    create: { label: "New refund", perm: "create", fields: [{ key: "payment_id", label: "Payment", kind: "ref", ref: "payments", query: () => ({ status: "verified,applied" }), required: true }, { key: "credit_id", label: "Credit", kind: "ref", ref: "credits", help: "Empty only for a deposit that was not used" }, { key: "amount", label: "Amount", kind: "money", required: true }, REASON] },
    edit: { when: is("draft"), fields: [{ key: "amount", label: "Amount", kind: "money", required: true }, REASON] },
    actions: [
      { verb: "approve", label: "Approve", icon: BadgeCheck, when: is("draft"), text: "A manager or finance officer who did not enter it." },
      { verb: "submit", label: "Pay out", icon: Send, when: is("approved"), text: "Cash goes out of your open shift. Another kind is sent through the bank and confirmed afterwards.", fields: [{ key: "provider_ref", label: "Number at the bank" }] },
      { verb: "reconcile", label: "Confirm result", icon: UserCheck, when: is("submitted", "uncertain"), fields: [{ key: "outcome", label: "Result", kind: "select", options: ["paid", "uncertain", "failed"], required: true }, { key: "provider_ref", label: "Number at the bank" }, { key: "evidence", label: "Where did you see it?", required: true, wide: true }] },
    ],
  },
  {
    href: "/pay/shifts", api: "/shifts", module: "pay", title: "Cash shifts", text: "What should be in the drawer and what was counted. QR money never lies in it.", icon: Wallet, dated: true,
    name: (r) => r.doc_no, search: "Search number or cashier...", status: { key: "status", options: ["open", "closed"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "cashier_id", label: "Cashier", kind: "ref" }, { key: "terminal_id", label: "Device", kind: "ref", from: "lg" }, { key: "expected", label: "Expected", kind: "money" }, { key: "counted", label: "Counted", kind: "money", from: "md" }, { key: "variance", label: "Difference", kind: "money", from: "md" }, { key: "status", label: "Status", kind: "status" },
      { key: "created_at", label: "Opened", kind: "datetime", detail: true }, { key: "closed_at", label: "Closed", kind: "datetime", detail: true }, { key: "opening", label: "Start money", kind: "money", detail: true }, { key: "expected_khr", label: "Expected riel", detail: true, show: (r) => riel(r.expected_khr) }, { key: "counted_khr", label: "Counted riel", detail: true, show: (r) => riel(r.counted_khr) }, { key: "variance_reason", label: "Reason of the difference", detail: true },
    ],
    actions: [
      { verb: "close", label: "Close shift", icon: Pause, when: is("open"), text: "Count the drawer first. A difference needs a reason.", fields: [{ key: "counted", label: "Counted dollars", kind: "money", required: true }, { key: "counted_khr", label: "Counted riel", kind: "number", start: "0" }, { key: "variance_reason", label: "Reason of the difference", wide: true }] },
      { verb: "approve-variance", label: "Accept difference", icon: BadgeCheck, when: (r) => Boolean(r.needs_approval), text: "A manager or finance officer who is not the cashier." },
    ],
    extra: ShiftExtra,
  },
  {
    href: "/pay/journals", api: "/journals", module: "pay", title: "Journal", text: "Entries for the accounting. Debit and credit are equal for every event.", icon: BookOpenText, dated: true,
    name: (r) => `${r.event_ref}`, search: "Search event, batch or account...", filters: [{ key: "currency", label: "All currencies", options: ["USD", "KHR"] }],
    columns: [
      { key: "posted_at", label: "Time", kind: "datetime" }, { key: "event_ref", label: "Event" }, { key: "account", label: "Account", show: (r) => `${r.account} ${r.account_name ?? ""}` }, { key: "side", label: "Side", from: "md" }, { key: "amount", label: "Amount", kind: "money" }, { key: "batch_ref", label: "Batch", from: "lg" },
    ],
    create: { label: "Make entries", verb: "generate", perm: "manage", text: "All events of these days that have no entries yet.", fields: [{ key: "branch_id", label: "Branch", kind: "branch" }, { key: "date_from", label: "From", kind: "datetime", start: () => startOfDay() }, { key: "date_to", label: "Until", kind: "datetime", start: () => new Date() }] },
    actions: [{ verb: "reverse", label: "Reverse batch", icon: Undo2, tone: "danger", when: () => true, fields: [REASON], text: "Opposite entries are made for the whole batch. The old ones stay." }],
  },
  {
    href: "/hr/rosters", api: "/rosters", module: "hr", title: "Rosters", text: "Who works when, and with which skills", icon: CalendarRange, dated: true,
    name: (r) => `${r.user_label}`, search: "Search person...", status: { key: "status", options: ["draft", "published", "withdrawn"] },
    columns: [
      { key: "user_id", label: "Person", kind: "ref" }, { key: "branch_id", label: "Branch", kind: "ref", from: "lg" }, { key: "starts_at", label: "Starts", kind: "datetime" }, { key: "ends_at", label: "Ends", kind: "datetime", from: "md" }, { key: "skills", label: "Skills", kind: "words", from: "md" }, { key: "status", label: "Status", kind: "status" },
    ],
    create: { label: "New duty", perm: "create", fields: [{ key: "branch_id", label: "Branch", kind: "branch" }, { key: "user_id", label: "Person", kind: "ref", ref: "staff", required: true }, { key: "starts_at", label: "Starts", kind: "datetime", required: true }, { key: "ends_at", label: "Ends", kind: "datetime", required: true }, { key: "skills", label: "Skills", kind: "skills", options: WORK, required: true }] },
    edit: { when: is("draft"), fields: [{ key: "starts_at", label: "Starts", kind: "datetime", required: true }, { key: "ends_at", label: "Ends", kind: "datetime", required: true }, { key: "skills", label: "Skills", kind: "skills", options: WORK }] },
    actions: [
      { verb: "publish", label: "Publish", icon: Send, when: is("draft"), text: "The person can get work in this time." },
      { verb: "withdraw", label: "Withdraw", icon: X, tone: "danger", when: is("draft", "published"), fields: [REASON] },
    ],
  },
  {
    href: "/hr/assignments", api: "/assignments", module: "hr", title: "Assignments", text: "Who does which stage, and with which share of the work", icon: UserCheck, dated: true,
    name: (r) => `${r.user_label} · ${r.stage_label}`, search: "Search person...", status: { key: "status", options: ["planned", "assigned", "released"] },
    columns: [
      { key: "user_id", label: "Person", kind: "ref" }, { key: "stage_id", label: "Stage", kind: "ref" }, { key: "starts_at", label: "Starts", kind: "datetime", from: "md" }, { key: "ends_at", label: "Ends", kind: "datetime", from: "lg" }, { key: "share", label: "Share", kind: "percent" }, { key: "status", label: "Status", kind: "status" }, { key: "exclusive", label: "Only this work", kind: "bool", detail: true },
    ],
    create: {
      label: "New assignment", perm: "create", text: "Start and end are taken from the plan of the stage when they are empty.", fields: [
        { key: "roster_id", label: "Duty", kind: "ref", ref: "rosters", required: true }, { key: "stage_id", label: "Stage", kind: "ref", ref: "stages", query: () => ({ status: "planned,active,paused" }), required: true }, { key: "starts_at", label: "Starts", kind: "datetime" }, { key: "ends_at", label: "Ends", kind: "datetime" },
        { key: "share", label: "Share (%)", kind: "number", start: "100" }, { key: "exclusive", label: "Only this work", kind: "bool", start: true, help: "The person cannot do another stage in this time" }],
      send: (f) => ({ ...f, exclusive: Boolean(f.exclusive) }),
    },
    edit: { when: is("planned", "assigned"), fields: [{ key: "starts_at", label: "Starts", kind: "datetime", required: true }, { key: "ends_at", label: "Ends", kind: "datetime", required: true }, { key: "share", label: "Share (%)", kind: "number", required: true }, { key: "exclusive", label: "Only this work", kind: "bool" }] },
    actions: [
      { verb: "assign", label: "Assign", icon: CircleCheck, when: is("planned"), text: "Skill, duty time and other work are checked." },
      { verb: "release", label: "Release", icon: X, tone: "danger", when: is("planned", "assigned"), fields: [REASON] },
    ],
  },
  {
    href: "/hr/time-entries", api: "/time-entries", module: "hr", title: "Working times", text: "Real minutes of each person, apart from the time in the bay", icon: AlarmClock,
    name: (r) => `${r.user_label} · ${r.stage_label}`, search: "Search person...", status: { key: "status", options: ["ready", "running", "recorded", "pending", "approved"] },
    columns: [
      { key: "user_id", label: "Person", kind: "ref" }, { key: "stage_id", label: "Stage", kind: "ref" }, { key: "clock_in", label: "Start", kind: "datetime", from: "md" }, { key: "clock_out", label: "End", kind: "datetime", from: "lg" }, { key: "paused_min", label: "Pause", kind: "minutes", from: "lg" }, { key: "minutes", label: "Work", kind: "minutes" }, { key: "status", label: "Status", kind: "status" },
      { key: "counted", label: "Counts", kind: "bool", detail: true }, { key: "approved_by", label: "Approved by", kind: "ref", detail: true },
    ],
    create: { label: "Enter time later", perm: "create", text: "A time that is entered later counts after somebody else approved it.", fields: [{ key: "assignment_id", label: "Assignment", kind: "ref", ref: "assignments", required: true, wide: true }, { key: "clock_in", label: "Start", kind: "datetime", required: true }, { key: "clock_out", label: "End", kind: "datetime", required: true }, { key: "paused_min", label: "Pause (min)", kind: "number", start: "0" }, REASON] },
    edit: { when: is("recorded", "pending", "approved"), fields: [{ key: "clock_in", label: "Start", kind: "datetime", required: true }, { key: "clock_out", label: "End", kind: "datetime", required: true }, { key: "paused_min", label: "Pause (min)", kind: "number" }, REASON] },
    actions: [
      { verb: "start", label: "Start", icon: Play, when: is("ready") },
      { verb: "stop", label: "Stop", icon: Pause, when: is("running") },
      { verb: "approve", label: "Approve", icon: BadgeCheck, when: is("pending"), text: "Not by the person who worked or who changed the time." },
    ],
  },
  {
    href: "/hr/incentives", api: "/incentives", module: "hr", title: "Incentives", text: "A part of paid service revenue, shared by the work of each person", icon: BadgePercent,
    name: (r) => `${r.doc_no} · ${r.user_label}`, search: "Search number, person or bill...", status: { key: "status", options: ["draft", "approved", "reversed"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "user_id", label: "Person", kind: "ref" }, { key: "invoice_id", label: "Bill", kind: "ref", from: "md" }, { key: "eligible", label: "Revenue", kind: "money", from: "lg" }, { key: "rate", label: "Rate", kind: "percent", from: "lg" }, { key: "share", label: "Share", kind: "percent", from: "md" }, { key: "accrued", label: "Incentive", kind: "money" }, { key: "status", label: "Status", kind: "status" },
    ],
    create: { label: "Calculate incentive", perm: "create", text: "One entry is made for each person who worked on the job.", fields: [{ key: "invoice_id", label: "Paid bill", kind: "ref", ref: "invoices", query: () => ({ status: "settled" }), required: true }, { key: "rate", label: "Rate (%)", kind: "number", step: "0.01", help: "Empty = rule of the branch" }] },
    edit: { when: is("draft"), fields: [{ key: "rate", label: "Rate (%)", kind: "number", step: "0.01", required: true }] },
    actions: [
      { verb: "calculate", label: "Calculate again", icon: Calculator, when: is("draft"), text: "The shares are read again from the working times." },
      { verb: "approve", label: "Approve", icon: BadgeCheck, when: is("draft"), text: "A manager or finance officer who did not calculate it and does not get it." },
      { verb: "reverse", label: "Reverse", icon: Undo2, tone: "danger", when: is("approved"), fields: [REASON] },
    ],
  },
  {
    href: "/gov/reports", api: "/reports", module: "gov", title: "Saved reports", text: "Reports you made. The file can be downloaded until it expires.", icon: FileBarChart,
    name: (r) => `${r.report_code} · ${r.name}`, search: "Search report number...",
    columns: [
      { key: "report_code", label: "Report", kind: "doc" }, { key: "name", label: "Name", show: (r, km) => <span className="khmer-safe">{(km && r.name_km) || r.name}</span> }, { key: "count", label: "Rows", kind: "number" }, { key: "created_at", label: "Made", kind: "datetime", from: "md" }, { key: "expires_at", label: "Kept until", kind: "datetime", from: "md" }, { key: "overdue", label: "Expired", kind: "bool", from: "lg" },
    ],
    extra: ReportExtra,
  },
  {
    href: "/gov/messages", api: "/messages", module: "gov", title: "Customer messages", text: "One message for each event. A message that failed changes nothing else.", icon: MessageSquareText, dated: true,
    name: (r) => `${r.customer_label ?? ""}`, search: "Search text or customer...", status: { key: "status", options: ["queued", "sent", "failed"] },
    columns: [
      { key: "customer_id", label: "Customer", kind: "ref" }, { key: "body", label: "Text", from: "md" }, { key: "channel", label: "Channel", kind: "word" }, { key: "created_at", label: "Time", kind: "datetime", from: "lg" }, { key: "status", label: "Status", kind: "status" }, { key: "attempts", label: "Attempts", kind: "number", from: "lg" }, { key: "next_at", label: "Next attempt", kind: "datetime", detail: true }, { key: "last_error", label: "Problem", detail: true }, { key: "event_ref", label: "Event", detail: true },
    ],
    create: { label: "New message", perm: "create", fields: [{ key: "customer_id", label: "Customer", kind: "ref", ref: "customers", required: true }, { key: "branch_id", label: "Branch", kind: "branch" }, { key: "channel", label: "Channel", kind: "select", options: ["sms", "chat", "email"], required: true }, { key: "purpose", label: "Purpose", kind: "select", options: ["service_updates", "marketing"], required: true }, { key: "body", label: "Text", kind: "area", required: true }] },
    edit: { when: is("queued", "failed"), fields: [{ key: "body", label: "Text", kind: "area", required: true }] },
    actions: [
      { verb: "dispatch", label: "Send now", icon: Send, when: is("queued") },
      { verb: "retry", label: "Try again", icon: RotateCw, when: is("failed") },
    ],
  },
  {
    href: "/gov/events", api: "/events", module: "gov", title: "Bank events", text: "Signed messages of the payment provider and what became of them", icon: Radio, dated: true,
    name: (r) => `${r.provider} · ${r.event_ref}`, search: "Search provider or number...", status: { key: "outcome", options: ["matched", "unmatched", "mismatch", "unverified", "conflict", "reconciled"] },
    columns: [
      { key: "received_at", label: "Time", kind: "datetime" }, { key: "provider", label: "Provider" }, { key: "event_ref", label: "Number", kind: "doc" }, { key: "payment_id", label: "Payment", kind: "ref", from: "md" }, { key: "outcome", label: "Result", kind: "status" }, { key: "payload_hash", label: "Checksum", detail: true, show: (r) => <span className="font-mono text-xs">{String(r.payload_hash ?? "").slice(0, 16)}…</span> },
    ],
    actions: [{ verb: "reconcile", label: "Settle by hand", icon: Link2, when: (r) => !["matched", "reconciled"].includes(r.outcome), fields: [{ key: "payment_id", label: "Payment", kind: "ref", ref: "payments", help: "Empty = it belongs to no payment" }, { key: "note", label: "What did you find out?", kind: "area", required: true }] }],
  },
  {
    href: "/gov/audits", api: "/audits", module: "gov", title: "Audit log", text: "Who did what and when. Entries can only be added.", icon: ScrollText, dated: true,
    name: (r) => `${r.target_ref}`, search: "Search action, record or person...",
    columns: [
      { key: "at_time", label: "Time", kind: "datetime" }, { key: "actor_label", label: "Person" }, { key: "action", label: "Action", kind: "word" }, { key: "entity_type", label: "Record", from: "md" }, { key: "branch_id", label: "Branch", kind: "ref", from: "lg" }, { key: "status", label: "Result", kind: "status", from: "md" }, { key: "reason", label: "Reason", from: "xl" },
      { key: "role_code", label: "Role", kind: "word", detail: true }, { key: "endpoint", label: "Address", detail: true }, { key: "old_values", label: "Before", detail: true, show: (r) => json(r.old_values) }, { key: "new_values", label: "After", detail: true, show: (r) => json(r.new_values) },
    ],
    create: { label: "Add entry", verb: "record", perm: "manage", fields: [{ key: "action", label: "Action", required: true, help: "Capital letters, for example KEY_CABINET_OPENED" }, { key: "target_ref", label: "Record", required: true }, REASON] },
  },
  {
    href: "/tasks", api: "/review-tasks", module: "dashboard", title: "Open decisions", text: "Things the system found that a person has to decide", icon: FileClock,
    name: (r) => r.title, search: "Search text...", status: { key: "status", options: ["open", "closed"] },
    columns: [{ key: "title", label: "What" }, { key: "kind", label: "Kind", kind: "word", from: "md" }, { key: "branch_id", label: "Branch", kind: "ref", from: "lg" }, { key: "created_at", label: "Since", kind: "datetime", from: "md" }, { key: "status", label: "Status", kind: "status" }, { key: "decision", label: "Decision", detail: true }],
    actions: [{ verb: "close", label: "Decide", icon: FileText, perm: "view", when: is("open"), fields: [{ key: "decision", label: "Decision", kind: "area", required: true }] }],
  },
];

function json(v: Row | null): React.ReactNode {
  return v ? <span className="font-mono text-xs break-all">{Object.entries(v).slice(0, 12).map(([k, x]) => `${k}: ${typeof x === "object" ? JSON.stringify(x) : x}`).join(", ").slice(0, 400)}</span> : null;
}
function plain(v: unknown) {
  return Number(v ?? 0).toFixed(2);
}
function riel(v: unknown) {
  return v === null || v === undefined ? null : `៛${Number(v).toLocaleString("en-US")}`;
}
function startOfDay() {
  const d = new Date();
  d.setHours(0, 0, 0, 0);
  return d;
}
