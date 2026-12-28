"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { CalendarPlus, CarFront, ClipboardList, DoorOpen, MonitorUp, Volume2 } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { ErrorBox, type Item, ItemsInput, Label } from "@/components/records/form";
import { money, StatusBadge } from "@/components/records/value";
import { Button, cn, Input, Modal, PageHeader, Select } from "@/components/ui";
import { BigButton, Empty, Loading, Panel, serviceNames, useDo, useLive } from "@/components/work/parts";
import { type Party, PartyPicker } from "@/components/work/party";
import { apiFetchPage, post } from "@/lib/api";
import { dayOf, formatDateTime, formatTime } from "@/lib/i18n";
import type { Row } from "@/resources/types";

export default function ArrivalDesk() {
  const { tr, can, lang, branches, activeBranchId } = useAuth();
  const km = lang === "km";
  const [form, setForm] = useState<"walkin" | "booking" | null>(null);
  const { data, err, reload } = useLive(async () => {
    const today = dayOf();
    const [bookings, tickets] = await Promise.all([
      apiFetchPage<Row>(`/bookings?status=held,confirmed&date_from=${today}&date_to=${today}&sort=requested_at&page_size=100`),
      apiFetchPage<Row>(`/tickets?status=waiting,called&date_from=${today}&sort=arrival_at&page_size=100`),
    ]);
    return { bookings: bookings.data, tickets: tickets.data };
  });
  const act = useDo(reload);
  const mayAct = can("bkg", "manage");
  const code = (branches.find((b) => b.id === activeBranchId) ?? branches[0])?.code;

  return (
    <div className="space-y-5">
      <PageHeader title="Arrival desk" subtitle="Today's bookings, the queue and walk-in customers" icon={DoorOpen}
        action={
          <>
            {code && <Link href={`/p/queue/${code}`} target="_blank" className="inline-flex h-9 items-center gap-2 rounded-lg border border-input bg-background px-3.5 text-sm font-medium shadow-sm hover:bg-accent khmer-safe"><MonitorUp className="size-4" /> {tr("Queue screen")}</Link>}
            {can("bkg", "create") && <Button variant="outline" onClick={() => setForm("booking")}><CalendarPlus className="size-4" /> {tr("New booking")}</Button>}
            {mayAct && can("crm", "manage") && <Button onClick={() => setForm("walkin")}><CarFront className="size-4" /> {tr("Walk-in")}</Button>}
          </>
        } />
      <ErrorBox text={act.err} />
      {!data ? <Loading err={err} /> : (
        <div className="grid gap-4 lg:grid-cols-2">
          <Panel title="Queue" count={data.tickets.length}>
            {data.tickets.length === 0 ? <Empty text="Nobody is waiting" /> : (
              <ul className="space-y-2.5">
                {data.tickets.map((t) => (
                  <li key={t.id} className="flex flex-wrap items-center gap-3 rounded-xl border border-border p-3">
                    <span className="grid h-12 min-w-14 place-items-center rounded-lg bg-accent px-2 text-lg font-bold text-primary tabular-nums">{t.token}</span>
                    <div className="min-w-40 flex-1 text-sm">
                      <p className="font-medium">{t.vehicle_label}</p>
                      <p className="text-xs text-muted-foreground khmer-safe">{t.customer_label} · {formatTime(t.arrival_at)}{t.booking_label ? ` · ${t.booking_label}` : ""}</p>
                      {t.priority_reason && <p className="text-xs text-warning khmer-safe">{t.priority_reason}</p>}
                    </div>
                    <StatusBadge value={t.status} />
                    <div className="flex gap-2">
                      {mayAct && <BigButton variant="outline" disabled={act.busy === t.id} onClick={() => act.run(t.id, () => post(`/tickets/${t.id}/call`, {}))}><Volume2 className="size-4" /> {tr("Call")}</BigButton>}
                      {can("int", "manage") && <Link href={`/int/workspace?ticket=${t.id}`} className="inline-flex min-h-[48px] items-center gap-2 rounded-lg bg-primary px-4 text-sm font-medium text-primary-foreground hover:bg-primary/90 khmer-safe"><ClipboardList className="size-4" /> {tr("Intake")}</Link>}
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </Panel>
          <Panel title="Bookings today" count={data.bookings.length}>
            {data.bookings.length === 0 ? <Empty text="No more bookings for today" /> : (
              <ul className="space-y-2.5">
                {data.bookings.map((b) => (
                  <li key={b.id} className="flex flex-wrap items-center gap-3 rounded-xl border border-border p-3">
                    <span className="min-w-14 text-lg font-bold tabular-nums">{formatTime(b.requested_at)}</span>
                    <div className="min-w-40 flex-1 text-sm">
                      <Link href={`/bkg/bookings?id=${b.id}`} className="font-medium hover:underline">{b.vehicle_label}</Link>
                      <p className="text-xs text-muted-foreground khmer-safe">{b.customer_label} · {serviceNames(b, km)}</p>
                    </div>
                    <StatusBadge value={b.status} />
                    {mayAct && b.status === "confirmed" && <BigButton disabled={act.busy === b.id} onClick={() => act.run(b.id, () => post("/tickets/register", { booking_id: b.id }))}>{tr("Arrived")}</BigButton>}
                    {mayAct && b.status === "held" && <BigButton variant="outline" disabled={act.busy === b.id} onClick={() => act.run(b.id, () => post(`/bookings/${b.id}/confirm`))}>{tr("Confirm")}</BigButton>}
                  </li>
                ))}
              </ul>
            )}
          </Panel>
        </div>
      )}
      <Modal open={form === "walkin"} onClose={() => setForm(null)} title="Walk-in"><WalkIn onDone={() => { setForm(null); reload(); }} /></Modal>
      <Modal open={form === "booking"} onClose={() => setForm(null)} title="New booking" maxWidth="max-w-4xl"><NewBooking onDone={() => { setForm(null); reload(); }} /></Modal>
    </div>
  );
}

function useBranchChoice() {
  const { branches, activeBranchId } = useAuth();
  const [branch, setBranch] = useState(activeBranchId || branches[0]?.id || "");
  return { branch, setBranch, field: branches.length > 1 ? <BranchField value={branch} onChange={setBranch} /> : null };
}

function BranchField({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  const { tr, branches, lang } = useAuth();
  return (
    <Label field={{ label: "Branch" }}>
      <Select value={value} aria-label={tr("Branch")} onChange={(e) => onChange(e.target.value)}>
        {branches.map((b) => <option key={b.id} value={b.id}>{b.code} · {lang === "km" && b.name_km ? b.name_km : b.name_en}</option>)}
      </Select>
    </Label>
  );
}

function WalkIn({ onDone }: { onDone: () => void }) {
  const { tr } = useAuth();
  const [party, setParty] = useState<Party>({ customer: null, vehicle: null });
  const [priority, setPriority] = useState("");
  const { branch, field } = useBranchChoice();
  const act = useDo(() => undefined);
  const save = async () => {
    const good = await act.run("save", () => post("/tickets/register", { customer_id: party.customer!.id, vehicle_id: party.vehicle!.id, branch_id: branch || undefined, ...(priority ? { priority_reason: priority } : {}) }));
    if (good) onDone();
  };
  return (
    <div className="space-y-4">
      {field}
      <PartyPicker value={party} onChange={setParty} />
      <Label field={{ label: "Goes first because", help: "Empty = normal order" }}><Input value={priority} onChange={(e) => setPriority(e.target.value)} /></Label>
      <ErrorBox text={act.err} />
      <div className="flex justify-end"><BigButton disabled={!party.customer || !party.vehicle || Boolean(act.busy)} onClick={save}>{tr("Give a queue number")}</BigButton></div>
    </div>
  );
}

function NewBooking({ onDone }: { onDone: () => void }) {
  const { tr, ts, can, lang } = useAuth();
  const [party, setParty] = useState<Party>({ customer: null, vehicle: null });
  const [items, setItems] = useState<Item[]>([]);
  const [day, setDay] = useState(dayOf());
  const [channel, setChannel] = useState("phone");
  const [slots, setSlots] = useState<Row[] | null>(null);
  const [slot, setSlot] = useState<Row | null>(null);
  const [quote, setQuote] = useState<Row | null>(null);
  const { branch, field } = useBranchChoice();
  const act = useDo(() => undefined);
  const size = party.vehicle?.class_code;
  const wanted = JSON.stringify(items);
  const { setErr } = act;

  useEffect(() => {
    setSlots(null);
    setSlot(null);
    setQuote(null);
    if (!size || wanted === "[]" || !day) return;
    let current = true;
    const body = { branch_id: branch || undefined, class_code: size, items: JSON.parse(wanted) };
    post<Row[]>("/bookings/availability", { ...body, day, after: new Date().toISOString() }).then((r) => { if (current) { setSlots(r); setErr(""); } }).catch((e) => { if (current) { setSlots([]); setErr(e.message); } });
    if (can("cat")) post<Row>("/rates/quote", body).then((q) => current && setQuote(q)).catch(() => undefined);
    return () => { current = false; };
  }, [size, wanted, day, branch, can, setErr]);

  const save = async () => {
    const good = await act.run("save", async () => {
      const b = await post<Row>("/bookings", { customer_id: party.customer!.id, vehicle_id: party.vehicle!.id, branch_id: branch || undefined, requested_at: slot!.starts_at, channel, items });
      if (b.status === "held") await post(`/bookings/${b.id}/confirm`);
    });
    if (good) onDone();
  };
  return (
    <div className="space-y-5">
      {field}
      <PartyPicker value={party} onChange={setParty} />
      <Label field={{ label: "Services", required: true }}><ItemsInput value={items} onChange={setItems} /></Label>
      <div className="grid gap-4 sm:grid-cols-2">
        <Label field={{ label: "Day", required: true }}><Input type="date" min={dayOf()} value={day} aria-label={tr("Day")} onChange={(e) => setDay(e.target.value)} /></Label>
        <Label field={{ label: "Channel" }}>
          <Select value={channel} aria-label={tr("Channel")} onChange={(e) => setChannel(e.target.value)}>{["phone", "counter", "online", "chat"].map((c) => <option key={c} value={c}>{ts(c)}</option>)}</Select>
        </Label>
      </div>
      <Label field={{ label: "Free times", required: true }}>
        {!size || items.length === 0 ? <p className="text-sm text-muted-foreground khmer-safe">{tr("Choose the vehicle and the services first")}</p>
          : slots === null ? <p className="text-sm text-muted-foreground khmer-safe">{tr("Searching...")}</p>
          : slots.length === 0 ? <p className="text-sm text-warning khmer-safe">{tr("No free time on this day. Try another day or the waiting list.")}</p>
          : <div className="flex max-h-40 flex-wrap gap-2 overflow-y-auto">{slots.map((s) => (
              <button key={s.starts_at} type="button" aria-pressed={slot?.starts_at === s.starts_at} onClick={() => setSlot(s)}
                className={cn("h-11 min-w-16 cursor-pointer rounded-lg border px-3 text-sm font-medium tabular-nums", slot?.starts_at === s.starts_at ? "border-primary bg-primary text-primary-foreground" : "border-border bg-card hover:bg-accent")}>{formatTime(s.starts_at)}</button>
            ))}</div>}
      </Label>
      <ErrorBox text={act.err} />
      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4">
        <p className="text-sm khmer-safe">
          {quote && <>{tr("Total")}: <b className="tabular-nums">{money(quote.total, quote.currency)}</b></>}
          {slot && <> · {tr("Ready at")} <b className="tabular-nums">{formatDateTime(slot.promised_at, lang)}</b></>}
        </p>
        <BigButton disabled={!party.customer || !slot || Boolean(act.busy)} onClick={save}>{tr("Confirm booking")}</BigButton>
      </div>
    </div>
  );
}
