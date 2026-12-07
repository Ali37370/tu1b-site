// Records a smooth scroll through the live TU1B site, frame by frame (30 fps).
import { chromium } from "playwright";
import fs from "node:fs";
const URL = "https://tu1b-live.netlify.app/";
const FPS = 30, DUR = 15;
fs.mkdirSync("frames", { recursive: true });
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 390, height: 734 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
await ctx.addInitScript(() => { try { localStorage.setItem("tu1b_lang", "ar"); sessionStorage.setItem("tu1b_intro2", "1"); } catch {} });
const p = await ctx.newPage();
await p.goto(URL, { waitUntil: "load", timeout: 90000 });
await p.waitForTimeout(3500);
// warm up: scroll through once so lazy images load, then back to top
const H = await p.evaluate(() => document.documentElement.scrollHeight);
for (let y = 0; y < H; y += 500) { await p.evaluate((yy) => window.scrollTo({ top: yy, behavior: "instant" }), y); await p.waitForTimeout(120); }
const removed = await p.evaluate(() => {
  const out = [];
  const kill = (el) => { out.push(el.tagName + "." + String(el.className).slice(0, 40)); el.remove(); };
  document.querySelectorAll("iframe").forEach((f) => { if (!/kick|youtube/.test(f.src || "")) kill(f); });
  document.querySelectorAll("body *").forEach((el) => { if (/^NETLIFY/i.test(el.tagName) || /netlify/i.test(el.id || "")) kill(el); });
  [...document.querySelectorAll("body *")].filter((el) => /Powered by Netlify/i.test(el.textContent || "") && el.children.length < 6).forEach((el) => { let a = el; while (a.parentElement && a.parentElement !== document.body && getComputedStyle(a).position !== "fixed") a = a.parentElement; kill(a); });
  return out;
});
console.log("removed", removed);
await p.addStyleTag({ content: "[class*=netlify i],[id*=netlify i]{display:none!important}" });
await p.evaluate(() => window.scrollTo({ top: 0, behavior: "instant" })); await p.waitForTimeout(1500);
const top = (id) => p.evaluate((i) => { const e = document.getElementById(i); return e ? e.getBoundingClientRect().top + scrollY - 70 : null; }, id);
const vh = 734;
const stops = [0];
for (const id of ["live", "goal", "about", "content", "schedule"]) { const t = await top(id); if (t != null && t > stops[stops.length - 1] + 200) stops.push(t); }
const maxY = (await p.evaluate(() => document.documentElement.scrollHeight)) - vh;
stops.push(maxY);
console.log("stops", stops, "maxY", maxY);
// timeline: hold 1.2s on hero, then move between stops with ease and short holds, finish by 14.4s
const holdFirst = 1.2, endHold = 0.6, segs = stops.length - 1;
const avail = DUR - holdFirst - endHold;
const per = avail / segs, moveFrac = 0.72;
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
function yAt(t) {
  if (t <= holdFirst) return 0;
  t -= holdFirst;
  const i = Math.min(segs - 1, Math.floor(t / per));
  const lt = (t - i * per) / per;
  const k = Math.min(1, lt / moveFrac);
  return stops[i] + (stops[i + 1] - stops[i]) * ease(k);
}
const N = FPS * DUR;
for (let f = 0; f < N; f++) {
  const y = Math.round(yAt(f / FPS));
  await p.evaluate((yy) => window.scrollTo({ top: yy, behavior: "instant" }), y);
  await p.waitForTimeout(28);
  await p.screenshot({ path: `frames/${String(f).padStart(4, "0")}.png` });
}
await b.close();
console.log("frames", N);
