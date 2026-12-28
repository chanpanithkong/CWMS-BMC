import km from "@/lib/locales/km.json";
import zh from "@/lib/locales/zh.json";

/** The languages a person can choose. Another one also needs its word list in lib/locales and an entry in DICTIONARY. */
export const LANGUAGES = [
  { code: "en", name: "English" },
  { code: "km", name: "ខ្មែរ" },
  { code: "zh", name: "中文" },
] as const;

export type Lang = (typeof LANGUAGES)[number]["code"];

const KM = km as Record<string, string>;
const ZH = zh as Record<string, string>;
let current: Lang = "en";

const KM_MONTHS = ["មករា", "កុម្ភៈ", "មីនា", "មេសា", "ឧសភា", "មិថុនា", "កក្កដា", "សីហា", "កញ្ញា", "តុលា", "វិច្ឆិកា", "ធ្នូ"];
const KM_DAYS = ["អាទិត្យ", "ចន្ទ", "អង្គារ", "ពុធ", "ព្រហស្បតិ៍", "សុក្រ", "សៅរ៍"];

/** A calendar day or month in words. Khmer names are kept here because many browsers do not have them. */
export function formatDay(day: string | Date, lang: Lang = current, style: "short" | "full" | "month" | "month-year" = "short"): string {
  const d = typeof day === "string" ? new Date(`${day.slice(0, 10)}T00:00:00`) : day;
  if (lang === "km") {
    const month = KM_MONTHS[d.getMonth()];
    if (style === "month") return month;
    if (style === "month-year") return `${month} ${d.getFullYear()}`;
    if (style === "short") return `${d.getDate()} ${month}`;
    return `${KM_DAYS[d.getDay()]} ${d.getDate()} ${month} ${d.getFullYear()}`;
  }
  const options: Record<typeof style, Intl.DateTimeFormatOptions> = {
    month: { month: "short" },
    "month-year": { month: "long", year: "numeric" },
    short: { month: "short", day: "numeric" },
    full: { weekday: "short", month: "short", day: "numeric", year: "numeric" },
  };
  return d.toLocaleDateString(lang === "zh" ? "zh-CN" : "en-US", options[style]);
}

/** "14:05", or with the day when it is not today. */
export function formatTime(iso: string): string {
  const d = new Date(iso);
  return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
}

/** The day of a moment in local time as "2026-12-28", for date fields and filters. */
export function dayOf(at: Date = new Date()): string {
  return `${at.getFullYear()}-${String(at.getMonth() + 1).padStart(2, "0")}-${String(at.getDate()).padStart(2, "0")}`;
}

/** Date and time of a record, the same in every browser: "26 Dec 2026, 14:05". */
export function formatDateTime(iso: string, lang: Lang = current): string {
  const d = new Date(iso);
  const time = `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
  if (lang === "zh") {
    return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日 ${time}`;
  }
  const month = lang === "km" ? KM_MONTHS[d.getMonth()] : d.toLocaleDateString("en-US", { month: "short" });
  return `${d.getDate()} ${month} ${d.getFullYear()}, ${time}`;
}


export function setCurrentLang(l: Lang) {
  current = l;
  if (typeof document !== "undefined") {
    document.documentElement.lang = l;
  }
}

export function getCurrentLang(): Lang {
  return current;
}

export function translate(
  text: string,
  lang: Lang = current,
  vars?: Record<string, string | number | null | undefined>
): string {
  let out = text;
  const table = lang === "km" ? KM : lang === "zh" ? ZH : null;
  if (table) {
    const normalized = text.trim().toUpperCase().replace(/\s+/g, "_");
    out = table[text] ?? table[text.trim()] ?? table[normalized] ?? text;
  }
  if (vars) {
    out = out.replace(/\{(\w+)\}/g, (m, k) => (vars[k] ?? m) + "");
  }
  return out;
}

export function tStatus(status: string, lang: Lang = current): string {
  const key = status.toUpperCase();
  const table = lang === "km" ? KM : lang === "zh" ? ZH : null;
  if (table && table[key]) {
    return table[key];
  }
  if (key === "QR" || key === "SMS") return key;
  const words = status.replaceAll("_", " ");
  return /^[a-z]/.test(words) ? words.charAt(0).toUpperCase() + words.slice(1) : words;
}

export const DICTIONARY = {
  en: {
    appTitle: "CWDS",
    appSubtitle: "Car Wash & Detailing Management System",
    searchPlaceholder: "Search or jump to a page (Ctrl+K)...",
    quickCreate: "Quick Create",
    logout: "Sign Out",
    nav: { dashboard: "Dashboard" },
    common: {
      add: "Add New",
      save: "Save",
      cancel: "Cancel",
      search: "Search...",
      loading: "Loading data...",
      empty: "No records found",
      actions: "Actions",
      status: "Status",
      exportPdf: "Export PDF",
      exportExcel: "Export Excel (.xlsx)",
      totalUsd: "Total (USD)",
      totalKhr: "Total (KHR)",
    },
  },
  km: {
    appTitle: "CWDS",
    appSubtitle: "ប្រព័ន្ធគ្រប់គ្រងលាងរថយន្ត និងថែទាំលម្អិត",
    searchPlaceholder: "ស្វែងរក ឬលោតទៅទំព័រ (Ctrl+K)...",
    quickCreate: "បង្កើតថ្មី",
    logout: "ចាកចេញ",
    nav: { dashboard: "ផ្ទាំងគ្រប់គ្រង" },
    common: {
      add: "បន្ថែមថ្មី",
      save: "រក្សាទុក",
      cancel: "បោះបង់",
      search: "ស្វែងរក...",
      loading: "កំពុងផ្ទុកទិន្នន័យ...",
      empty: "មិនមានទិន្នន័យ",
      actions: "សកម្មភាព",
      status: "ស្ថានភាព",
      exportPdf: "ទាញយក PDF",
      exportExcel: "ទាញយក Excel (.xlsx)",
      totalUsd: "សរុប (ដុល្លារ)",
      totalKhr: "សរុប (រៀល)",
    },
  },
  zh: {
    appTitle: "CWDS",
    appSubtitle: "洗车与汽车美容管理系统",
    searchPlaceholder: "搜索或跳转到页面 (Ctrl+K)...",
    quickCreate: "快速新建",
    logout: "退出登录",
    nav: { dashboard: "仪表盘" },
    common: {
      add: "新建",
      save: "保存",
      cancel: "取消",
      search: "搜索...",
      loading: "正在加载数据...",
      empty: "未找到记录",
      actions: "操作",
      status: "状态",
      exportPdf: "导出 PDF",
      exportExcel: "导出 Excel (.xlsx)",
      totalUsd: "合计 (美元)",
      totalKhr: "合计 (瑞尔)",
    },
  },
} as const;
