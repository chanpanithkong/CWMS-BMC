"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { ChevronDown, X } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { cn, Input, useDismissPopover } from "@/components/ui";
import { apiFetchPage } from "@/lib/api";
import { REFS } from "@/resources/refs";
import type { Row } from "@/resources/types";

/** Look for a record by typing a part of its name, number or plate. */
export function RefPicker({
  name,
  value,
  onChange,
  query,
  required,
  placeholder = "Type to search...",
  label,
  id,
}: {
  name: string;
  value: string;
  onChange: (id: string, row: Row | null) => void;
  query?: Record<string, string>;
  required?: boolean;
  placeholder?: string;
  /** The text for a value that was there before the list was read */
  label?: string;
  id?: string;
}) {
  const { tr, lang } = useAuth();
  const km = lang === "km";
  const ref = REFS[name];
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [rows, setRows] = useState<Row[]>([]);
  const [chosen, setChosen] = useState<Row | null>(null);
  const [state, setState] = useState<"idle" | "loading" | "failed">("idle");
  const box = useDismissPopover(open, useCallback(() => setOpen(false), []));
  const input = useRef<HTMLInputElement>(null);
  const filter = new URLSearchParams({ ...ref.params, ...query }).toString();

  useEffect(() => {
    if (!open) return;
    let current = true;
    setState("loading");
    const wait = setTimeout(() => {
      const sp = new URLSearchParams(filter);
      if (ref.search !== false) {
        sp.set("page_size", "20");
        if (q) sp.set("q", q);
      }
      apiFetchPage<Row>(`${ref.api}?${sp}`)
        .then((r) => {
          if (!current) return;
          const needle = q.toLowerCase();
          setRows(ref.search === false && q ? r.data.filter((x) => `${ref.label(x, false)} ${ref.label(x, true)} ${ref.hint?.(x, km) ?? ""}`.toLowerCase().includes(needle)) : r.data);
          setState("idle");
        })
        .catch(() => current && setState("failed"));
    }, q ? 250 : 0);
    return () => {
      current = false;
      clearTimeout(wait);
    };
  }, [open, q, filter, ref, km]);

  const text = chosen && chosen.id === value ? ref.label(chosen, km) : value ? label || "…" : "";

  return (
    <div className="relative" ref={box}>
      <Input
        ref={input}
        id={id}
        role="combobox"
        aria-expanded={open}
        aria-controls={`${name}-list`}
        autoComplete="off"
        className="pr-16"
        placeholder={placeholder}
        value={open ? q : text}
        required={required && !value}
        onFocus={() => { setQ(""); setOpen(true); }}
        onChange={(e) => { setQ(e.target.value); setOpen(true); }}
        onKeyDown={(e) => {
          if (e.key === "Escape" && open) { e.stopPropagation(); setOpen(false); }
          if (e.key === "Enter" && open) {
            e.preventDefault();
            if (rows[0]) { setChosen(rows[0]); onChange(rows[0].id, rows[0]); setOpen(false); input.current?.blur(); }
          }
        }}
      />
      <span className="absolute inset-y-0 right-2 flex items-center gap-1 text-muted-foreground">
        {value && !open && (
          <button type="button" aria-label={tr("Clear")} className="grid size-6 cursor-pointer place-items-center rounded hover:bg-accent" onClick={() => { setChosen(null); onChange("", null); }}>
            <X className="size-3.5" />
          </button>
        )}
        <ChevronDown className="pointer-events-none size-4" />
      </span>
      {open && (
        <ul id={`${name}-list`} role="listbox" className="absolute z-30 mt-1 max-h-64 w-full min-w-56 overflow-y-auto rounded-lg border border-border bg-popover p-1 text-sm text-popover-foreground shadow-xl">
          {rows.map((r) => (
            <li key={r.id} role="option" aria-selected={r.id === value}>
              <button
                type="button"
                className={cn("flex w-full cursor-pointer flex-col rounded-md px-2.5 py-1.5 text-left hover:bg-accent", r.id === value && "bg-accent")}
                onMouseDown={(e) => e.preventDefault()}
                onClick={() => { setChosen(r); onChange(r.id, r); setOpen(false); input.current?.blur(); }}
              >
                <span className="khmer-safe">{ref.label(r, km)}</span>
                {ref.hint?.(r, km) && <span className="text-xs text-muted-foreground khmer-safe">{ref.hint(r, km)}</span>}
              </button>
            </li>
          ))}
          {rows.length === 0 && (
            <li className="px-2.5 py-3 text-center text-xs text-muted-foreground khmer-safe">
              {state === "loading" ? tr("Searching...") : state === "failed" ? tr("The list could not be loaded") : tr("Nothing found")}
            </li>
          )}
        </ul>
      )}
    </div>
  );
}
