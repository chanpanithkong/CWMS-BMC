"use client";

import React, { Suspense, useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Banknote, CreditCard, Landmark, QrCode, Receipt, Wallet } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { ErrorBox, Label } from "@/components/records/form";
import { money, StatusBadge } from "@/components/records/value";
import { Card, cn, Input, Modal, PageHeader, Select } from "@/components/ui";
import { BigButton, Empty, Loading, Panel, useDo, useLive } from "@/components/work/parts";
import { apiFetch, apiFetchPage, formatKHR, post } from "@/lib/api";
import { formatTime } from "@/lib/i18n";
import { InvoiceExtra } from "@/resources/extras";
import type { Row } from "@/resources/types";

export default function Page() {
  return <Suspense fallback={null}><Checkout /></Suspense>;
}

function Checkout() {
  const { tr, can, user } = useAuth();
  const router = useRouter();
  const chosen = useSearchParams().get("job");
  const [drawer, setDrawer] = useState(false);
  const { data, err, reload } = useLive(async () => {
    const [jobs, shifts] = await Promise.all([apiFetch<Row[]>("/invoices/billable"), can("pay") ? apiFetchPage<Row>("/shifts?status=open&page_size=100").catch(() => ({ data: [] as Row[] })) : Promise.resolve({ data: [] as Row[] })]);
    return { jobs, shift: shifts.data.find((s) => s.cashier_id === user?.id) ?? null };
  });
  const job = data?.jobs.find((j) => j.id === chosen);
  return (
    <div className="space-y-5">
      <PageHeader title="Checkout" subtitle="Bill, payment and receipt" icon={Receipt}
        action={can("pay", "manage") && data && <BigButton variant={data.shift ? "outline" : "primary"} onClick={() => setDrawer(true)}><Wallet className="size-4" /> {data.shift ? `${tr("Drawer")}: ${money(data.shift.expected)}` : tr("Open drawer")}</BigButton>} />
      {!data ? <Loading err={err} /> : (
        <div className="grid items-start gap-4 xl:grid-cols-[22rem_1fr]">
          <Panel title="To pay" count={data.jobs.filter((j) => j.invoice?.status !== "settled").length}>
            {data.jobs.length === 0 && <Empty text="Nothing has to be paid now" />}
            <ul className="space-y-2">
              {data.jobs.map((j) => (
                <li key={j.id}>
                  <button type="button" onClick={() => router.replace(`/bil/workspace?job=${j.id}`, { scroll: false })} className={cn("flex w-full cursor-pointer items-center gap-3 rounded-xl border p-3 text-left", j.id === chosen ? "border-primary bg-accent" : "border-border hover:bg-muted/40")}>
                    <span className="min-w-0 flex-1"><span className="block truncate text-sm font-medium">{j.vehicle_label}</span><span className="block text-xs text-muted-foreground khmer-safe">{j.customer_label} · {formatTime(j.promised_at)}</span></span>
                    <span className="text-right text-sm font-semibold tabular-nums">{j.invoice ? money(j.invoice.balance, j.invoice.currency) : ""}<span className="mt-1 block"><StatusBadge value={j.invoice?.status ?? j.status} /></span></span>
                  </button>
                </li>
              ))}
            </ul>
          </Panel>
          {job ? <Bill key={job.id} job={job} shift={data.shift} reload={reload} openDrawer={() => setDrawer(true)} /> : <Card className="grid min-h-60 place-items-center p-6 text-sm text-muted-foreground khmer-safe">{tr("Choose a vehicle from the list")}</Card>}
        </div>
      )}
      {drawer && data && <Modal open onClose={() => setDrawer(false)} title={data.shift ? "Close shift" : "Open drawer"}><Drawer shift={data.shift} done={() => { setDrawer(false); reload(); }} /></Modal>}
    </div>
  );
}

const WAYS = [["cash", Banknote], ["qr", QrCode], ["card", CreditCard], ["bank", Landmark]] as const;

function Bill({ job, shift, reload, openDrawer }: { job: Row; shift: Row | null; reload: () => void; openDrawer: () => void }) {
  const { tr, ts, can, exchangeRate } = useAuth();
  const [row, setRow] = useState<Row | null>(null);
  const [deposits, setDeposits] = useState<Row[]>([]);
  const [way, setWay] = useState<string>("cash");
  const [currency, setCurrency] = useState("USD");
  const [amount, setAmount] = useState("");
  const [ref, setRef] = useState("");
  const [err, setErr] = useState("");
  const invoiceId = job.invoice?.id;
  const load = useCallback(async () => {
    if (!invoiceId) return;
    const i = await apiFetch<Row>(`/invoices/${invoiceId}`);
    setRow(i);
    setDeposits((await apiFetchPage<Row>(`/payments?status=verified&page_size=100`).catch(() => ({ data: [] as Row[] }))).data.filter((p) => p.booking_id && !p.invoice_id));
  }, [invoiceId]);
  useEffect(() => { load().catch((e) => setErr(e.message)); }, [load]);
  const act = useDo(() => { load().catch(() => undefined); reload(); });

  if (!invoiceId) {
    return <Card className="space-y-4 p-6 text-center"><p className="text-sm khmer-safe">{job.vehicle_label} · {job.doc_no}</p><ErrorBox text={act.err} />
      {can("bil", "create") ? <BigButton disabled={Boolean(act.busy)} onClick={() => act.run("bill", async () => { const i = await post<Row>("/invoices", { job_id: job.id }); await post(`/invoices/${i.id}/issue`); })}>{tr("Make the bill")}</BigButton> : <p className="text-sm text-muted-foreground khmer-safe">{tr("The cashier has not made the bill yet")}</p>}</Card>;
  }
  if (!row) return <Card className="p-4"><Loading err={err} /></Card>;
  const due = Number(row.balance);
  const riel = Math.ceil((due * exchangeRate) / 100) * 100;
  const pay = () => act.run("pay", async () => {
    const p = await post<Row>("/payments", { invoice_id: row.id, method: way, currency, amount, ...(way === "cash" ? {} : { reference: ref }) });
    await post(`/payments/${p.id}/submit`);
    if (way === "cash") {
      const v = await apiFetch<Row>(`/payments/${p.id}`);
      if (v.status === "submitted") await post(`/payments/${p.id}/verify`, { confirmation: "Counted" });
      if ((await apiFetch<Row>(`/payments/${p.id}`)).status === "verified") await post(`/payments/${p.id}/apply`, {});
    }
    setAmount("");
    setRef("");
  });
  const waiting = (row.payments ?? []).filter((p: Row) => ["submitted", "uncertain", "verified"].includes(p.status));

  return (
    <div className="space-y-4">
      <Card className="space-y-5 p-5">
        <div className="flex flex-wrap items-center gap-3"><b>{job.vehicle_label}</b><span className="font-mono text-xs text-muted-foreground">{row.doc_no ?? tr("Draft")}</span><StatusBadge value={row.status} />
          <div className="ml-auto text-right"><p className="text-xs text-muted-foreground khmer-safe">{tr("Still open")}</p><p className="text-2xl font-bold tabular-nums">{money(due, row.currency)}</p>{row.currency === "USD" && due > 0 && <p className="text-xs text-muted-foreground tabular-nums">{formatKHR(due, exchangeRate)}</p>}</div></div>
        <ErrorBox text={act.err} />
        {row.status === "draft" && can("bil", "manage") && <BigButton disabled={Boolean(act.busy)} onClick={() => act.run("issue", () => post(`/invoices/${row.id}/issue`))}>{tr("Issue")}</BigButton>}
        {row.status === "issued" && due > 0 && can("pay", "create") && (
          <div className="space-y-4 rounded-xl border border-border bg-muted/20 p-4">
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">{WAYS.map(([w, I]) => <button key={w} type="button" aria-pressed={way === w} onClick={() => { setWay(w); if (w !== "cash") setCurrency(row.currency); }} className={cn("flex min-h-14 cursor-pointer items-center justify-center gap-2 rounded-xl border text-sm font-medium khmer-safe", way === w ? "border-primary bg-primary text-primary-foreground" : "border-border bg-card hover:bg-accent")}><I className="size-5" /> {ts(w)}</button>)}</div>
            {way === "cash" && !shift ? <div className="flex flex-wrap items-center gap-3"><p className="text-sm text-warning khmer-safe">{tr("Open your drawer before you take cash")}</p><BigButton variant="outline" onClick={openDrawer}>{tr("Open drawer")}</BigButton></div> : (
              <div className={cn("grid items-end gap-3 sm:grid-cols-2", way === "cash" ? "lg:grid-cols-[7rem_minmax(14rem,1fr)_auto]" : "lg:grid-cols-2")}>
                <Label field={{ label: "Currency" }}><Select value={currency} aria-label={tr("Currency")} onChange={(e) => { setCurrency(e.target.value); setAmount(""); }}><option value="USD">USD</option><option value="KHR">KHR</option></Select></Label>
                <Label field={{ label: "Amount" }}><div className="flex gap-2"><Input type="number" min="0" step={currency === "KHR" ? "100" : "0.01"} inputMode="decimal" aria-label={tr("Amount")} className="h-12 text-lg tabular-nums" value={amount} onChange={(e) => setAmount(e.target.value)} /><BigButton variant="outline" className="shrink-0" onClick={() => setAmount(currency === "KHR" ? String(riel) : due.toFixed(2))}>{tr("All")}</BigButton></div></Label>
                {way !== "cash" ? <Label field={{ label: "Number of the transfer" }}><Input className="h-12" value={ref} aria-label={tr("Number of the transfer")} onChange={(e) => setRef(e.target.value)} /></Label> : null}
                <BigButton disabled={!Number(amount) || (way !== "cash" && !ref.trim()) || Boolean(act.busy)} onClick={pay}>{way === "cash" ? tr("Take cash") : tr("Record payment")}</BigButton>
              </div>
            )}
            {deposits.length > 0 && <div className="flex flex-wrap items-center gap-2 text-sm khmer-safe">{tr("Deposits that can be used")}: {deposits.filter((d) => d.customer_id === undefined || d.customer_id === row.customer_id).map((d) => <BigButton key={d.id} variant="outline" disabled={Boolean(act.busy)} onClick={() => act.run(d.id, () => post(`/payments/${d.id}/apply`, { invoice_id: row.id }))}>{money(d.amount, d.currency)} · {d.booking_label}</BigButton>)}</div>}
          </div>
        )}
        {waiting.map((p: Row) => (
          <div key={p.id} className="flex flex-wrap items-center gap-3 rounded-xl border border-warning/40 bg-warning-soft/40 p-3 text-sm">
            <span className="flex-1 khmer-safe">{ts(p.method)} {money(p.amount, p.currency)} · {p.reference}</span><StatusBadge value={p.status} />
            {p.status === "verified" ? can("pay", "manage") && <BigButton disabled={Boolean(act.busy)} onClick={() => act.run(p.id, () => post(`/payments/${p.id}/apply`, { invoice_id: row.id }))}>{tr("Use for bill")}</BigButton> : <span className="text-xs text-muted-foreground khmer-safe">{tr("Waits for the bank or for a manager")}</span>}
          </div>
        ))}
      </Card>
      <Card className="space-y-5 p-5"><InvoiceExtra row={row} reload={() => { load().catch(() => undefined); }} /></Card>
    </div>
  );
}

function Drawer({ shift, done }: { shift: Row | null; done: () => void }) {
  const { tr, branches, activeBranchId } = useAuth();
  const [terminals, setTerminals] = useState<Row[]>([]);
  const [terminal, setTerminal] = useState("");
  const [usd, setUsd] = useState("");
  const [khr, setKhr] = useState("0");
  const [why, setWhy] = useState("");
  const act = useDo(() => undefined);
  const branch = activeBranchId || branches[0]?.id;
  const { setErr } = act;
  useEffect(() => {
    if (shift || !branch) return;
    apiFetch<Row[]>(`/terminals/options/${branch}`).then((t) => { setTerminals(t); setTerminal(t[0]?.id ?? ""); }).catch((e) => setErr(e.message));
  }, [shift, branch, setErr]);
  const go = async () => {
    const good = await act.run("go", () => shift ? post(`/shifts/${shift.id}/close`, { counted: usd || "0", counted_khr: khr || "0", ...(why ? { variance_reason: why } : {}) }) : post("/shifts/open", { terminal_id: terminal, opening: usd || "0", opening_khr: khr || "0" }));
    if (good) done();
  };
  return (
    <div className="space-y-4">
      {shift ? <p className="text-sm khmer-safe">{tr("Count the drawer first. A difference needs a reason.")}</p>
        : terminals.length === 0 ? <p className="text-sm text-warning khmer-safe">{tr("No paired device in this branch. An administrator pairs it under Devices.")}</p>
        : <Label field={{ label: "Device", required: true }}><Select value={terminal} aria-label={tr("Device")} onChange={(e) => setTerminal(e.target.value)}>{terminals.map((t) => <option key={t.id} value={t.id}>{t.device_ref}</option>)}</Select></Label>}
      <div className="grid gap-3 sm:grid-cols-2">
        <Label field={{ label: shift ? "Counted dollars" : "Start money in dollars", required: true }}><Input type="number" min="0" step="0.01" className="h-12 text-lg" aria-label={tr(shift ? "Counted dollars" : "Start money in dollars")} value={usd} onChange={(e) => setUsd(e.target.value)} /></Label>
        <Label field={{ label: shift ? "Counted riel" : "Start money in riel" }}><Input type="number" min="0" step="100" className="h-12 text-lg" aria-label={tr(shift ? "Counted riel" : "Start money in riel")} value={khr} onChange={(e) => setKhr(e.target.value)} /></Label>
      </div>
      {shift && <Label field={{ label: "Reason of the difference" }}><Input value={why} onChange={(e) => setWhy(e.target.value)} /></Label>}
      <ErrorBox text={act.err} />
      <BigButton className="w-full" disabled={usd === "" || (!shift && !terminal) || Boolean(act.busy)} onClick={go}>{shift ? tr("Close shift") : tr("Open drawer")}</BigButton>
    </div>
  );
}
