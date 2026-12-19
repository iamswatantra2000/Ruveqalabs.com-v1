"use client";

import { ImagePlus } from "lucide-react";
import { useRef, useState } from "react";

import { PhotoGrid } from "./photo-grid";
import { useAct } from "./use-act";
import { btn, Problem, Spin } from "@/features/ncr/flow-ui";
import { apiDelete, apiUpload } from "@/lib/api/client";
import type { NcrDetail, PhotoSection } from "@/lib/api/types";

/** One section's photos, with adding and removing while the section can still change. */
export function Photos({ ncr, section, live }: { ncr: NcrDetail; section: PhotoSection; live: boolean }) {
  const { busy, problem, run } = useAct();
  const any = ncr.photos.some((p) => p.section === section);
  if (!any && !live) return null;
  return (
    <div className="flex flex-col gap-5">
      <PhotoGrid
        ncr={ncr}
        section={section}
        extra={
          live
            ? (p) => (
                <button
                  type="button"
                  aria-label={`Remove the photo: ${p.caption}`}
                  className="shrink-0 font-medium text-accent-fg hover:underline"
                  disabled={!!busy}
                  onClick={() => void run(`rm-${p.id}`, () => apiDelete(`/ncrs/${ncr.id}/photos/${p.id}`))}
                >
                  {busy === `rm-${p.id}` ? "Removing…" : "Remove"}
                </button>
              )
            : undefined
        }
      />
      <Problem text={problem} />
      {live && <AddPhoto ncrId={ncr.id} section={section} />}
    </div>
  );
}

/** Pick a photo, say what it shows, add it. The caption is what the customer reads under it. */
function AddPhoto({ ncrId, section }: { ncrId: string; section: PhotoSection }) {
  const { busy, problem, run } = useAct();
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [caption, setCaption] = useState("");

  function clear() {
    setFile(null);
    setCaption("");
    if (input.current) input.current.value = "";
  }

  async function add() {
    if (!file) return;
    const form = new FormData();
    form.append("section", section);
    form.append("caption", caption);
    form.append("file", file);
    if (await run("add", () => apiUpload(`/ncrs/${ncrId}/photos`, form))) clear();
  }

  return (
    <div className="flex flex-col gap-4">
      <input ref={input} type="file" accept="image/jpeg,image/png,image/webp" aria-label="Photo" className="sr-only" tabIndex={-1} onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
      {file ? (
        <form
          className="flex flex-col gap-4 rounded-[12px] border border-subtle p-5"
          onSubmit={(e) => {
            e.preventDefault();
            void add();
          }}
        >
          <label className="flex flex-col gap-2 type-caption text-fg-secondary">
            What does {file.name} show?
            <input autoFocus value={caption} onChange={(e) => setCaption(e.target.value)} placeholder="e.g. Crack at the flange, returned part" maxLength={200} className="pt-field type-body" />
          </label>
          <div className="flex justify-end gap-3">
            <button type="button" className={btn.ghostSm} onClick={clear}>
              Cancel
            </button>
            <button type="submit" className={btn.primarySm} disabled={!!busy || caption.trim().length < 3}>
              <Spin on={busy === "add"} /> Add photo
            </button>
          </div>
        </form>
      ) : (
        <button type="button" className={`${btn.ghostSm} self-start`} onClick={() => input.current?.click()}>
          <ImagePlus aria-hidden size={15} strokeWidth={2} /> Add a photo
        </button>
      )}
      <Problem text={problem} />
    </div>
  );
}
