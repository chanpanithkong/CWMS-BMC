"use client";

import React, { useCallback, useRef, useState } from "react";
import { Check, ChevronDown } from "lucide-react";
import { useAuth } from "@/components/auth-provider";
import { useDismissPopover } from "@/components/ui";
import { LANGUAGES } from "@/lib/i18n";

/** Crisp inline SVG country flags so Windows never renders fallback two-letter emoji codes. */
function CountryFlag({ code, className = "h-3.5 w-5" }: { code: string; className?: string }) {
  if (code === "km") {
    return (
      <svg viewBox="0 0 24 16" className={`${className} shrink-0 rounded-[2px] ring-1 ring-black/15`} aria-hidden="true">
        <rect width="24" height="16" fill="#032EA1" />
        <rect y="4" width="24" height="8" fill="#E00025" />
        <path d="M7.5 11.2h9v-.9h-.8V8.5l-.9-.9-.6.7V7l-.8-1-.8 1v-.8L12 5.1l-.6 1.1V7l-.8-1-.8 1v1.3l-.6-.7-.9.9v1.8h-.8v.9z" fill="#FFFFFF" />
      </svg>
    );
  }
  if (code === "zh") {
    return (
      <svg viewBox="0 0 24 16" className={`${className} shrink-0 rounded-[2px] ring-1 ring-black/15`} aria-hidden="true">
        <rect width="24" height="16" fill="#DE2910" />
        <polygon points="4.5,2.2 5.1,4.1 7.1,4.1 5.5,5.2 6.1,7.1 4.5,5.9 2.9,7.1 3.5,5.2 1.9,4.1 3.9,4.1" fill="#FFDE00" />
        <circle cx="8.6" cy="2.6" r="0.65" fill="#FFDE00" />
        <circle cx="9.8" cy="4.1" r="0.65" fill="#FFDE00" />
        <circle cx="9.8" cy="6.0" r="0.65" fill="#FFDE00" />
        <circle cx="8.6" cy="7.5" r="0.65" fill="#FFDE00" />
      </svg>
    );
  }
  // Default: UK flag for English (en)
  return (
    <svg viewBox="0 0 24 16" className={`${className} shrink-0 rounded-[2px] ring-1 ring-black/15`} aria-hidden="true">
      <rect width="24" height="16" fill="#012169" />
      <path d="M0 0L24 16M24 0L0 16" stroke="#FFFFFF" strokeWidth="3.2" />
      <path d="M0 0L24 16M24 0L0 16" stroke="#C8102E" strokeWidth="1.6" />
      <path d="M12 0V16M0 8H24" stroke="#FFFFFF" strokeWidth="4.8" />
      <path d="M12 0V16M0 8H24" stroke="#C8102E" strokeWidth="2.8" />
    </svg>
  );
}

/** Dropdown to choose the language of the screens. Every language names itself with its country flag. */
export function LanguageMenu({ className = "", align = "right" }: { className?: string; align?: "left" | "right" }) {
  const { lang, setLang, tr } = useAuth();
  const [open, setOpen] = useState(false);
  const trigger = useRef<HTMLButtonElement | null>(null);
  const box = useDismissPopover(open, useCallback(() => setOpen(false), []));
  const current = LANGUAGES.find((l) => l.code === lang) || LANGUAGES[0];

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    if (!open) return setOpen(true);
    const items = Array.from(box.current?.querySelectorAll<HTMLButtonElement>("[role=menuitemradio]") || []);
    const step = e.key === "ArrowDown" ? 1 : -1;
    const at = items.indexOf(document.activeElement as HTMLButtonElement);
    items[(at + step + items.length) % items.length]?.focus();
  };

  return (
    <div ref={box} onKeyDown={onKeyDown} className={`relative shrink-0 ${className}`}>
      <button
        ref={trigger}
        type="button"
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label={`${tr("Language")}: ${current.name}`}
        onClick={() => setOpen((v) => !v)}
        className="khmer-safe inline-flex h-10 shrink-0 items-center gap-2 whitespace-nowrap rounded-full border border-border bg-card px-3 text-xs font-medium text-foreground shadow-[0_1px_2px_0_rgb(0_0_0/0.04)] transition-colors hover:border-primary/40"
      >
        <CountryFlag code={current.code} />
        <span lang={current.code}>{current.name}</span>
        <ChevronDown className={`size-3.5 shrink-0 text-muted-foreground transition-transform ${open ? "rotate-180" : ""}`} />
      </button>
      {open ? (
        <div role="menu" aria-label={tr("Language")} className={`absolute z-50 mt-2 w-44 ${align === "right" ? "right-0" : "left-0"} space-y-0.5 rounded-xl border border-border bg-popover p-1.5 text-popover-foreground shadow-xl`}>
          {LANGUAGES.map((l) => (
            <button
              key={l.code}
              type="button"
              role="menuitemradio"
              aria-checked={l.code === lang}
              lang={l.code}
              onClick={() => {
                setLang(l.code);
                setOpen(false);
                trigger.current?.focus();
              }}
              className={`khmer-safe flex w-full items-center justify-between gap-2 whitespace-nowrap rounded-lg px-2.5 py-2 text-left text-sm transition-colors ${
                l.code === lang ? "bg-accent font-semibold text-primary" : "hover:bg-muted/70"
              }`}
            >
              <span className="inline-flex items-center gap-2">
                <CountryFlag code={l.code} />
                <span>{l.name}</span>
              </span>
              {l.code === lang ? <Check className="size-3.5 shrink-0" /> : null}
            </button>
          ))}
        </div>
      ) : null}
    </div>
  );
}
