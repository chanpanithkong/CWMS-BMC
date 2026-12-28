"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { ErrorBox } from "@/components/records/form";
import { useAuth } from "@/components/auth-provider";
import { Button, Card, cn } from "@/components/ui";
import { dayOf } from "@/lib/i18n";
import type { Row } from "@/resources/types";

/** Reads now, again every few seconds while the page is visible, and when `reload` is called. */
export function useLive<T>(read: () => Promise<T>, seconds = 20) {
  const { activeBranchId } = useAuth();
  const [data, setData] = useState<T | null>(null);
  const [err, setErr] = useState("");
  const reader = useRef(read);
  reader.current = read;
  const turn = useRef(0);
  const reload = useCallback(async () => {
    const mine = ++turn.current;
    try {
      const d = await reader.current();
      if (mine === turn.current) { setData(d); setErr(""); }
    } catch (e) {
      if (mine === turn.current) setErr((e as Error).message);
    }
  }, []);
  useEffect(() => {
    reload();
    const t = setInterval(() => { if (!document.hidden) reload(); }, seconds * 1000);
    return () => clearInterval(t);
  }, [reload, seconds, activeBranchId]);
  return { data, err, reload };
}

/** A command with one touch. What the server refuses is shown in `err`. */
export function useDo(after: () => void) {
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");
  const run = async (name: string, work: () => Promise<unknown>) => {
    if (busy) return false;
    setBusy(name);
    setErr("");
    try {
      await work();
      return true;
    } catch (e) {
      setErr((e as Error).message);
      return false;
    } finally {
      setBusy("");
      after();
    }
  };
  return { busy, err, setErr, run };
}

/** Buttons on the floor are at least 48 px high, so that they can be hit with wet hands or gloves. */
export function BigButton({ className, ...props }: React.ComponentProps<typeof Button>) {
  return <Button size="lg" className={cn("px-4", className)} {...props} />;
}

export function Panel({ title, count, actions, children, className }: { title: string; count?: number; actions?: React.ReactNode; children: React.ReactNode; className?: string }) {
  const { tr } = useAuth();
  return (
    <Card className={cn("flex flex-col p-4", className)}>
      <div className="mb-3 flex flex-wrap items-center gap-2">
        <h2 className="text-[15px] font-semibold khmer-safe">{tr(title)}</h2>
        {count !== undefined && <span className="rounded-full bg-secondary px-2 py-0.5 text-xs font-semibold tabular-nums">{count}</span>}
        <div className="ml-auto flex flex-wrap gap-2">{actions}</div>
      </div>
      {children}
    </Card>
  );
}

export function Empty({ text }: { text: string }) {
  const { tr } = useAuth();
  return <p className="rounded-lg border border-dashed border-border px-3 py-8 text-center text-sm text-muted-foreground khmer-safe">{tr(text)}</p>;
}

export function Loading({ err }: { err?: string }) {
  const { tr } = useAuth();
  return err ? <ErrorBox text={err} /> : <p className="py-10 text-center text-sm text-muted-foreground khmer-safe">{tr("Loading data...")}</p>;
}

export function serviceNames(row: Row, km: boolean): string {
  return (row.scope?.items ?? []).map((i: Row) => (km && i.name_km) || i.name_en).join(" + ");
}

/** The day that lies `days` before today. */
export function daysAgo(days: number): string {
  const d = new Date();
  d.setDate(d.getDate() - days);
  return dayOf(d);
}
