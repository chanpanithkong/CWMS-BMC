"use client";

import React, { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { CommandForm, Label } from "@/components/records/form";
import { RefPicker } from "@/components/records/ref-picker";
import { createRecord } from "@/components/records/record-page";
import { Button, cn } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { byHref } from "@/resources";
import type { Row } from "@/resources/types";

export interface Party { customer: Row | null; vehicle: Row | null }

/** The customer and one of the vehicles; both can be new. */
export function PartyPicker({ value, onChange }: { value: Party; onChange: (p: Party) => void }) {
  const { tr } = useAuth();
  const [adding, setAdding] = useState<"customer" | "vehicle" | null>(null);
  const [mine, setMine] = useState<Row[]>([]);
  const id = value.customer?.id;
  useEffect(() => {
    setMine([]);
    if (!id) return;
    let current = true;
    apiFetch<Row>(`/customers/${id}`).then((c) => current && setMine(c.vehicles ?? [])).catch(() => undefined);
    return () => { current = false; };
  }, [id]);

  if (adding) {
    const r = byHref(adding === "customer" ? "/crm/customers" : "/crm/vehicles")!;
    const fields = r.create!.fields.filter((f) => f.key !== "customer_id" && (f.key !== "authority" || value.customer)).map((f) => (f.key === "authority" ? { ...f, when: undefined } : f));
    return (
      <div className="rounded-xl border border-border bg-muted/20 p-4" onSubmit={(e) => e.stopPropagation()}>
        <p className="mb-3 text-sm font-semibold khmer-safe">{tr(r.create!.label)}</p>
        <CommandForm fields={fields} button="Save" onCancel={() => setAdding(null)}
          submit={(body) => createRecord(r, adding === "vehicle" && id ? { ...body, customer_id: id } : body)}
          onDone={(made) => { onChange(adding === "customer" ? { customer: made as Row, vehicle: null } : { ...value, vehicle: made as Row }); setAdding(null); }} />
      </div>
    );
  }
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      <div className="space-y-2">
        <Label field={{ label: "Customer", required: true }}>
          <RefPicker name="customers" value={id ?? ""} label={value.customer?.name} placeholder="Name or phone..." onChange={(_, r) => onChange({ customer: r, vehicle: null })} />
        </Label>
        <Button type="button" size="sm" variant="outline" onClick={() => setAdding("customer")}><Plus className="size-3.5" /> {tr("New customer")}</Button>
      </div>
      <div className="space-y-2">
        <Label field={{ label: "Vehicle", required: true }}>
          <RefPicker name="vehicles" value={value.vehicle?.id ?? ""} label={value.vehicle?.label} placeholder="Plate, make or colour..." onChange={(_, r) => onChange({ ...value, vehicle: r })} />
        </Label>
        <div className="flex flex-wrap gap-1.5">
          {mine.map((v) => (
            <button key={v.id} type="button" onClick={() => onChange({ ...value, vehicle: v })}
              className={cn("cursor-pointer rounded-full border px-3 py-1.5 text-xs", value.vehicle?.id === v.id ? "border-primary bg-primary text-primary-foreground" : "border-border bg-card hover:bg-accent")}>{v.label}</button>
          ))}
          <Button type="button" size="sm" variant="outline" onClick={() => setAdding("vehicle")}><Plus className="size-3.5" /> {tr("New vehicle")}</Button>
        </div>
      </div>
    </div>
  );
}
