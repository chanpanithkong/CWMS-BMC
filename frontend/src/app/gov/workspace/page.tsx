"use client";

import React, { useEffect, useState } from "react";
import { FileBarChart, Play } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { ErrorBox, Label } from "@/components/records/form";
import { Card, cn, Input, PageHeader, Select } from "@/components/ui";
import { BigButton, Empty, Loading, Panel, useDo } from "@/components/work/parts";
import { apiFetch, post } from "@/lib/api";
import { dayOf } from "@/lib/i18n";
import { ReportExtra } from "@/resources/extras";
import type { Row } from "@/resources/types";

const back = (days: number) => { const d = new Date(); d.setDate(d.getDate() - days); return dayOf(d); };

export default function ReportCentre() {
  const { tr, lang, branches, activeBranchId, can } = useAuth();
  const km = lang === "km";
  const [list, setList] = useState<Row[] | null>(null);
  const [code, setCode] = useState("");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [branch, setBranch] = useState("");
  const [result, setResult] = useState<Row | null>(null);
  const act = useDo(() => undefined);
  const { setErr } = act;
  useEffect(() => { setFrom(back(29)); setTo(dayOf()); }, []);
  useEffect(() => {
    if (!can("gov", "manage")) { setList([]); return; }
    apiFetch<Row[]>("/reports/catalogue").then((r) => { setList(r); setCode((c) => c || r[0]?.code || ""); }).catch((e) => { setErr(e.message); setList([]); });
  }, [can, setErr]);
  useEffect(() => setBranch(activeBranchId), [activeBranchId]);
  const chosen = list?.find((r) => r.code === code);
  const run = () => act.run("run", async () => {
    setResult(null);
    const r = await post<Row>("/reports/run", { report_code: code, date_from: from || undefined, date_to: to || undefined, branch_id: branch || undefined });
    setResult(await apiFetch<Row>(`/reports/${r.id}`));
  });
  return (
    <div className="space-y-5">
      <PageHeader title="Reports" subtitle="Figures of your branches for any time, on the screen, as PDF or Excel" icon={FileBarChart} />
      {!list ? <Loading err={act.err} /> : list.length === 0 ? <Card className="p-6"><Empty text="There are no reports for your role" /></Card> : (
        <div className="grid items-start gap-4 xl:grid-cols-[19rem_1fr]">
          <Panel title="Choose a report">
            <div className="xl:hidden"><Select value={code} aria-label={tr("Choose a report")} onChange={(e) => { setCode(e.target.value); setResult(null); }}>{list.map((r) => <option key={r.code} value={r.code}>{(km && r.name_km) || r.name}</option>)}</Select></div>
            <ul className="hidden space-y-1 xl:block">{list.map((r) => <li key={r.code}><button type="button" aria-pressed={r.code === code} onClick={() => { setCode(r.code); setResult(null); }} className={cn("w-full cursor-pointer rounded-lg px-3 py-2 text-left text-sm khmer-safe", r.code === code ? "bg-accent font-medium text-accent-foreground" : "hover:bg-muted/60")}>{(km && r.name_km) || r.name}</button></li>)}</ul>
          </Panel>
          <div className="min-w-0 space-y-4">
            <Card className="space-y-4 p-4">
              {chosen && <p className="text-sm text-muted-foreground khmer-safe">{(km && chosen.about_km) || chosen.about}</p>}
              <div className="flex flex-wrap items-end gap-3">
                <div className="w-40"><Label field={{ label: "From" }}><Input type="date" aria-label={tr("From")} value={from} onChange={(e) => setFrom(e.target.value)} /></Label></div>
                <div className="w-40"><Label field={{ label: "To" }}><Input type="date" aria-label={tr("To")} value={to} onChange={(e) => setTo(e.target.value)} /></Label></div>
                {branches.length > 1 && <div className="w-52"><Label field={{ label: "Branch" }}><Select value={branch} aria-label={tr("Branch")} onChange={(e) => setBranch(e.target.value)}><option value="">{tr("All my branches")}</option>{branches.map((b) => <option key={b.id} value={b.id}>{b.code} · {km && b.name_km ? b.name_km : b.name_en}</option>)}</Select></Label></div>}
                <BigButton disabled={!code || Boolean(act.busy)} onClick={run}><Play className="size-4" /> {act.busy ? tr("One moment...") : tr("Run")}</BigButton>
              </div>
              <ErrorBox text={act.err} />
            </Card>
            {result && <Card className="space-y-4 p-4"><h2 className="font-semibold khmer-safe">{(km && result.name_km) || result.name}</h2><ReportExtra row={result} /></Card>}
          </div>
        </div>
      )}
    </div>
  );
}
