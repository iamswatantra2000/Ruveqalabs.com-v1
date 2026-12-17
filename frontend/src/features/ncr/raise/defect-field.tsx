"use client";

import { useState } from "react";

import type { DefectChoice } from "@/lib/api/types";

const OTHER = "\u0000other";

/** The plant's own defects (Plant settings), or any other word when the list doesn't have it yet. */
export function DefectField({ id, choices, value, onChange }: { id: string; choices: DefectChoice[]; value: string; onChange: (v: string) => void }) {
  const listed = choices.some((d) => d.code === value);
  const [other, setOther] = useState(false);
  const typing = choices.length === 0 || other || (value !== "" && !listed);
  return (
    <>
      {choices.length > 0 && (
        <select
          id={id}
          value={typing ? OTHER : value}
          className="pt-field"
          onChange={(e) => {
            setOther(e.target.value === OTHER);
            onChange(e.target.value === OTHER ? "" : e.target.value);
          }}
        >
          <option value="">Choose a defect</option>
          {choices.map((d) => (
            <option key={d.code} value={d.code}>
              {d.name ? `${d.name} (${d.code})` : d.code}
            </option>
          ))}
          <option value={OTHER}>Something else</option>
        </select>
      )}
      {typing && (
        <input
          id={choices.length ? undefined : id}
          aria-label={choices.length ? "The defect" : undefined}
          value={value}
          maxLength={40}
          autoFocus={other}
          placeholder="Code or word"
          onChange={(e) => onChange(e.target.value)}
          className="pt-field"
        />
      )}
    </>
  );
}
