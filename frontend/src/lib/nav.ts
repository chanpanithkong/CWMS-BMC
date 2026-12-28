// Navigation config — the ONLY file to edit when adding modules to the sidebar.
// Order and groups follow the SRS screen inventory (Section 14.3). Labels are English source strings;
// Khmer comes from lib/locales/km.json via tr(). `module` is a key of MODULES in backend app/core/rbac.py.
import type { LucideIcon } from "lucide-react";
import {
  AlarmClock, ArrowLeftRight, Award, BadgePercent, Bell, BookOpenText, Boxes, Building2, CalendarCheck, CalendarClock, CalendarPlus, CalendarRange, CalendarX, Camera, Car, CarFront, CircleDollarSign, ClipboardCheck,
  ClipboardList, ClockAlert, CreditCard, DoorOpen, FileBarChart, FileClock, FileMinus2, FilePlus2, FileSpreadsheet, FileText, Gift, HandCoins, KeyRound, LayoutDashboard, LayoutGrid, ListChecks, ListOrdered, MessageSquareText, Package, Printer, Radio,
  Receipt, ReceiptText, Ruler, ScrollText, Settings, ShieldAlert, ShieldCheck, SprayCan, Tags, Ticket, TicketCheck, Truck, Undo2, UserCheck, UserCog, Users, Wallet, Warehouse, Wrench, FileCheck2, MonitorSmartphone, TicketPercent, Contact,
} from "lucide-react";

export interface NavItem {
  href: string;
  label: string;
  icon: LucideIcon;
  module: string;
}

export interface NavGroup {
  key: string;
  label: string;
  items: NavItem[];
}

export const NAV_GROUPS: NavGroup[] = [
  {
    key: "main",
    label: "Main",
    items: [
      { href: "/", label: "Dashboard", icon: LayoutDashboard, module: "dashboard" },
      { href: "/bkg/workspace", label: "Arrival desk", icon: DoorOpen, module: "bkg" },
      { href: "/int/workspace", label: "Intake desk", icon: ClipboardList, module: "int" },
      { href: "/job/workspace", label: "Work board", icon: LayoutGrid, module: "job" },
      { href: "/qac/workspace", label: "Collection desk", icon: HandCoins, module: "qac" },
      { href: "/bil/workspace", label: "Checkout", icon: Receipt, module: "bil" },
      { href: "/gov/workspace", label: "Reports", icon: FileBarChart, module: "gov" },
      { href: "/tasks", label: "Open decisions", icon: FileClock, module: "dashboard" },
    ],
  },
  {
    key: "customers",
    label: "Customers",
    items: [
      { href: "/crm/customers", label: "Customers", icon: Contact, module: "crm" },
      { href: "/crm/vehicles", label: "Vehicles", icon: Car, module: "crm" },
      { href: "/crm/custodians", label: "Collectors", icon: Users, module: "crm" },
      { href: "/crm/consents", label: "Consents", icon: FileCheck2, module: "crm" },
    ],
  },
  {
    key: "bookings",
    label: "Bookings and queue",
    items: [
      { href: "/bkg/bookings", label: "Bookings", icon: CalendarCheck, module: "bkg" },
      { href: "/bkg/tickets", label: "Queue tickets", icon: Ticket, module: "bkg" },
      { href: "/bkg/waitlist", label: "Waiting list", icon: CalendarPlus, module: "bkg" },
      { href: "/bkg/reminders", label: "Reminders", icon: Bell, module: "bkg" },
    ],
  },
  {
    key: "intake",
    label: "Intake",
    items: [
      { href: "/int/inspections", label: "Intakes", icon: ClipboardList, module: "int" },
      { href: "/int/photos", label: "Photos", icon: Camera, module: "int" },
      { href: "/int/key-events", label: "Keys", icon: KeyRound, module: "int" },
      { href: "/int/estimates", label: "Estimates", icon: FileText, module: "int" },
    ],
  },
  {
    key: "work",
    label: "Work",
    items: [
      { href: "/job/jobs", label: "Jobs", icon: Wrench, module: "job" },
      { href: "/job/stages", label: "Stages", icon: ListChecks, module: "job" },
      { href: "/job/changes", label: "Extra work", icon: FilePlus2, module: "job" },
      { href: "/job/stage-events", label: "Work times", icon: ClockAlert, module: "job" },
    ],
  },
  {
    key: "quality",
    label: "Quality and collection",
    items: [
      { href: "/qac/checks", label: "Quality checks", icon: ClipboardCheck, module: "qac" },
      { href: "/qac/reworks", label: "Corrections", icon: Undo2, module: "qac" },
      { href: "/qac/handovers", label: "Collections", icon: HandCoins, module: "qac" },
      { href: "/qac/incidents", label: "Damage reports", icon: ShieldAlert, module: "qac" },
    ],
  },
  {
    key: "stock",
    label: "Stock",
    items: [
      { href: "/inv/products", label: "Products", icon: Boxes, module: "inv" },
      { href: "/inv/receipts", label: "Deliveries", icon: Truck, module: "inv" },
      { href: "/inv/movements", label: "Stock movements", icon: ArrowLeftRight, module: "inv" },
      { href: "/inv/standards", label: "Usage standards", icon: Ruler, module: "inv" },
    ],
  },
  {
    key: "money",
    label: "Billing and payments",
    items: [
      { href: "/bil/invoices", label: "Invoices", icon: ReceiptText, module: "bil" },
      { href: "/bil/lines", label: "Bill lines", icon: ListOrdered, module: "bil" },
      { href: "/bil/credits", label: "Credits", icon: FileMinus2, module: "bil" },
      { href: "/bil/documents", label: "Receipts", icon: Printer, module: "bil" },
      { href: "/pay/payments", label: "Payments", icon: CircleDollarSign, module: "pay" },
      { href: "/pay/refunds", label: "Refunds", icon: Undo2, module: "pay" },
      { href: "/pay/shifts", label: "Cash shifts", icon: Wallet, module: "pay" },
      { href: "/pay/journals", label: "Journal", icon: BookOpenText, module: "pay" },
    ],
  },
  {
    key: "staff",
    label: "Staff",
    items: [
      { href: "/hr/rosters", label: "Rosters", icon: CalendarRange, module: "hr" },
      { href: "/hr/assignments", label: "Assignments", icon: UserCheck, module: "hr" },
      { href: "/hr/time-entries", label: "Working times", icon: AlarmClock, module: "hr" },
      { href: "/hr/incentives", label: "Incentives", icon: BadgePercent, module: "hr" },
    ],
  },
  {
    key: "catalogue",
    label: "Services and bays",
    items: [
      { href: "/cat/services", label: "Services", icon: SprayCan, module: "cat" },
      { href: "/cat/packages", label: "Packages", icon: Package, module: "cat" },
      { href: "/cat/rates", label: "Prices", icon: Tags, module: "cat" },
      { href: "/cat/promotions", label: "Promotions", icon: TicketPercent, module: "cat" },
      { href: "/bay/bays", label: "Bays", icon: Warehouse, module: "bay" },
      { href: "/bay/allocations", label: "Bay plan", icon: CalendarClock, module: "bay" },
      { href: "/bay/equipment", label: "Machines", icon: Wrench, module: "bay" },
      { href: "/bay/outages", label: "Closures", icon: CalendarX, module: "bay" },
    ],
  },
  {
    key: "memberships",
    label: "Memberships and rewards",
    items: [
      { href: "/mem/plans", label: "Prepaid plans", icon: Gift, module: "mem" },
      { href: "/mem/memberships", label: "Memberships", icon: CreditCard, module: "mem" },
      { href: "/mem/redemptions", label: "Redemptions", icon: TicketCheck, module: "mem" },
      { href: "/mem/points", label: "Loyalty points", icon: Award, module: "mem" },
    ],
  },
  {
    key: "fleet",
    label: "Fleet accounts",
    items: [
      { href: "/flt/accounts", label: "Fleet accounts", icon: Building2, module: "flt" },
      { href: "/flt/fleet-units", label: "Fleet vehicles", icon: CarFront, module: "flt" },
      { href: "/flt/authorizations", label: "Fleet authorizations", icon: FileCheck2, module: "flt" },
      { href: "/flt/statements", label: "Fleet statements", icon: FileSpreadsheet, module: "flt" },
    ],
  },
  {
    key: "control",
    label: "Records",
    items: [
      { href: "/gov/reports", label: "Saved reports", icon: FileBarChart, module: "gov" },
      { href: "/gov/messages", label: "Customer messages", icon: MessageSquareText, module: "gov" },
      { href: "/gov/events", label: "Bank events", icon: Radio, module: "gov" },
      { href: "/gov/audits", label: "Audit log", icon: ScrollText, module: "gov" },
    ],
  },
  {
    key: "admin",
    label: "Administration",
    items: [
      { href: "/iam/branches", label: "Branches", icon: Building2, module: "iam" },
      { href: "/iam/users", label: "Users & Roles", icon: UserCog, module: "users" },
      { href: "/iam/grants", label: "Branch rights", icon: ShieldCheck, module: "iam" },
      { href: "/iam/terminals", label: "Devices", icon: MonitorSmartphone, module: "iam" },
      { href: "/notifications", label: "Notifications", icon: Bell, module: "notifications" },
      { href: "/settings", label: "Settings", icon: Settings, module: "settings" },
    ],
  },
];

// Quick-create menu in the top bar. Pages open their create window when `?create=1` is present.
export const QUICK_ACTIONS: { href: string; label: string; module: string }[] = [
  { href: "/bkg/bookings?create=1", label: "New booking", module: "bkg" },
  { href: "/crm/customers?create=1", label: "New customer", module: "crm" },
  { href: "/crm/vehicles?create=1", label: "New vehicle", module: "crm" },
  { href: "/pay/payments?create=1", label: "New payment", module: "pay" },
  { href: "/inv/receipts?create=1", label: "New delivery", module: "inv" },
  { href: "/hr/rosters?create=1", label: "New duty", module: "hr" },
  { href: "/mem/memberships?create=1", label: "New membership", module: "mem" },
  { href: "/flt/accounts?create=1", label: "New fleet account", module: "flt" },
  { href: "/iam/users?create=1", label: "New User", module: "users" },
];

// Global search (Ctrl+K): a query with a document code jumps to that list page.
export const SEARCH_CODE_ROUTES: { code: string; href: string }[] = [
  { code: "BKG", href: "/bkg/bookings" },
  { code: "TKT", href: "/bkg/tickets" },
  { code: "INT", href: "/int/inspections" },
  { code: "INS", href: "/int/inspections" },
  { code: "EST", href: "/int/estimates" },
  { code: "JOB", href: "/job/jobs" },
  { code: "STG", href: "/job/stages" },
  { code: "CHG", href: "/job/changes" },
  { code: "HND", href: "/qac/handovers" },
  { code: "GRN", href: "/inv/receipts" },
  { code: "INV", href: "/bil/invoices" },
  { code: "CRN", href: "/bil/credits" },
  { code: "RCP", href: "/pay/payments" },
  { code: "RFD", href: "/pay/refunds" },
  { code: "SHF", href: "/pay/shifts" },
  { code: "INC", href: "/hr/incentives" },
  { code: "MEM", href: "/mem/memberships" },
  { code: "RDM", href: "/mem/redemptions" },
  { code: "STM", href: "/flt/statements" },
];
// First of these pages that the person may open gets every other search.
export const SEARCH_FALLBACK_ROUTES: { href: string; module: string }[] = [
  { href: "/crm/vehicles", module: "crm" },
  { href: "/job/jobs", module: "job" },
  { href: "/bil/invoices", module: "bil" },
  { href: "/inv/products", module: "inv" },
  { href: "/pay/payments", module: "pay" },
  { href: "/iam/users", module: "users" },
];

export const ROLE_BADGE_ICON = ShieldCheck;
