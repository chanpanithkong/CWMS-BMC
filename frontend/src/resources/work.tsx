// M05 Bookings, M06 Intake, M07 Work, M08 Quality and collection, M09 Stock
import { BadgeCheck, Bell, BellRing, Boxes, CalendarCheck, CalendarClock, CalendarPlus, CalendarX, Camera, Check, CircleCheck, ClipboardCheck, ClipboardList, ClockAlert, EyeOff, FilePlus2, FileText, HandCoins, KeyRound, ListChecks, LogOut, Pause, Play, Ruler, Send, ShieldAlert, Square, Ticket, Truck, Undo2, UserRoundCheck, Volume2, Wrench, X, Archive, ArrowLeftRight } from "lucide-react";
import { CLASSES } from "@/components/records/form";
import { BookingPlan, ChangeExtra, CheckExtra, HandoverExtra, IncidentExtra, InspectionExtra, JobExtra, MoneyLines, PhotoExtra, StageExtra } from "@/resources/extras";
import { REASON } from "@/resources/people-and-prices";
import type { Field, Resource, Row } from "@/resources/types";

const is = (...states: string[]) => (r: Row) => states.includes(r.status);
const SEND = ["sms", "chat", "email"] as const;
export const ZONES = ["front", "hood", "roof", "rear", "left_front_door", "left_rear_door", "right_front_door", "right_rear_door", "wheels", "glass", "interior", "boot"] as const;
const ITEMS: Field = { key: "items", label: "Services", kind: "items", required: true };
const KEY_EXCEPTION: Field = { key: "key_exception", label: "Reason to work without the key", help: "Only when no key is on the board" };

export const SECOND: Resource[] = [
  {
    href: "/bkg/bookings", api: "/bookings", module: "bkg", title: "Bookings", text: "A booking is confirmed only when every bay it needs is free", icon: CalendarCheck, dated: true,
    name: (r) => r.doc_no, search: "Search number, customer or plate...", status: { key: "status", options: ["held", "confirmed", "arrived", "cancelled", "missed", "expired"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "requested_at", label: "Time", kind: "datetime" }, { key: "customer_id", label: "Customer", kind: "ref" }, { key: "vehicle_id", label: "Vehicle", kind: "ref", from: "md" },
      { key: "scope", label: "Services", from: "lg", show: (r, km) => <span className="khmer-safe">{(r.scope?.items ?? []).map((i: Row) => (km && i.name_km) || i.name_en).join(" + ")}</span> },
      { key: "status", label: "Status", kind: "status" }, { key: "branch_id", label: "Branch", kind: "ref", from: "xl" }, { key: "promised_at", label: "Ready at", kind: "datetime", detail: true }, { key: "channel", label: "Channel", kind: "word", detail: true }, { key: "hold_until", label: "Reserved until", kind: "datetime", detail: true },
    ],
    create: {
      label: "New booking", perm: "create", text: "The bays are reserved for a short time. Confirm the booking to keep them.", fields: [
        { key: "branch_id", label: "Branch", kind: "branch" }, { key: "customer_id", label: "Customer", kind: "ref", ref: "customers", required: true }, { key: "vehicle_id", label: "Vehicle", kind: "ref", ref: "vehicles", required: true },
        { key: "requested_at", label: "Time", kind: "datetime", required: true }, { key: "channel", label: "Channel", kind: "select", options: ["counter", "phone", "online", "chat"], required: true }, ITEMS],
    },
    edit: { when: is("held"), fields: [{ key: "channel", label: "Channel", kind: "select", options: ["counter", "phone", "online", "chat"], required: true }] },
    actions: [
      { verb: "confirm", label: "Confirm", icon: CircleCheck, when: is("held"), text: "All bays are kept for this time." },
      { verb: "reserve", label: "Reserve again", icon: CalendarClock, when: is("held"), text: "The bays are looked for once more." },
      { verb: "reschedule", label: "Other time", icon: CalendarClock, when: is("held", "confirmed"), fields: [{ key: "requested_at", label: "New time", kind: "datetime", required: true, start: (r?: Row) => r?.requested_at }] },
      { verb: "cancel", label: "Cancel booking", icon: CalendarX, tone: "danger", when: is("held", "confirmed"), fields: [{ key: "outcome", label: "What happened?", kind: "select", options: ["cancelled", "missed"], required: true, when: (_, r) => r?.status === "confirmed" }, REASON] },
    ],
    extra: BookingPlan,
  },
  {
    href: "/bkg/tickets", api: "/tickets", module: "bkg", title: "Queue tickets", text: "One ticket for each arrival. The public screen shows only the number.", icon: Ticket, dated: true,
    name: (r) => `${r.token} · ${r.vehicle_label}`, search: "Search number, customer or plate...", status: { key: "status", options: ["waiting", "called", "admitted", "withdrawn"] },
    columns: [
      { key: "token", label: "Number", kind: "doc" }, { key: "arrival_at", label: "Arrived", kind: "datetime" }, { key: "customer_id", label: "Customer", kind: "ref" }, { key: "vehicle_id", label: "Vehicle", kind: "ref", from: "md" },
      { key: "booking_id", label: "Booking", kind: "ref", from: "lg" }, { key: "priority_reason", label: "Goes first because", from: "xl" }, { key: "status", label: "Status", kind: "status" }, { key: "counter", label: "Counter", detail: true }, { key: "called_at", label: "Called", kind: "datetime", detail: true }, { key: "doc_no", label: "Document", kind: "doc", detail: true },
    ],
    create: {
      label: "Register arrival", verb: "register", perm: "manage", text: "Choose the booking, or the customer and the vehicle of a walk-in.", fields: [
        { key: "booking_id", label: "Booking", kind: "ref", ref: "bookings", query: () => ({ status: "confirmed" }), wide: true, when: (f) => !f.customer_id && !f.vehicle_id },
        { key: "customer_id", label: "Customer", kind: "ref", ref: "customers", when: (f) => !f.booking_id }, { key: "vehicle_id", label: "Vehicle", kind: "ref", ref: "vehicles", when: (f) => !f.booking_id },
        { key: "branch_id", label: "Branch", kind: "branch", when: (f) => !f.booking_id }, { key: "priority_reason", label: "Goes first because", help: "Empty = normal order" }],
    },
    actions: [
      { verb: "call", label: "Call", icon: Volume2, when: is("waiting", "called"), fields: [{ key: "counter", label: "Counter" }] },
      { verb: "withdraw", label: "Customer left", icon: LogOut, tone: "danger", when: is("waiting"), fields: [REASON] },
    ],
  },
  {
    href: "/bkg/waitlist", api: "/waitlist", module: "bkg", title: "Waiting list", text: "Customers who want a time that is full now", icon: CalendarPlus, dated: true,
    name: (r) => `${r.customer_label}`, search: "Search customer or plate...", status: { key: "status", options: ["waiting", "offered", "accepted"] },
    columns: [
      { key: "customer_id", label: "Customer", kind: "ref" }, { key: "vehicle_id", label: "Vehicle", kind: "ref", from: "md" }, { key: "services", label: "Services", from: "lg", show: (r, km) => <span className="khmer-safe">{(km && r.services_km) || r.services}</span> },
      { key: "earliest", label: "Earliest", kind: "datetime" }, { key: "latest", label: "Latest", kind: "datetime", from: "md" }, { key: "offered_start", label: "Offered time", kind: "datetime", from: "xl" }, { key: "offer_until", label: "Answer until", kind: "datetime", detail: true }, { key: "status", label: "Status", kind: "status" },
    ],
    create: {
      label: "Add to the list", perm: "create", fields: [
        { key: "branch_id", label: "Branch", kind: "branch" }, { key: "customer_id", label: "Customer", kind: "ref", ref: "customers", required: true }, { key: "vehicle_id", label: "Vehicle", kind: "ref", ref: "vehicles", required: true },
        { key: "earliest", label: "Earliest", kind: "datetime", required: true }, { key: "latest", label: "Latest", kind: "datetime", required: true }, ITEMS],
    },
    edit: { when: is("waiting"), fields: [{ key: "earliest", label: "Earliest", kind: "datetime", required: true }, { key: "latest", label: "Latest", kind: "datetime", required: true }] },
    actions: [
      { verb: "offer", label: "Offer a time", icon: BellRing, when: is("waiting", "offered"), text: "Leave the time empty to take the first free one.", fields: [{ key: "starts_at", label: "Time", kind: "datetime" }, { key: "minutes", label: "Answer within (min)", kind: "number", start: "30" }] },
      { verb: "accept", label: "Customer agrees", icon: Check, when: is("offered"), text: "The time is checked once more and a booking is made." },
    ],
  },
  {
    href: "/bkg/reminders", api: "/reminders", module: "bkg", title: "Reminders", text: "Sent only for the time that is valid now", icon: Bell, dated: true,
    name: (r) => r.booking_label, search: "Search booking...", status: { key: "status", options: ["scheduled", "sent", "suppressed"] },
    columns: [
      { key: "booking_id", label: "Booking", kind: "ref" }, { key: "channel", label: "Channel", kind: "word" }, { key: "scheduled_at", label: "Send at", kind: "datetime" }, { key: "status", label: "Status", kind: "status" }, { key: "revision", label: "Version", kind: "number", from: "lg" },
    ],
    create: { label: "New reminder", perm: "create", fields: [{ key: "booking_id", label: "Booking", kind: "ref", ref: "bookings", query: () => ({ status: "confirmed" }), required: true, wide: true }, { key: "channel", label: "Channel", kind: "select", options: SEND, required: true }, { key: "scheduled_at", label: "Send at", kind: "datetime", required: true }] },
    edit: { when: is("scheduled"), fields: [{ key: "channel", label: "Channel", kind: "select", options: SEND, required: true }, { key: "scheduled_at", label: "Send at", kind: "datetime", required: true }] },
    actions: [
      { verb: "dispatch", label: "Send now", icon: Send, when: is("scheduled"), text: "The message goes to the customer when service messages are allowed." },
      { verb: "suppress", label: "Do not send", icon: X, tone: "danger", when: is("scheduled"), fields: [REASON] },
    ],
  },
  {
    href: "/int/inspections", api: "/inspections", module: "int", title: "Intakes", text: "The condition of the vehicle before work, zone by zone, with the signature of the customer", icon: ClipboardList, dated: true,
    name: (r) => r.doc_no, search: "Search number, customer or plate...", status: { key: "status", options: ["recorded", "acknowledged", "exception"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "vehicle_id", label: "Vehicle", kind: "ref" }, { key: "customer_id", label: "Customer", kind: "ref", from: "md" }, { key: "ticket_id", label: "Ticket", kind: "ref", from: "lg" },
      { key: "inspector_id", label: "Recorded by", kind: "ref", from: "lg" }, { key: "created_at", label: "Time", kind: "datetime", from: "md" }, { key: "status", label: "Status", kind: "status" },
      { key: "belongings", label: "Belongings", kind: "list", detail: true }, { key: "acknowledged_by", label: "Signed by", detail: true }, { key: "acknowledged_at", label: "Signed", kind: "datetime", detail: true }, { key: "exception_reason", label: "Why nobody signed", detail: true }, { key: "photo_decision", label: "Photos allowed", kind: "word", detail: true },
    ],
    actions: [{
      verb: "acknowledge", label: "Customer signs", icon: BadgeCheck, when: is("recorded"), text: "Write the name of the person who agrees, or the reason why nobody can sign.", fields: [
        { key: "acknowledged_by", label: "Name of the person", when: (f) => !f.exception_reason, start: (r?: Row) => r?.customer_label ?? "" }, { key: "exception_reason", label: "Why nobody signed", when: (f) => !f.acknowledged_by }],
    }],
    extra: InspectionExtra,
  },
  {
    href: "/int/photos", api: "/photos", module: "int", title: "Photos", text: "Each photo belongs to one visit, one zone and one purpose", icon: Camera, dated: true,
    name: (r) => `${r.inspection_label}`, search: "Search visit or zone...", status: { key: "status", options: ["stored", "redacted", "deleted"] }, filters: [{ key: "purpose", label: "All purposes", options: ["intake", "progress", "result", "incident"] }],
    columns: [
      { key: "inspection_id", label: "Intake", kind: "ref" }, { key: "zone", label: "Zone", kind: "word" }, { key: "purpose", label: "Purpose", kind: "word", from: "md" }, { key: "captured_at", label: "Time", kind: "datetime", from: "md" }, { key: "status", label: "Status", kind: "status" },
      { key: "stage_id", label: "Stage", kind: "ref", detail: true }, { key: "checksum", label: "Checksum", detail: true, show: (r) => (r.checksum ? <span className="font-mono text-xs">{String(r.checksum).slice(0, 16)}…</span> : null) },
    ],
    create: {
      label: "Add photo", verb: "register", perm: "manage", text: "Only possible when the customer allowed photos for this visit.", fields: [
        { key: "inspection_id", label: "Intake", kind: "ref", ref: "inspections", required: true, wide: true }, { key: "zone", label: "Zone", kind: "select", options: ZONES, required: true },
        { key: "purpose", label: "Purpose", kind: "select", options: ["intake", "progress", "result", "incident"], required: true }, { key: "file", label: "Photo", kind: "photo", required: true }],
    },
    actions: [{ verb: "redact", label: "Hide photo", icon: EyeOff, tone: "danger", when: is("stored"), fields: [REASON], text: "Nobody can open the photo after this. The record stays." }],
    extra: PhotoExtra,
  },
  {
    href: "/int/key-events", api: "/key-events", module: "int", title: "Keys", text: "Who has the key of each vehicle, and who had it before", icon: KeyRound, dated: true,
    name: (r) => `${r.tag} · ${r.recipient_ref}`, search: "Search tag or person...", filters: [{ key: "action", label: "All movements", options: ["checkin", "transfer", "return", "reconcile"] }],
    columns: [
      { key: "tag", label: "Tag", kind: "doc" }, { key: "action", label: "Movement", kind: "word" }, { key: "recipient_ref", label: "Went to" }, { key: "inspection_id", label: "Intake", kind: "ref", from: "md" }, { key: "actor_id", label: "Recorded by", kind: "ref", from: "lg" },
      { key: "event_at", label: "Time", kind: "datetime", from: "md" }, { key: "current", label: "Last holder", kind: "bool" }, { key: "reason", label: "Reason", detail: true },
    ],
    create: {
      label: "Record key", verb: "record", perm: "manage", fields: [
        { key: "inspection_id", label: "Intake", kind: "ref", ref: "inspections", required: true, wide: true }, { key: "action", label: "Movement", kind: "select", options: ["checkin", "transfer", "return"], required: true },
        { key: "tag", label: "Tag", when: (f) => f.action === "checkin", required: true, help: "Number on the key tag, for example K17" }, { key: "from_ref", label: "Who gives it?", when: (f) => f.action !== "checkin", required: true, help: "The person or place that has the key now" },
        { key: "recipient_ref", label: "Who gets it?", required: true, start: "Key board" }, { key: "reason", label: "Reason", when: (f) => f.action === "return", required: true }],
    },
    actions: [{ verb: "reconcile", label: "Correct holder", icon: ArrowLeftRight, when: (r) => r.current && r.action !== "return", text: "Only a manager or production lead can do this. The old entries stay.", fields: [{ key: "recipient_ref", label: "Where is the key really?", required: true }, REASON] }],
  },
  {
    href: "/int/estimates", api: "/estimates", module: "int", title: "Estimates", text: "Services and total that the customer accepts before work starts", icon: FileText, dated: true,
    name: (r) => `${r.doc_no} · v${r.revision}`, search: "Search number or intake...", status: { key: "status", options: ["draft", "submitted", "accepted", "declined", "expired"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "inspection_id", label: "Intake", kind: "ref", from: "md" }, { key: "revision", label: "Version", kind: "number", from: "lg" }, { key: "gross", label: "Price", kind: "money", from: "lg" }, { key: "discount", label: "Discount", kind: "money", from: "lg" },
      { key: "total", label: "Total", kind: "money" }, { key: "status", label: "Status", kind: "status" }, { key: "promised_at", label: "Ready at", kind: "datetime", detail: true }, { key: "expires_at", label: "Valid until", kind: "datetime", detail: true }, { key: "accepted_by", label: "Accepted by", detail: true }, { key: "evidence_ref", label: "Proof", detail: true },
    ],
    create: { label: "New estimate", perm: "create", fields: [{ key: "inspection_id", label: "Intake", kind: "ref", ref: "inspections", required: true }, { key: "promotion_codes", label: "Promotion codes", kind: "tags" }, ITEMS] },
    edit: { when: is("draft"), fields: [{ key: "promised_at", label: "Ready at", kind: "datetime" }, { key: "promotion_codes", label: "Promotion codes", kind: "tags" }] },
    actions: [
      { verb: "submit", label: "Show to customer", icon: Send, when: is("draft"), text: "The estimate cannot be changed after this." },
      {
        verb: "accept", label: "Customer accepts", icon: CircleCheck, when: is("submitted"), send: (f, r) => ({ ...f, revision: r.revision, total: String(r.total) }), text: "The customer agrees with exactly this version and total.",
        fields: [{ key: "accepted_by", label: "Name of the person", required: true }, { key: "evidence_ref", label: "Proof", required: true, start: "Signature", help: "Signature, phone call with time, or message" }],
      },
      { verb: "decline", label: "Customer declines", icon: X, tone: "danger", when: is("submitted"), fields: [REASON] },
    ],
    extra: MoneyLines,
  },
  {
    href: "/job/jobs", api: "/jobs", module: "job", title: "Jobs", text: "One job for each intake, from the first stage to collection", icon: Wrench, dated: true,
    name: (r) => r.doc_no, search: "Search number, customer or plate...", status: { key: "status", options: ["open", "active", "checking", "rework", "ready", "collected", "cancelled"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "vehicle_id", label: "Vehicle", kind: "ref" }, { key: "customer_id", label: "Customer", kind: "ref", from: "lg" }, { key: "progress", label: "Stages done" }, { key: "promised_at", label: "Ready at", kind: "datetime", from: "md" },
      { key: "overdue", label: "Late", kind: "bool", from: "md" }, { key: "status", label: "Status", kind: "status" }, { key: "lead_id", label: "Lead", kind: "ref", from: "xl" }, { key: "opened_at", label: "Opened", kind: "datetime", detail: true }, { key: "finished_at", label: "Finished", kind: "datetime", detail: true },
      { key: "original_promised_at", label: "First promised for", kind: "datetime", detail: true }, { key: "inspection_id", label: "Intake", kind: "ref", detail: true }, { key: "estimate_id", label: "Estimate", kind: "ref", detail: true }, { key: "cancel_reason", label: "Reason", detail: true },
    ],
    create: { label: "Open job", verb: "open", perm: "manage", text: "The estimate has to be accepted and the intake signed.", fields: [{ key: "inspection_id", label: "Intake", kind: "ref", ref: "inspections", required: true, wide: true }] },
    actions: [
      { verb: "start", label: "Start", icon: Play, when: is("open"), fields: [KEY_EXCEPTION] },
      { verb: "complete", label: "Send to quality check", icon: ClipboardCheck, when: is("active"), text: "All stages have to be finished." },
      { verb: "cancel", label: "Cancel job", icon: X, tone: "danger", when: is("open", "active"), fields: [REASON], text: "Material that was used stays booked." },
    ],
    extra: JobExtra,
  },
  {
    href: "/job/stages", api: "/stages", module: "job", title: "Stages", text: "Each step of a job in its order, with rest times between them", icon: ListChecks,
    name: (r) => `${r.service_label} · ${r.doc_no}`, search: "Search number...", status: { key: "status", options: ["planned", "active", "paused", "completed", "cancelled"] },
    columns: [
      { key: "service_id", label: "Service", kind: "ref" }, { key: "job_id", label: "Job", kind: "ref" }, { key: "sequence_no", label: "No.", kind: "number", from: "md" }, { key: "planned_min", label: "Planned", kind: "minutes", from: "md" },
      { key: "started_at", label: "Started", kind: "datetime", from: "lg" }, { key: "ended_at", label: "Ended", kind: "datetime", from: "lg" }, { key: "status", label: "Status", kind: "status" }, { key: "doc_no", label: "Number", kind: "doc", detail: true }, { key: "predecessor_id", label: "After", kind: "ref", detail: true }, { key: "ready_after", label: "Next stage from", kind: "datetime", detail: true }, { key: "is_rework", label: "Correction", kind: "bool", detail: true },
    ],
    create: { label: "Add stage", perm: "create", text: "Only for a service that the customer accepted.", fields: [{ key: "job_id", label: "Job", kind: "ref", ref: "jobs", query: () => ({ status: "open,active" }), required: true }, { key: "service_id", label: "Service", kind: "ref", ref: "services", required: true }] },
    edit: { when: is("planned"), fields: [{ key: "planned_min", label: "Planned time (min)", kind: "number", required: true }] },
    actions: [
      { verb: "start", label: "Start", icon: Play, when: is("planned"), fields: [KEY_EXCEPTION] },
      { verb: "pause", label: "Pause", icon: Pause, when: is("active"), fields: [REASON] },
      { verb: "resume", label: "Go on", icon: Play, when: is("paused"), fields: [KEY_EXCEPTION] },
      { verb: "complete", label: "Finish", icon: Square, when: is("active"), text: "This confirms every point of the checklist. Use the work board to answer them one by one.", send: (_, r) => ({ checklist: (r.checklist ?? []).map((c: Row) => ({ key: c.key, done: true })) }) },
    ],
    extra: StageExtra,
  },
  {
    href: "/job/changes", api: "/changes", module: "job", title: "Extra work", text: "Work that was not agreed needs a yes of the customer first", icon: FilePlus2, dated: true,
    name: (r) => `${r.job_label}`, search: "Search job or reason...", status: { key: "status", options: ["draft", "submitted", "approved", "declined"] },
    columns: [
      { key: "job_id", label: "Job", kind: "ref" }, { key: "reason", label: "Reason" }, { key: "delta", label: "More", kind: "money", from: "md" }, { key: "total", label: "New total", kind: "money" }, { key: "promised_at", label: "New ready time", kind: "datetime", from: "lg" }, { key: "status", label: "Status", kind: "status" },
      { key: "requested_by", label: "Asked by", kind: "ref", detail: true }, { key: "decision_at", label: "Decided", kind: "datetime", detail: true }, { key: "evidence_ref", label: "Proof", detail: true },
    ],
    create: { label: "New extra work", perm: "create", fields: [{ key: "job_id", label: "Job", kind: "ref", ref: "jobs", query: () => ({ status: "open,active" }), required: true }, { key: "promised_at", label: "New ready time", kind: "datetime", help: "Empty = calculated" }, { key: "reason", label: "Reason", required: true, wide: true }, ITEMS] },
    edit: { when: is("draft"), fields: [{ key: "reason", label: "Reason", required: true, wide: true }, { key: "promised_at", label: "New ready time", kind: "datetime" }] },
    actions: [
      { verb: "submit", label: "Ask customer", icon: Send, when: is("draft"), text: "The price and time are fixed for the question to the customer." },
      { verb: "approve", label: "Customer agrees", icon: CircleCheck, when: is("submitted"), text: "Somebody other than the person who asked for it records the answer.", send: (f, r) => ({ ...f, total: String(r.total) }), fields: [{ key: "approved_by_ref", label: "Name of the person", required: true }, { key: "evidence_ref", label: "Proof", required: true, help: "Signature, phone call with time, or message" }] },
      { verb: "decline", label: "Customer declines", icon: X, tone: "danger", when: is("submitted"), fields: [REASON] },
    ],
    extra: ChangeExtra,
  },
  {
    href: "/job/stage-events", api: "/stage-events", module: "job", title: "Work times", text: "Starts, pauses and ends. A wrong time is corrected by a new entry.", icon: ClockAlert, dated: true,
    name: (r) => r.stage_label, search: "Search stage...", filters: [{ key: "kind", label: "All kinds", options: ["start", "pause", "resume", "complete", "note", "correction"] }],
    columns: [
      { key: "stage_id", label: "Stage", kind: "ref" }, { key: "kind", label: "What", kind: "word" }, { key: "event_at", label: "Time", kind: "datetime" }, { key: "actor_id", label: "Person", kind: "ref", from: "md" }, { key: "reason", label: "Reason", from: "lg" },
    ],
    create: { label: "Add note", verb: "record", perm: "manage", fields: [{ key: "stage_id", label: "Stage", kind: "ref", ref: "stages", required: true, wide: true }, REASON] },
    actions: [{ verb: "correct", label: "Correct time", icon: Undo2, when: (r) => ["start", "pause", "resume", "complete"].includes(r.kind), fields: [{ key: "event_at", label: "Right time", kind: "datetime", required: true, start: (r?: Row) => r?.event_at }, REASON] }],
  },
  {
    href: "/qac/checks", api: "/checks", module: "qac", title: "Quality checks", text: "The finished work is checked point by point before collection", icon: ClipboardCheck,
    name: (r) => `${r.job_label}`, search: "Search job...", status: { key: "status", options: ["passed", "failed", "approved"] },
    columns: [{ key: "job_id", label: "Job", kind: "ref" }, { key: "checked_at", label: "Checked", kind: "datetime" }, { key: "reviewer_id", label: "Checked by", kind: "ref", from: "md" }, { key: "status", label: "Status", kind: "status" }],
    actions: [
      { verb: "approve", label: "Approve", icon: BadgeCheck, when: is("passed"), text: "The vehicle is ready and the customer is informed." },
    ],
    extra: CheckExtra,
  },
  {
    href: "/qac/reworks", api: "/reworks", module: "qac", title: "Corrections", text: "Work that is done again after a failed check, free for the customer", icon: Undo2,
    name: (r) => r.stage_label ?? r.reason, search: "Search reason...", status: { key: "status", options: ["open", "closed"] },
    columns: [
      { key: "stage_id", label: "Stage", kind: "ref" }, { key: "reason", label: "Reason" }, { key: "owner_id", label: "Responsible", kind: "ref", from: "md" }, { key: "opened_at", label: "Opened", kind: "datetime", from: "lg" }, { key: "closed_at", label: "Closed", kind: "datetime", from: "lg" }, { key: "status", label: "Status", kind: "status" },
    ],
    create: { label: "New correction", verb: "open", perm: "manage", fields: [{ key: "check_id", label: "Failed check", kind: "ref", ref: "checks", query: () => ({ status: "failed" }), required: true }, { key: "minutes", label: "Planned time (min)", kind: "number", start: "15", required: true }, REASON] },
    actions: [{ verb: "close", label: "Close", icon: CircleCheck, when: is("open"), text: "The stage has to be finished and a new check passed." }],
  },
  {
    href: "/qac/handovers", api: "/handovers", module: "qac", title: "Collections", text: "The right person, approved quality and a paid bill before the key goes back", icon: HandCoins,
    name: (r) => r.doc_no, search: "Search number, job or collector...", status: { key: "status", options: ["draft", "verified", "released"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "job_id", label: "Job", kind: "ref" }, { key: "collector_ref", label: "Collector" }, { key: "released_at", label: "Given back", kind: "datetime", from: "md" }, { key: "status", label: "Status", kind: "status" },
      { key: "verification_ref", label: "What was shown", detail: true }, { key: "exception_reason", label: "Released without payment because", detail: true }, { key: "approved_by", label: "Approved by", kind: "ref", detail: true },
    ],
    actions: [
      { verb: "verify", label: "Check collector", icon: UserRoundCheck, when: is("draft"), fields: [{ key: "collector_ref", label: "Collector", required: true, start: (r?: Row) => r?.collector_ref ?? "" }, { key: "verification_ref", label: "What was shown?", required: true, help: "For example: ID card, collection ticket" }] },
      { verb: "release", label: "Give vehicle back", icon: KeyRound, when: is("verified"), text: "Without payment only a branch manager can do this, with a reason.", fields: [{ key: "exception_reason", label: "Reason without payment" }] },
    ],
    extra: HandoverExtra,
  },
  {
    href: "/qac/incidents", api: "/incidents", module: "qac", title: "Damage reports", text: "A claim is compared with what was written down at arrival", icon: ShieldAlert,
    name: (r) => `${r.job_label}`, search: "Search job or text...", status: { key: "status", options: ["open", "resolved"] },
    columns: [
      { key: "job_id", label: "Job", kind: "ref" }, { key: "zone", label: "Zone", kind: "word" }, { key: "description", label: "Description", from: "md" }, { key: "owner_id", label: "Responsible", kind: "ref", from: "lg" }, { key: "status", label: "Status", kind: "status" }, { key: "decision", label: "Decision", detail: true },
    ],
    create: { label: "New report", verb: "open", perm: "manage", fields: [{ key: "job_id", label: "Job", kind: "ref", ref: "jobs", required: true }, { key: "zone", label: "Zone", kind: "select", options: ZONES, required: true }, { key: "description", label: "Description", kind: "area", required: true }] },
    actions: [{ verb: "resolve", label: "Decide", icon: CircleCheck, when: is("open"), fields: [{ key: "decision", label: "Decision", kind: "area", required: true }, { key: "release_hold", label: "Photos may be deleted in time", kind: "bool" }] }],
    extra: IncidentExtra,
  },
  {
    href: "/inv/products", api: "/products", module: "inv", title: "Products", text: "Consumables in one base unit, with the level when to order", icon: Boxes,
    name: (r) => `${r.sku} · ${r.label}`, search: "Search code or name...", status: { key: "status", options: ["draft", "active", "retired"] },
    columns: [
      { key: "sku", label: "Code", kind: "doc" }, { key: "label", label: "Name", show: (r, km) => <span className="khmer-safe">{(km && r.label_km) || r.label}</span> }, { key: "category", label: "Group", from: "lg" }, { key: "on_hand", label: "In stock", kind: "quantity", unit: "base_unit" },
      { key: "reorder_at", label: "Order at", kind: "quantity", unit: "base_unit", from: "md" }, { key: "low", label: "Order now", kind: "bool" }, { key: "stock_value", label: "Value", kind: "money", from: "lg" }, { key: "status", label: "Status", kind: "status" },
      { key: "pack_qty", label: "One pack", kind: "quantity", unit: "base_unit", detail: true }, { key: "standard_cost", label: "Usual cost of a pack", kind: "money", detail: true },
    ],
    create: { label: "New product", perm: "create", fields: [{ key: "sku", label: "Code", required: true, help: "Capital letters, digits and dashes" }, { key: "base_unit", label: "Base unit", kind: "select", options: ["mL", "g", "piece"], required: true }, ...productFields()] },
    edit: { when: () => true, fields: productFields() },
    actions: [
      { verb: "activate", label: "Activate", icon: CircleCheck, when: (r) => r.status !== "active" },
      { verb: "retire", label: "Retire", icon: Archive, tone: "danger", when: is("active"), fields: [REASON] },
    ],
  },
  {
    href: "/inv/receipts", api: "/receipts", module: "inv", title: "Deliveries", text: "Goods from suppliers. The same delivery line is accepted only once.", icon: Truck, dated: true,
    name: (r) => r.doc_no, search: "Search number, supplier or batch...", status: { key: "status", options: ["draft", "posted", "reversed"] },
    columns: [
      { key: "doc_no", label: "Number", kind: "doc" }, { key: "product_id", label: "Product", kind: "ref" }, { key: "supplier_ref", label: "Supplier", from: "md" }, { key: "delivery_ref", label: "Delivery note", from: "lg" }, { key: "pack_count", label: "Packs", kind: "number" },
      { key: "value", label: "Value", kind: "money", from: "md" }, { key: "status", label: "Status", kind: "status" }, { key: "batch", label: "Batch", detail: true }, { key: "quantity", label: "Quantity in base unit", kind: "number", detail: true }, { key: "unit_cost", label: "Cost of a pack", kind: "money", detail: true }, { key: "posted_at", label: "Posted", kind: "datetime", detail: true }, { key: "branch_id", label: "Branch", kind: "ref", detail: true },
    ],
    create: {
      label: "New delivery", perm: "create", fields: [
        { key: "branch_id", label: "Branch", kind: "branch" }, { key: "product_id", label: "Product", kind: "ref", ref: "products", required: true }, { key: "supplier_ref", label: "Supplier", required: true }, { key: "delivery_ref", label: "Delivery note", required: true },
        { key: "line_ref", label: "Line on the note", start: "1" }, { key: "pack_count", label: "Packs", kind: "number", step: "0.001", required: true }, { key: "batch", label: "Batch", required: true }, { key: "unit_cost", label: "Cost of a pack", kind: "money", required: true }],
    },
    edit: { when: is("draft"), fields: [{ key: "pack_count", label: "Packs", kind: "number", step: "0.001", required: true }, { key: "batch", label: "Batch", required: true }, { key: "unit_cost", label: "Cost of a pack", kind: "money", required: true }] },
    actions: [
      { verb: "post", label: "Post", icon: CircleCheck, when: is("draft"), text: "The goods are added to the stock. This cannot be edited afterwards." },
      { verb: "reverse", label: "Reverse", icon: Undo2, tone: "danger", when: is("posted"), fields: [REASON], text: "Somebody else than the person who entered it has to do this, and only while nothing was used." },
    ],
  },
  {
    href: "/inv/standards", api: "/standards", module: "inv", title: "Usage standards", text: "How much material a service should need for each vehicle size", icon: Ruler,
    name: (r) => `${r.product_label} · ${r.class_code}`, search: "Search product or service...", status: { key: "status", options: ["draft", "published", "retired"] }, filters: [{ key: "class_code", label: "All sizes", options: CLASSES }],
    columns: [{ key: "product_id", label: "Product", kind: "ref" }, { key: "service_id", label: "Service", kind: "ref" }, { key: "class_code", label: "Size", kind: "word" }, { key: "expected", label: "Expected", kind: "number" }, { key: "revision", label: "Version", kind: "number", from: "lg" }, { key: "status", label: "Status", kind: "status" }],
    create: { label: "New standard", perm: "create", fields: [{ key: "product_id", label: "Product", kind: "ref", ref: "products", required: true }, { key: "service_id", label: "Service", kind: "ref", ref: "services", required: true }, { key: "class_code", label: "Size", kind: "select", options: CLASSES, required: true, start: "SEDAN" }, { key: "expected", label: "Expected (base unit)", kind: "number", step: "0.001", required: true }] },
    edit: { when: is("draft"), fields: [{ key: "expected", label: "Expected (base unit)", kind: "number", step: "0.001", required: true }] },
    actions: [
      { verb: "publish", label: "Publish", icon: Send, when: is("draft"), text: "New jobs use this value. An older version is retired." },
      { verb: "retire", label: "Retire", icon: Archive, tone: "danger", when: is("published"), fields: [REASON] },
    ],
  },
  {
    href: "/inv/movements", api: "/movements", module: "inv", title: "Stock movements", text: "Everything that came in or went out. Entries are never deleted.", icon: ArrowLeftRight, dated: true,
    name: (r) => `${r.product_label}`, search: "Search product or note...", filters: [{ key: "reason", label: "All reasons", options: ["receipt", "consumption", "rework", "waste", "return", "count", "reversal"] }],
    columns: [
      { key: "product_id", label: "Product", kind: "ref" }, { key: "delta", label: "Quantity", kind: "quantity", unit: "base_unit" }, { key: "reason", label: "Reason", kind: "word" }, { key: "event_at", label: "Time", kind: "datetime", from: "md" }, { key: "stage_id", label: "Stage", kind: "ref", from: "lg" },
      { key: "created_by_label", label: "Recorded by", from: "xl" }, { key: "cost", label: "Cost", kind: "money", from: "xl" }, { key: "note", label: "Note", detail: true }, { key: "is_reversed", label: "Reversed", kind: "bool", detail: true }, { key: "branch_id", label: "Branch", kind: "ref", detail: true },
    ],
    create: {
      label: "Record use", verb: "record", perm: "manage", fields: [
        { key: "product_id", label: "Product", kind: "ref", ref: "products", required: true }, { key: "quantity", label: "Quantity (base unit)", kind: "number", step: "0.001", required: true }, { key: "reason", label: "Reason", kind: "select", options: ["consumption", "rework", "waste", "return", "count"], required: true },
        { key: "stage_id", label: "Stage", kind: "ref", ref: "stages", when: (f) => ["consumption", "rework"].includes(f.reason), required: true }, { key: "direction", label: "Direction", kind: "select", options: ["out", "in"], required: true, when: (f) => f.reason === "count" },
        { key: "receipt_id", label: "Delivery", kind: "ref", ref: "receipts", when: (f) => f.reason === "return" }, { key: "branch_id", label: "Branch", kind: "branch", when: (f) => !["consumption", "rework"].includes(f.reason) }, { key: "note", label: "Note", wide: true }],
    },
    actions: [{ verb: "reverse", label: "Reverse", icon: Undo2, tone: "danger", when: (r) => !r.is_reversed && !["reversal", "receipt"].includes(r.reason), fields: [REASON] }],
  },
];

function productFields(): Field[] {
  return [
    { key: "label", label: "Name (English)", required: true }, { key: "label_km", label: "Name (Khmer)" }, { key: "category", label: "Group", required: true }, { key: "pack_qty", label: "Content of one pack", kind: "number", step: "0.001", required: true, help: "In the base unit, for example 1000 mL" },
    { key: "reorder_at", label: "Order at", kind: "number", step: "0.001" }, { key: "standard_cost", label: "Usual cost of a pack", kind: "money" },
  ];
}
