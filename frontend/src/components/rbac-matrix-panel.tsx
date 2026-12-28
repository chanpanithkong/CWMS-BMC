"use client";

import React, { useMemo, useState } from "react";
import { Check, Grid3X3, List, RotateCcw, Save, ShieldCheck, SlidersHorizontal } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { Badge, Button, Card, cn, Tooltip } from "@/components/ui";

export interface RbacPerm {
  module: string;
  can_view: boolean;
  can_create: boolean;
  can_update: boolean;
  can_delete: boolean;
  can_approve: boolean;
  can_reject: boolean;
  can_process: boolean;
  can_reverse: boolean;
  can_cancel: boolean;
  can_export: boolean;
  can_manage: boolean;
}

export interface RbacRole {
  id: string;
  code: string;
  name_en: string;
  name_km?: string;
  permissions: RbacPerm[];
}

const FLAG_COLS: { key: keyof RbacPerm; code: string; label: string }[] = [
  { key: "can_view", code: "V", label: "View" },
  { key: "can_create", code: "C", label: "Create" },
  { key: "can_update", code: "U", label: "Update" },
  { key: "can_manage", code: "M", label: "Manage" },
];

const MODULE_GROUPS: { group: string; modules: { key: string; label: string }[] }[] = [
  {
    group: "Core & Administration",
    modules: [
      { key: "dashboard", label: "Dashboard" },
      { key: "iam", label: "Branch administration" },
      { key: "users", label: "Users" },
      { key: "roles", label: "Roles & Permissions" },
      { key: "settings", label: "Settings" },
      { key: "notifications", label: "Notifications" },
    ],
  },
  {
    group: "Front Desk & Operations",
    modules: [
      { key: "crm", label: "Customers and vehicles" },
      { key: "cat", label: "Services and pricing" },
      { key: "bay", label: "Bays and equipment" },
      { key: "bkg", label: "Bookings and queue" },
      { key: "int", label: "Intake and key custody" },
      { key: "job", label: "Wash and detailing" },
      { key: "qac", label: "Quality and collection" },
      { key: "inv", label: "Consumables and stock" },
    ],
  },
  {
    group: "Finance, Memberships & Fleet",
    modules: [
      { key: "bil", label: "Billing and checkout" },
      { key: "pay", label: "Payments and cash shifts" },
      { key: "mem", label: "Memberships and rewards" },
      { key: "flt", label: "Fleet accounts" },
      { key: "hr", label: "Staff and incentives" },
      { key: "gov", label: "Reports and governance" },
    ],
  },
];

type Tier = "M" | "W" | "V" | "—";

function tierOf(p?: RbacPerm): { tier: Tier; flags: string } {
  if (!p) return { tier: "—", flags: "" };
  const flags = FLAG_COLS.filter((f) => p[f.key]).map((f) => f.code).join("");
  if (p.can_manage) return { tier: "M", flags };
  if (p.can_create || p.can_update || p.can_delete) return { tier: "W", flags };
  if (p.can_view) return { tier: "V", flags };
  return { tier: "—", flags: "" };
}

const TIER_STYLE: Record<Tier, string> = {
  M: "border-primary/30 bg-accent text-primary font-semibold",
  W: "border-info/30 bg-info-soft text-info font-semibold",
  V: "border-success/25 bg-success-soft text-success font-medium",
  "—": "border-transparent bg-muted/40 text-muted-foreground/60",
};

export function RbacMatrixPanel({
  roles,
  canEdit,
  onSaved,
}: {
  roles: RbacRole[];
  canEdit: boolean;
  onSaved: () => Promise<void>;
}) {
  const { tr, lang } = useAuth();
  const [view, setView] = useState<"matrix" | "editor" | "directory">("matrix");
  const [selectedId, setSelectedId] = useState<string>(() => roles[0]?.id ?? "");
  const [draft, setDraft] = useState<RbacPerm[] | null>(null);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const roleName = (r: RbacRole) => (lang === "km" && r.name_km) || r.name_en;
  const activeRole = useMemo(() => roles.find((r) => r.id === selectedId) ?? roles[0] ?? null, [roles, selectedId]);
  const perms = draft ?? activeRole?.permissions ?? [];
  const allModules = useMemo(() => MODULE_GROUPS.flatMap((g) => g.modules), []);

  const selectRole = (r: RbacRole) => {
    setSelectedId(r.id);
    setDraft(null);
    setMsg("");
    setErr("");
  };

  const updatePerm = (moduleKey: string, patch: Partial<RbacPerm>) => {
    if (!activeRole) return;
    const base = draft ?? activeRole.permissions.map((p) => ({ ...p }));
    const idx = base.findIndex((p) => p.module === moduleKey);
    if (idx >= 0) {
      base[idx] = { ...base[idx], ...patch };
    } else {
      base.push({
        module: moduleKey,
        can_view: false, can_create: false, can_update: false, can_delete: false,
        can_approve: false, can_reject: false, can_process: false, can_reverse: false,
        can_cancel: false, can_export: false, can_manage: false,
        ...patch,
      });
    }
    setDraft([...base]);
    setMsg("");
  };

  const applyPreset = (moduleKey: string, preset: "none" | "view" | "edit" | "full") => {
    if (preset === "none") updatePerm(moduleKey, { can_view: false, can_create: false, can_update: false, can_manage: false });
    if (preset === "view") updatePerm(moduleKey, { can_view: true, can_create: false, can_update: false, can_manage: false });
    if (preset === "edit") updatePerm(moduleKey, { can_view: true, can_create: true, can_update: true, can_manage: false });
    if (preset === "full") updatePerm(moduleKey, { can_view: true, can_create: true, can_update: true, can_manage: true });
  };

  const saveDraft = async () => {
    if (!activeRole || !draft) return;
    setSaving(true);
    setErr("");
    try {
      await apiFetch(`/roles/${activeRole.id}/permissions`, {
        method: "PUT",
        body: JSON.stringify({ permissions: draft }),
      });
      await onSaved();
      setDraft(null);
      setMsg(tr("Permissions saved"));
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : tr("Could not save permissions"));
    } finally {
      setSaving(false);
    }
  };

  const coverageOf = (r: RbacRole) => {
    const active = r.permissions.filter((p) => p.can_view || p.can_create || p.can_update || p.can_manage);
    const manage = r.permissions.filter((p) => p.can_manage).length;
    const write = r.permissions.filter((p) => !p.can_manage && (p.can_create || p.can_update)).length;
    const viewOnly = r.permissions.filter((p) => !p.can_manage && !p.can_create && !p.can_update && p.can_view).length;
    const pct = allModules.length ? Math.round((active.length / allModules.length) * 100) : 0;
    return { total: active.length, manage, write, viewOnly, pct };
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="inline-flex rounded-lg border border-border bg-muted/40 p-0.5">
          {([
            ["matrix", "Matrix grid", Grid3X3],
            ["editor", "Role editor", SlidersHorizontal],
            ["directory", "Role directory", List],
          ] as const).map(([id, label, Icon]) => (
            <button
              key={id}
              type="button"
              onClick={() => setView(id)}
              className={cn(
                "khmer-safe inline-flex h-8 items-center gap-1.5 whitespace-nowrap rounded-md px-3 text-xs font-medium transition-colors",
                view === id ? "bg-card text-foreground shadow-sm ring-1 ring-border" : "text-muted-foreground hover:text-foreground"
              )}
            >
              <Icon className="size-3.5" />
              {tr(label)}
            </button>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
          <span className={cn("inline-flex h-5 items-center rounded border px-1.5", TIER_STYLE.M)}>M</span> {tr("Manage")}
          <span className={cn("inline-flex h-5 items-center rounded border px-1.5", TIER_STYLE.W)}>W</span> {tr("Write")}
          <span className={cn("inline-flex h-5 items-center rounded border px-1.5", TIER_STYLE.V)}>V</span> {tr("View")}
        </div>
      </div>

      {view === "matrix" && (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full border-collapse text-xs">
              <thead>
                <tr className="border-b border-border bg-muted/40 text-muted-foreground">
                  <th className="sticky left-0 z-10 bg-muted/95 px-3 py-2.5 text-left font-semibold backdrop-blur">{tr("Module")}</th>
                  {roles.map((r) => (
                    <th key={r.id} className="min-w-[88px] px-2 py-2.5 text-center font-medium">
                      <button
                        type="button"
                        onClick={() => { selectRole(r); setView("editor"); }}
                        className="khmer-safe hover:text-primary hover:underline"
                      >
                        {roleName(r)}
                      </button>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {MODULE_GROUPS.map((g) => (
                  <React.Fragment key={g.group}>
                    <tr className="bg-muted/25">
                      <td colSpan={roles.length + 1} className="px-3 py-1.5 text-[11px] font-semibold tracking-wider text-muted-foreground uppercase khmer-safe">
                        {tr(g.group)}
                      </td>
                    </tr>
                    {g.modules.map((m) => (
                      <tr key={m.key} className="hover:bg-muted/20">
                        <td className="sticky left-0 z-10 bg-card px-3 py-2 font-medium text-foreground khmer-safe">{tr(m.label)}</td>
                        {roles.map((r) => {
                          const p = r.permissions.find((x) => x.module === m.key);
                          const { tier, flags } = tierOf(p);
                          return (
                            <td key={r.id} className="px-2 py-1.5 text-center">
                              <Tooltip content={flags ? `${roleName(r)} · ${tr(m.label)}: ${flags}` : `${roleName(r)} · ${tr("No access")}`} side="top">
                                <span className={cn("inline-flex h-6 w-8 items-center justify-center rounded-md border text-[11px]", TIER_STYLE[tier])}>
                                  {tier}
                                </span>
                              </Tooltip>
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </React.Fragment>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {view === "editor" && activeRole && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-[260px_1fr]">
          <Card className="p-2.5">
            <p className="mb-2 px-2 text-[11px] font-semibold tracking-wider text-muted-foreground uppercase">{tr("Roles")}</p>
            <div className="space-y-1">
              {roles.map((r) => {
                const cov = coverageOf(r);
                const selected = r.id === activeRole.id;
                return (
                  <button
                    key={r.id}
                    type="button"
                    onClick={() => selectRole(r)}
                    className={cn(
                      "w-full rounded-lg border px-2.5 py-2 text-left transition-colors",
                      selected ? "border-primary/35 bg-accent/70 text-foreground" : "border-transparent hover:bg-muted/50"
                    )}
                  >
                    <div className="flex items-center justify-between gap-2 text-xs font-medium khmer-safe">
                      <span className="truncate">{roleName(r)}</span>
                      <span className="tabular-nums text-[11px] text-muted-foreground">{cov.pct}%</span>
                    </div>
                    <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-muted">
                      <div className="h-full rounded-full bg-primary transition-all" style={{ width: `${cov.pct}%` }} />
                    </div>
                  </button>
                );
              })}
            </div>
          </Card>

          <Card className="overflow-hidden">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border px-4 py-3">
              <div>
                <h3 className="flex items-center gap-2 text-sm font-semibold khmer-safe">
                  <ShieldCheck className="size-4 text-primary" />
                  {roleName(activeRole)}
                </h3>
                <p className="text-xs text-muted-foreground">{tr("V see · C create · U change · M all other actions, such as approve, post or reverse")}</p>
              </div>
              {canEdit && (
                <div className="flex items-center gap-2">
                  {draft && (
                    <Button size="sm" variant="outline" onClick={() => setDraft(null)}>
                      <RotateCcw className="size-3.5" /> {tr("Reset")}
                    </Button>
                  )}
                  <Button size="sm" variant="secondary" disabled={!draft || saving} onClick={saveDraft}>
                    <Save className="size-3.5" /> {saving ? tr("Saving...") : tr("Save changes")}
                  </Button>
                </div>
              )}
            </div>

            {msg && <div className="border-b border-success/25 bg-success-soft px-4 py-2 text-xs text-success">{msg}</div>}
            {err && <div className="border-b border-danger/25 bg-danger-soft px-4 py-2 text-xs text-danger">{err}</div>}

            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-border bg-muted/35 text-muted-foreground">
                    <th className="px-4 py-2.5 text-left font-semibold">{tr("Module")}</th>
                    {FLAG_COLS.map((f) => (
                      <th key={f.key} className="px-2 py-2.5 text-center font-semibold">{f.code}</th>
                    ))}
                    {canEdit && <th className="px-3 py-2.5 text-right font-semibold">{tr("Presets")}</th>}
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {allModules.map((m) => {
                    const p = perms.find((x) => x.module === m.key);
                    return (
                      <tr key={m.key} className="hover:bg-muted/20">
                        <td className="px-4 py-2 font-medium khmer-safe">{tr(m.label)}</td>
                        {FLAG_COLS.map((f) => {
                          const on = Boolean(p?.[f.key]);
                          return (
                            <td key={f.key} className="px-2 py-1.5 text-center">
                              <button
                                type="button"
                                disabled={!canEdit}
                                aria-pressed={on}
                                onClick={() => updatePerm(m.key, { [f.key]: !on })}
                                className={cn(
                                  "inline-flex size-7 items-center justify-center rounded-md border text-xs transition-colors",
                                  on ? "border-primary/40 bg-accent font-semibold text-primary" : "border-border bg-card text-muted-foreground/50 hover:border-primary/30",
                                  !canEdit && "cursor-default opacity-70"
                                )}
                              >
                                {on ? <Check className="size-3.5" /> : "—"}
                              </button>
                            </td>
                          );
                        })}
                        {canEdit && (
                          <td className="px-3 py-1.5 text-right whitespace-nowrap">
                            <div className="inline-flex gap-1">
                              {(["none", "view", "edit", "full"] as const).map((preset) => (
                                <button
                                  key={preset}
                                  type="button"
                                  onClick={() => applyPreset(m.key, preset)}
                                  className="rounded border border-border bg-card px-1.5 py-0.5 text-[11px] text-muted-foreground hover:border-primary/40 hover:text-foreground"
                                >
                                  {tr(preset)}
                                </button>
                              ))}
                            </div>
                          </td>
                        )}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </Card>
        </div>
      )}

      {view === "directory" && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {roles.map((r) => {
            const cov = coverageOf(r);
            return (
              <Card key={r.id} className="p-4">
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <div className="truncate font-semibold khmer-safe">{roleName(r)}</div>
                    <div className="mt-0.5 text-xs text-muted-foreground tabular-nums">{cov.total} / {allModules.length} {tr("modules")}</div>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => { selectRole(r); setView("editor"); }}>
                    <ShieldCheck className="size-3.5" /> {tr("Inspect")}
                  </Button>
                </div>
                <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-muted">
                  <div className="h-full rounded-full bg-primary transition-all" style={{ width: `${cov.pct}%` }} />
                </div>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  <Badge tone="indigo">{tr("Manage")}: {cov.manage}</Badge>
                  <Badge tone="blue">{tr("Write")}: {cov.write}</Badge>
                  <Badge tone="emerald">{tr("View")}: {cov.viewOnly}</Badge>
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
