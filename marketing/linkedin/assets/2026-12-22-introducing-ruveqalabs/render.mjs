// node render.mjs stills 2.5,7.5,...            -> still-<t>.png
// node render.mjs part <from frame> <to frame> <out.mp4>   (25 fps)
import { spawn } from "node:child_process"; import { createRequire } from "node:module"; import path from "node:path"; import { fileURLToPath, pathToFileURL } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url)), { chromium } = createRequire(path.join(here, "../../../../frontend/package.json"))("playwright");
const b = await chromium.launch({ channel: "chrome", args: ["--allow-file-access-from-files"] }), p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
await p.goto(pathToFileURL(path.join(here, "scenes.html")).href); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
const [mode, a, z, out] = process.argv.slice(2);
if (mode === "stills") { for (const t of a.split(",")) { await p.evaluate((x) => render(x), +t); await p.screenshot({ path: `${process.env.OUT || here}/still-${t}.png` }); } }
else { const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", "25", "-c:v", "mjpeg", "-i", "-", "-threads", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "17", out], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = +a; f < +z; f++) { await p.evaluate((x) => render(x), f / 25); const i = await p.screenshot({ type: "jpeg", quality: 94 }); if (!ff.stdin.write(i)) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); }
await b.close();
