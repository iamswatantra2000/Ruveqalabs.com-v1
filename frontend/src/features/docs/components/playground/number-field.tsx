"use client";

import { useId } from "react";

/** Number input used by the calculators. Keeps the raw text so a half-typed value isn't
 *  rewritten; the caller parses it. Invalid → danger border + message (aria-invalid). */
export function NumberField({
  label,
  unit,
  value,
  onChange,
  error,
}: {
  label: string;
  unit?: string;
  value: string;
  onChange: (v: string) => void;
  error?: string;
}) {
  const id = useId();
  return (
    <div className="flex min-w-0 flex-col gap-1">
      <label htmlFor={id} className="type-docs-caption text-fg-secondary">
        {label}
      </label>
      <div
        className={`flex min-h-10 items-center gap-2 rounded-input border bg-canvas px-3 has-[:focus-visible]:shadow-focus [[data-density=floor]_&]:min-h-docs-target ${
          error ? "border-danger-border" : "border-control"
        }`}
      >
        <input
          id={id}
          inputMode="decimal"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? `${id}-err` : undefined}
          className="w-full min-w-0 bg-transparent type-docs-code text-[14px] text-fg-primary outline-none"
        />
        {unit ? <span className="type-docs-caption text-fg-muted">{unit}</span> : null}
      </div>
      {error ? (
        <p id={`${id}-err`} className="!m-0 type-docs-caption text-danger-fg">
          {error}
        </p>
      ) : null}
    </div>
  );
}

/** Parses a field: a finite number ≥ min, or an error message. */
export function parseField(v: string, min = 0): { n: number; error?: undefined } | { n: null; error: string } {
  const n = Number(v.replace(",", "."));
  if (v.trim() === "" || !Number.isFinite(n)) return { n: null, error: "Enter a number." };
  if (n < min) return { n: null, error: `Enter ${min} or more.` };
  return { n };
}
