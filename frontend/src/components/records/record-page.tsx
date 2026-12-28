"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { History, Info, Pencil, Plus, RefreshCw, Search } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { CommandForm, editForm, ErrorBox, send } from "@/components/records/form";
import { StatusBadge, Value } from "@/components/records/value";
import { Button, Card, cn, Input, Modal, PageHeader, PaginationBar, Select } from "@/components/ui";
import { apiFetch, apiFetchPage, type PageMeta } from "@/lib/api";
import { formatDateTime } from "@/lib/i18n";
import type { Action, Resource, Row } from "@/resources/types";

const FROM = { md: "hidden md:table-cell", lg: "hidden lg:table-cell", xl: "hidden xl:table-cell" };
const RIGHT = ["money", "quantity", "number", "percent", "minutes"];

export function RecordPage({ resource: r }: { resource: Resource }) {
  const { tr, ts, can, activeBranchId } = useAuth();
  const router = useRouter();
  const pathname = usePathname();
  const params = useSearchParams();
  const openId = params.get("id");
  const [rows, setRows] = useState<Row[] | null>(null);
  const [meta, setMeta] = useState<PageMeta>({ page: 1, page_size: 25, total: 0 });
  const [q, setQ] = useState(params.get("q") ?? "");
  const [filters, setFilters] = useState<Record<string, string>>(() => {
    const keys = [r.status?.key, ...(r.filters ?? []).map((f) => f.key)].filter(Boolean) as string[];
    return Object.fromEntries(keys.map((k) => [k, params.get(k) ?? ""]));
  });
  const [day, setDay] = useState({ from: params.get("date_from") ?? "", to: params.get("date_to") ?? "" });
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [creating, setCreating] = useState(params.get("create") === "1");
  const [err, setErr] = useState("");

  const load = useCallback(async () => {
    const sp = new URLSearchParams({ page: String(page), page_size: String(pageSize) });
    if (q.trim()) sp.set("q", q.trim());
    for (const [k, v] of Object.entries(filters)) if (v) sp.set(k, v);
    if (day.from) sp.set("date_from", new Date(`${day.from}T00:00`).toISOString());
    if (day.to) {
      const end = new Date(`${day.to}T00:00`);
      end.setDate(end.getDate() + 1);
      sp.set("date_to", end.toISOString());
    }
    const res = await apiFetchPage<Row>(`${r.api}?${sp}`);
    setRows(res.data);
    setMeta(res.meta);
    setErr("");
  }, [r.api, page, pageSize, q, filters, day]);

  useEffect(() => {
    let current = true;
    const wait = setTimeout(() => load().catch((e) => { if (current) { setErr(e.message); setRows([]); } }), 200);
    return () => { current = false; clearTimeout(wait); };
  }, [load, activeBranchId]);

  const show = useCallback((id: string | null) => router.replace(id ? `${pathname}?id=${id}` : pathname, { scroll: false }), [router, pathname]);
  const columns = r.columns.filter((c) => !c.detail);
  const change = (k: string, v: string) => { setFilters((f) => ({ ...f, [k]: v })); setPage(1); };
  const statuses = r.status ? [{ key: r.status.key, label: "All statuses", options: r.status.options }] : [];

  return (
    <div className="space-y-5">
      <PageHeader
        title={r.title}
        subtitle={r.text}
        icon={r.icon}
        action={r.create && can(r.module, r.create.perm) && <Button onClick={() => setCreating(true)}><Plus className="size-4" /> {tr(r.create.label)}</Button>}
      />
      <Card className="p-4">
        <div className="mb-4 flex flex-wrap items-center gap-2.5">
          <div className="relative min-w-52 flex-1">
            <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
            <Input className="pl-9" aria-label={tr("Search")} placeholder={r.search ?? "Search..."} value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} />
          </div>
          {[...statuses, ...(r.filters ?? [])].map((f) => (
            <div key={f.key} className="w-44">
              <Select aria-label={tr(f.label)} value={filters[f.key]} onChange={(e) => change(f.key, e.target.value)}>
                <option value="">{tr(f.label)}</option>
                {filters[f.key].includes(",") && <option value={filters[f.key]}>{filters[f.key].split(",").map(ts).join(" + ")}</option>}
                {f.options.map((s) => <option key={s} value={s}>{ts(s)}</option>)}
              </Select>
            </div>
          ))}
          {r.dated && (
            <div className="flex items-center gap-1.5">
              <Input type="date" aria-label={tr("From")} className="w-36" value={day.from} onChange={(e) => { setDay({ ...day, from: e.target.value }); setPage(1); }} />
              <span className="text-muted-foreground">–</span>
              <Input type="date" aria-label={tr("To")} className="w-36" value={day.to} onChange={(e) => { setDay({ ...day, to: e.target.value }); setPage(1); }} />
            </div>
          )}
          <Button variant="outline" className="px-2.5" aria-label={tr("Refresh")} tooltip={tr("Refresh")} onClick={() => load().catch((e) => setErr(e.message))}><RefreshCw className="size-4" /></Button>
        </div>
        <ErrorBox text={err} />
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border text-xs font-semibold text-muted-foreground khmer-safe">
                {columns.map((c) => <th key={c.key} className={cn("px-2 py-2 whitespace-nowrap", RIGHT.includes(c.kind ?? "") && "text-right", c.from && FROM[c.from])}>{tr(c.label)}</th>)}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {(rows ?? []).map((row) => (
                <tr key={row.id} tabIndex={0} className="cursor-pointer outline-none hover:bg-muted/40 focus-visible:bg-accent" onClick={() => show(row.id)} onKeyDown={(e) => e.key === "Enter" && e.target === e.currentTarget && show(row.id)}>
                  {columns.map((c) => <td key={c.key} className={cn("max-w-72 px-2 py-3", RIGHT.includes(c.kind ?? "") && "text-right", c.from && FROM[c.from])}><Value row={row} column={c} /></td>)}
                </tr>
              ))}
              {rows === null && <tr><td colSpan={columns.length} className="py-10 text-center text-sm text-muted-foreground khmer-safe">{tr("Loading data...")}</td></tr>}
              {rows?.length === 0 && !err && <tr><td colSpan={columns.length} className="py-10 text-center text-sm text-muted-foreground khmer-safe">{tr("No records found")}</td></tr>}
            </tbody>
          </table>
        </div>
        <PaginationBar page={meta.page} totalPages={Math.max(1, Math.ceil(meta.total / meta.page_size))} totalItems={meta.total} pageSize={meta.page_size} onPageChange={setPage} onPageSizeChange={(s) => { setPageSize(s); setPage(1); }} />
      </Card>

      {r.create && (
        <Modal open={creating} onClose={() => setCreating(false)} title={r.create.title ?? r.create.label}>
          <CommandForm fields={r.create.fields} text={r.create.text} button={r.create.label} onCancel={() => setCreating(false)}
            submit={(body) => createRecord(r, body)}
            onDone={(made) => { setCreating(false); load().catch(() => undefined); const id = (made as Row)?.id; if (id) show(id); }} />
        </Modal>
      )}
      {openId && <RecordWindow resource={r} id={openId} onClose={() => show(null)} onChange={() => load().catch(() => undefined)} />}
    </div>
  );
}

export async function createRecord(r: Resource, body: Row): Promise<Row> {
  const c = r.create!;
  const path = c.verb ? `${r.api}/${c.verb}` : r.api;
  const data = c.send ? c.send(body) : body;
  if (Object.values(data).some((v) => typeof File !== "undefined" && v instanceof File)) {
    const form = new FormData();
    for (const [k, v] of Object.entries(data)) form.append(k, v as string | Blob);
    return apiFetch<Row>(path, { method: "POST", body: form });
  }
  return send(path, data);
}

/** One record: its fields, what can be done with it now, and who did what. */
export function RecordWindow({ resource: r, id, onClose, onChange }: { resource: Resource; id: string; onClose: () => void; onChange?: () => void }) {
  const { tr, can } = useAuth();
  const [row, setRow] = useState<Row | null>(null);
  const [tab, setTab] = useState<"record" | "history">("record");
  const [log, setLog] = useState<Row[] | null>(null);
  const [doing, setDoing] = useState<Action | "edit" | null>(null);
  const [secret, setSecret] = useState<Row | null>(null);
  const [err, setErr] = useState("");

  const load = useCallback(async () => {
    setRow(await apiFetch<Row>(`${r.api}/${id}`));
    setLog(null);
  }, [r.api, id]);
  useEffect(() => { load().catch((e) => setErr(e.message)); }, [load]);
  useEffect(() => {
    if (tab === "history" && log === null) apiFetch<Row[]>(`${r.api}/${id}/history`).then(setLog).catch((e) => setErr(e.message));
  }, [tab, log, r.api, id]);

  const actions = useMemo(() => (row ? (r.actions ?? []).filter((a) => can(r.module, a.perm ?? "manage") && a.when(row)) : []), [row, r, can]);
  const mayEdit = Boolean(row && r.edit && can(r.module, "update") && r.edit.when(row));
  const Extra = r.extra;
  const done = (result: unknown) => {
    setDoing(null);
    if ((result as Row)?.terminal_token) setSecret(result as Row);
    load().catch((e) => setErr(e.message));
    onChange?.();
  };
  const status = row && r.status ? row[r.status.key] : null;

  if (secret) return <Modal open onClose={() => setSecret(null)} title="This device is paired"><PairThisDevice token={secret.terminal_token} name={secret.device_ref} onDone={() => setSecret(null)} /></Modal>;
  if (row && doing) {
    const a = doing === "edit" ? null : doing;
    const fields = a ? a.fields ?? [] : r.edit!.fields;
    return (
      <Modal open onClose={() => setDoing(null)} title={`${tr(a ? a.label : "Edit")} · ${r.name(row)}`}>
        <CommandForm fields={fields} row={row} start={a ? undefined : editForm(fields, row)} text={a?.text} tone={a?.tone} button={a ? a.label : "Save"} onCancel={() => setDoing(null)} onDone={done}
          submit={(body) => (a ? send(`${r.api}/${id}/${a.verb}`, { ...(a.send ? a.send(body, row) : body), ...(row.row_version ? { row_version: row.row_version } : {}) })
            : send(`${r.api}/${id}`, { ...(r.edit!.send ? r.edit!.send(body, row) : body), row_version: row.row_version }, "PATCH"))} />
      </Modal>
    );
  }
  return (
    <Modal open onClose={onClose} title={row ? r.name(row) : r.title} maxWidth="max-w-4xl">
      <ErrorBox text={err} />
      {!row && !err && <p className="py-8 text-center text-sm text-muted-foreground khmer-safe">{tr("Loading data...")}</p>}
      {row && (
        <div className="space-y-5">
          <div className="flex flex-wrap items-center gap-2">
            {status && <StatusBadge value={String(status)} />}
            <div className="ml-auto flex flex-wrap gap-2">
              {actions.map((a) => <Button key={a.verb + a.label} size="sm" variant={a.tone === "danger" ? "outline" : "primary"} className={cn(a.tone === "danger" && "text-danger")} onClick={() => setDoing(a)}><a.icon className="size-3.5" /> {tr(a.label)}</Button>)}
              {mayEdit && <Button size="sm" variant="outline" onClick={() => setDoing("edit")}><Pencil className="size-3.5" /> {tr("Edit")}</Button>}
            </div>
          </div>
          <div role="tablist" className="flex gap-1 border-b border-border">
            {([["record", "Record", Info], ["history", "History", History]] as const).map(([k, label, I]) => (
              <button key={k} type="button" role="tab" aria-selected={tab === k} onClick={() => setTab(k)}
                className={cn("-mb-px flex cursor-pointer items-center gap-1.5 border-b-2 px-3 py-2 text-sm khmer-safe", tab === k ? "border-primary font-medium text-foreground" : "border-transparent text-muted-foreground hover:text-foreground")}>
                <I className="size-3.5" /> {tr(label)}
              </button>
            ))}
          </div>
          {tab === "record" ? (
            <>
              <dl className="grid grid-cols-1 gap-x-6 gap-y-3 text-sm sm:grid-cols-2 lg:grid-cols-3">
                {r.columns.filter((c) => c.kind !== "status").map((c) => (
                  <div key={c.key} className="min-w-0">
                    <dt className="text-xs text-muted-foreground khmer-safe">{tr(c.label)}</dt>
                    <dd className="mt-0.5 break-words"><Value row={row} column={c} /></dd>
                  </div>
                ))}
              </dl>
              {Extra && <Extra row={row} reload={() => { load().catch((e) => setErr(e.message)); onChange?.(); }} />}
            </>
          ) : (
            <HistoryList rows={log} />
          )}
        </div>
      )}
    </Modal>
  );
}

function short(value: unknown): string {
  if (value === null || value === undefined || value === "") return "–";
  const text = typeof value === "object" ? JSON.stringify(value) : String(value);
  return text.length > 60 ? `${text.slice(0, 60)}…` : text;
}

export function HistoryList({ rows }: { rows: Row[] | null }) {
  const { tr, ts, lang } = useAuth();
  if (rows === null) return <p className="py-6 text-center text-sm text-muted-foreground khmer-safe">{tr("Loading data...")}</p>;
  if (rows.length === 0) return <p className="py-6 text-center text-sm text-muted-foreground khmer-safe">{tr("Nothing was recorded yet")}</p>;
  return (
    <ol className="space-y-3 border-l border-border pl-4 text-sm">
      {rows.map((a) => (
        <li key={a.id} className="relative">
          <span className="absolute top-1.5 -left-[21px] size-2 rounded-full bg-primary" />
          <div className="flex flex-wrap items-baseline gap-x-2">
            <b className="font-medium khmer-safe">{ts(String(a.action).toLowerCase())}</b>
            <span className="text-xs text-muted-foreground khmer-safe">{a.actor ?? tr("System")} · {formatDateTime(a.at, lang)}</span>
          </div>
          {a.reason && <p className="text-xs khmer-safe">{a.reason}</p>}
          {a.new && (
            <p className="text-xs break-words text-muted-foreground khmer-safe">
              {Object.entries(a.new as Row).filter(([k]) => !k.endsWith("_id")).slice(0, 6).map(([k, v]) => `${k.replaceAll("_", " ")}: ${a.old && k in a.old ? `${short(a.old[k])} → ` : ""}${short(v)}`).join(" · ")}
            </p>
          )}
        </li>
      ))}
    </ol>
  );
}

function PairThisDevice({ token, name, onDone }: { token: string; name: string; onDone: () => void }) {
  const { tr } = useAuth();
  const [copied, setCopied] = useState(false);
  return (
    <div className="space-y-4 text-sm">
      <p className="khmer-safe">{tr("The key of {name} is shown only now. Use it on the device that stands in the branch.", { name })}</p>
      <div className="rounded-lg border border-border bg-muted/40 p-3 font-mono text-xs break-all">{token}</div>
      <div className="flex flex-wrap justify-end gap-2">
        <Button variant="outline" onClick={() => navigator.clipboard?.writeText(token).then(() => setCopied(true)).catch(() => undefined)}>{copied ? tr("Copied") : tr("Copy the key")}</Button>
        <Button onClick={() => { localStorage.setItem("app.terminal", token); onDone(); }}>{tr("This computer is the device")}</Button>
      </div>
      <p className="text-xs text-muted-foreground khmer-safe">{tr("On another device: sign in there, open My Account and enter the key.")}</p>
    </div>
  );
}
