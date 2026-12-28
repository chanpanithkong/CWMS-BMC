"use client";

import React from "react";
import Link from "next/link";
import { Check, Minus } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { Badge, statusTone } from "@/components/ui";
import { formatKHRDirect, formatUSD } from "@/lib/api";
import { formatDateTime, formatDay } from "@/lib/i18n";
import { REF_OF, REFS } from "@/resources/refs";
import type { Column, Row } from "@/resources/types";

export function money(value: unknown, currency?: string): string {
  return currency === "KHR" ? formatKHRDirect(value as number) : formatUSD(value as number);
}

export function plainNumber(value: unknown): string {
  return Number(value ?? 0).toLocaleString("en-US", { maximumFractionDigits: 3 });
}

export function StatusBadge({ value }: { value: string }) {
  const { ts } = useAuth();
  return <Badge tone={statusTone(value)} dot><span>{ts(value)}</span></Badge>;
}

const NONE = <span className="text-muted-foreground/60">–</span>;

/** One value of a record in the way its kind wants it. */
export function Value({ row, column }: { row: Row; column: Column }) {
  const { lang, ts, can } = useAuth();
  const km = lang === "km";
  if (column.show) return <>{column.show(row, km) ?? NONE}</>;
  const value = row[column.key];
  if (value === null || value === undefined || value === "" || (Array.isArray(value) && value.length === 0)) {
    return column.kind === "bool" ? <Minus className="size-4 text-muted-foreground/60" /> : NONE;
  }
  switch (column.kind) {
    case "status":
      return <StatusBadge value={String(value)} />;
    case "word":
      return <>{ts(String(value))}</>;
    case "words":
      return <>{(value as string[]).map(ts).join(", ")}</>;
    case "list":
      return <>{(value as string[]).join(", ")}</>;
    case "doc":
      return <span className="font-mono text-xs font-semibold">{String(value)}</span>;
    case "date":
      return <span className="tabular-nums whitespace-nowrap">{formatDay(String(value), lang, "full")}</span>;
    case "datetime":
      return <span className="tabular-nums whitespace-nowrap">{formatDateTime(String(value), lang)}</span>;
    case "money":
      return <span className="tabular-nums whitespace-nowrap">{money(value, row[column.unit ?? "currency"])}</span>;
    case "quantity":
      return <span className="tabular-nums whitespace-nowrap">{plainNumber(value)} {column.unit ? row[column.unit] : ""}</span>;
    case "number":
      return <span className="tabular-nums">{plainNumber(value)}</span>;
    case "percent":
      return <span className="tabular-nums">{plainNumber(value)}%</span>;
    case "minutes":
      return <span className="tabular-nums whitespace-nowrap">{plainNumber(value)} {km ? "នាទី" : "min"}</span>;
    case "bool":
      return value ? <Check className="size-4 text-success" /> : <Minus className="size-4 text-muted-foreground/60" />;
    case "ref": {
      const base = column.key.replace(/_id$/, "");
      const label = (km && row[`${base}_label_km`]) || row[`${base}_label`];
      if (!label) return NONE;
      const ref = REFS[REF_OF[column.key] ?? ""];
      const text = column.key === "custodian_id" ? ts(label) : label;
      return ref?.href && can(ref.module) ? (
        <Link href={`${ref.href}?id=${value}`} onClick={(e) => e.stopPropagation()} className="text-primary hover:underline khmer-safe">{text}</Link>
      ) : (
        <span className="khmer-safe">{text}</span>
      );
    }
    default:
      return <span className="khmer-safe">{String(value)}</span>;
  }
}
