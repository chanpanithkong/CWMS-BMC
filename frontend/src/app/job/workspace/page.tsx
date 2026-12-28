"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AlarmClock, CalendarRange, ClipboardCheck, Droplets, KeyRound, LayoutGrid, Pause, Play, Square, UserPlus } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { CommandForm, ErrorBox } from "@/components/records/form";
import { plainNumber, StatusBadge } from "@/components/records/value";
import { Button, Card, cn, Input, Modal, PageHeader } from "@/components/ui";
import { BayTimeline } from "@/components/work/bay-timeline";
import { BigButton, Empty, Loading, useDo, useLive } from "@/components/work/parts";
import { apiFetch, apiFetchPage, post } from "@/lib/api";
import { formatDateTime, formatTime } from "@/lib/i18n";
import { byHref } from "@/resources";
import type { Row } from "@/resources/types";

type Doing = { what: "pause" | "finish" | "material" | "assign" | "key"; stage: Row; job: Row; verb?: string };

export default function WorkBoard() {
  const { tr, can, lang } = useAuth();
  const km = lang === "km";
  const [tab, setTab] = useState<"board" | "bays">("board");
  const [doing, setDoing] = useState<Doing | null>(null);
  const { data, err, reload } = useLive(async () => {
    const [board, times] = await Promise.all([
      apiFetch<Row>("/jobs/board"),
      can("hr") ? apiFetchPage<Row>("/time-entries?status=ready,running&page_size=100").catch(() => ({ data: [] as Row[] })) : Promise.resolve({ data: [] as Row[] }),
    ]);
    return { jobs: board.jobs as Row[], times: times.data };
  }, 15);
  const act = useDo(reload);
  const may = can("job", "manage");
  const step = async (job: Row, s: Row, verb: string) => {
    if (await act.run(s.id, async () => {
      if (job.status === "open" && verb === "start") await post(`/jobs/${job.id}/start`);
      await post(`/stages/${s.id}/${verb}`);
    })) return;
  };
  const tabs = [["board", "Vehicles", LayoutGrid], ...(can("bay") ? [["bays", "Bays", CalendarRange]] : [])] as [typeof tab, string, typeof LayoutGrid][];

  return (
    <div className="space-y-5">
      <PageHeader title="Work board" subtitle="All vehicles in the house, their stages and who works on them" icon={LayoutGrid}
        action={tabs.length > 1 && tabs.map(([k, label, I]) => <Button key={k} variant={tab === k ? "primary" : "outline"} onClick={() => setTab(k)}><I className="size-4" /> {tr(label)}</Button>)} />
      <ErrorBox text={act.err} />
      {tab === "bays" ? <Card className="p-4"><BayTimeline /></Card> : !data ? <Loading err={err} /> : data.jobs.length === 0 ? <Empty text="No vehicle is in work now" /> : (
        <div className="grid items-start gap-4 lg:grid-cols-2 2xl:grid-cols-3">
          {data.jobs.map((job) => {
            const open = job.stages.filter((s: Row) => s.status !== "completed");
            return (
              <Card key={job.id} className={cn("p-4", job.overdue && "border-danger/50")}>
                <div className="flex items-start gap-3">
                  <div className="min-w-0 flex-1">
                    <Link href={`/job/jobs?id=${job.id}`} className="block truncate text-base font-semibold hover:underline">{job.vehicle}</Link>
                    <p className="font-mono text-xs text-muted-foreground">{job.doc_no}</p>
                  </div>
                  <StatusBadge value={job.status} />
                </div>
                <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs khmer-safe">
                  <span className={cn("flex items-center gap-1.5", job.overdue ? "font-semibold text-danger" : "text-muted-foreground")}><AlarmClock className="size-3.5" /> {tr("Ready at")} {new Date(job.promised_at).toDateString() === new Date().toDateString() ? formatTime(job.promised_at) : formatDateTime(job.promised_at, lang)}</span>
                  <span className="flex items-center gap-1.5 text-muted-foreground"><KeyRound className="size-3.5" /> {job.key_tag ?? tr("no key")}</span>
                  <span className="text-muted-foreground tabular-nums">{tr("Stages done")}: {job.progress}</span>
                </div>
                <ol className="mt-3 space-y-2">
                  {job.stages.map((s: Row) => {
                    const waiting = s.status === "planned" && !job.stages.every((p: Row) => p.sequence_no >= s.sequence_no || p.status === "completed");
                    const mine = data.times.find((t) => t.stage_id === s.id);
                    return (
                      <li key={s.id} className={cn("rounded-xl border p-3", s.status === "active" ? "border-success/40 bg-success-soft/40" : s.status === "paused" ? "border-warning/40 bg-warning-soft/40" : "border-border", s.status === "completed" && "opacity-60")}>
                        <div className="flex items-center gap-2 text-sm">
                          <span className="text-xs text-muted-foreground tabular-nums">{s.sequence_no}</span>
                          <Link href={`/job/stages?id=${s.id}`} className="min-w-0 flex-1 truncate font-medium hover:underline khmer-safe">{(km && s.name_km) || s.name_en}{s.is_rework ? ` · ${tr("Correction")}` : ""}</Link>
                          <StatusBadge value={s.status} />
                        </div>
                        <p className="mt-1 text-xs text-muted-foreground khmer-safe">
                          {s.bay ?? "–"}{s.planned_start && s.status === "planned" ? ` · ${formatTime(s.planned_start)}` : ""} · <span className={cn("tabular-nums", s.overdue && "font-semibold text-danger")}>{plainNumber(Math.round(s.active_min ?? 0))}/{s.planned_min} {km ? "នាទី" : "min"}</span>
                          {s.staff?.length ? ` · ${s.staff.map((p: Row) => (km && p.name_km) || p.name).join(", ")}` : ""}
                        </p>
                        {may && s.status !== "completed" && (
                          <div className="mt-2.5 flex flex-wrap gap-2">
                            {s.status === "planned" && !waiting && <BigButton disabled={act.busy === s.id} onClick={() => step(job, s, "start")}><Play className="size-4" /> {tr("Start")}</BigButton>}
                            {s.status === "paused" && <BigButton disabled={act.busy === s.id} onClick={() => step(job, s, "resume")}><Play className="size-4" /> {tr("Go on")}</BigButton>}
                            {s.status === "active" && <BigButton onClick={() => setDoing({ what: "finish", stage: s, job })}><Square className="size-4" /> {tr("Finish")}</BigButton>}
                            {s.status === "active" && <BigButton variant="outline" onClick={() => setDoing({ what: "pause", stage: s, job })}><Pause className="size-4" /> {tr("Pause")}</BigButton>}
                            {["active", "paused"].includes(s.status) && can("inv", "manage") && <BigButton variant="outline" onClick={() => setDoing({ what: "material", stage: s, job })}><Droplets className="size-4" /> {tr("Material")}</BigButton>}
                            {can("hr", "create") && s.status !== "completed" && <BigButton variant="outline" aria-label={tr("Assign person")} tooltip={tr("Assign person")} onClick={() => setDoing({ what: "assign", stage: s, job })}><UserPlus className="size-4" /></BigButton>}
                            {mine && !can("hr", "create") && s.status === "active" && (
                              <BigButton variant="outline" disabled={act.busy === mine.id} onClick={() => act.run(mine.id, () => post(`/time-entries/${mine.id}/${mine.status === "ready" ? "start" : "stop"}`))}><AlarmClock className="size-4" /> {mine.status === "ready" ? tr("Start my time") : tr("Stop my time")}</BigButton>
                            )}
                          </div>
                        )}
                      </li>
                    );
                  })}
                </ol>
                {may && job.status === "active" && open.length === 0 && !job.floor && <BigButton className="mt-3 w-full" disabled={act.busy === job.id} onClick={() => act.run(job.id, () => post(`/jobs/${job.id}/complete`))}><ClipboardCheck className="size-4" /> {tr("Send to quality check")}</BigButton>}
              </Card>
            );
          })}
        </div>
      )}
      {doing && <DoingWindow doing={doing} close={(changed) => { setDoing(null); if (changed) { act.setErr(""); reload(); } }} />}
    </div>
  );
}

function DoingWindow({ doing: { what, stage, job }, close }: { doing: Doing; close: (changed: boolean) => void }) {
  const { tr, lang } = useAuth();
  const name = `${(lang === "km" && stage.name_km) || stage.name_en} · ${job.vehicle}`;
  if (what === "pause") {
    return (
      <Modal open onClose={() => close(false)} title={`${tr("Pause")} · ${name}`}>
        <CommandForm fields={[{ key: "reason", label: "Reason", required: true, wide: true }]} button="Pause" onCancel={() => close(false)} onDone={() => close(true)} submit={(b) => post(`/stages/${stage.id}/pause`, b)} />
      </Modal>
    );
  }
  if (what === "assign") {
    const fields = byHref("/hr/assignments")!.create!.fields.filter((f) => f.key !== "stage_id");
    return (
      <Modal open onClose={() => close(false)} title={`${tr("Assign person")} · ${name}`}>
        <CommandForm fields={fields} button="Assign" onCancel={() => close(false)} onDone={() => close(true)}
          submit={async (b) => { const a = await post<Row>("/assignments", { ...b, stage_id: stage.id, exclusive: Boolean(b.exclusive) }); return a.status === "planned" ? post(`/assignments/${a.id}/assign`) : a; }} />
      </Modal>
    );
  }
  return <Modal open onClose={() => close(false)} title={`${tr(what === "finish" ? "Finish" : "Material")} · ${name}`}>{what === "finish" ? <Finish stage={stage} close={close} /> : <Material stage={stage} close={close} />}</Modal>;
}

function Finish({ stage, close }: { stage: Row; close: (changed: boolean) => void }) {
  const { tr, lang } = useAuth();
  const [done, setDone] = useState<Record<string, boolean>>({});
  const act = useDo(() => undefined);
  const list: Row[] = stage.checklist ?? [];
  return (
    <div className="space-y-4">
      <ul className="space-y-2">
        {list.map((c) => (
          <li key={c.key}>
            <button type="button" role="checkbox" aria-checked={Boolean(done[c.key])} onClick={() => setDone({ ...done, [c.key]: !done[c.key] })}
              className={cn("flex min-h-[52px] w-full cursor-pointer items-center gap-3 rounded-xl border px-4 text-left text-sm font-medium khmer-safe", done[c.key] ? "border-success bg-success-soft text-success" : "border-border hover:bg-muted/40")}>
              <span className={cn("grid size-6 shrink-0 place-items-center rounded-md border-2 text-sm", done[c.key] ? "border-success" : "border-input")}>{done[c.key] ? "✓" : ""}</span>
              {(lang === "km" && c.label_km) || c.label}{c.mandatory && !done[c.key] && <span className="text-danger">*</span>}
            </button>
          </li>
        ))}
      </ul>
      <ErrorBox text={act.err} />
      <BigButton className="w-full" disabled={Boolean(act.busy) || list.some((c) => c.mandatory && !done[c.key])}
        onClick={async () => { if (await act.run("finish", () => post(`/stages/${stage.id}/complete`, { checklist: list.map((c) => ({ key: c.key, done: Boolean(done[c.key]) })) }))) close(true); }}>{tr("Finish")}</BigButton>
    </div>
  );
}

function Material({ stage, close }: { stage: Row; close: (changed: boolean) => void }) {
  const { tr } = useAuth();
  const { data, err, reload } = useLive(() => apiFetch<Row>(`/stages/${stage.id}`), 60);
  const [qty, setQty] = useState<Record<string, string>>({});
  const act = useDo(reload);
  if (!data) return <Loading err={err} />;
  const book = (id: string) => act.run(id, () => post("/movements/record", { product_id: id, stage_id: stage.id, quantity: qty[id], reason: "consumption" })).then((good) => good && setQty({ ...qty, [id]: "" }));
  return (
    <div className="space-y-4">
      {(data.materials ?? []).length === 0 && <Empty text="No material is planned for this stage" />}
      <ul className="space-y-3">
        {(data.materials ?? []).map((m: Row) => (
          <li key={m.product_id} className="rounded-xl border border-border p-3">
            <p className="text-sm font-medium khmer-safe">{m.label}</p>
            <p className="text-xs text-muted-foreground tabular-nums khmer-safe">{tr("Used")}: {plainNumber(m.actual)} / {tr("Expected")}: {plainNumber(m.expected)} {m.base_unit}</p>
            <div className="mt-2 flex items-center gap-2">
              <Input type="number" inputMode="decimal" min="0" step="0.001" aria-label={`${tr("Quantity")} ${m.label}`} className="h-12 w-32 text-lg" value={qty[m.product_id] ?? ""} onChange={(e) => setQty({ ...qty, [m.product_id]: e.target.value })} />
              <span className="text-sm text-muted-foreground">{m.base_unit}</span>
              {m.expected > m.actual && <Button variant="outline" className="h-12" onClick={() => setQty({ ...qty, [m.product_id]: String(m.expected - m.actual) })}>{plainNumber(m.expected - m.actual)}</Button>}
              <BigButton disabled={!Number(qty[m.product_id]) || Boolean(act.busy)} onClick={() => book(m.product_id)}>{tr("Book")}</BigButton>
            </div>
          </li>
        ))}
      </ul>
      <ErrorBox text={act.err} />
      <div className="flex justify-end"><Button variant="outline" onClick={() => close(true)}>{tr("Close")}</Button></div>
    </div>
  );
}
