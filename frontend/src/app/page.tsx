"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Activity, Banknote, Boxes, CalendarCheck, CarFront, CircleCheck, CircleHelp, FileClock, ListChecks, ReceiptText, Ticket, Users } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { type Period, type PeriodReport, PerformanceCard, PeriodSwitch } from "@/components/performance-card";
import { ErrorBox } from "@/components/records/form";
import { DashboardSkeleton } from "@/components/skeletons";
import { apiFetch, formatKHR, formatUSD } from "@/lib/api";
import { formatDateTime } from "@/lib/i18n";
import { NAV_GROUPS } from "@/lib/nav";
import { Card, PageHeader, StatCard } from "@/components/ui";

interface Kpi {
  key: string;
  label: string;
  value: number;
  format: "number" | "money";
  href: string;
  tone: "blue" | "green" | "amber" | "red";
}

interface Summary {
  kpis: Kpi[];
  performance: PeriodReport;
  tasks: { id: string; title: string; kind: string; href?: string; branch: string; created_at: string }[];
  recent_activity: { action: string; entity_type: string; entity_id: string; created_at: string }[];
}

const TONE = { blue: "info", green: "success", amber: "warning", red: "danger" } as const;
const ICON: Record<string, typeof Users> = {
  my_stages: ListChecks, my_done: CircleCheck, bookings_today: CalendarCheck, waiting: Ticket, in_work: CarFront, ready: CircleCheck,
  sales_today: Banknote, open_bills: ReceiptText, uncertain: CircleHelp, low_stock: Boxes, active_users: Users,
};

export default function DashboardPage() {
  const { can, lang, t, tr, ts, exchangeRate, activeBranchId } = useAuth();
  const router = useRouter();
  const allowed = can("dashboard");
  const [data, setData] = useState<Summary | null>(null);
  const [period, setPeriod] = useState<Period>("30d");
  const [err, setErr] = useState("");

  // Everybody arrives here after signing in; a role without the dashboard goes on to its first own page.
  useEffect(() => {
    if (allowed) return;
    const first = NAV_GROUPS.flatMap((g) => g.items).find((i) => can(i.module));
    router.replace(first?.href ?? "/account");
  }, [allowed, can, router]);

  useEffect(() => {
    if (!allowed) return;
    let current = true; // a slow answer for an earlier period must not replace a newer one
    apiFetch<Summary>(`/dashboard/summary?period=${period}`)
      .then((d) => {
        if (!current) return;
        setData(d);
        setErr("");
      })
      .catch((e) => current && setErr(e.message));
    return () => {
      current = false;
    };
  }, [allowed, period, activeBranchId]);

  if (!allowed) return null;
  if (data === null && !err) return <DashboardSkeleton />;
  const sells = data ? "revenue" in data.performance.totals : false;
  const mayDecide = data !== null && (data.tasks.length > 0 || can("qac", "manage") || can("gov", "manage"));

  return (
    <div className="space-y-5">
      <PageHeader title={t.nav.dashboard} subtitle="What happens today and what needs a decision" action={<PeriodSwitch value={period} onChange={setPeriod} />} />
      <ErrorBox text={err} />
      <div className="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">
        {(data?.kpis ?? []).map((k) => {
          const I = ICON[k.key] ?? Activity;
          return (
            <Link key={k.key} href={k.href} className="block rounded-xl focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none">
              <StatCard label={k.label} value={k.format === "money" ? formatUSD(k.value) : k.value.toLocaleString("en-US")} subvalue={k.format === "money" ? formatKHR(k.value, exchangeRate) : undefined}
                accent={k.value === 0 && k.tone !== "blue" ? "info" : TONE[k.tone]} icon={<I className="size-4" />} />
            </Link>
          );
        })}
      </div>
      {data && (sells ? (
        <PerformanceCard title="Sales" report={data.performance} measures={[{ key: "revenue", label: "Sales without tax" }]} format={formatUSD} />
      ) : (
        <PerformanceCard title="Finished vehicles" report={data.performance} measures={[{ key: "jobs", label: "Finished jobs" }]} format={(v) => v.toLocaleString("en-US")} />
      ))}
      <div className="grid items-start gap-4 lg:grid-cols-2">
        {mayDecide && (
          <Card className="p-4">
            <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold khmer-safe"><FileClock className="size-4 text-primary" /> {tr("Open decisions")}
              <Link href="/tasks?status=open" className="ml-auto text-xs font-medium text-primary hover:underline">{tr("Show all")}</Link></h2>
            <ul className="divide-y divide-border text-sm">
              {data.tasks.map((x) => (
                <li key={x.id} className="flex items-start gap-3 py-2.5">
                  <Link href={x.href ?? `/tasks?id=${x.id}`} className="min-w-0 flex-1 hover:underline khmer-safe"><b className="block font-medium">{ts(x.kind)}</b>{x.title}</Link>
                  <span className="text-xs whitespace-nowrap text-muted-foreground tabular-nums">{x.branch} · {formatDateTime(x.created_at, lang)}</span>
                </li>
              ))}
              {data.tasks.length === 0 && <li className="py-6 text-center text-muted-foreground khmer-safe">{tr("Nothing waits for a decision")}</li>}
            </ul>
          </Card>
        )}
        <Card className="p-4">
          <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold khmer-safe"><Activity className="size-4 text-primary" /> {tr("What you did last")}</h2>
          <ul className="divide-y divide-border text-sm">
            {(data?.recent_activity ?? []).map((a, i) => (
              <li key={i} className="flex items-center justify-between gap-3 py-2">
                <span className="khmer-safe"><b className="font-medium">{ts(a.action)}</b> · {ts(a.entity_type)}</span>
                <span className="text-xs whitespace-nowrap text-muted-foreground tabular-nums">{formatDateTime(a.created_at, lang)}</span>
              </li>
            ))}
            {data && data.recent_activity.length === 0 && <li className="py-6 text-center text-muted-foreground khmer-safe">{t.common.empty}</li>}
          </ul>
        </Card>
      </div>
    </div>
  );
}
