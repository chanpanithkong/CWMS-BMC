"use client";

import React, { useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { Button, cn, Input } from "@/components/ui";
import { Loading, useLive } from "@/components/work/parts";
import { apiFetch } from "@/lib/api";
import { dayOf, formatTime } from "@/lib/i18n";
import type { Row } from "@/resources/types";

/** One day of all bays: work, the cleaning after it, and closures. */
export function BayTimeline() {
  const { tr, ts } = useAuth();
  const [day, setDay] = useState(dayOf());
  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <Button variant="outline" className="px-2.5" aria-label={tr("Day before")} onClick={() => setDay(move(day, -1))}><ChevronLeft className="size-4" /></Button>
        <Input type="date" aria-label={tr("Day")} className="w-40" value={day} onChange={(e) => e.target.value && setDay(e.target.value)} />
        <Button variant="outline" className="px-2.5" aria-label={tr("Next day")} onClick={() => setDay(move(day, 1))}><ChevronRight className="size-4" /></Button>
      </div>
      <Day key={day} day={day} />
      <div className="flex flex-wrap gap-4 text-xs text-muted-foreground khmer-safe">
        <Key className="bg-info" text={tr("Planned")} /><Key className="bg-success" text={tr("In work")} /><Key className="border border-border bg-muted" text={tr("Finished")} /><Key className="bg-warning" text={ts("held")} /><Key className="bg-muted-foreground/30" text={tr("Cleaning after it")} /><Key className="bg-danger" text={tr("Closed")} />
      </div>
    </div>
  );
}

function Day({ day }: { day: string }) {
  const { tr, ts, lang } = useAuth();
  const { data, err } = useLive(() => apiFetch<Row>(`/bays/schedule?day=${day}`), 30);
  if (!data) return <Loading err={err} />;
  if (!data.opens) return <p className="py-10 text-center text-sm text-muted-foreground khmer-safe">{tr("The branch is closed on this day")}</p>;
  const a = Date.parse(data.opens), b = Date.parse(data.closes);
  const x = (iso: string | number) => Math.min(100, Math.max(0, ((typeof iso === "number" ? iso : Date.parse(iso)) - a) / (b - a) * 100));
  const box = (from: string, to: string) => ({ left: `${x(from)}%`, width: `${Math.max(0, x(to) - x(from))}%` });
  const hours: number[] = [];
  for (let t = Math.ceil(a / 3600e3) * 3600e3; t < b; t += 3600e3) hours.push(t);
  const now = Date.now();
  return (
    <div className="overflow-x-auto">
      <div className="min-w-[760px]">
        <div className="relative ml-24 h-6 text-[11px] text-muted-foreground tabular-nums">{hours.map((t) => <span key={t} className="absolute" style={{ left: `${x(t)}%` }}>{formatTime(new Date(t).toISOString())}</span>)}</div>
        {data.bays.map((bay: Row) => (
          <div key={bay.id} className="flex border-t border-border">
            <div className="w-24 shrink-0 py-2 pr-2"><b className="text-sm">{bay.code}</b><span className="block truncate text-[11px] text-muted-foreground khmer-safe">{ts(bay.capability)}</span></div>
            <div className={cn("relative h-14 flex-1", !bay.active && "bg-danger-soft")}>
              {hours.map((t) => <span key={t} className="absolute inset-y-0 w-px bg-border/60" style={{ left: `${x(t)}%` }} />)}
              {bay.outages.map((o: Row) => <span key={o.id} data-tip={o.reason} className="absolute inset-y-1 overflow-hidden rounded bg-danger/25 px-1.5 py-1 text-[11px] text-danger" style={box(o.start_at, o.end_at)}>{o.reason}</span>)}
              {bay.allocations.map((c: Row) => (
                <React.Fragment key={c.id}>
                  <span className="absolute inset-y-2.5 rounded-r bg-muted-foreground/20" style={box(c.ends_at, c.blocked_until)} />
                  <span tabIndex={0} data-tip={`${formatTime(c.starts_at)}–${formatTime(c.ends_at)} · ${c.vehicle ?? ""} · ${c.doc_no ?? ""}`}
                    className={cn("absolute inset-y-1 overflow-hidden rounded border px-1.5 py-1 text-[11px] leading-tight", c.stage_status === "active" ? "border-success/50 bg-success-soft text-success" : c.stage_status === "completed" ? "border-border bg-muted text-muted-foreground" : c.status === "held" ? "border-warning/50 bg-warning-soft text-warning" : "border-info/40 bg-info-soft text-info")} style={box(c.starts_at, c.ends_at)}>
                    <b className="block truncate">{(c.vehicle ?? c.doc_no ?? "").split(" · ")[0]}</b><span className="block truncate khmer-safe">{(lang === "km" && c.service_km) || c.service || c.doc_no}</span>
                  </span>
                </React.Fragment>
              ))}
              {now > a && now < b && <span className="absolute inset-y-0 w-0.5 bg-primary" style={{ left: `${x(now)}%` }} />}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
function move(day: string, by: number) {
  const d = new Date(`${day}T12:00`);
  d.setDate(d.getDate() + by);
  return dayOf(d);
}

function Key({ className, text }: { className: string; text: string }) {
  return <span className="flex items-center gap-1.5"><span className={cn("size-2.5 rounded-sm", className)} />{text}</span>;
}
