"use client";

import React, { useEffect, useState } from "react";
import { KeyRound, MonitorSmartphone, ShieldCheck } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { ErrorBox, Label } from "@/components/records/form";
import { Button, Card, Input, PageHeader, Select } from "@/components/ui";
import { post } from "@/lib/api";

export default function AccountPage() {
  const { user, tr, lang, setLang } = useAuth();
  if (!user) return null;
  return (
    <div className="space-y-5">
      <PageHeader title="My Account" subtitle={`${user.full_name_en} · ${(lang === "km" && user.role_name_km) || user.role_name_en}`} />
      <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-2">
        <Card className="space-y-2 p-5 text-sm">
          <div><span className="text-muted-foreground khmer-safe">{tr("Username")}:</span> {user.username}</div>
          <div className="break-all"><span className="text-muted-foreground khmer-safe">{tr("E-mail")}:</span> {user.email}</div>
          <div><span className="text-muted-foreground khmer-safe">{tr("Phone")}:</span> {user.phone}</div>
          <div className="pt-2">
            <Label field={{ label: "Interface Language" }}>
              <Select value={lang} aria-label={tr("Interface Language")} onChange={(e) => setLang(e.target.value as "en" | "km")}>
                <option value="en">English</option>
                <option value="km">ខ្មែរ</option>
              </Select>
            </Label>
          </div>
        </Card>
        <Password />
        <SecondFactor />
        <Device />
      </div>
    </div>
  );
}

function Head({ icon: I, title }: { icon: typeof KeyRound; title: string }) {
  const { tr } = useAuth();
  return <h2 className="flex items-center gap-2 text-sm font-semibold khmer-safe"><I className="size-4" /> {tr(title)}</h2>;
}

function Password() {
  const { tr } = useAuth();
  const [cur, setCur] = useState("");
  const [next, setNext] = useState("");
  const [err, setErr] = useState("");
  const [done, setDone] = useState(false);
  const change = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setDone(false);
    try {
      await post("/auth/change-password", { current_password: cur, new_password: next });
      setCur("");
      setNext("");
      setDone(true);
    } catch (ex) { setErr((ex as Error).message); }
  };
  return (
    <Card className="p-5">
      <form onSubmit={change} className="space-y-3">
        <Head icon={KeyRound} title="Change Password" />
        <Input type="password" autoComplete="current-password" placeholder="Current password" value={cur} onChange={(e) => setCur(e.target.value)} required />
        <Input type="password" autoComplete="new-password" placeholder="New password (8+ chars, upper, lower, digit, symbol)" value={next} onChange={(e) => setNext(e.target.value)} required />
        <ErrorBox text={err} />
        {done && <p className="text-sm text-success khmer-safe">{tr("Password changed")}</p>}
        <Button type="submit">{tr("Save")}</Button>
      </form>
    </Card>
  );
}

function SecondFactor() {
  const { user, tr, refreshProfile } = useAuth();
  const [secret, setSecret] = useState("");
  const [code, setCode] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const on = Boolean(user?.mfa_enabled);
  const run = async (work: () => Promise<unknown>) => {
    setErr("");
    try { await work(); } catch (e) { setErr((e as Error).message); }
  };
  return (
    <Card className="space-y-3 p-5">
      <Head icon={ShieldCheck} title="Second step at sign-in" />
      <p className="text-sm text-muted-foreground khmer-safe">{tr(on ? "On. A code from your phone is asked at every sign-in." : "Off. An authenticator app on your phone protects this account even when somebody knows the password.")}</p>
      {on ? (
        <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); run(async () => { await post("/auth/mfa/disable", { password }); setPassword(""); await refreshProfile(); }); }}>
          <Input type="password" autoComplete="current-password" placeholder="Current password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <Button type="submit" variant="outline">{tr("Turn off")}</Button>
        </form>
      ) : !secret ? (
        <Button variant="outline" onClick={() => run(async () => setSecret((await post<{ secret: string }>("/auth/mfa/setup")).secret))}>{tr("Set up")}</Button>
      ) : (
        <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); run(async () => { await post("/auth/mfa/enable", { code }); setSecret(""); setCode(""); await refreshProfile(); }); }}>
          <p className="text-sm khmer-safe">{tr("Enter this key in the app, then write the 6 digits that it shows.")}</p>
          <p className="rounded-lg bg-muted/50 px-3 py-2 font-mono text-sm break-all select-all">{secret}</p>
          <Input inputMode="numeric" autoComplete="one-time-code" maxLength={6} placeholder="6 digits" value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))} required />
          <Button type="submit">{tr("Turn on")}</Button>
        </form>
      )}
      <ErrorBox text={err} />
    </Card>
  );
}

/** The key of a paired cash desk. It stays in this browser only. */
function Device() {
  const { tr } = useAuth();
  const [paired, setPaired] = useState(false);
  const [key, setKey] = useState("");
  useEffect(() => setPaired(Boolean(localStorage.getItem("app.terminal"))), []);
  const store = (value: string) => {
    if (value) localStorage.setItem("app.terminal", value);
    else localStorage.removeItem("app.terminal");
    setKey("");
    setPaired(Boolean(value));
  };
  return (
    <Card className="space-y-3 p-5">
      <Head icon={MonitorSmartphone} title="This device" />
      <p className="text-sm text-muted-foreground khmer-safe">{tr(paired ? "This browser is a paired device and can be used for cash." : "This browser is not paired. An administrator pairs it under Devices and gives you the key.")}</p>
      {paired ? <Button variant="outline" onClick={() => store("")}>{tr("Remove key from this browser")}</Button> : (
        <form className="flex flex-wrap gap-2" onSubmit={(e) => { e.preventDefault(); store(key.trim()); }}>
          <div className="min-w-48 flex-1"><Input type="password" autoComplete="off" placeholder="Key of the device" value={key} onChange={(e) => setKey(e.target.value)} required /></div>
          <Button type="submit">{tr("Save")}</Button>
        </form>
      )}
    </Card>
  );
}
