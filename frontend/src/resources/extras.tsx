"use client";
// Parts of a record window that only one kind of record has.
import React, { useEffect, useState } from "react";
import { Download, FileText, Printer } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { money, plainNumber, StatusBadge } from "@/components/records/value";
import { Button, cn } from "@/components/ui";
import { downloadFile, fetchFile, post } from "@/lib/api";
import { formatDateTime, formatDay, formatTime } from "@/lib/i18n";
import type { Row } from "@/resources/types";

export function Block({ title, children }: { title: string; children: React.ReactNode }) {
  const { tr } = useAuth();
  return (
    <section>
      <h4 className="mb-2 text-sm font-semibold khmer-safe">{tr(title)}</h4>
      {children}
    </section>
  );
}

export function Table({ head, rows, right = [] }: { head: string[]; rows: React.ReactNode[][]; right?: number[] }) {
  const { tr } = useAuth();
  if (rows.length === 0) return <p className="text-sm text-muted-foreground khmer-safe">{tr("Nothing yet")}</p>;
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead><tr className="border-b border-border text-xs text-muted-foreground khmer-safe">{head.map((h, i) => <th key={i} className={cn("px-2 py-1.5 font-semibold whitespace-nowrap", right.includes(i) && "text-right")}>{tr(h)}</th>)}</tr></thead>
        <tbody className="divide-y divide-border">{rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j} className={cn("px-2 py-2 khmer-safe", right.includes(j) && "text-right tabular-nums whitespace-nowrap")}>{c}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}

export function useWords() {
  const { lang, ts, tr } = useAuth();
  const km = lang === "km";
  return { km, ts, tr, lang, of: (r: Row, base: string) => (km && r[`${base}_km`]) || r[base] || "" };
}

export function VehiclesOf({ row }: { row: Row }) {
  const { ts } = useWords();
  return <Block title="Vehicles"><Table head={["Vehicle", "Size", "Right"]} rows={(row.vehicles ?? []).map((v: Row) => [v.label, ts(v.class_code), ts(v.authority)])} /></Block>;
}

export function PeopleOf({ row }: { row: Row }) {
  const { ts } = useWords();
  return <Block title="People"><Table head={["Name", "Phone", "Right"]} rows={(row.custodians ?? []).map((c: Row) => [c.name, c.phone ?? "–", ts(c.authority)])} /></Block>;
}

export function BookingPlan({ row }: { row: Row }) {
  const { of, lang } = useWords();
  const live = (row.allocations ?? []).filter((a: Row) => ["held", "confirmed"].includes(a.status));
  return <Block title="Reserved bays"><Table head={["Service", "Bay", "Starts", "Ends", "Status"]} rows={live.map((a: Row) => [of(a, "service_label"), a.bay_label, formatDateTime(a.starts_at, lang), formatTime(a.ends_at), <StatusBadge key="s" value={a.status} />])} /></Block>;
}

export function ConditionList({ map }: { map: Row }) {
  const { ts, tr } = useWords();
  const zones = Object.entries(map ?? {}).filter(([, m]) => (m as Row[]).length);
  if (!zones.length) return <p className="text-sm text-muted-foreground khmer-safe">{tr("No marks were found")}</p>;
  return (
    <ul className="grid gap-1.5 text-sm sm:grid-cols-2">
      {zones.map(([z, marks]) => (
        <li key={z} className="rounded-lg border border-border bg-muted/30 px-3 py-2 khmer-safe">
          <b className="font-medium">{ts(z)}</b>: {(marks as Row[]).map((m) => ts(m.kind) + (m.note ? ` (${m.note})` : "")).join(", ")}
        </li>
      ))}
    </ul>
  );
}

export function PhotoView({ url, label }: { url: string; label: string }) {
  const [src, setSrc] = useState("");
  useEffect(() => {
    let made = "";
    let current = true;
    fetchFile(url).then((b) => { if (current) { made = URL.createObjectURL(b); setSrc(made); } }).catch(() => undefined);
    return () => { current = false; if (made) URL.revokeObjectURL(made); };
  }, [url]);
  // eslint-disable-next-line @next/next/no-img-element
  return src ? <img src={src} alt={label} className="max-h-72 rounded-lg border border-border object-contain" /> : <div className="grid h-32 w-44 place-items-center rounded-lg border border-border bg-muted/40 text-xs text-muted-foreground">…</div>;
}

export function InspectionExtra({ row }: { row: Row }) {
  const { ts, lang } = useWords();
  return (
    <>
      <Block title="Condition of the vehicle"><ConditionList map={row.condition_map} /></Block>
      {(row.photos ?? []).some((p: Row) => p.url) && <Block title="Photos"><div className="flex flex-wrap gap-3">{row.photos.filter((p: Row) => p.url).map((p: Row) => <figure key={p.id}><PhotoView url={p.url} label={ts(p.zone)} /><figcaption className="mt-1 text-xs text-muted-foreground khmer-safe">{ts(p.zone)} · {formatDateTime(p.captured_at, lang)}</figcaption></figure>)}</div></Block>}
      <Block title="Estimates"><Table head={["Version", "Total", "Status"]} right={[1]} rows={(row.estimates ?? []).map((e: Row) => [e.revision, money(e.total, e.currency), <StatusBadge key="s" value={e.status} />])} /></Block>
    </>
  );
}

export function PhotoExtra({ row }: { row: Row }) {
  const { ts } = useWords();
  return row.url ? <PhotoView url={row.url} label={ts(row.zone)} /> : null;
}

export function MoneyLines({ row }: { row: Row }) {
  const { of, km, tr } = useWords();
  const name = (l: Row) => (l.description !== undefined ? of(l, "description") : (km && l.name_km) || l.name_en);
  return (
    <Block title="Services and prices">
      <Table head={["Service", "Price", "Discount", "Tax", "Total"]} right={[1, 2, 3, 4]}
        rows={[
          ...(row.lines ?? []).map((l: Row) => [name(l), money(l.gross, row.currency), money(l.discount, row.currency), money(l.tax, row.currency), money(Number(l.net) + Number(l.tax), row.currency)]),
          [<b key="t">{tr("Total")}</b>, money(row.gross ?? row.subtotal, row.currency), money(row.discount, row.currency), money(row.tax, row.currency), <b key="s">{money(row.total, row.currency)}</b>],
        ]} />
    </Block>
  );
}

export function InvoiceExtra({ row, reload }: { row: Row; reload: () => void }) {
  const { ts, tr } = useWords();
  const { can } = useAuth();
  const [err, setErr] = useState("");
  const print = async (locale: string) => {
    setErr("");
    try {
      const doc = await post<Row>("/documents/generate", { invoice_id: row.id, locale });
      await downloadFile(doc.url, `${row.doc_no}.pdf`);
      reload();
    } catch (e) { setErr((e as Error).message); }
  };
  return (
    <>
      <MoneyLines row={row} />
      <Block title="Payments"><Table head={["Number", "Kind", "Amount", "Counted for the bill", "Status"]} right={[2, 3]} rows={(row.payments ?? []).map((p: Row) => [p.doc_no, ts(p.method), money(p.amount, p.currency), money(p.applied, row.currency), <StatusBadge key="s" value={p.status} />])} /></Block>
      {["issued", "settled"].includes(row.status) && can("bil", "manage") && (
        <div className="flex flex-wrap items-center gap-2">
          <Printer className="size-4 text-muted-foreground" />
          {([["both", "Receipt in both languages"], ["km", "Khmer receipt"], ["en", "English receipt"]] as const).map(([l, label]) => <Button key={l} size="sm" variant="outline" onClick={() => print(l)}>{tr(label)}</Button>)}
        </div>
      )}
      {err && <p className="text-sm text-danger khmer-safe">{err}</p>}
    </>
  );
}

export function DocumentExtra({ row }: { row: Row }) {
  const { tr } = useWords();
  return <Button size="sm" variant="outline" onClick={() => downloadFile(row.url, `${row.invoice_label}-${row.copy_no}.pdf`)}><Download className="size-3.5" /> {tr("Download PDF")}</Button>;
}

export function StageTable({ stages }: { stages: Row[] }) {
  const { of, lang, tr } = useWords();
  return <Table head={["No.", "Service", "Planned", "Started", "Ended", "Status"]} rows={stages.map((s) => [s.sequence_no, of(s, "service_label"), tr("{n} min", { n: s.planned_min }), s.started_at ? formatDateTime(s.started_at, lang) : "–", s.ended_at ? formatTime(s.ended_at) : "–", <StatusBadge key="s" value={s.status} />])} />;
}

export function JobExtra({ row }: { row: Row }) {
  return <Block title="Stages"><StageTable stages={row.stages ?? []} /></Block>;
}

export function StageExtra({ row }: { row: Row }) {
  const { of, ts, tr, lang } = useWords();
  return (
    <>
      <Block title="Checklist">
        <ul className="space-y-1 text-sm">{(row.checklist ?? []).map((c: Row) => <li key={c.key} className="khmer-safe">{c.done ? "✓" : "○"} {of(c, "label")}{c.note ? ` – ${c.note}` : ""}</li>)}</ul>
      </Block>
      <Block title="Material"><Table head={["Product", "Expected", "Used", "Difference"]} right={[1, 2, 3]} rows={(row.materials ?? []).map((m: Row) => [m.label, `${plainNumber(m.expected)} ${m.base_unit}`, `${plainNumber(m.actual)} ${m.base_unit}`, plainNumber(m.variance)])} /></Block>
      <Block title="Times">
        <Table head={["What", "Time", "Reason"]} rows={(row.events ?? []).map((e: Row) => [ts(e.kind), formatDateTime(e.event_at, lang), e.reason ?? "–"])} />
        {row.active_min !== undefined && row.active_min !== null && <p className="mt-2 text-sm khmer-safe">{tr("Work")}: {tr("{n} min", { n: plainNumber(row.active_min) })} · {tr("Pause")}: {tr("{n} min", { n: plainNumber(row.paused_min) })}</p>}
      </Block>
    </>
  );
}

export function ChangeExtra({ row }: { row: Row }) {
  return row.estimate ? <MoneyLines row={row.estimate} /> : null;
}

export function CheckExtra({ row }: { row: Row }) {
  const { of, tr } = useWords();
  return (
    <Block title="Results">
      <ul className="space-y-1 text-sm">
        {(row.results ?? []).map((r: Row) => <li key={r.key} className={cn("khmer-safe", !r.passed && "text-danger")}>{r.passed ? "✓" : "✗"} {of(r, "label")}{r.note ? ` – ${r.note}` : ""}{!r.passed && <span className="text-xs"> ({tr("Not good")})</span>}</li>)}
      </ul>
    </Block>
  );
}

export function HandoverExtra({ row }: { row: Row }) {
  const { tr } = useWords();
  return (
    <>
      <Block title="Condition at arrival"><ConditionList map={row.condition_map} /></Block>
      {(row.belongings ?? []).length > 0 && <Block title="Belongings"><p className="text-sm khmer-safe">{row.belongings.join(", ")}</p></Block>}
      {row.payment_open && <p className="rounded-lg bg-warning-soft px-3 py-2 text-sm text-warning khmer-safe">{tr("The bill is not paid yet")}</p>}
    </>
  );
}

export function IncidentExtra({ row }: { row: Row }) {
  const { tr, lang } = useWords();
  const i = row.intake;
  if (!i) return null;
  return (
    <Block title="This zone at arrival">
      <ConditionList map={i.marks?.length ? { [row.zone]: i.marks } : {}} />
      <p className="mt-2 text-xs text-muted-foreground khmer-safe">{tr("Written down")}: {i.recorded_at ? formatDateTime(i.recorded_at, lang) : "–"} · {tr("Signed by")}: {i.acknowledged_by ?? i.exception_reason ?? "–"}</p>
    </Block>
  );
}

export function ShiftExtra({ row }: { row: Row }) {
  const { ts, tr } = useWords();
  const work = row.open_work ?? {};
  return (
    <>
      <Block title="Cash taken"><Table head={["Number", "Kind", "Amount", "Status"]} right={[2]} rows={(row.payments ?? []).map((p: Row) => [p.doc_no, ts(p.method), money(p.amount, p.currency), <StatusBadge key="s" value={p.status} />])} /></Block>
      {(work.keys ?? []).length > 0 && <Block title="Keys that are still here"><Table head={["Tag", "Holder"]} rows={work.keys.map((k: Row) => [k.tag, k.holder])} /></Block>}
      {(work.paused ?? []).length > 0 && <p className="text-sm text-warning khmer-safe">{tr("Paused stages")}: {work.paused.length}</p>}
    </>
  );
}

/** Rows of a report with the formats that the server names per column. */
export function ReportTable({ result }: { result: Row }) {
  const { km, ts, tr, lang } = useWords();
  const cell = (c: Row, v: unknown, row: Row): React.ReactNode => {
    if (v === null || v === undefined || v === "") return "–";
    switch (c.kind) {
      case "money": return money(v, row.currency);
      case "number": case "quantity": return plainNumber(v);
      case "percent": return `${plainNumber(v)}%`;
      case "date": return formatDay(String(v), lang, "full");
      case "datetime": return formatDateTime(String(v), lang);
      case "status": return <StatusBadge value={String(v)} />;
      case "zone": return ts(String(v));
      case "bool": return v ? "✓" : "–";
      default: return String(v);
    }
  };
  const cols: Row[] = result.columns ?? [];
  const right = cols.flatMap((c, i) => (["money", "number", "quantity", "percent"].includes(c.kind) ? [i] : []));
  const [all, setAll] = useState(false);
  const rows: Row[] = result.rows ?? [];
  return (
    <>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead><tr className="border-b border-border text-xs text-muted-foreground khmer-safe">{cols.map((c, i) => <th key={c.key} className={cn("px-2 py-2 font-semibold whitespace-nowrap", right.includes(i) && "text-right")}>{(km && c.km) || c.en}</th>)}</tr></thead>
          <tbody className="divide-y divide-border">
            {(all ? rows : rows.slice(0, 50)).map((r, i) => <tr key={i}>{cols.map((c, j) => <td key={c.key} className={cn("px-2 py-2 khmer-safe", right.includes(j) && "text-right tabular-nums whitespace-nowrap")}>{cell(c, r[c.key], r)}</td>)}</tr>)}
            {rows.length === 0 && <tr><td colSpan={cols.length} className="py-8 text-center text-muted-foreground khmer-safe">{tr("Nothing in this time")}</td></tr>}
          </tbody>
          {Object.entries((result.totals ?? {}) as Record<string, Row>).map(([cur, t]) => (
            <tfoot key={cur}><tr className="border-t-2 border-border font-semibold">{cols.map((c, j) => <td key={c.key} className={cn("px-2 py-2 khmer-safe", right.includes(j) && "text-right tabular-nums whitespace-nowrap")}>{j === 0 ? `${tr("Total")} ${["USD", "KHR"].includes(cur) ? cur : ""}` : t && typeof t === "object" && c.key in t ? cell(c, t[c.key], { currency: cur }) : ""}</td>)}</tr></tfoot>
          ))}
        </table>
      </div>
      {!all && rows.length > 50 && <Button size="sm" variant="outline" className="mt-3" onClick={() => setAll(true)}>{tr("Show all {n} rows", { n: rows.length })}</Button>}
    </>
  );
}

export function ReportExtra({ row }: { row: Row }) {
  const { tr } = useWords();
  const [err, setErr] = useState("");
  const get = (format: "pdf" | "xlsx") => {
    setErr("");
    post<Row>(`/reports/${row.id}/export`, { format }).then((r) => downloadFile(r.url, `${row.report_code}.${format}`)).catch((e) => setErr(e.message));
  };
  return (
    <>
      <div className="flex gap-2">
        <Button size="sm" variant="outline" onClick={() => get("xlsx")}><Download className="size-3.5" /> Excel</Button>
        <Button size="sm" variant="outline" onClick={() => get("pdf")}><FileText className="size-3.5" /> PDF</Button>
      </div>
      {err && <p className="text-sm text-danger khmer-safe">{err}</p>}
      {row.result ? <ReportTable result={row.result} /> : <p className="text-sm text-muted-foreground khmer-safe">{tr("Loading data...")}</p>}
    </>
  );
}
