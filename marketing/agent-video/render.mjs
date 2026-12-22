// Renders scenes.html frame by frame (deterministic, via window.render(t)) into a silent MP4.
// Usage: node render.mjs out/frames.mp4 [fps] [seconds]
//        STILLS="2,9,16,22" node render.mjs out/still   → out/still-2.png … for checking frames
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, "../../frontend/package.json"));
const { chromium } = require("playwright");

const [outFile = "out/frames.mp4", fpsArg = "30", secArg = "24"] = process.argv.slice(2);
const fps = Number(fpsArg), total = Math.round(Number(secArg) * fps);

const browser = await chromium.launch({ channel: "chrome", args: ["--allow-file-access-from-files"] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(path.join(here, "scenes.html")).href);
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(300);

if (process.env.STILLS) {
  for (const t of process.env.STILLS.split(",").map(Number)) {
    await page.evaluate((x) => window.render(x), t);
    await page.screenshot({ path: `${outFile}-${t}.png` });
  }
  await browser.close();
  process.exit(0);
}

const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-",
  "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "18", outFile], { stdio: ["pipe", "inherit", "inherit"] });

for (let f = 0; f < total; f++) {
  await page.evaluate((t) => window.render(t), f / fps);
  const buf = await page.screenshot({ type: "jpeg", quality: 95 });
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
  if (f % (fps * 4) === 0) process.stdout.write(`frame ${f}/${total}\n`);
}
ff.stdin.end();
await new Promise((r) => ff.on("close", r));
await browser.close();
console.log("wrote", outFile);
