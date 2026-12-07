import { chromium } from "playwright";
import fs from "node:fs"; import path from "node:path";
const dir = path.dirname(new URL(import.meta.url).pathname);
fs.mkdirSync("ov", { recursive: true });
const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
const errs = []; p.on("pageerror", (e) => errs.push(e.message));
await p.goto("file://" + dir + "/overlay.html"); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
for (let f = 0; f < 900; f++) {
  await p.evaluate((t) => window.renderAt(t), f / 30);
  await p.screenshot({ path: `ov/${String(f).padStart(4, "0")}.png`, omitBackground: true });
}
console.log("overlay frames 900", errs);
await b.close();
