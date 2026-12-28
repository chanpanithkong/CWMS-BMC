"use client";

import React, { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { apiFetch } from "@/lib/api";
import { translate } from "@/lib/i18n";

interface Queue { branch: string; branch_km: string; called: { token: string; counter: string | null }[]; waiting: string[] }

/** The screen in the waiting room: numbers only, in both languages, without a sign-in. */
export default function QueueScreen() {
  const { branch } = useParams<{ branch: string }>();
  const [data, setData] = useState<Queue | null>(null);
  const [gone, setGone] = useState(false);
  useEffect(() => {
    const read = () => apiFetch<Queue>(`/public/queue/${branch}`).then((d) => { setData(d); setGone(false); }).catch(() => setGone(true));
    read();
    const t = setInterval(read, 5000);
    return () => clearInterval(t);
  }, [branch]);
  const both = (en: string) => <>{translate(en, "km")} <span className="opacity-60">· {en}</span></>;
  return (
    <main className="flex min-h-screen flex-col gap-8 bg-slate-950 p-6 text-white sm:p-10">
      <header className="flex items-baseline justify-between gap-4">
        <h1 className="text-2xl font-semibold khmer-safe sm:text-4xl">{data ? <>{data.branch_km} <span className="opacity-60">· {data.branch}</span></> : "CWDS"}</h1>
        {gone && <p className="text-sm text-amber-300 khmer-safe">{both("Connecting...")}</p>}
      </header>
      <section className="flex-1">
        <h2 className="mb-5 text-xl text-emerald-300 khmer-safe sm:text-3xl">{both("Please come to the counter")}</h2>
        <div className="grid grid-cols-2 gap-5 lg:grid-cols-3">
          {data?.called.map((c, i) => (
            <div key={c.token} className={`rounded-3xl p-6 text-center ${i === 0 ? "bg-emerald-500 text-slate-950" : "bg-white/10"}`}>
              <p className="text-6xl font-bold tabular-nums sm:text-8xl">{c.token}</p>
              {c.counter && <p className="mt-2 text-lg khmer-safe">{translate("Counter", "km")} {c.counter}</p>}
            </div>
          ))}
          {data && data.called.length === 0 && <p className="col-span-full py-10 text-lg text-white/50 khmer-safe">{both("Nobody is called now")}</p>}
        </div>
      </section>
      <section>
        <h2 className="mb-4 text-lg text-white/70 khmer-safe sm:text-2xl">{both("Waiting")}</h2>
        <div className="flex flex-wrap gap-3">{data?.waiting.map((w) => <span key={w} className="rounded-2xl bg-white/10 px-5 py-3 text-2xl font-semibold tabular-nums sm:text-3xl">{w}</span>)}</div>
      </section>
    </main>
  );
}
