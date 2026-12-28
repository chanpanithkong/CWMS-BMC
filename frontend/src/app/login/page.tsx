"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Building2, CalendarCheck, ClipboardList, Loader2, LockKeyhole, ShieldCheck, Wallet } from "lucide-react";
import { LanguageMenu } from "@/components/language-menu";
import { useAuth } from "@/components/auth-provider";
import { Button, Input } from "@/components/ui";
import { apiFetch } from "@/lib/api";

/** Only a test system (ALLOW_DEMO_LOGINS=true) sends these; the list is SEED_USERS in backend app/services/seed.py. */
interface DemoAccount {
  username: string;
  password: string;
  role: string;
  name_en: string;
  name_km?: string;
}

// Feature highlights on the login hero — rewrite from the SRS "Product Functions Summary" (Section 6.2).
const FEATURES = [
  { icon: CalendarCheck, title: "Bookings that fit the bays", text: "A time is confirmed only when every bay, machine and rest time it needs is free." },
  { icon: ClipboardList, title: "Condition written down at arrival", text: "Every zone, belonging and key is recorded and signed before the work starts." },
  { icon: ShieldCheck, title: "Checked before it goes back", text: "Quality, payment and the right person are checked before the key leaves the house." },
  { icon: Wallet, title: "Money that adds up", text: "Cash in dollars and riel, QR, card and bank, counted for each shift and each bill." },
];

export default function LoginPage() {
  const { login, replaceTemporaryPassword, tr, lang } = useAuth();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [totpCode, setTotpCode] = useState("");
  const [mfaRequired, setMfaRequired] = useState(false);
  const [changeToken, setChangeToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [repeated, setRepeated] = useState("");
  const [demo, setDemo] = useState<DemoAccount[]>([]);
  const [quickUser, setQuickUser] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    apiFetch<DemoAccount[]>("/auth/demo-accounts").then(setDemo).catch(() => {});
  }, []);

  const quickSignIn = async (acc: DemoAccount) => {
    setError("");
    setUsername(acc.username);
    setPassword(acc.password);
    setMfaRequired(false);
    setTotpCode("");
    setQuickUser(acc.username);
    setSubmitting(true);
    try {
      const next = await login(acc.username, acc.password);
      if (next.need === "code") setMfaRequired(true);
      if (next.need === "password") setChangeToken(next.changeToken);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setSubmitting(false);
      setQuickUser("");
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (changeToken) {
        if (newPassword !== repeated) setError(tr("The two passwords are not the same."));
        else await replaceTemporaryPassword(changeToken, newPassword);
        return;
      }
      const next = await login(username, password, mfaRequired ? totpCode : undefined);
      if (next.need === "code") setMfaRequired(true);
      if (next.need === "password") setChangeToken(next.changeToken);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="grid min-h-screen bg-background lg:grid-cols-[1.1fr_1fr]">
      <aside className="relative hidden overflow-hidden bg-[linear-gradient(150deg,oklch(0.3_0.06_175),oklch(0.22_0.045_195))] p-12 text-white lg:flex lg:flex-col">
        <div aria-hidden className="absolute -top-24 -left-24 size-96 rounded-full bg-[oklch(0.6_0.12_165)] opacity-25 blur-3xl" />
        <div aria-hidden className="absolute -right-20 bottom-0 size-80 rounded-full bg-[oklch(0.75_0.13_80)] opacity-20 blur-3xl" />
        <div aria-hidden className="absolute inset-0 bg-[radial-gradient(circle_at_1px_1px,rgb(255_255_255/0.06)_1px,transparent_0)] [background-size:22px_22px]" />

        <div className="relative flex items-center gap-3">
          <span className="relative grid size-10 place-items-center rounded-xl bg-white/12 ring-1 ring-white/20 backdrop-blur">
            <Building2 className="size-5" />
            <span className="absolute -right-0.5 -bottom-0.5 size-3 rounded-full border-2 border-[oklch(0.28_0.055_180)] bg-[oklch(0.78_0.13_80)]" />
          </span>
          <div>
            <p className="font-semibold tracking-tight">CWDS</p>
            <p className="text-xs text-white/60 khmer-safe">{tr("Car Wash & Detailing Management System")}</p>
          </div>
        </div>

        <div className="relative mt-auto max-w-lg">
          <h2 className="text-3xl leading-tight font-semibold tracking-tight khmer-safe">
            {tr("Every vehicle, key, bay and payment accounted for.")}
          </h2>
          <ul className="mt-8 grid gap-5">
            {FEATURES.map((f) => (
              <li key={f.title} className="flex gap-3">
                <span className="grid size-9 shrink-0 place-items-center rounded-lg bg-white/10 ring-1 ring-white/15">
                  <f.icon className="size-4" />
                </span>
                <span>
                  <span className="block text-sm font-medium khmer-safe">{tr(f.title)}</span>
                  <span className="block text-sm text-white/65 khmer-safe">{tr(f.text)}</span>
                </span>
              </li>
            ))}
          </ul>
        </div>
        <p className="relative mt-12 text-xs text-white/45 khmer-safe">
          {tr("Car wash and detailing management")}
        </p>
      </aside>

      <main className="flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-sm">
          <div className="mb-6 flex justify-end gap-1 text-xs">
            <LanguageMenu />
          </div>

          <div className="mb-8 lg:hidden">
            <p className="text-lg font-semibold">CWDS</p>
            <p className="text-sm text-muted-foreground khmer-safe">{tr("Car Wash & Detailing Management System")}</p>
          </div>

          <h1 className="text-2xl font-semibold tracking-tight text-foreground khmer-safe">{tr("Welcome back")}</h1>
          <p className="mt-1 mb-7 text-sm text-muted-foreground khmer-safe">{tr("Sign in with your staff account to continue.")}</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="rounded-lg border border-danger/20 bg-danger-soft/70 px-3.5 py-2.5 text-sm text-danger">
                {error}
              </div>
            )}
            {changeToken ? (
              <>
                <p className="rounded-lg bg-muted px-3.5 py-2.5 text-sm khmer-safe">
                  {tr("You signed in with a temporary password. Choose your own to go on: at least 8 characters with a capital letter, a small letter, a digit and a sign.")}
                </p>
                <div className="grid gap-1.5">
                  <label htmlFor="new-password" className="text-sm font-medium khmer-safe">{tr("New password")}</label>
                  <Input id="new-password" className="h-10" type="password" autoComplete="new-password" autoFocus value={newPassword} onChange={(e) => setNewPassword(e.target.value)} required />
                </div>
                <div className="grid gap-1.5">
                  <label htmlFor="repeat-password" className="text-sm font-medium khmer-safe">{tr("New password again")}</label>
                  <Input id="repeat-password" className="h-10" type="password" autoComplete="new-password" value={repeated} onChange={(e) => setRepeated(e.target.value)} required />
                </div>
              </>
            ) : (
              <>
                <div className="grid gap-1.5">
                  <label className="text-sm font-medium khmer-safe">{tr("Username")}</label>
                  <Input
                    className="h-10"
                    autoComplete="username"
                    autoFocus
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    required
                  />
                </div>
                <div className="grid gap-1.5">
                  <div className="flex items-center justify-between">
                    <label className="text-sm font-medium khmer-safe">{tr("Password")}</label>
                    <Link href="/reset-password" className="text-xs font-medium text-primary hover:underline khmer-safe">
                      {tr("Forgot password?")}
                    </Link>
                  </div>
                  <Input
                    className="h-10"
                    type="password"
                    autoComplete="current-password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                  />
                </div>
                {mfaRequired && (
                  <div className="grid gap-1.5">
                    <label className="text-sm font-medium khmer-safe">{tr("Authenticator Code (6 digits)")}</label>
                    <Input
                      className="h-10 font-mono tracking-widest"
                      inputMode="numeric"
                      maxLength={6}
                      placeholder="123456"
                      value={totpCode}
                      onChange={(e) => setTotpCode(e.target.value)}
                      required
                    />
                  </div>
                )}
              </>
            )}
            <Button type="submit" className="h-10 w-full khmer-safe" disabled={submitting}>
              {submitting ? <Loader2 className="size-4 animate-spin" /> : <LockKeyhole className="size-4" />}
              {tr(changeToken ? "Save and sign in" : "Sign in")}
            </Button>
          </form>

          {demo.length > 0 && !changeToken && (
            <div className="mt-6 border-t border-border pt-4">
              <p className="mb-2.5 text-xs font-semibold text-muted-foreground khmer-safe">{tr("Quick login (demo accounts)")}</p>
              <div className="grid grid-cols-2 gap-1.5">
                {demo.map((acc) => {
                  const busy = submitting && quickUser === acc.username;
                  return (
                    <button
                      key={acc.username}
                      type="button"
                      disabled={submitting}
                      onClick={() => void quickSignIn(acc)}
                      className={`cursor-pointer rounded-lg border px-2.5 py-2 text-left transition-colors disabled:opacity-60 ${
                        username === acc.username
                          ? "border-primary/40 bg-accent text-accent-foreground"
                          : "border-border bg-card text-foreground hover:border-primary/35 hover:bg-muted/50"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-1">
                        <span className="truncate text-xs font-medium khmer-safe">{(lang === "km" && acc.name_km) || acc.name_en}</span>
                        {busy && <Loader2 className="size-3 shrink-0 animate-spin text-primary" />}
                      </div>
                      <div className="truncate text-[10.5px] text-muted-foreground">{acc.username} · {acc.role.replaceAll("_", " ").toLowerCase()}</div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          <p className="mt-6 border-t border-border pt-4 text-xs text-muted-foreground khmer-safe">
            {tr("Authorised staff only. Sign-in activity, failed attempts and lockouts are audited.")}
          </p>
        </div>
      </main>
    </div>
  );
}
