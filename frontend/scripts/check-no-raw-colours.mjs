// Fails if any source file under src/ hard-codes a colour (CLAUDE.md: Signal semantic tokens
// only). Signal itself lives in design-system/signal and is imported, so nothing here needs one.
import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../src");
const PATTERNS = [
  [/#[0-9a-fA-F]{3,8}(?![0-9a-zA-Z_-])/, "hex colour"],
  [/\b(?:rgba?|hsla?|oklch|oklab|lab|lch|hwb|color)\(/, "colour function"],
  [/\b(?:bg|text|border|ring|fill|stroke|from|to|via|outline|shadow|decoration)-\[(?:#|rgb|hsl|oklch)/, "arbitrary colour class"],
];

function* files(dir) {
  for (const name of readdirSync(dir)) {
    const full = path.join(dir, name);
    if (statSync(full).isDirectory()) yield* files(full);
    else if (/\.(tsx?|css|mjs)$/.test(name)) yield full;
  }
}

const problems = [];
for (const file of files(ROOT)) {
  readFileSync(file, "utf8")
    .split("\n")
    .forEach((line, i) => {
      for (const [re, what] of PATTERNS) {
        if (re.test(line)) problems.push(`${path.relative(process.cwd(), file)}:${i + 1}: ${what}: ${line.trim()}`);
      }
    });
}

if (problems.length) {
  console.error(`Use Signal semantic tokens, not raw colours:\n${problems.join("\n")}`);
  process.exit(1);
}
console.log("No raw colours in src/.");
