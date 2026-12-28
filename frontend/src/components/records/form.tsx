"use client";

import React, { useEffect, useId, useState } from "react";
import { ArrowDown, ArrowUp, Plus, Trash2, X } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { RefPicker } from "@/components/records/ref-picker";
import { Button, cn, Input, Select } from "@/components/ui";
import { apiFetch, apiFetchPage } from "@/lib/api";
import { dayOf } from "@/lib/i18n";
import type { Field, Row } from "@/resources/types";

export const AREA =
  "flex min-h-20 w-full rounded-lg border border-input bg-card px-3 py-2 text-sm text-foreground shadow-sm placeholder:text-muted-foreground focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/25 focus-visible:outline-none";
export const CLASSES = ["MOTO", "SEDAN", "SUV", "PICKUP", "VAN", "TRUCK"] as const;
export const WORK = ["wash", "interior", "polish", "coating", "finishing"] as const;

export function ErrorBox({ text }: { text: string }) {
  if (!text) return null;
  return <div role="alert" className="rounded-lg border border-danger/25 bg-danger-soft px-3 py-2 text-sm text-danger khmer-safe">{text}</div>;
}

/** "2026-12-28T09:30" of a moment, in the time of this computer. */
export function localTime(iso?: string | Date | null): string {
  if (!iso) return "";
  const d = new Date(iso);
  return `${dayOf(d)}T${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
}

function startValue(f: Field, row?: Row): unknown {
  const v = typeof f.start === "function" ? (f.start as (r?: Row) => unknown)(row) : f.start !== undefined ? f.start : undefined;
  if (v !== undefined) return f.kind === "datetime" && v ? localTime(v as string) : v;
  switch (f.kind) {
    case "bool": return false;
    case "items": case "services": case "checklist": case "tags": case "skills": return [];
    case "zones": case "hours": case "policy": return {};
    case "eligible": return { service_ids: [], package_ids: [] };
    case "select": return f.required ? f.options?.[0] ?? "" : "";
    default: return "";
  }
}

export function startForm(fields: Field[], row?: Row): Row {
  return Object.fromEntries(fields.map((f) => [f.key, startValue(f, row)]));
}

/** The values of a saved record for its edit form. */
export function editForm(fields: Field[], row: Row): Row {
  return Object.fromEntries(
    fields.map((f) => {
      const v = row[f.key];
      if (f.kind === "datetime") return [f.key, localTime(v)];
      if (f.kind === "services") return [f.key, (v ?? []).map((c: Row) => c.service_id)];
      if (v === null || v === undefined) return [f.key, startValue({ ...f, start: undefined, required: false }, row)];
      return [f.key, f.kind === "number" || f.kind === "money" ? String(v) : v];
    })
  );
}

/** What the server gets: moments in UTC, empty answers as nothing. */
export function sendable(fields: Field[], form: Row, row?: Row): Row {
  const out: Row = {};
  for (const f of fields) {
    if (f.when && !f.when(form, row)) continue;
    const v = form[f.key];
    if (v === "" || v === undefined || v === null) continue;
    if (f.kind === "datetime") out[f.key] = new Date(v).toISOString();
    else if (f.kind === "services") out[f.key] = (v as string[]).map((service_id) => ({ service_id }));
    else out[f.key] = v;
  }
  return out;
}

export function Label({ field, children, id }: { field: Pick<Field, "label" | "required" | "help">; children: React.ReactNode; id?: string }) {
  const { tr } = useAuth();
  return (
    <div className="space-y-1">
      <label htmlFor={id} className="block text-xs font-medium text-muted-foreground khmer-safe">
        {tr(field.label)}
        {field.required && <span className="text-danger"> *</span>}
      </label>
      {children}
      {field.help && <p className="text-xs text-muted-foreground khmer-safe">{tr(field.help)}</p>}
    </div>
  );
}

export function FormFields({ fields, form, setForm, row }: { fields: Field[]; form: Row; setForm: (f: Row) => void; row?: Row }) {
  const { branches } = useAuth();
  return (
    <div className="grid grid-cols-1 gap-x-4 gap-y-3.5 sm:grid-cols-2">
      {fields
        .filter((f) => (!f.when || f.when(form, row)) && !(f.kind === "branch" && branches.length < 2))
        .map((f) => (
          <div key={f.key} className={cn((f.wide || ["area", "items", "services", "checklist", "zones", "tags", "skills", "eligible", "hours", "policy", "photo"].includes(f.kind ?? "")) && "sm:col-span-2")}>
            <FieldInput field={f} form={form} setForm={setForm} row={row} />
          </div>
        ))}
    </div>
  );
}

function FieldInput({ field: f, form, setForm, row }: { field: Field; form: Row; setForm: (f: Row) => void; row?: Row }) {
  const { tr, ts, branches, activeBranchId, lang } = useAuth();
  const id = useId();
  const value = form[f.key];
  const set = (v: unknown) => setForm({ ...form, [f.key]: v });
  const chosenBranch = f.kind === "branch" && !value ? activeBranchId || branches[0]?.id : "";
  useEffect(() => {
    if (chosenBranch) setForm({ ...form, [f.key]: chosenBranch });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chosenBranch]);

  switch (f.kind) {
    case "area":
      return <Label field={f} id={id}><textarea id={id} className={AREA} value={value ?? ""} required={f.required} onChange={(e) => set(e.target.value)} /></Label>;
    case "number":
    case "money":
      return (
        <Label field={f} id={id}>
          <Input id={id} type="number" inputMode="decimal" min="0" step={f.step ?? (f.kind === "money" ? "0.01" : "1")} value={value ?? ""} required={f.required} onChange={(e) => set(e.target.value)} />
        </Label>
      );
    case "date":
      return <Label field={f} id={id}><Input id={id} type="date" value={value ?? ""} required={f.required} onChange={(e) => set(e.target.value)} /></Label>;
    case "datetime":
      return <Label field={f} id={id}><Input id={id} type="datetime-local" value={value ?? ""} required={f.required} onChange={(e) => set(e.target.value)} /></Label>;
    case "select":
      return (
        <Label field={f}>
          <Select value={value ?? ""} aria-label={tr(f.label)} onChange={(e) => set(e.target.value)}>
            {!f.required && <option value="">{tr("Not chosen")}</option>}
            {(f.options ?? []).map((o) => <option key={o} value={o}>{ts(o)}</option>)}
          </Select>
        </Label>
      );
    case "branch":
      return (
        <Label field={{ ...f, required: true }}>
          <Select value={value ?? ""} aria-label={tr(f.label)} onChange={(e) => set(e.target.value)}>
            {branches.map((b) => <option key={b.id} value={b.id}>{b.code} · {lang === "km" && b.name_km ? b.name_km : b.name_en}</option>)}
          </Select>
        </Label>
      );
    case "bool":
      return (
        <div className="pt-1">
          <label className="flex cursor-pointer items-start gap-2.5 rounded-lg border border-border bg-muted/30 px-3 py-2.5 text-sm khmer-safe">
            <input type="checkbox" className="mt-0.5 size-4 accent-primary" checked={Boolean(value)} onChange={(e) => set(e.target.checked)} />
            <span>{tr(f.label)}{f.help && <span className="block text-xs text-muted-foreground">{tr(f.help)}</span>}</span>
          </label>
        </div>
      );
    case "ref":
      return (
        <Label field={f} id={id}>
          <RefPicker id={id} name={f.ref!} value={value ?? ""} required={f.required} query={f.query?.(form, row)} label={row?.[`${f.key.replace(/_id$/, "")}_label`]}
            onChange={(v, r) => setForm({ ...form, [f.key]: v, [`_${f.key}`]: r })} />
        </Label>
      );
    case "items":
      return <Label field={f}><ItemsInput value={value ?? []} onChange={set} /></Label>;
    case "services":
      return <Label field={f}><ServiceOrder value={value ?? []} onChange={set} /></Label>;
    case "eligible":
      return <Label field={f}><Eligible value={value} onChange={set} /></Label>;
    case "checklist":
      return <Label field={f}><Checklist value={value ?? []} onChange={set} /></Label>;
    case "skills":
      return (
        <Label field={f}>
          <Chips options={f.options ?? WORK} value={value ?? []} onChange={set} />
        </Label>
      );
    case "tags":
      return <Label field={f} id={id}><Tags id={id} value={value ?? []} onChange={set} /></Label>;
    case "hours":
      return <Label field={f}><Hours value={value ?? {}} onChange={set} /></Label>;
    case "policy":
      return <Label field={f}><Policy value={value ?? {}} onChange={set} /></Label>;
    case "photo":
      return (
        <Label field={f} id={id}>
          <input id={id} type="file" accept="image/jpeg,image/png,image/webp" capture="environment" required={f.required} className="block w-full text-sm file:mr-3 file:h-9 file:cursor-pointer file:rounded-lg file:border file:border-input file:bg-card file:px-3 file:text-sm"
            onChange={(e) => set(e.target.files?.[0] ?? null)} />
        </Label>
      );
    default:
      return <Label field={f} id={id}><Input id={id} value={value ?? ""} required={f.required} onChange={(e) => set(e.target.value)} /></Label>;
  }
}

export function Chips({ options, value, onChange }: { options: readonly string[]; value: string[]; onChange: (v: string[]) => void }) {
  const { ts } = useAuth();
  return (
    <div className="flex flex-wrap gap-2">
      {options.map((o) => {
        const on = value.includes(o);
        return (
          <button key={o} type="button" aria-pressed={on} onClick={() => onChange(on ? value.filter((x) => x !== o) : [...value, o])}
            className={cn("cursor-pointer rounded-full border px-3 py-1.5 text-xs font-medium khmer-safe transition-colors", on ? "border-primary bg-primary text-primary-foreground" : "border-border bg-card hover:bg-accent")}>
            {ts(o)}
          </button>
        );
      })}
    </div>
  );
}

function Tags({ id, value, onChange }: { id: string; value: string[]; onChange: (v: string[]) => void }) {
  const { tr } = useAuth();
  const [text, setText] = useState("");
  const add = () => {
    const t = text.trim();
    if (t && !value.includes(t)) onChange([...value, t]);
    setText("");
  };
  return (
    <div className="space-y-2">
      <div className="flex gap-2">
        <Input id={id} value={text} placeholder="Write one and press Enter" onChange={(e) => setText(e.target.value)} onBlur={add} onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); add(); } }} />
        <Button type="button" variant="outline" aria-label={tr("Add")} onClick={add}><Plus className="size-4" /></Button>
      </div>
      {value.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {value.map((v) => (
            <span key={v} className="inline-flex items-center gap-1 rounded-full border border-border bg-muted/50 py-1 pr-1 pl-2.5 text-xs khmer-safe">
              {v}
              <button type="button" aria-label={`${tr("Remove")} ${v}`} className="grid size-5 cursor-pointer place-items-center rounded-full hover:bg-accent" onClick={() => onChange(value.filter((x) => x !== v))}><X className="size-3" /></button>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

let offer: Promise<{ packages: Row[]; services: Row[] }> | null = null;
/** Everything that can be sold now. Read once per page view. */
export function useOffer() {
  const [data, setData] = useState<{ packages: Row[]; services: Row[] }>({ packages: [], services: [] });
  useEffect(() => {
    offer ??= Promise.all([apiFetchPage<Row>("/packages?status=published&page_size=100"), apiFetchPage<Row>("/services?status=published&page_size=100")]).then(([p, s]) => ({ packages: p.data, services: s.data }));
    let current = true;
    offer.then((d) => current && setData(d)).catch(() => { offer = null; });
    const forget = setTimeout(() => { offer = null; }, 60_000);
    return () => { current = false; clearTimeout(forget); };
  }, []);
  return data;
}

export type Item = { package_id?: string; service_id?: string };

export function ItemsInput({ value, onChange }: { value: Item[]; onChange: (v: Item[]) => void }) {
  const { tr, lang } = useAuth();
  const { packages, services } = useOffer();
  const km = lang === "km";
  const toggle = (key: "package_id" | "service_id", id: string) =>
    onChange(value.some((v) => v[key] === id) ? value.filter((v) => v[key] !== id) : [...value, { [key]: id }]);
  const tile = (key: "package_id" | "service_id", r: Row, name: string, more: string) => {
    const on = value.some((v) => v[key] === r.id);
    return (
      <button key={r.id} type="button" aria-pressed={on} onClick={() => toggle(key, r.id)}
        className={cn("cursor-pointer rounded-lg border px-3 py-2 text-left text-sm transition-colors", on ? "border-primary bg-accent ring-1 ring-primary" : "border-border bg-card hover:bg-accent/60")}>
        <span className="block font-medium khmer-safe">{name}</span>
        <span className="block text-xs text-muted-foreground khmer-safe">{more}</span>
      </button>
    );
  };
  return (
    <div className="space-y-2.5">
      <p className="text-xs font-semibold text-muted-foreground khmer-safe">{tr("Packages")}</p>
      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
        {packages.map((p) => tile("package_id", p, (km && p.title_km) || p.title, (p.contents ?? []).map((c: Row) => (km && c.name_km) || c.name_en).join(" · ")))}
      </div>
      <p className="text-xs font-semibold text-muted-foreground khmer-safe">{tr("Single services")}</p>
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
        {services.map((s) => tile("service_id", s, (km && s.name_km) || s.name_en, `${s.duration_min} ${km ? "នាទី" : "min"}`))}
      </div>
    </div>
  );
}

function ServiceOrder({ value, onChange }: { value: string[]; onChange: (v: string[]) => void }) {
  const { tr, lang } = useAuth();
  const { services } = useOffer();
  const name = (id: string) => { const s = services.find((x) => x.id === id); return s ? (lang === "km" && s.name_km) || s.name_en : "…"; };
  const swap = (i: number, j: number) => { const next = [...value]; [next[i], next[j]] = [next[j], next[i]]; onChange(next); };
  return (
    <div className="space-y-2">
      <Select value="" aria-label={tr("Add a service")} onChange={(e) => e.target.value && onChange([...value, e.target.value])}>
        <option value="">{tr("Add a service")}</option>
        {services.filter((s) => !value.includes(s.id)).map((s) => <option key={s.id} value={s.id}>{name(s.id)}</option>)}
      </Select>
      <ol className="space-y-1.5">
        {value.map((id, i) => (
          <li key={id} className="flex items-center gap-2 rounded-lg border border-border bg-muted/30 py-1 pr-1 pl-3 text-sm">
            <span className="text-xs text-muted-foreground tabular-nums">{i + 1}</span>
            <span className="flex-1 khmer-safe">{name(id)}</span>
            <Button type="button" size="sm" variant="ghost" className="px-2" aria-label={tr("Move up")} disabled={i === 0} onClick={() => swap(i, i - 1)}><ArrowUp className="size-3.5" /></Button>
            <Button type="button" size="sm" variant="ghost" className="px-2" aria-label={tr("Move down")} disabled={i === value.length - 1} onClick={() => swap(i, i + 1)}><ArrowDown className="size-3.5" /></Button>
            <Button type="button" size="sm" variant="ghost" className="px-2" aria-label={tr("Remove")} onClick={() => onChange(value.filter((x) => x !== id))}><Trash2 className="size-3.5" /></Button>
          </li>
        ))}
      </ol>
    </div>
  );
}

function Eligible({ value, onChange }: { value: { service_ids: string[]; package_ids: string[] }; onChange: (v: unknown) => void }) {
  const items: Item[] = [...(value?.package_ids ?? []).map((package_id) => ({ package_id })), ...(value?.service_ids ?? []).map((service_id) => ({ service_id }))];
  return <ItemsInput value={items} onChange={(v) => onChange({ package_ids: v.flatMap((x) => (x.package_id ? [x.package_id] : [])), service_ids: v.flatMap((x) => (x.service_id ? [x.service_id] : [])) })} />;
}

function Checklist({ value, onChange }: { value: Row[]; onChange: (v: Row[]) => void }) {
  const { tr } = useAuth();
  const set = (i: number, change: Row) => onChange(value.map((v, j) => (j === i ? { ...v, ...change } : v)));
  return (
    <div className="space-y-2">
      {value.map((c, i) => (
        <div key={i} className="grid grid-cols-[1fr_1fr_auto] items-center gap-2">
          <Input value={c.label} placeholder="Point (English)" required
            onChange={(e) => set(i, { label: e.target.value, ...(c.fixed ? {} : { key: e.target.value.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 36).padEnd(2, "_") }) })} />
          <Input value={c.label_km ?? ""} placeholder="Point (Khmer)" onChange={(e) => set(i, { label_km: e.target.value })} />
          <Button type="button" variant="ghost" className="px-2.5" aria-label={tr("Remove")} onClick={() => onChange(value.filter((_, j) => j !== i))}><Trash2 className="size-3.5" /></Button>
          <label className="col-span-3 -mt-1 flex items-center gap-2 text-xs text-muted-foreground khmer-safe">
            <input type="checkbox" className="accent-primary" checked={c.mandatory !== false} onChange={(e) => set(i, { mandatory: e.target.checked })} /> {tr("Has to be done")}
          </label>
        </div>
      ))}
      <Button type="button" size="sm" variant="outline" onClick={() => onChange([...value, { key: "", label: "", label_km: "", mandatory: true }])}><Plus className="size-3.5" /> {tr("Add a point")}</Button>
    </div>
  );
}

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
function Hours({ value, onChange }: { value: Row; onChange: (v: Row) => void }) {
  const { tr } = useAuth();
  const v = { open: "07:30", close: "18:00", days: [0, 1, 2, 3, 4, 5, 6], ...value };
  return (
    <div className="flex flex-wrap items-center gap-2">
      <Input type="time" aria-label={tr("Opens")} className="w-32" value={v.open} onChange={(e) => onChange({ ...v, open: e.target.value })} />
      <span className="text-muted-foreground">–</span>
      <Input type="time" aria-label={tr("Closes")} className="w-32" value={v.close} onChange={(e) => onChange({ ...v, close: e.target.value })} />
      <div className="flex flex-wrap gap-1">
        {DAYS.map((d, i) => {
          const on = v.days.includes(i);
          return (
            <button key={d} type="button" aria-pressed={on} onClick={() => onChange({ ...v, days: on ? v.days.filter((x: number) => x !== i) : [...v.days, i].sort() })}
              className={cn("h-9 min-w-9 cursor-pointer rounded-lg border px-2 text-xs khmer-safe", on ? "border-primary bg-primary text-primary-foreground" : "border-border bg-card")}>{tr(d)}</button>
          );
        })}
      </div>
    </div>
  );
}

const RULES = [
  { key: "hold_minutes", label: "A chosen time stays reserved (min)", start: 15 },
  { key: "grace_minutes", label: "Late arrival allowed (min)", start: 20 },
  { key: "promise_margin_minutes", label: "Extra time before collection (min)", start: 15 },
  { key: "estimate_valid_minutes", label: "Estimate is valid for (min)", start: 1440 },
  { key: "reminder_minutes", label: "Reminder before the booking (min)", start: 120 },
  { key: "incentive_percent", label: "Incentive pool (%)", start: 10 },
  { key: "report_valid_hours", label: "Report file is kept (hours)", start: 24 },
  { key: "photo_retention_days", label: "Photos are kept (days)", start: 180 },
];
function Policy({ value, onChange }: { value: Row; onChange: (v: Row) => void }) {
  const { tr } = useAuth();
  return (
    <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
      {RULES.map((r) => (
        <label key={r.key} className="flex items-center justify-between gap-3 text-sm khmer-safe">
          {tr(r.label)}
          <Input type="number" min="0" className="w-24" value={value[r.key] ?? r.start} onChange={(e) => onChange({ ...value, [r.key]: e.target.value === "" ? undefined : Number(e.target.value) })} />
        </label>
      ))}
    </div>
  );
}

/** A form in a window: shows what the server refused and closes when it worked. */
export function CommandForm({
  fields,
  row,
  start,
  submit,
  onDone,
  onCancel,
  button = "Save",
  tone,
  text,
}: {
  fields: Field[];
  row?: Row;
  start?: Row;
  submit: (body: Row) => Promise<unknown>;
  onDone: (result: unknown) => void;
  onCancel: () => void;
  button?: string;
  tone?: "danger" | "primary";
  text?: string;
}) {
  const { tr } = useAuth();
  const [form, setForm] = useState<Row>(() => start ?? startForm(fields, row));
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const go = async (e: React.FormEvent) => {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setErr("");
    try {
      onDone(await submit(sendable(fields, form, row)));
    } catch (ex) {
      setErr(ex instanceof Error ? ex.message : String(ex));
    } finally {
      setBusy(false);
    }
  };
  return (
    <form onSubmit={go} className="space-y-4">
      {text && <p className="text-sm text-muted-foreground khmer-safe">{tr(text)}</p>}
      <FormFields fields={fields} form={form} setForm={setForm} row={row} />
      <ErrorBox text={err} />
      <div className="flex justify-end gap-2 border-t border-border pt-4">
        <Button type="button" variant="outline" onClick={onCancel}>{tr("Cancel")}</Button>
        <Button type="submit" variant={tone === "danger" ? "danger" : "primary"} disabled={busy}>{busy ? tr("One moment...") : tr(button)}</Button>
      </div>
    </form>
  );
}

export function send(path: string, body: Row, method = "POST") {
  return apiFetch<Row>(path, { method, body: JSON.stringify(body) });
}
