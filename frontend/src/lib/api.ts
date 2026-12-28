import { getCurrentLang } from "@/lib/i18n";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "/api/v1";

export function getApiBase(): string {
  return API_BASE;
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("app_access_token");
}

export function setTokens(access: string, refresh?: string) {
  if (typeof window === "undefined") return;
  localStorage.setItem("app_access_token", access);
  if (refresh) localStorage.setItem("app_refresh_token", refresh);
}

export function clearTokens() {
  if (typeof window === "undefined") return;
  localStorage.removeItem("app_access_token");
  localStorage.removeItem("app_refresh_token");
}

export function formatUSD(amount: number | string | null | undefined): string {
  const num = Number(amount ?? 0);
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(Number.isFinite(num) ? num : 0);
}

export function formatKHR(amountUsd: number | string | null | undefined, rate = 4050): string {
  const num = Number(amountUsd ?? 0) * rate;
  const rounded = Math.round(num / 100) * 100;
  return `៛${new Intl.NumberFormat("en-US").format(Number.isFinite(rounded) ? rounded : 0)}`;
}

export function formatKHRDirect(amountKhr: number | string | null | undefined): string {
  const num = Math.round(Number(amountKhr ?? 0));
  return `៛${new Intl.NumberFormat("en-US").format(Number.isFinite(num) ? num : 0)}`;
}

export class ApiError extends Error {
  status: number;
  code: string;
  details: unknown;
  constructor(status: number, code: string, message: string, details?: unknown) {
    super(message);
    this.details = details;
    this.status = status;
    this.code = code;
  }
}

interface ErrorBody {
  code?: string;
  message?: string;
  message_km?: string;
  details?: unknown;
}

/** The server gives every reason in both languages; for wrong input it also names the fields. */
function readError(status: number, body: ErrorBody | undefined): ApiError {
  const km = getCurrentLang() === "km";
  let message = (km && body?.message_km) || body?.message || `Request failed (${status})`;
  if (Array.isArray(body?.details)) {
    const fields = (body.details as { field?: string; message_en?: string; message_km?: string }[])
      .map((d) => `${(d.field ?? "").replace(/^body\.?/, "").replaceAll("_", " ")}: ${(km && d.message_km) || d.message_en || ""}`)
      .filter((x) => x.length > 3);
    if (fields.length) message += ` (${fields.join("; ")})`;
  }
  return new ApiError(status, body?.code || "ERR_API", message, body?.details);
}

function newKey(): string {
  if (typeof crypto.randomUUID === "function") return crypto.randomUUID();
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");
}

/**
 * Every command carries a key, so that the server does it only once. A second click while the first is still running, and a
 * new try after the connection broke, send the same key; as soon as there is an answer the next command gets a new one.
 */
const running = new Map<string, string>();

function commonHeaders(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const out: Record<string, string> = {};
  const token = getAccessToken();
  const branch = localStorage.getItem("app.branch");
  const terminal = localStorage.getItem("app.terminal");
  if (token) out.Authorization = `Bearer ${token}`;
  if (branch) out["X-Branch-Id"] = branch;
  if (terminal) out["X-Terminal-Token"] = terminal;
  return out;
}

async function tryRefresh(): Promise<string | null> {
  const refresh = typeof window !== "undefined" ? localStorage.getItem("app_refresh_token") : null;
  if (!refresh) return null;
  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
    });
    if (!res.ok) return null;
    const json = await res.json();
    const newAccess = json?.data?.access_token;
    const newRefresh = json?.data?.refresh_token;
    if (newAccess) {
      setTokens(newAccess, newRefresh);
      return newAccess;
    }
    return null;
  } catch {
    return null;
  }
}

export async function apiFetch<T = unknown>(path: string, options: RequestInit = {}, retry = true): Promise<T> {
  const headers = new Headers(options.headers || {});
  for (const [k, v] of Object.entries(commonHeaders())) if (k === "Authorization" || !headers.has(k)) headers.set(k, v);
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const command = options.method === "POST" && !path.startsWith("/auth/") ? `${path} ${typeof options.body === "string" ? options.body : ""}` : "";
  if (command && !headers.has("Idempotency-Key")) {
    if (!running.has(command)) running.set(command, newKey());
    headers.set("Idempotency-Key", running.get(command)!);
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  } catch {
    throw new ApiError(0, "ERR_NETWORK", getCurrentLang() === "km" ? "មិនអាចភ្ជាប់ទៅម៉ាស៊ីនមេបានទេ។ សូមព្យាយាមម្តងទៀត។" : "The server cannot be reached. Please try again.");
  }

  if (res.status === 401 && retry && !path.startsWith("/auth/login")) {
    const refreshed = await tryRefresh();
    if (refreshed) {
      return apiFetch<T>(path, options, false);
    }
    clearTokens();
    if (typeof window !== "undefined" && window.location.pathname !== "/login") {
      window.location.href = "/login";
    }
  }
  if (command) running.delete(command);

  const text = await res.text();
  let json: Record<string, unknown> = {};
  try {
    json = text ? JSON.parse(text) : {};
  } catch {
    throw new ApiError(res.status, "ERR_PARSE", `Unexpected server response (${res.status})`);
  }
  if (!res.ok) throw readError(res.status, json?.error as ErrorBody);
  return (json.data !== undefined ? json.data : json) as T;
}

export function post<T = unknown>(path: string, body: unknown = {}): Promise<T> {
  return apiFetch<T>(path, { method: "POST", body: JSON.stringify(body) });
}

/** A file that needs the sign-in of this person (photo, receipt, report). */
export async function fetchFile(path: string): Promise<Blob> {
  let res = await fetch(`${API_BASE}${path}`, { headers: commonHeaders() });
  if (res.status === 401 && (await tryRefresh())) res = await fetch(`${API_BASE}${path}`, { headers: commonHeaders() });
  if (!res.ok) throw readError(res.status, (await res.json().catch(() => ({})))?.error);
  return res.blob();
}

export async function downloadFile(path: string, filename: string) {
  const url = URL.createObjectURL(await fetchFile(path));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
}

export interface PageMeta {
  page: number;
  page_size: number;
  total: number;
}

/** For server-paginated list endpoints that return { data, meta } (see backend services/common.paginate). */
export async function apiFetchPage<T = unknown>(path: string): Promise<{ data: T[]; meta: PageMeta }> {
  let res = await fetch(`${API_BASE}${path}`, { headers: commonHeaders() });
  if (res.status === 401 && (await tryRefresh())) res = await fetch(`${API_BASE}${path}`, { headers: commonHeaders() });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw readError(res.status, json?.error);
  return { data: (json.data ?? []) as T[], meta: (json.meta ?? { page: 1, page_size: 25, total: (json.data ?? []).length }) as PageMeta };
}
