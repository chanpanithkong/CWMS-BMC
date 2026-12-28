"use client";

import React, { Suspense, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Check, ClipboardList, X } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { type Item, ErrorBox, FormFields, ItemsInput, Label } from "@/components/records/form";
import { StatusBadge } from "@/components/records/value";
import { Button, Card, cn, Input, PageHeader, Select } from "@/components/ui";
import { BigButton, Empty, Loading, Panel, daysAgo, useDo, useLive } from "@/components/work/parts";
import { apiFetch, apiFetchPage, post } from "@/lib/api";
import { formatTime } from "@/lib/i18n";
import { InspectionExtra, MoneyLines, PhotoView } from "@/resources/extras";
import type { Row } from "@/resources/types";
import { ZONES } from "@/resources/work";

const MARKS = ["scratch", "dent", "chip", "crack", "stain", "missing", "other"];

export default function Page() {
  return <Suspense fallback={null}><IntakeDesk /></Suspense>;
}

function IntakeDesk() {
  const { tr, can } = useAuth();
  const params = useSearchParams();
  const router = useRouter();
  const ticketId = params.get("ticket");
  const visitId = params.get("visit");
  const { data, err, reload } = useLive(async () => {
    const from = daysAgo(6); // a vehicle that stayed over night is still here
    const [tickets, visits, jobs] = await Promise.all([
      can("bkg") ? apiFetchPage<Row>(`/tickets?status=waiting,called&date_from=${daysAgo(0)}&sort=arrival_at&page_size=100`).catch(() => ({ data: [] as Row[] })) : Promise.resolve({ data: [] as Row[] }),
      apiFetchPage<Row>(`/inspections?date_from=${from}&page_size=100`),
      apiFetchPage<Row>(`/jobs?date_from=${from}&page_size=100`).catch(() => ({ data: [] as Row[] })),
    ]);
    const open = new Set(jobs.data.map((j) => j.inspection_id));
    return { tickets: tickets.data, visits: visits.data.filter((v) => !open.has(v.id)) };
  });
  const go = (q: string) => router.replace(`/int/workspace${q}`, { scroll: false });
  const ticket = data?.tickets.find((t) => t.id === ticketId);

  return (
    <div className="space-y-5">
      <PageHeader title="Intake desk" subtitle="Condition, signature, key and estimate before the work starts" icon={ClipboardList} />
      {!data ? <Loading err={err} /> : (
        <div className="grid items-start gap-4 xl:grid-cols-[20rem_1fr]">
          <Panel title="Vehicles to take in" count={data.tickets.length + data.visits.length}>
            {data.tickets.length + data.visits.length === 0 && <Empty text="No vehicle is waiting for its intake" />}
            <ul className="space-y-2">
              {[...data.tickets.map((t) => ({ row: t, q: `?ticket=${t.id}`, on: t.id === ticketId, name: `${t.token} · ${t.vehicle_label}`, sub: `${t.customer_label} · ${formatTime(t.arrival_at)}` })),
                ...data.visits.map((v) => ({ row: v, q: `?visit=${v.id}`, on: v.id === visitId, name: v.vehicle_label, sub: [v.customer_label, v.doc_no].filter(Boolean).join(" · ") }))].map((x) => (
                <li key={x.row.id}>
                  <button type="button" onClick={() => go(x.q)} className={cn("w-full cursor-pointer rounded-xl border p-3 text-left", x.on ? "border-primary bg-accent" : "border-border hover:bg-muted/40")}>
                    <span className="block text-sm font-medium">{x.name}</span>
                    <span className="mb-1.5 block text-xs text-muted-foreground khmer-safe">{x.sub}</span>
                    <StatusBadge value={x.row.status} />
                  </button>
                </li>
              ))}
            </ul>
          </Panel>
          {visitId ? <Visit key={visitId} id={visitId} onChange={reload} />
            : ticket ? <NewIntake key={ticket.id} ticket={ticket} onDone={(id) => { reload(); go(`?visit=${id}`); }} />
            : <Card className="grid min-h-60 place-items-center p-6 text-sm text-muted-foreground khmer-safe">{tr("Choose a vehicle from the list")}</Card>}
        </div>
      )}
    </div>
  );
}

/** Rough drawing of the vehicle from above; every zone can be touched. */
function ZoneMap({ value, zone, onZone }: { value: Row; zone: string; onZone: (z: string) => void }) {
  const { ts } = useAuth();
  const at: Record<string, string> = {
    front: "col-start-2 row-start-1", hood: "col-start-2 row-start-2", glass: "col-start-2 row-start-3", roof: "col-start-2 row-start-4", interior: "col-start-2 row-start-5", boot: "col-start-2 row-start-6", rear: "col-start-2 row-start-7",
    left_front_door: "col-start-1 row-start-3 row-span-2", left_rear_door: "col-start-1 row-start-5 row-span-2", right_front_door: "col-start-3 row-start-3 row-span-2", right_rear_door: "col-start-3 row-start-5 row-span-2", wheels: "col-start-1 row-start-7 col-span-1",
  };
  return (
    <div className="grid grid-cols-3 gap-1.5">
      {ZONES.map((z) => {
        const n = (value[z] ?? []).length;
        return (
          <button key={z} type="button" aria-pressed={zone === z} onClick={() => onZone(z)}
            className={cn("min-h-11 cursor-pointer rounded-lg border px-1.5 py-1 text-xs font-medium khmer-safe", at[z], n ? "border-danger/40 bg-danger-soft text-danger" : "border-border bg-card hover:bg-accent", zone === z && "ring-2 ring-primary")}>
            {ts(z)}{n > 0 && ` (${n})`}
          </button>
        );
      })}
    </div>
  );
}

function NewIntake({ ticket, onDone }: { ticket: Row; onDone: (id: string) => void }) {
  const { tr, ts } = useAuth();
  const [form, setForm] = useState<Row>({ belongings: [], photo_decision: "declined" });
  const [map, setMap] = useState<Record<string, Row[]>>({});
  const [zone, setZone] = useState("front");
  const [kind, setKind] = useState("scratch");
  const [note, setNote] = useState("");
  const act = useDo(() => undefined);
  const add = () => { setMap({ ...map, [zone]: [...(map[zone] ?? []), { kind, ...(note.trim() ? { note: note.trim() } : {}) }] }); setNote(""); };
  const save = () => act.run("save", async () => {
    const v = await post<Row>("/inspections/record", { ticket_id: ticket.id, vehicle_id: ticket.vehicle_id, condition_map: map, ...form });
    onDone(v.id);
  });
  return (
    <Panel title="Condition of the vehicle">
      <p className="mb-4 text-sm khmer-safe"><b>{ticket.vehicle_label}</b> · {ticket.customer_label}</p>
      <div className="grid gap-5 md:grid-cols-2">
        <ZoneMap value={map} zone={zone} onZone={setZone} />
        <div className="space-y-3">
          <p className="text-sm font-semibold khmer-safe">{ts(zone)}</p>
          <div className="flex flex-wrap gap-2">
            {MARKS.map((m) => <button key={m} type="button" aria-pressed={kind === m} onClick={() => setKind(m)} className={cn("h-10 cursor-pointer rounded-lg border px-3 text-sm khmer-safe", kind === m ? "border-primary bg-primary text-primary-foreground" : "border-border bg-card hover:bg-accent")}>{ts(m)}</button>)}
          </div>
          <Input value={note} placeholder="Size and place, for example 5 cm below the handle" onChange={(e) => setNote(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); add(); } }} />
          <Button type="button" variant="outline" onClick={add}>{tr("Add mark")}</Button>
          <ul className="space-y-1.5 text-sm">
            {Object.entries(map).flatMap(([z, marks]) => marks.map((m, i) => (
              <li key={`${z}${i}`} className="flex items-center gap-2 rounded-lg bg-muted/40 py-1 pr-1 pl-3 khmer-safe">
                <span className="flex-1"><b className="font-medium">{ts(z)}</b>: {ts(m.kind)}{m.note ? ` – ${m.note}` : ""}</span>
                <button type="button" aria-label={tr("Remove")} className="grid size-8 cursor-pointer place-items-center rounded hover:bg-accent" onClick={() => setMap({ ...map, [z]: marks.filter((_, j) => j !== i) })}><X className="size-3.5" /></button>
              </li>
            )))}
          </ul>
        </div>
      </div>
      <div className="mt-5 space-y-4">
        <FormFields form={form} setForm={setForm} fields={[{ key: "belongings", label: "Belongings in the vehicle", kind: "tags" }, { key: "photo_decision", label: "May we take photos of this visit?", kind: "select", options: ["declined", "granted"], required: true }]} />
        <ErrorBox text={act.err} />
        <div className="flex justify-end"><BigButton disabled={Boolean(act.busy)} onClick={save}>{tr("Save condition")}</BigButton></div>
      </div>
    </Panel>
  );
}

function Step({ n, title, done, children }: { n: number; title: string; done: boolean; children?: React.ReactNode }) {
  const { tr } = useAuth();
  return (
    <Card className="p-4">
      <div className="flex items-center gap-3">
        <span className={cn("grid size-7 shrink-0 place-items-center rounded-full text-xs font-bold", done ? "bg-success text-white" : "bg-secondary")}>{done ? <Check className="size-4" /> : n}</span>
        <h3 className="text-sm font-semibold khmer-safe">{tr(title)}</h3>
      </div>
      {children && <div className="mt-3 sm:pl-10">{children}</div>}
    </Card>
  );
}

function Visit({ id, onChange }: { id: string; onChange: () => void }) {
  const { tr, can, ts } = useAuth();
  const [row, setRow] = useState<Row | null>(null);
  const [key, setKey] = useState<Row | null>(null);
  const [job, setJob] = useState<Row | null>(null);
  const [err, setErr] = useState("");
  const [signer, setSigner] = useState("");
  const [why, setWhy] = useState("");
  const [tag, setTag] = useState("");
  const [items, setItems] = useState<Item[]>([]);
  const [codes, setCodes] = useState<Row>({ codes: [] });
  const [proof, setProof] = useState("Signature");
  const [photoZone, setPhotoZone] = useState("front");
  const load = useCallback(async () => {
    try {
      const v = await apiFetch<Row>(`/inspections/${id}`);
      const [keys, jobs] = await Promise.all([apiFetchPage<Row>(`/key-events?inspection_id=${id}`), apiFetchPage<Row>(`/jobs?inspection_id=${id}`).catch(() => ({ data: [] as Row[] }))]);
      setRow(v);
      setSigner((s) => s || v.customer_label || "");
      setKey(keys.data.find((k) => k.current) ?? null);
      setJob(jobs.data[0] ?? null);
    } catch (e) { setErr((e as Error).message); }
  }, [id]);
  useEffect(() => { load(); }, [load]);
  const act = useDo(() => { load(); onChange(); });
  if (!row) return <Card className="p-4"><Loading err={err} /></Card>;
  const signed = row.status !== "recorded";
  const estimate = [...(row.estimates ?? [])].sort((a: Row, b: Row) => b.revision - a.revision).find((e: Row) => ["draft", "submitted", "accepted"].includes(e.status));
  const may = can("int", "manage");

  return (
    <div className="space-y-3">
      <Card className="flex flex-wrap items-center gap-x-4 gap-y-1 p-4 text-sm">
        <b>{row.vehicle_label}</b><span className="khmer-safe">{row.customer_label}</span><span className="font-mono text-xs text-muted-foreground">{row.doc_no}</span>
        {row.belongings?.length > 0 && <span className="text-xs text-muted-foreground khmer-safe">{tr("Belongings")}: {row.belongings.join(", ")}</span>}
      </Card>
      <ErrorBox text={act.err || err} />
      <Step n={1} title="Condition written down" done>
        <div className="space-y-4">
          <InspectionExtra row={{ ...row, photos: [], estimates: row.estimates }} />
          {row.photo_decision === "granted" && (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-3">{(row.photos ?? []).filter((p: Row) => p.url).map((p: Row) => <PhotoView key={p.id} url={p.url} label={ts(p.zone)} />)}</div>
              {may && (
                <div className="flex flex-wrap items-center gap-2">
                  <div className="w-44"><Select value={photoZone} aria-label={tr("Zone")} onChange={(e) => setPhotoZone(e.target.value)}>{ZONES.map((z) => <option key={z} value={z}>{ts(z)}</option>)}</Select></div>
                  <label className="inline-flex h-10 cursor-pointer items-center rounded-lg border border-input bg-background px-4 text-sm font-medium shadow-sm hover:bg-accent khmer-safe">
                    {tr("Take photo")}
                    <input type="file" className="sr-only" accept="image/jpeg,image/png,image/webp" capture="environment" onChange={(e) => {
                      const file = e.target.files?.[0];
                      e.target.value = "";
                      if (!file) return;
                      const body = new FormData();
                      body.append("file", file); body.append("inspection_id", id); body.append("zone", photoZone);
                      act.run("photo", () => apiFetch("/photos/register", { method: "POST", body }));
                    }} />
                  </label>
                </div>
              )}
            </div>
          )}
        </div>
      </Step>
      <Step n={2} title="Customer agrees with the condition" done={signed}>
        {signed ? <p className="text-sm khmer-safe">{row.acknowledged_by ?? row.exception_reason}</p> : may && (
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="space-y-2"><Label field={{ label: "Name of the person" }}><Input value={signer} onChange={(e) => setSigner(e.target.value)} /></Label><BigButton disabled={!signer.trim() || Boolean(act.busy)} onClick={() => act.run("sign", () => post(`/inspections/${id}/acknowledge`, { acknowledged_by: signer }))}>{tr("Customer signs")}</BigButton></div>
            <div className="space-y-2"><Label field={{ label: "Or: why nobody can sign" }}><Input value={why} onChange={(e) => setWhy(e.target.value)} /></Label><BigButton variant="outline" disabled={why.trim().length < 3 || Boolean(act.busy)} onClick={() => act.run("sign", () => post(`/inspections/${id}/acknowledge`, { exception_reason: why }))}>{tr("Continue without signature")}</BigButton></div>
          </div>
        )}
      </Step>
      <Step n={3} title="Key on the board" done={Boolean(key)}>
        {key ? <p className="text-sm khmer-safe"><span className="font-mono font-semibold">{key.tag}</span> · {key.recipient_ref}</p> : may && (
          <div className="flex flex-wrap items-end gap-2">
            <div className="w-40"><Label field={{ label: "Number of the key tag" }}><Input value={tag} className="h-12 text-lg uppercase" onChange={(e) => setTag(e.target.value)} /></Label></div>
            <BigButton disabled={!tag.trim() || Boolean(act.busy)} onClick={() => act.run("key", () => post("/key-events/record", { inspection_id: id, action: "checkin", tag: tag.trim(), recipient_ref: "Key board" }))}>{tr("Hang up key")}</BigButton>
          </div>
        )}
      </Step>
      <Step n={4} title="Estimate accepted" done={estimate?.status === "accepted"}>
        {!estimate ? can("int", "create") && (
          <div className="space-y-4">
            <ItemsInput value={items} onChange={setItems} />
            <FormFields form={codes} setForm={setCodes} fields={[{ key: "codes", label: "Promotion codes", kind: "tags" }]} />
            <div className="flex justify-end"><BigButton disabled={!items.length || Boolean(act.busy)} onClick={() => act.run("estimate", () => post("/estimates", { inspection_id: id, items, promotion_codes: codes.codes }))}>{tr("Calculate estimate")}</BigButton></div>
          </div>
        ) : (
          <div className="space-y-4">
            <MoneyLines row={estimate} />
            {estimate.status === "draft" && may && <BigButton disabled={Boolean(act.busy)} onClick={() => act.run("submit", () => post(`/estimates/${estimate.id}/submit`))}>{tr("Show to customer")}</BigButton>}
            {estimate.status === "submitted" && may && (
              <div className="grid items-end gap-3 sm:grid-cols-[1fr_1fr_auto]">
                <Label field={{ label: "Name of the person" }}><Input value={signer} onChange={(e) => setSigner(e.target.value)} /></Label>
                <Label field={{ label: "Proof" }}><Input value={proof} onChange={(e) => setProof(e.target.value)} /></Label>
                <div className="flex gap-2">
                  <BigButton disabled={!signer.trim() || !proof.trim() || Boolean(act.busy)} onClick={() => act.run("accept", () => post(`/estimates/${estimate.id}/accept`, { revision: estimate.revision, total: String(estimate.total), accepted_by: signer, evidence_ref: proof }))}>{tr("Customer accepts")}</BigButton>
                  <BigButton variant="outline" disabled={Boolean(act.busy)} onClick={() => act.run("decline", () => post(`/estimates/${estimate.id}/decline`, { reason: tr("Customer declines") }))}>{tr("Declines")}</BigButton>
                </div>
              </div>
            )}
          </div>
        )}
      </Step>
      <Step n={5} title="Job for the workshop" done={Boolean(job)}>
        {job ? <Link href={`/job/jobs?id=${job.id}`} className="font-mono text-sm font-semibold text-primary hover:underline">{job.doc_no}</Link>
          : can("job", "manage") && <BigButton disabled={!signed || estimate?.status !== "accepted" || Boolean(act.busy)} onClick={() => act.run("job", () => post("/jobs/open", { inspection_id: id }))}>{tr("Open job")}</BigButton>}
      </Step>
    </div>
  );
}
