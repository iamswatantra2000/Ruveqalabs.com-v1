// Unit-style checks for Ask the docs prompt building (no Next, no network, no API key).
// Run: node src/features/docs/ask/prompt.check.mjs   (Node ≥ 23 strips the TypeScript types.)
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync } from "node:fs";
import path from "node:path";

import {
  buildCorpus,
  CitationRewriter,
  NOT_COVERED,
  stripTodo,
  SYSTEM_PROMPT,
  validQuestion,
} from "./prompt.ts";

// Question validation: 1–500 characters after trimming.
assert.equal(validQuestion("  What is 8D?  "), "What is 8D?");
assert.equal(validQuestion(""), undefined);
assert.equal(validQuestion("   "), undefined);
assert.equal(validQuestion("x".repeat(500))?.length, 500);
assert.equal(validQuestion("x".repeat(501)), undefined);
assert.equal(validQuestion(42), undefined);

// [!TODO] blocks never reach the model; other callouts stay.
const body = "Intro.\n\n> [!NOTE] Keep me.\n\n> [!TODO] Confirm: secret\n> second line\n\nAfter.";
const stripped = stripTodo(body);
assert.ok(!stripped.includes("TODO") && !stripped.includes("secret") && !stripped.includes("second line"));
assert.ok(stripped.includes("> [!NOTE] Keep me.") && stripped.includes("After."));

// Corpus from the real content folder (all pages, as `next dev` would see them).
const dir = path.resolve(import.meta.dirname, "../../../../content/docs");
const pages = [];
for (const section of readdirSync(dir)) {
  if (!statSync(path.join(dir, section)).isDirectory()) continue;
  for (const file of readdirSync(path.join(dir, section)).filter((f) => f.endsWith(".mdx"))) {
    const raw = readFileSync(path.join(dir, section, file), "utf8");
    const title = /^title:\s*"?(.+?)"?\s*$/m.exec(raw)?.[1] ?? file;
    pages.push({ title, href: `/docs/${section}/${file.replace(/\.mdx$/, "")}`, body: raw.replace(/^---[\s\S]*?---\n/, "") });
  }
}
const corpus = buildCorpus(pages);
assert.ok(pages.length > 0);
assert.ok(corpus.startsWith("<documentation>") && corpus.endsWith("</documentation>"));
assert.equal((corpus.match(/<page n="/g) ?? []).length, pages.length);
assert.ok(!/\[!TODO\]/.test(corpus), "no [!TODO] in the corpus");
assert.ok(corpus.includes('url="/docs/quality/8d-method"'));
assert.equal(buildCorpus(pages), corpus, "corpus is deterministic (cache-stable)");
assert.ok(SYSTEM_PROMPT.includes(NOT_COVERED) && !/\d{4}-\d{2}-\d{2}/.test(SYSTEM_PROMPT), "stable system prompt");

// Citations renumber in order of first use, across split deltas; unknown pages drop.
const three = [
  { title: "A", href: "/docs/a", body: "" },
  { title: "B", href: "/docs/b", body: "" },
  { title: "C", href: "/docs/c", body: "" },
];
const r = new CitationRewriter(three);
let out = r.push("Contain the range [");
out += r.push("3]. Trace back [1");
out += r.push("][3] and [9]. ");
out += r.push("Done [1]");
out += r.end();
assert.equal(out, "Contain the range [1]. Trace back [2][1] and . Done [2]");
assert.deepEqual(r.sources(), [
  { n: 1, title: "C", href: "/docs/c" },
  { n: 2, title: "A", href: "/docs/a" },
]);

console.log(`ask prompt checks passed · ${pages.length} pages · corpus ${corpus.length} chars (~${Math.round(corpus.length / 4)} tokens)`);
