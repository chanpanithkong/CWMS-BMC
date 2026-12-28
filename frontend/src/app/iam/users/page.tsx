"use client";

import React, { useCallback, useEffect, useState } from "react";
import { BadgeCheck, Pencil, Plus, Search, ShieldCheck } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useAuth } from "@/components/auth-provider";
import { CommandForm, ErrorBox } from "@/components/records/form";
import { apiFetch, post } from "@/lib/api";
import { Badge, Button, Card, Input, Modal, PageHeader, PaginationBar, Select, Th, usePagination } from "@/components/ui";

interface UserRow {
  id: string;
  username: string;
  email: string;
  full_name_en: string;
  full_name_km?: string;
  phone: string;
  role_id: string;
  role_code: string;
  role_name_en: string;
  branch_id?: string | null;
  verified_at?: string | null;
  mfa_enabled?: boolean;
  is_active: boolean;
  last_login_at?: string | null;
}

interface Perm {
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

interface RoleRow {
  id: string;
  code: string;
  name_en: string;
  name_km?: string;
  permissions: Perm[];
}

const FLAGS: { key: keyof Perm; label: string }[] = [
  { key: "can_view", label: "V" },
  { key: "can_create", label: "C" },
  { key: "can_update", label: "U" },
  { key: "can_manage", label: "M" },
];

const EMPTY = { username: "", email: "", password: "", full_name_en: "", full_name_km: "", phone: "", role_id: "", branch_id: "" };

function UsersPageInner() {
  const { tr, can, lang, user, branches } = useAuth();
  const [disabling, setDisabling] = useState<UserRow | null>(null);
  const roleName = (id: string, fallback: string) => { const x = roles.find((y) => y.id === id); return (lang === "km" && x?.name_km) || x?.name_en || fallback; };
  const params = useSearchParams();
  const [tab, setTab] = useState<"users" | "roles">("users");
  const [rows, setRows] = useState<UserRow[]>([]);
  const [roles, setRoles] = useState<RoleRow[]>([]);
  const [q, setQ] = useState(params.get("q") || "");
  const [open, setOpen] = useState(params.get("create") === "1");
  const [editing, setEditing] = useState<UserRow | null>(null);
  const [form, setForm] = useState(EMPTY);
  const [err, setErr] = useState("");
  const [roleEdit, setRoleEdit] = useState<RoleRow | null>(null);

  const filtered = rows.filter((r) =>
    [r.username, r.full_name_en, r.full_name_km, r.email, r.role_code].join(" ").toLowerCase().includes(q.toLowerCase())
  );
  const pager = usePagination(filtered);

  const load = useCallback(async () => {
    const [u, r] = await Promise.all([apiFetch<UserRow[]>("/users"), apiFetch<RoleRow[]>("/roles")]);
    setRows(u);
    setRoles(r);
  }, []);

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, [load]);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      if (editing) {
        const { full_name_en, full_name_km, phone, role_id } = form;
        const branch_id = form.branch_id || undefined;
        await apiFetch(`/users/${editing.id}`, {
          method: "PATCH",
          body: JSON.stringify({ full_name_en, full_name_km, phone, role_id, branch_id, ...(form.password ? { reset_password: form.password } : {}) }),
        });
      } else {
        await apiFetch("/users", { method: "POST", body: JSON.stringify({ ...form, branch_id: form.branch_id || undefined }) });
      }
      setOpen(false);
      setEditing(null);
      setForm(EMPTY);
      await load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Failed to save");
    }
  };

  const act = async (work: () => Promise<unknown>) => {
    setErr("");
    try {
      await work();
      await load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : String(ex));
    }
  };

  const saveRole = async () => {
    if (!roleEdit) return;
    await act(() => apiFetch(`/roles/${roleEdit.id}/permissions`, { method: "PATCH", body: JSON.stringify({ permissions: roleEdit.permissions }) }));
    setRoleEdit(null);
  };

  return (
    <div className="space-y-5">
      <PageHeader
        title={tr("Users & Roles")}
        subtitle={tr("User accounts, role assignment and the role-by-module permission matrix")}
        action={
          can("users", "create") && (
            <Button variant="secondary" onClick={() => { setEditing(null); setForm({ ...EMPTY, role_id: roles[0]?.id || "" }); setOpen(true); }}>
              <Plus className="h-4 w-4" /> {tr("New User")}
            </Button>
          )
        }
      />

      {!open && <ErrorBox text={err} />}
      <div className="flex gap-2">
        <Button variant={tab === "users" ? "primary" : "outline"} size="sm" onClick={() => setTab("users")}>{tr("Users")}</Button>
        <Button variant={tab === "roles" ? "primary" : "outline"} size="sm" onClick={() => setTab("roles")}>{tr("Roles & Permissions")}</Button>
      </div>

      {tab === "users" ? (
        <Card className="p-4">
          <div className="relative mb-4 max-w-md">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input className="pl-9" placeholder="Search name, username, e-mail or role..." value={q} onChange={(e) => setQ(e.target.value)} />
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-border text-xs font-semibold uppercase text-muted-foreground khmer-safe">
                  <Th sortKey="username" pager={pager}>{tr("Username")}</Th>
                  <Th sortKey="full_name_en" pager={pager}>{tr("Name (EN / KM)")}</Th>
                  <Th sortKey="role_code" pager={pager}>{tr("Role")}</Th>
                  <Th sortKey="email" pager={pager}>{tr("E-mail")}</Th>
                  <Th sortKey="is_active" pager={pager}>{tr("Status")}</Th>
                  <Th align="right">{tr("Actions")}</Th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {pager.pagedItems.map((u) => (
                  <tr key={u.id} className="hover:bg-muted/40">
                    <td className="px-2 py-3 font-mono text-xs font-semibold">{u.username}</td>
                    <td className="px-2 py-3">
                      <div className="flex items-center gap-1.5 font-medium">{u.full_name_en}{u.verified_at && <BadgeCheck className="size-3.5 text-success" aria-label={tr("Verified")} />}</div>
                      {u.full_name_km && <div className="text-xs text-muted-foreground khmer-safe">{u.full_name_km}</div>}
                    </td>
                    <td className="px-2 py-3"><Badge tone="indigo">{roleName(u.role_id, u.role_name_en)}</Badge></td>
                    <td className="px-2 py-3 text-xs">{u.email}</td>
                    <td className="px-2 py-3"><Badge tone={u.is_active ? "emerald" : "rose"} dot>{u.is_active ? "ACTIVE" : "INACTIVE"}</Badge></td>
                    <td className="space-x-1 px-2 py-3 text-right">
                      {can("users", "update") && (
                        <>
                          <Button size="sm" variant="outline" tooltip={tr("Edit")} aria-label={tr("Edit")} onClick={() => {
                            setEditing(u);
                            setForm({ ...EMPTY, username: u.username, email: u.email, full_name_en: u.full_name_en, full_name_km: u.full_name_km || "", phone: u.phone, role_id: u.role_id, branch_id: u.branch_id || "" });
                            setOpen(true);
                          }}>
                            <Pencil className="h-3.5 w-3.5" />
                          </Button>
                          {!u.verified_at && u.id !== user?.id && can("iam", "manage") && <Button size="sm" variant="ghost" onClick={() => act(() => post(`/users/${u.id}/verify`))}>{tr("Verify")}</Button>}
                          {!u.is_active ? <Button size="sm" variant="ghost" onClick={() => act(() => apiFetch(`/users/${u.id}`, { method: "PATCH", body: JSON.stringify({ is_active: true }) }))}>{tr("Activate")}</Button>
                            : u.id !== user?.id && can("iam", "manage") && <Button size="sm" variant="ghost" onClick={() => setDisabling(u)}>{tr("Disable")}</Button>}
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <PaginationBar page={pager.page} totalPages={pager.totalPages} totalItems={pager.totalItems} pageSize={pager.pageSize} onPageChange={pager.setPage} onPageSizeChange={pager.setPageSize} />
        </Card>
      ) : (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {roles.map((r) => (
            <Card key={r.id} className="p-4">
              <div className="mb-2 flex items-center justify-between">
                <div>
                  <div className="font-semibold khmer-safe">{roleName(r.id, r.name_en)}</div>
                  <div className="text-xs text-muted-foreground khmer-safe">{r.code}</div>
                </div>
                {can("roles", "manage") && (
                  <Button size="sm" variant="outline" onClick={() => setRoleEdit(JSON.parse(JSON.stringify(r)))}>
                    <ShieldCheck className="h-3.5 w-3.5" /> {tr("Edit Permissions")}
                  </Button>
                )}
              </div>
              <div className="flex flex-wrap gap-1">
                {r.permissions.filter((p) => p.can_view || p.can_manage).map((p) => (
                  <Badge key={p.module} tone="slate">
                    {p.module}: {FLAGS.filter((f) => p[f.key]).map((f) => f.label).join("")}
                  </Badge>
                ))}
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title={editing ? tr("Edit User") : tr("New User")}>
        <form onSubmit={save} className="space-y-3">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <label className="text-xs font-medium text-muted-foreground">{tr("Username")}*
              <Input value={form.username} disabled={!!editing} onChange={(e) => setForm({ ...form, username: e.target.value })} required />
            </label>
            <label className="text-xs font-medium text-muted-foreground">{tr("E-mail")}*
              <Input type="email" value={form.email} disabled={!!editing} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
            </label>
            <label className="text-xs font-medium text-muted-foreground">{tr("Full Name (EN)")}*
              <Input value={form.full_name_en} onChange={(e) => setForm({ ...form, full_name_en: e.target.value })} required />
            </label>
            <label className="text-xs font-medium text-muted-foreground khmer-safe">{tr("Full Name (KM)")}
              <Input value={form.full_name_km} onChange={(e) => setForm({ ...form, full_name_km: e.target.value })} />
            </label>
            <label className="text-xs font-medium text-muted-foreground">{tr("Phone")}*
              <Input value={form.phone} placeholder="012345678" onChange={(e) => setForm({ ...form, phone: e.target.value })} required />
            </label>
            <label className="text-xs font-medium text-muted-foreground">{tr("Role")}*
              <Select value={form.role_id} onChange={(e) => setForm({ ...form, role_id: e.target.value })} required>
                {roles.map((r) => <option key={r.id} value={r.id}>{roleName(r.id, r.name_en)}</option>)}
              </Select>
            </label>
            <label className="text-xs font-medium text-muted-foreground khmer-safe sm:col-span-2">{tr("Home branch")}
              <Select value={form.branch_id} onChange={(e) => setForm({ ...form, branch_id: e.target.value })}>
                <option value="">{tr("None")}</option>
                {branches.map((b) => <option key={b.id} value={b.id}>{b.code} · {lang === "km" && b.name_km ? b.name_km : b.name_en}</option>)}
              </Select>
              <span className="mt-1 block font-normal">{tr("Rights in other branches are given under Branch rights.")}</span>
            </label>
            <label className="text-xs font-medium text-muted-foreground sm:col-span-2">{editing ? tr("New temporary password (optional)") : tr("Temporary password") + "*"}
              <Input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required={!editing} autoComplete="new-password" />
              <span className="mt-1 block font-normal khmer-safe">{tr("The person chooses their own password at the next sign-in. Setting one here signs them out everywhere.")}</span>
            </label>
          </div>
          <ErrorBox text={err} />
          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="outline" onClick={() => setOpen(false)}>{tr("Cancel")}</Button>
            <Button type="submit" variant="secondary">{tr("Save")}</Button>
          </div>
        </form>
      </Modal>

      <Modal open={!!disabling} onClose={() => setDisabling(null)} title={disabling ? `${tr("Disable")} · ${disabling.full_name_en}` : ""}>
        {disabling && (
          <CommandForm fields={[{ key: "reason", label: "Reason", required: true, wide: true }]} button="Disable" onCancel={() => setDisabling(null)}
            submit={(b) => post(`/users/${disabling.id}/disable`, b)} onDone={() => { setDisabling(null); load().catch(() => undefined); }} />
        )}
      </Modal>

      <Modal open={!!roleEdit} onClose={() => setRoleEdit(null)} title={roleEdit ? `${tr("Permissions")} · ${roleName(roleEdit.id, roleEdit.name_en)}` : ""} maxWidth="max-w-4xl">
        {roleEdit && (
          <div className="space-y-3">
            <div className="max-h-[60vh] overflow-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-xs text-muted-foreground">
                    <th className="px-2 py-2 text-left">{tr("Module")}</th>
                    {FLAGS.map((f) => <th key={f.key} className="px-1 py-2 text-center">{f.label}</th>)}
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {roleEdit.permissions.map((p, i) => (
                    <tr key={p.module}>
                      <td className="px-2 py-1.5 font-mono text-xs">{p.module}</td>
                      {FLAGS.map((f) => (
                        <td key={f.key} className="px-1 py-1.5 text-center">
                          <input
                            type="checkbox"
                            aria-label={`${p.module} ${f.label}`}
                            checked={Boolean(p[f.key])}
                            onChange={(e) => {
                              const next = { ...roleEdit, permissions: [...roleEdit.permissions] };
                              next.permissions[i] = { ...p, [f.key]: e.target.checked };
                              setRoleEdit(next);
                            }}
                          />
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-xs text-muted-foreground khmer-safe">{tr("V see · C create · U change · M all other actions, such as approve, post or reverse")}</p>
            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={() => setRoleEdit(null)}>{tr("Cancel")}</Button>
              <Button variant="secondary" onClick={saveRole}>{tr("Save")}</Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

export default function UsersPage() {
  return (
    <React.Suspense fallback={null}>
      <UsersPageInner />
    </React.Suspense>
  );
}
