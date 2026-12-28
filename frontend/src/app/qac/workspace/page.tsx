"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ClipboardCheck, HandCoins, KeyRound, ThumbsDown, ThumbsUp } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { ErrorBox, Label } from "@/components/records/form";
import { StatusBadge } from "@/components/records/value";
import { cn, Input, Modal, PageHeader, Select } from "@/components/ui";
import { BigButton, Empty, Loading, Panel, useDo, useLive } from "@/components/work/parts";
import { apiFetch, apiFetchPage, post } from "@/lib/api";
import { formatTime } from "@/lib/i18n";
import { HandoverExtra } from "@/resources/extras";
import type { Row } from "@/resources/types";

export default function CollectionDesk() {
  const { tr, can } = useAuth();
  const [checking, setChecking] = useState<Row | null>(null);
  const [collecting, setCollecting] = useState<Row | null>(null);
  const [fixing, setFixing] = useState<Row | null>(null);
  const { data, err, reload } = useLive(async () => {
    const [jobs, handovers, checks, reworks] = await Promise.all([
      apiFetchPage<Row>("/jobs?status=checking,rework,ready&sort=promised_at&page_size=100"),
      apiFetchPage<Row>("/handovers?status=draft,verified&page_size=100"),
      apiFetchPage<Row>("/checks?sort=-checked_at&page_size=100"),
      apiFetchPage<Row>("/reworks?status=open&page_size=100"),
    ]);
    const last: Record<string, Row> = {};
    for (const c of checks.data) last[c.job_id] ??= c;
    return { jobs: jobs.data, handovers: handovers.data, last, reworks: reworks.data };
  });
  const act = useDo(reload);
  const may = can("qac", "manage");
  const toCheck = data?.jobs.filter((j) => j.status !== "ready") ?? [];
  const ready = data?.jobs.filter((j) => j.status === "ready") ?? [];

  return (
    <div className="space-y-5">
      <PageHeader title="Collection desk" subtitle="Check the finished work, then give the vehicle to the right person" icon={HandCoins} />
      <ErrorBox text={act.err} />
      {!data ? <Loading err={err} /> : (
        <div className="grid items-start gap-4 lg:grid-cols-2">
          <Panel title="Quality check" count={toCheck.length}>
            {toCheck.length === 0 ? <Empty text="No finished work is waiting for its check" /> : (
              <ul className="space-y-2.5">
                {toCheck.map((j) => {
                  const c = data.last[j.id];
                  const fix = data.reworks.find((r) => r.check_id === c?.id);
                  return (
                    <li key={j.id} className="space-y-2 rounded-xl border border-border p-3">
                      <div className="flex items-start gap-3">
                        <div className="min-w-0 flex-1"><Link href={`/job/jobs?id=${j.id}`} className="block truncate text-sm font-semibold hover:underline">{j.vehicle_label}</Link><p className="font-mono text-xs text-muted-foreground">{j.doc_no}</p></div>
                        <span className={cn("text-sm tabular-nums", j.overdue && "font-semibold text-danger")}>{formatTime(j.promised_at)}</span>
                        <StatusBadge value={j.status} />
                      </div>
                      {c && <p className="flex items-center gap-2 text-xs text-muted-foreground khmer-safe">{tr("Last check")}: <StatusBadge value={c.status} /> {c.reviewer_label}</p>}
                      {may && (
                        <div className="flex flex-wrap gap-2">
                          {c?.status === "passed" && j.status === "checking" ? <BigButton disabled={act.busy === j.id} onClick={() => act.run(j.id, () => post(`/checks/${c.id}/approve`))}><ThumbsUp className="size-4" /> {tr("Approve")}</BigButton>
                            : c?.status === "failed" && !fix && j.status === "checking" ? <BigButton onClick={() => setFixing(c)}><ThumbsDown className="size-4" /> {tr("Order correction")}</BigButton> : null}
                          {fix && <BigButton variant="outline" disabled={act.busy === j.id} onClick={() => act.run(j.id, () => post(`/reworks/${fix.id}/close`))}>{tr("Close correction")}</BigButton>}
                          <BigButton variant={c && c.status === "passed" ? "outline" : "primary"} onClick={() => setChecking(j)}><ClipboardCheck className="size-4" /> {tr("Check")}</BigButton>
                        </div>
                      )}
                    </li>
                  );
                })}
              </ul>
            )}
          </Panel>
          <Panel title="Ready for collection" count={ready.length}>
            {ready.length === 0 ? <Empty text="No vehicle is ready now" /> : (
              <ul className="space-y-2.5">
                {ready.map((j) => {
                  const h = data.handovers.find((x) => x.job_id === j.id);
                  return (
                    <li key={j.id} className="flex flex-wrap items-center gap-3 rounded-xl border border-border p-3">
                      <div className="min-w-40 flex-1"><p className="text-sm font-semibold">{j.vehicle_label}</p><p className="text-xs text-muted-foreground khmer-safe">{[j.customer_label, j.doc_no].filter(Boolean).join(" · ")}</p></div>
                      {can("bil") && <Link href={`/bil/workspace?job=${j.id}`} className="inline-flex min-h-[48px] items-center rounded-lg border border-input bg-background px-4 text-sm font-medium shadow-sm hover:bg-accent khmer-safe">{tr("Bill")}</Link>}
                      {may && h && <BigButton onClick={() => setCollecting(h)}><KeyRound className="size-4" /> {tr("Collection")}</BigButton>}
                    </li>
                  );
                })}
              </ul>
            )}
          </Panel>
        </div>
      )}
      {checking && <Modal open onClose={() => setChecking(null)} title={`${tr("Quality check")} · ${checking.vehicle_label}`}><CheckForm job={checking} done={() => { setChecking(null); reload(); }} /></Modal>}
      {fixing && <Modal open onClose={() => setFixing(null)} title="Order correction"><FixForm check={fixing} done={() => { setFixing(null); reload(); }} /></Modal>}
      {collecting && <Modal open onClose={() => { setCollecting(null); reload(); }} title={`${tr("Collection")} · ${collecting.job_label}`}><Collect id={collecting.id} done={() => { setCollecting(null); reload(); }} /></Modal>}
    </div>
  );
}

function CheckForm({ job, done }: { job: Row; done: () => void }) {
  const { tr, lang } = useAuth();
  const [points, setPoints] = useState<Row[] | null>(null);
  const [answers, setAnswers] = useState<Record<string, { passed?: boolean; note?: string }>>({});
  const act = useDo(() => undefined);
  const { setErr } = act;
  useEffect(() => {
    apiFetch<Row[]>(`/checks/template/${job.id}`).then((p) => { setPoints(p); setAnswers(Object.fromEntries(p.map((x) => [x.key, { passed: x.last === true ? true : undefined }]))); }).catch((e) => setErr(e.message));
  }, [job.id, setErr]);
  if (!points) return <Loading err={act.err} />;
  const set = (k: string, v: object) => setAnswers({ ...answers, [k]: { ...answers[k], ...v } });
  const open = points.filter((p) => answers[p.key]?.passed === undefined);
  const save = async () => {
    const results = points.map((p) => ({ key: p.key, passed: Boolean(answers[p.key].passed), ...(answers[p.key].note ? { note: answers[p.key].note } : {}) }));
    if (await act.run("save", () => post("/checks/record", { job_id: job.id, results }))) done();
  };
  return (
    <div className="space-y-4">
      <ul className="space-y-2">
        {points.map((p) => {
          const a = answers[p.key] ?? {};
          return (
            <li key={p.key} className="rounded-xl border border-border p-3">
              <div className="flex items-center gap-3">
                <span className="min-w-0 flex-1 text-sm khmer-safe">{(lang === "km" && p.label_km) || p.label}</span>
                <button type="button" aria-label={`${tr("Good")}: ${p.label}`} aria-pressed={a.passed === true} onClick={() => set(p.key, { passed: true })} className={cn("grid size-12 cursor-pointer place-items-center rounded-lg border", a.passed === true ? "border-success bg-success text-white" : "border-border hover:bg-accent")}><ThumbsUp className="size-5" /></button>
                <button type="button" aria-label={`${tr("Not good")}: ${p.label}`} aria-pressed={a.passed === false} onClick={() => set(p.key, { passed: false })} className={cn("grid size-12 cursor-pointer place-items-center rounded-lg border", a.passed === false ? "border-danger bg-danger text-white" : "border-border hover:bg-accent")}><ThumbsDown className="size-5" /></button>
              </div>
              {a.passed === false && <Input className="mt-2" placeholder="What has to be better?" value={a.note ?? ""} onChange={(e) => set(p.key, { note: e.target.value })} />}
            </li>
          );
        })}
      </ul>
      <ErrorBox text={act.err} />
      <BigButton className="w-full" disabled={open.length > 0 || Boolean(act.busy)} onClick={save}>{open.length ? tr("{n} points are still open", { n: open.length }) : tr("Save check")}</BigButton>
    </div>
  );
}

function FixForm({ check, done }: { check: Row; done: () => void }) {
  const { tr, lang } = useAuth();
  const bad = (check.results ?? []).filter((r: Row) => !r.passed);
  const [reason, setReason] = useState(() => bad.map((r: Row) => r.note || (lang === "km" && r.label_km) || r.label).join(", "));
  const [minutes, setMinutes] = useState("15");
  const act = useDo(() => undefined);
  return (
    <div className="space-y-4">
      <Label field={{ label: "What has to be done again?", required: true }}><Input value={reason} onChange={(e) => setReason(e.target.value)} /></Label>
      <Label field={{ label: "Planned time (min)" }}><Input type="number" min="1" value={minutes} onChange={(e) => setMinutes(e.target.value)} /></Label>
      <ErrorBox text={act.err} />
      <BigButton className="w-full" disabled={reason.trim().length < 3 || Boolean(act.busy)} onClick={async () => { if (await act.run("fix", () => post("/reworks/open", { check_id: check.id, reason, minutes: Number(minutes) || 15 }))) done(); }}>{tr("Order correction")}</BigButton>
    </div>
  );
}

function Collect({ id, done }: { id: string; done: () => void }) {
  const { tr, ts } = useAuth();
  const [row, setRow] = useState<Row | null>(null);
  const [people, setPeople] = useState<Row[]>([]);
  const [who, setWho] = useState("");
  const [shown, setShown] = useState("");
  const [why, setWhy] = useState("");
  const load = async () => {
    const h = await apiFetch<Row>(`/handovers/${id}`);
    const list = await apiFetch<Row[]>(`/handovers/collectors/${h.job_id}`);
    setRow(h);
    setPeople(list);
    setWho((w) => w || h.custodian_id);
  };
  const act = useDo(() => { load().catch(() => undefined); });
  const { setErr } = act;
  useEffect(() => {
    load().catch((e) => setErr(e.message));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);
  if (!row) return <Loading err={act.err} />;
  const person = people.find((p) => p.id === who);
  return (
    <div className="space-y-5">
      <HandoverExtra row={row} />
      {row.status === "draft" ? (
        <div className="space-y-3">
          <Label field={{ label: "Who collects the vehicle?", required: true }}>
            <Select value={who} aria-label={tr("Who collects the vehicle?")} onChange={(e) => setWho(e.target.value)}>{people.map((p) => <option key={p.id} value={p.id} disabled={!p.valid}>{p.name} · {ts(p.authority)}{p.valid ? "" : ` (${tr("no right")})`}</option>)}</Select>
          </Label>
          <Label field={{ label: "What was shown?", required: true, help: "For example: ID card, collection ticket" }}><Input value={shown} onChange={(e) => setShown(e.target.value)} /></Label>
          <ErrorBox text={act.err} />
          <BigButton className="w-full" disabled={!person?.valid || !shown.trim() || Boolean(act.busy)} onClick={() => act.run("verify", () => post(`/handovers/${id}/verify`, { verification_ref: shown, custodian_id: who, collector_ref: person!.name }))}>{tr("This is the right person")}</BigButton>
        </div>
      ) : (
        <div className="space-y-3">
          <p className="text-sm khmer-safe">{tr("Collector")}: <b>{row.collector_ref}</b> · {row.verification_ref}{row.key ? <> · {tr("Tag")} <b className="font-mono">{row.key.tag ?? row.key}</b></> : null}</p>
          {row.payment_open && <Label field={{ label: "Reason without payment", help: "Only a branch manager can give the vehicle back without payment" }}><Input value={why} onChange={(e) => setWhy(e.target.value)} /></Label>}
          <ErrorBox text={act.err} />
          <BigButton className="w-full" disabled={Boolean(act.busy)} onClick={async () => { if (await act.run("release", () => post(`/handovers/${id}/release`, why ? { exception_reason: why } : {}))) done(); }}><KeyRound className="size-4" /> {tr("Give vehicle and key back")}</BigButton>
        </div>
      )}
    </div>
  );
}
