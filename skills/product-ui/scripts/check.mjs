#!/usr/bin/env bun
// product-ui browser proof: generic render + accessibility/UX checks, zero deps.
// Usage: bun scripts/check.mjs <file.html> [--scheme dark|light] [--out DIR] [--states]
//        bun scripts/check.mjs --url http://127.0.0.1:3000/path [same options]
//        [--wait ms] [--wait-for selector] [--timeout ms]
//        [--flows flow.json] [--json report.json] [--frames 0,120,320]
// Proves 1440x900 desktop + true 390x844 mobile + 320x568 narrow + 720px (200% zoom)
// layouts (CDP device metrics), writes 1440/390 PNGs, reports horizontal overflow,
// console errors, text contrast, heading order, unnamed/unfocusable controls,
// <12px text, <24px desktop / <44px touch targets, broken images, failed network
// requests and [data-state-panel] hidden states.
// Hard floor checks exit 1. Heuristic checks (first-viewport halo, radius/divider
// family, art placement, sticky-header collision, icon centering, app-home showcase)
// are report-only: printed as `report <viewport>: ...` lines and recorded in --json.
// --json writes a deterministic per-viewport metrics/findings report.
// --frames captures extra desktop PNGs (desktop-<scheme>-frame-<ms>.png) at
// cumulative wait offsets after the standard desktop capture.
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, existsSync, rmSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import os from "node:os";

const args = process.argv.slice(2);
const valueFlags = new Set(["--url", "--scheme", "--out", "--wait", "--wait-for", "--timeout", "--flows", "--json", "--frames"]);
const opt = (name, def) => {
  const i = args.indexOf("--" + name);
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith("--") ? args[i + 1] : def;
};
const urlOpt = opt("url", null);
const file = args.find((a, i) => !a.startsWith("--") && !valueFlags.has(args[i - 1]));
if (urlOpt && file) { console.error("usage: pass either <file.html> or --url <url>, not both"); process.exit(2); }
if (!urlOpt && (!file || !existsSync(file))) {
  console.error("usage: bun scripts/check.mjs <file.html> | --url <url> [--scheme dark|light] [--out DIR] [--states] [--wait ms] [--wait-for selector] [--timeout ms] [--flows flow.json] [--json report.json] [--frames 0,120]");
  process.exit(2);
}
if (urlOpt && !/^https?:\/\//i.test(urlOpt)) { console.error("--url must start with http:// or https://"); process.exit(2); }
const scheme = opt("scheme", "dark");
if (scheme !== "dark" && scheme !== "light") { console.error("--scheme must be dark or light"); process.exit(2); }
const outDir = opt("out", "/tmp/ui-check");
const showStates = args.includes("--states");
const waitParsed = Number(opt("wait", 900));
const waitMs = Number.isFinite(waitParsed) ? Math.max(0, waitParsed) : 900;
const timeoutMs = Math.max(1000, Number(opt("timeout", 15000)) || 15000);
const waitFor = opt("wait-for", "");
const flowsFile = opt("flows", null);
const jsonPath = opt("json", null);
if (args.includes("--json") && !jsonPath) { console.error("--json requires a report path"); process.exit(2); }
const framesRaw = opt("frames", null);
if (args.includes("--frames") && framesRaw === null) { console.error("--frames requires a comma-separated list of ms offsets"); process.exit(2); }
const frames = framesRaw === null ? [] : [...new Set(framesRaw.split(",").map(s => s.trim()).filter(Boolean).map(Number))].sort((a, b) => a - b);
if (framesRaw !== null && (!frames.length || frames.some(n => !Number.isFinite(n) || n < 0))) {
  console.error("--frames must be a comma-separated list of non-negative ms values");
  process.exit(2);
}
const url = urlOpt || ("file://" + resolve(file));
const sleep = ms => new Promise(r => setTimeout(r, ms));

if (urlOpt) {
  const deadline = Date.now() + timeoutMs;
  let ready = false, lastErr = "";
  while (Date.now() < deadline) {
    try { await fetch(url, { method: "GET", redirect: "manual" }); ready = true; break; }
    catch (e) { lastErr = e?.message || String(e); await sleep(250); }
  }
  if (!ready) { console.error(`dev server not reachable at ${url} within ${timeoutMs}ms${lastErr ? `: ${lastErr}` : ""}`); process.exit(2); }
}
mkdirSync(outDir, { recursive: true });

const chrome = [
  process.env.CHROME_PATH,
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
].find(p => p && existsSync(p));
if (!chrome) { console.error("CHROME_PATH not set and no Chrome/Chromium found"); process.exit(2); }

const profile = mkdtempSync(os.tmpdir() + "/ui-check-");
const activePortFile = profile + "/DevToolsActivePort";
const proc = spawn(chrome, [
  "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--no-first-run",
  "--disable-extensions", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "about:blank",
], { stdio: ["ignore", "ignore", "pipe"] });
let chromeStderr = "", spawnError = null, exited = null;
proc.stderr.on("data", d => { chromeStderr = (chromeStderr + d).slice(-2000); });
proc.once("error", e => { spawnError = e; });
proc.once("exit", (code, signal) => { exited = { code, signal }; });
const chromeDetail = () => {
  const bits = [];
  if (spawnError) bits.push(`spawn error: ${spawnError.message}`);
  if (exited) bits.push(`exited code=${exited.code} signal=${exited.signal}`);
  if (chromeStderr.trim()) bits.push(chromeStderr.trim().split(/\r?\n/).slice(-3).join(" | "));
  return bits.length ? ` (${bits.join("; ")})` : "";
};
async function findTarget() {
  // --remote-debugging-port=0 lets Chrome pick a free port, written to DevToolsActivePort
  // in the profile dir, so concurrent check.mjs launches never collide.
  const deadline = Date.now() + 30000;
  let port = null;
  while (Date.now() < deadline) {
    if (spawnError || exited) throw new Error("Chrome stopped before DevTools started" + chromeDetail());
    if (port === null) {
      try {
        const p = Number(readFileSync(activePortFile, "utf8").split(/\r?\n/)[0]);
        if (Number.isInteger(p) && p > 0) port = p;
      } catch {}
    }
    if (port !== null) {
      try {
        const r = await fetch(`http://127.0.0.1:${port}/json/list`);
        if (r.ok) {
          const list = await r.json();
          const page = list.find(t => t.type === "page");
          if (page) return page;
        }
      } catch {}
    }
    await sleep(40);
  }
  throw new Error("Chrome DevTools endpoint did not start within 30s" + chromeDetail());
}
let target;
try { target = await findTarget(); }
catch (e) {
  try { proc.kill(); } catch {}
  try { rmSync(profile, { recursive: true, force: true }); } catch {}
  throw e;
}
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0; const pending = new Map(); const events = [];
ws.onmessage = e => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  else if (m.method) events.push(m);
};
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });

await send("Page.enable");
await send("Runtime.enable");
await send("Log.enable");
await send("Network.enable");

const noise = /(\[vite\]|\[hmr\]|webpack|hot-update|react devtools|download the react devtools)/i;
const nextFrame = () => send("Runtime.evaluate", {
  expression: "new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))",
  awaitPromise: true,
}).catch(() => {});
async function waitReady() {
  const deadline = Date.now() + Math.max(5000, waitMs + 4000);
  const selExpr = waitFor ? JSON.stringify(waitFor) : "null";
  while (Date.now() < deadline) {
    const r = await send("Runtime.evaluate", {
      expression: `(() => ({ ready: document.readyState === "complete", sel: (${selExpr}) ? !!document.querySelector(${selExpr}) : true }))()`,
      returnByValue: true,
    });
    const v = r.result?.result?.value;
    if (v && v.ready && v.sel) break;
    await sleep(30);
  }
  if (waitFor) {
    const r = await send("Runtime.evaluate", { expression: `!!document.querySelector(${JSON.stringify(waitFor)})`, returnByValue: true });
    if (!r.result?.result?.value) console.error(`warning: --wait-for not found: ${waitFor}`);
  }
  let stable = 0;
  const netDeadline = Date.now() + 2500;
  while (stable < 3 && Date.now() < netDeadline) {
    const inFlight = new Set();
    for (const e of events) {
      if (e.method === "Network.requestWillBeSent" && e.params?.type !== "WebSocket") inFlight.add(e.params?.requestId);
      else if (e.method === "Network.loadingFinished" || e.method === "Network.loadingFailed") inFlight.delete(e.params?.requestId);
    }
    if (inFlight.size === 0) stable++; else stable = 0;
    if (stable < 3) await sleep(40);
  }
  try { await send("Runtime.evaluate", { expression: "document.fonts && document.fonts.ready", awaitPromise: true, timeout: 1500 }); } catch {}
  await nextFrame();
  await sleep(Math.min(waitMs, 900));
}

// Runs inside the page. Kept as a source function so it stringifies without escaping bugs.
function probeInPage() {
  const vw = innerWidth, vh = innerHeight;
  const vis = el => {
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none";
  };
  const insideScroller = el => {
    for (let p = el.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (/(auto|scroll|hidden|clip)/.test(s.overflowX)) return true;
    }
    return false;
  };
  const parseColor = s => {
    const m = String(s || "").match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
    if (p.length < 3 || p.some(v => Number.isNaN(v))) return null;
    return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
  };
  const blend = (fg, bg) => {
    const a = fg[3] + bg[3] * (1 - fg[3]);
    if (a <= 0) return [255, 255, 255, 0];
    return [(fg[0] * fg[3] + bg[0] * bg[3] * (1 - fg[3])) / a, (fg[1] * fg[3] + bg[1] * bg[3] * (1 - fg[3])) / a, (fg[2] * fg[3] + bg[2] * bg[3] * (1 - fg[3])) / a, a];
  };
  const lum = c => {
    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const contrast = (a, b) => { const la = lum(a), lb = lum(b); return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05); };
  const effectiveBg = el => {
    const chain = [];
    for (let p = el; p && p.nodeType === 1; p = p.parentElement) chain.unshift(p);
    let bg = [255, 255, 255, 1];
    for (const p of chain) {
      const cs = getComputedStyle(p);
      if (cs.backgroundImage && cs.backgroundImage !== "none") return null;
      const c = parseColor(cs.backgroundColor);
      if (c && c[3] > 0) bg = blend(c, bg);
    }
    return bg;
  };
  const out = { sw: document.documentElement.scrollWidth, iw: vw, overflowEls: [], bleed: [], small: [], tiny: [], noname: [], unfocusable: [], contrast: [], headings: [], broken: [], statePanels: [], offcenter: [], doubleLine: [], mixedRadius: [], nestedRadius: [], stickyUnderHeader: [], appHome: [], halo: null, metrics: null };
  const vwNow = document.documentElement.clientWidth;
  document.querySelectorAll('[data-bleed="full"]').forEach(el => {
    if (!vis(el)) return;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    const pad = ["paddingLeft", "paddingRight", "paddingTop", "paddingBottom"].reduce((s, k) => s + (parseFloat(cs[k]) || 0), 0);
    const marg = ["marginLeft", "marginRight", "marginTop", "marginBottom"].reduce((s, k) => s + (parseFloat(cs[k]) || 0), 0);
    if (r.left > 1 || r.right < vwNow - 1 || pad > 0.5 || marg > 0.5) {
      out.bleed.push((el.className || el.tagName).slice(0, 40) + ` ${Math.round(r.left)}..${Math.round(r.right)}/${vwNow} pad=${pad} margin=${marg}`);
    }
  });
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el) || el.closest("svg") || el.closest(".skip") || insideScroller(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > vw + 2 || r.left < -2) {
      if (out.overflowEls.length < 4) {
        out.overflowEls.push((el.tagName + "." + (el.className || "")).slice(0, 50) + " " + Math.round(r.left) + ".." + Math.round(r.right));
      }
    }
  }
  document.querySelectorAll("a,button,input,select,textarea,[role=button],[role=tab],[role=link]").forEach(el => {
    if (!vis(el) || el.type === "hidden") return;
    const r = el.getBoundingClientRect();
    const imgAlt = el.querySelector("img[alt]")?.getAttribute("alt") || "";
    const label = (el.getAttribute("aria-label") || el.getAttribute("aria-labelledby") || el.getAttribute("title") || el.innerText || el.value || imgAlt || "").trim() || (el.labels && el.labels.length);
    if (!label) out.noname.push(el.outerHTML.slice(0, 100));
    const roving = (el.getAttribute("role") || "").toLowerCase() === "tab";
    if (!el.disabled && el.tabIndex < 0 && !roving) out.unfocusable.push((el.tagName + "." + (el.className || "")).slice(0, 60) + " " + (el.outerHTML || "").slice(0, 60));
    const target = (el.labels && el.labels.length) ? el.labels[0].getBoundingClientRect() : r;
    const minTarget = vw < 500 ? 44 : 24;
    if ((Math.round(target.width) < minTarget || Math.round(target.height) < minTarget) && !(el.tagName === "A" && el.closest("p,li") && getComputedStyle(el).display === "inline")) {
      out.small.push((el.tagName + "." + (el.className || "")).slice(0, 40) + " " + Math.round(target.width) + "x" + Math.round(target.height) + " <" + minTarget + "px");
    }
  });
  document.querySelectorAll("h1,h2,h3,h4,h5,h6").forEach(el => {
    if (!vis(el)) return;
    out.headings.push({ level: Number(el.tagName.slice(1)), text: (el.textContent || "").trim().slice(0, 60) });
  });
  const textWalker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (textWalker.nextNode()) {
    const n = textWalker.currentNode;
    if (!n.textContent.trim()) continue;
    const el = n.parentElement;
    if (!el || !vis(el) || el.closest("svg,script,style,template,noscript,[aria-hidden='true']")) continue;
    const cs = getComputedStyle(el);
    const fg = parseColor(cs.color);
    const bg = effectiveBg(el);
    if (!fg || !bg) continue;
    const composite = blend(fg, bg);
    const fs = parseFloat(cs.fontSize) || 16;
    const weight = Number(cs.fontWeight) || 400;
    const large = fs >= 24 || (fs >= 18.66 && weight >= 700);
    const need = large ? 3 : 4.5;
    const ratio = contrast(composite, bg);
    if (ratio + 0.02 < need && out.contrast.length < 6) {
      out.contrast.push(`${el.tagName.toLowerCase()} "${n.textContent.trim().replace(/\s+/g, " ").slice(0, 30)}" ${ratio.toFixed(2)}:1 < ${need}:1`);
    }
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.textContent.trim()) continue;
    const el = n.parentElement;
    if (!el || !vis(el) || el.closest("svg,script,style,template") || seen.has(el)) continue;
    seen.add(el);
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 12 && out.tiny.length < 8) out.tiny.push(el.tagName + " " + fs + "px: " + n.textContent.trim().slice(0, 30));
  }
  document.querySelectorAll("img").forEach(i => {
    if (i.complete && i.naturalWidth === 0) out.broken.push((i.getAttribute("src") || "").slice(0, 80));
  });
  out.statePanels = [...document.querySelectorAll("[data-state-panel]")].map((el, i) => ({
    i,
    name: el.getAttribute("data-state-panel") || el.id || ("state-" + (i + 1)),
    hidden: el.hasAttribute("hidden"),
  }));
  // ---- heuristic report probes (report-only; printed as `report ...`, never hard) ----
  const alphaOf = c => {
    if (!c) return 0;
    const rgb = /rgba?\(([^)]+)\)/.exec(c);
    if (rgb) { const p = rgb[1].split(/[,\s/]+/).filter(Boolean).map(Number); return p.length > 3 ? p[3] : 1; }
    const srgb = /^color\(srgb\s+[\d.]+\s+[\d.]+\s+[\d.]+\s*\/\s*([\d.]+)\)$/.exec(c);
    return srgb ? Number(srgb[1]) : (c === "transparent" ? 0 : 1);
  };
  const labelOf = el => (el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (typeof el.className === "string" && el.className.trim() ? "." + el.className.trim().split(/\s+/).slice(0, 2).join(".") : "")).slice(0, 48);
  const groundBg = getComputedStyle(document.body).backgroundColor;
  const isCardLike = el => { const s = getComputedStyle(el); const bg = s.backgroundColor; return !!bg && alphaOf(bg) > 0.5 && bg !== groundBg; };
  const radOf = el => parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0;

  // Icon-only containers: a single icon inside a small styled box must be optically centred.
  out.offcenter = [];
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el)) continue;
    const kids = [...el.children].filter(k => vis(k) && k.tagName !== "SCRIPT");
    if (kids.length !== 1 || !["SVG", "svg"].includes(kids[0].tagName) || (el.textContent || "").trim()) continue;
    const er = el.getBoundingClientRect(), kr = kids[0].getBoundingClientRect();
    if (er.width > 80 || er.height > 80 || er.width < 12 || er.height < 12) continue;
    const dx = (kr.left + kr.width / 2) - (er.left + er.width / 2);
    const dy = (kr.top + kr.height / 2) - (er.top + er.height / 2);
    if (Math.abs(dx) > 2.5 || Math.abs(dy) > 2.5) out.offcenter.push((el.tagName + "." + (el.className || "")).slice(0, 40) + " dx=" + dx.toFixed(1) + " dy=" + dy.toFixed(1));
  }

  // Divider family: two horizontal separator lines stacked right next to each other.
  out.doubleLine = [];
  const hlines = [];
  const addLine = (el, y, left, right, kind) => {
    if (right - left < 24) return;
    hlines.push({ el, y, left, right, kind, label: labelOf(el) });
  };
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el) || el.closest("svg")) continue;
    const csPos = getComputedStyle(el).position;
    if (csPos === "fixed" || csPos === "sticky") continue;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    for (const [side, y] of [["Top", r.top], ["Bottom", r.bottom]]) {
      const bw = parseFloat(cs["border" + side + "Width"]) || 0;
      const bs = cs["border" + side + "Style"];
      const bc = cs["border" + side + "Color"];
      if (bw >= 0.5 && bs !== "none" && bs !== "hidden" && alphaOf(bc) > 0.12) addLine(el, Math.round(y * 2) / 2, r.left, r.right, "border-" + side.toLowerCase());
    }
    if (el.tagName.toLowerCase() === "hr") addLine(el, r.top + r.height / 2, r.left, r.right, "hr");
  }
  for (let i = 0; i < hlines.length; i++) {
    const a = hlines[i];
    for (let j = i + 1; j < hlines.length; j++) {
      const b = hlines[j];
      if (a.el === b.el) continue;
      if (a.el.contains(b.el) || b.el.contains(a.el)) {
        if (a.y !== b.y) continue;
      }
      const dy = Math.abs(a.y - b.y);
      if (dy > 12) continue;
      const overlap = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const minW = Math.min(a.right - a.left, b.right - b.left);
      const maxW = Math.max(a.right - a.left, b.right - b.left);
      if (overlap < minW * 0.75 || maxW - minW > Math.max(14, maxW * 0.12)) continue;
      if (isCardLike(a.el) && isCardLike(b.el)) continue;
      const isCtl = el => /^(button|a|input|select|textarea|summary)$/i.test(el.tagName) || !!el.closest("button");
      if (isCtl(a.el) || isCtl(b.el)) continue;
      if (radOf(a.el) > 4 && radOf(b.el) > 4 && !["hr"].includes(a.kind) && !["hr"].includes(b.kind)) continue;
      if (out.doubleLine.length < 6) out.doubleLine.push(a.label + " + " + b.label + " gap=" + dy.toFixed(1) + "px");
      break;
    }
    if (out.doubleLine.length >= 6) break;
  }

  // Radius family: one base radius across rounded surfaces; nested inner = outer - padding.
  out.mixedRadius = [];
  const nestedKids = new Set();
  out.nestedRadius = [];
  const ownSurface = (el, s) => {
    const bw = ["Top", "Right", "Bottom", "Left"].filter(side => {
      const w = parseFloat(s["border" + side + "Width"]) || 0;
      const st = s["border" + side + "Style"];
      return w >= 0.5 && st !== "none" && st !== "hidden";
    }).length;
    return alphaOf(s.backgroundColor) > 0.4 || bw >= 2;
  };
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el) || el.closest("svg")) continue;
    let p = el.parentElement, parent = null, ps = null, pr = 0;
    for (let depth = 0; p && depth < 4; depth++, p = p.parentElement) {
      if (p === document.body || p === document.documentElement || p.closest("[aria-hidden='true']")) break;
      const st = getComputedStyle(p);
      const rr = parseFloat(st.borderTopLeftRadius) || 0;
      if (rr >= 10 && ownSurface(p, st) && (parseFloat(st.paddingTop) || 0) > 0 && (parseFloat(st.paddingLeft) || 0) > 0) { parent = p; ps = st; pr = rr; break; }
    }
    if (!parent) continue;
    const cs = getComputedStyle(el);
    const cr = parseFloat(cs.borderTopLeftRadius) || 0;
    if (cr < 1 || !ownSurface(el, cs)) continue;
    if (pr < 10) continue;
    const prec = parent.getBoundingClientRect(), crect = el.getBoundingClientRect();
    if (!(prec.height <= 96 || crect.width * crect.height >= 5000)) continue;
    if (Math.abs(crect.width - crect.height) <= Math.max(4, Math.min(crect.width, crect.height) * 0.12) && cr >= Math.min(crect.width, crect.height) / 2 - 0.5) continue;
    const bL = parseFloat(ps.borderLeftWidth) || 0, bR = parseFloat(ps.borderRightWidth) || 0, bT = parseFloat(ps.borderTopWidth) || 0, bB = parseFloat(ps.borderBottomWidth) || 0;
    const pl = parseFloat(ps.paddingLeft) || 0, prg = parseFloat(ps.paddingRight) || 0, pt = parseFloat(ps.paddingTop) || 0, pb = parseFloat(ps.paddingBottom) || 0;
    const corners = [
      [Math.abs((crect.left - prec.left - bL) - pl) <= 3 && Math.abs((crect.top - prec.top - bT) - pt) <= 3, pl, pt],
      [Math.abs((prec.right - bR - crect.right) - prg) <= 3 && Math.abs((crect.top - prec.top - bT) - pt) <= 3, prg, pt],
      [Math.abs((crect.left - prec.left - bL) - pl) <= 3 && Math.abs((prec.bottom - bB - crect.bottom) - pb) <= 3, pl, pb],
      [Math.abs((prec.right - bR - crect.right) - prg) <= 3 && Math.abs((prec.bottom - bB - crect.bottom) - pb) <= 3, prg, pb],
    ];
    for (const [hit, px, py] of corners) {
      if (!hit) continue;
      const d = Math.min(px, py);
      if (d >= pr - 1) continue;
      const expected = Math.max(0, pr - d);
      nestedKids.add(el);
      if (Math.abs(cr - expected) > 2.5 && out.nestedRadius.length < 5) {
        out.nestedRadius.push(labelOf(parent) + " r=" + pr + " pad=" + d + " has " + labelOf(el) + " r=" + cr + " (expected " + expected + ")");
      }
      break;
    }
  }
  const surfRadii = new Map();
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el) || el.closest("svg") || nestedKids.has(el)) continue;
    if (el.closest(".skip") || el.closest("[aria-hidden='true']")) continue;
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (Math.min(r.width, r.height) < 24 || r.width < 28) continue;
    if (r.height >= vh * 0.8) continue;
    if (el.closest("[role=tablist]") || el.getAttribute("role") === "tab") continue;
    const bw = ["Top", "Right", "Bottom", "Left"].filter(side => {
      const w = parseFloat(s["border" + side + "Width"]) || 0;
      const st = s["border" + side + "Style"];
      return w >= 0.5 && st !== "none" && st !== "hidden";
    }).length;
    const hasSurface = alphaOf(s.backgroundColor) > 0.4 || bw >= 2;
    if (!hasSurface) continue;
    const raw = parseFloat(s.borderTopLeftRadius) || 0;
    if (raw < 0.5) continue;
    const nearSquare = Math.abs(r.width - r.height) <= Math.max(4, Math.min(r.width, r.height) * 0.12);
    if (nearSquare && raw >= Math.min(r.width, r.height) / 2 - 0.5) continue;
    const fam = (Math.round(raw * 2) / 2) + "px";
    if (!surfRadii.has(fam)) surfRadii.set(fam, labelOf(el));
  }
  if (surfRadii.size > 1) {
    const fams = [...surfRadii.entries()].sort((a, b) => parseFloat(a[0]) - parseFloat(b[0]));
    const nums = fams.map(([f]) => parseFloat(f));
    if (Math.max(...nums) - Math.min(...nums) > 1.5) {
      out.mixedRadius.push(fams.map(([f, l]) => f + " (" + l + ")").slice(0, 5).join(" vs "));
    }
  }

  // App home showcase: populated used-weekly state, not an empty skeleton.
  out.appHome = [];
  const tabPanelsAll = [...document.querySelectorAll("[role=tabpanel]")];
  const tabBarApp = [...document.querySelectorAll(".tabbar, .m-tabs, .tab-bar")].some(el => vis(el) && !el.closest("[aria-hidden='true']") && el.querySelectorAll("button, a, [role=tab]").length >= 3);
  const bottomNavApp = [...document.querySelectorAll("nav, [role=tablist]")].some(el => {
    if (!vis(el) || el.closest("[aria-hidden='true']") || el.querySelectorAll("button, a, [role=tab]").length < 3) return false;
    const r = el.getBoundingClientRect();
    if (r.bottom < vh - 140) return false;
    let p = el, anchored = false;
    while (p && p !== document.body && p !== document.documentElement) {
      const pos = getComputedStyle(p).position;
      if (pos === "fixed" || pos === "sticky") { anchored = true; break; }
      p = p.parentElement;
    }
    return anchored;
  });
  const sideNavApp = [...document.querySelectorAll(".sidebar, aside nav, aside.sidebar")].some(el => vis(el) && !el.closest("[aria-hidden='true']") && el.querySelectorAll("button, a").length >= 3 && el.getBoundingClientRect().height > vh * 0.5);
  const visibleState = [...document.querySelectorAll("[data-state-panel]")].find(el => vis(el) && !el.closest("[aria-hidden='true']"));
  const onHomeState = !visibleState || /^(home|today|active|main|default)$/i.test(visibleState.getAttribute("data-state-panel") || "");
  const isAppShell = tabBarApp || bottomNavApp || sideNavApp;
  if (isAppShell && onHomeState) {
    const panels = tabPanelsAll.filter(el => vis(el) && !el.closest("[aria-hidden='true']"));
    const activeTab = [...document.querySelectorAll("[role=tab][aria-selected='true']")].find(el => vis(el) && !el.closest("[aria-hidden='true']"));
    const controlled = activeTab ? document.getElementById(activeTab.getAttribute("aria-controls") || "") : null;
    const home = controlled || panels[0] || document.querySelector("main");
    if (home && vis(home) && !home.closest("[aria-hidden='true']")) {
      const hr = home.getBoundingClientRect();
      const anchors = [...home.querySelectorAll("svg, canvas, img, [class*='chart'], [class*='ring'], [class*='gauge'], [class*='hero'], [class*='showcase']")].filter(el => {
        if (!vis(el) || el.closest("svg")) return false;
        const r = el.getBoundingClientRect();
        if (r.top > Math.min(hr.top + vh * 0.85, vh * 0.85)) return false;
        if (el.tagName.toLowerCase() === "svg") return r.width >= 80 && r.height >= 80;
        return r.width >= 120 && r.height >= 70;
      });
      let bigNum = false, committedField = false;
      for (const el of home.querySelectorAll("*")) {
        if (!vis(el) || el.closest("svg") || el.closest("[aria-hidden='true']")) continue;
        const r = el.getBoundingClientRect();
        if (r.top > Math.min(hr.top + vh * 0.85, vh * 0.85) || r.width < 60 || r.height < 40) continue;
        const s = getComputedStyle(el);
        const fs = parseFloat(s.fontSize) || 0;
        if (fs >= 30 && /\d/.test((el.textContent || "").trim().slice(0, 24))) bigNum = true;
        if (alphaOf(s.backgroundColor) > 0.5 && s.backgroundColor !== groundBg && r.width >= 220 && r.height >= 96) committedField = true;
      }
      const heroObject = anchors.length > 0 || bigNum || committedField;
      const density = [...home.querySelectorAll("button, a, input, [role=button], svg, canvas, img, p, strong, b")].filter(el => vis(el) && !el.closest("svg")).length;
      if (!heroObject) out.appHome.push(labelOf(home) + " has no showcase anchor (ring/gauge/chart/large numeral/committed field)");
      if (density < 6) out.appHome.push(labelOf(home) + " looks empty (only " + density + " content elements); populate the used-weekly state");
    }
  }

  // Sticky elements that would park underneath a sticky top header instead of below it.
  out.stickyUnderHeader = [];
  const topHeaders = [];
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el) || el.closest("svg")) continue;
    const s = getComputedStyle(el);
    if (!/sticky|fixed/.test(s.position)) continue;
    const r = el.getBoundingClientRect();
    if (r.top > 2 || r.height > 140 || r.width < vw * 0.7) continue;
    if (el.querySelector("nav") || el.matches("header,nav,[class*='head'],[class*='nav'],[class*='topbar']")) topHeaders.push({ el, bottom: r.bottom, height: r.height });
  }
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el) || el.closest("svg")) continue;
    const s = getComputedStyle(el);
    if (s.position !== "sticky" || s.top === "auto") continue;
    if (topHeaders.some(h => h.el === el || h.el.contains(el) || el.contains(h.el))) continue;
    const top = parseFloat(s.top);
    if (!Number.isFinite(top)) continue;
    const r = el.getBoundingClientRect();
    for (const h of topHeaders) {
      const hr = h.el.getBoundingClientRect();
      const overlap = Math.min(r.right, vw) - Math.max(r.left, hr.left);
      if (overlap < Math.min(r.width, hr.width) * 0.5) continue;
      if (top < h.height + 2 && out.stickyUnderHeader.length < 4) out.stickyUnderHeader.push(labelOf(el) + " top=" + top + "px under " + h.height + "px header");
    }
  }

  // First-viewport halo: report competing primary actions/badges/chips/dots/nav.
  out.halo = { scope: "hero", primary: [], secondary: [], badges: [], chips: [], dots: [], nav: 0, waived: false };
  const inFold = el => { const r = el.getBoundingClientRect(); return r.bottom > 0 && r.top < vh && r.right > 0 && r.left < vw; };
  const haloSkip = el => !!el.closest(".skip, [aria-hidden='true'], [data-artifact], header, nav, footer, [role='tablist'], [role='tab'], .demo, .demo-bar, .console, .phone, [aria-label*='demo' i], [aria-label*='console' i], [aria-label*='walkthrough' i]");
  const haloIsApp = isAppShell || !!document.querySelector(".demo-bar, .demo-btn, .m-tabbar, .tabbar, .side-nav");
  out.halo.scope = haloIsApp ? "app" : "hero";
  for (const el of document.querySelectorAll("a, button, [role='button'], input[type='submit'], input[type='button']")) {
    if (!vis(el) || haloSkip(el) || !inFold(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 8 || r.height < 8) continue;
    const cls = String(el.className || "");
    const label = (el.getAttribute("aria-label") || el.innerText || el.value || "").replace(/\s+/g, " ").trim().slice(0, 48);
    const primaryClass = /(?:^|[-_ ])(primary|btn-primary|btn-solid|btn--main|btn-main|cta-primary)(?:$|[-_ ])/.test(cls);
    if (primaryClass) {
      if (out.halo.primary.length < 6) out.halo.primary.push((label || el.tagName.toLowerCase()) + " [" + cls.split(" ").slice(0, 2).join(".") + "]");
    } else if (/(?:^|[-_ ])(btn-quiet|btn--quiet|quiet-link|btn-outline|btn-ghost|btn--ghost)(?:$|[-_ ])/.test(cls)) {
      if (out.halo.secondary.length < 6) out.halo.secondary.push(label || el.tagName.toLowerCase());
    }
  }
  for (const el of document.querySelectorAll(".badge, [class*='badge']")) {
    if (vis(el) && !el.closest("[aria-hidden='true'], [data-artifact], .demo, .console, .phone") && inFold(el) && out.halo.badges.length < 6) out.halo.badges.push(labelOf(el));
  }
  for (const el of document.querySelectorAll(".chip, [class*='chip']")) {
    if (vis(el) && !el.closest("[aria-hidden='true'], [data-artifact], .demo, .console, .phone") && inFold(el) && out.halo.chips.length < 6) out.halo.chips.push(labelOf(el));
  }
  for (const el of document.querySelectorAll("[class*='dot'], [class*='pagination'], [class*='indicator']")) {
    if (vis(el) && !el.closest("[aria-hidden='true'], [data-artifact], .demo, .console, .phone") && inFold(el) && out.halo.dots.length < 6) out.halo.dots.push(labelOf(el));
  }
  const haloNav = document.querySelector("header nav, nav");
  if (haloNav && vis(haloNav)) {
    out.halo.nav = [...haloNav.querySelectorAll("a, button, [role='tab']")].filter(el => vis(el) && inFold(el)).length;
  }
  const waiveEl = document.querySelector("[data-hero-waiver]");
  out.halo.waived = !!(waiveEl && (waiveEl.getAttribute("data-hero-waiver") || "").trim());

  // ---- deterministic metrics (measured proxies, not taste) ----
  const ctaSkip = el => !!el.closest(".skip, [aria-hidden='true'], [data-artifact], header, nav, footer, [role='tablist'], [role='tab']");
  let primaryCtas = 0, secondaryCtas = 0;
  for (const el of document.querySelectorAll("a, button, [role='button'], input[type='submit'], input[type='button']")) {
    if (!vis(el) || ctaSkip(el) || !inFold(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 8 || r.height < 8) continue;
    const cls = String(el.className || "");
    const isPrimary = /(?:^|[-_ ])(primary|btn-primary|btn-solid|btn--main|btn-main|cta-primary)(?:$|[-_ ])/.test(cls) || el.tagName === "BUTTON" || (el.tagName === "INPUT" && /submit|button/i.test(el.type));
    if (isPrimary) primaryCtas++; else secondaryCtas++;
  }
  const typeSizes = new Set();
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) {
    const n = tw.currentNode;
    if (!n.textContent.trim()) continue;
    const el = n.parentElement;
    if (!el || !vis(el) || el.closest("svg,script,style,template,noscript,[aria-hidden='true']")) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (Number.isFinite(fs)) typeSizes.add(Math.round(fs * 100) / 100);
  }
  const uniqueTypeSizes = [...typeSizes].sort((a, b) => a - b);
  let foldCount = 0;
  for (const el of document.querySelectorAll("body *")) {
    if (el.closest("svg,script,style,template,noscript")) continue;
    if (!vis(el)) continue;
    if (inFold(el)) foldCount++;
  }
  const durSec = v => String(v || "0s").split(",").map(x => { const t = x.trim(); const n = parseFloat(t) || 0; return /ms$/i.test(t) ? n / 1000 : n; });
  const hasMotionStyle = st => {
    const an = String(st.animationName || "none").split(",").map(x => x.trim());
    const ad = durSec(st.animationDuration);
    if (an.some((n, i) => n && n !== "none" && (ad[i] ?? ad[0] ?? 0) > 0)) return true;
    const tp = String(st.transitionProperty || "none").split(",").map(x => x.trim());
    const td = durSec(st.transitionDuration);
    return tp.some((p, i) => p && p !== "none" && (td[i] ?? td[0] ?? 0) > 0);
  };
  let motionCount = 0;
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el)) continue;
    let m = hasMotionStyle(getComputedStyle(el));
    if (!m) {
      for (const which of ["::before", "::after"]) {
        const ps = getComputedStyle(el, which);
        if (ps.content && ps.content !== "none" && ps.content !== "normal" && hasMotionStyle(ps)) { m = true; break; }
      }
    }
    if (m) motionCount++;
  }
  const headingsList = out.headings.map(h => ({ level: h.level, text: h.text }));
  out.metrics = {
    headings: headingsList,
    heading_count: headingsList.length,
    ctas: { primary: primaryCtas, secondary: secondaryCtas },
    sections: document.querySelectorAll("body section").length,
    unique_type_sizes: uniqueTypeSizes,
    first_viewport_density: foldCount,
    motion_count: motionCount,
  };
  return out;
}

const collectErrors = () => {
  const out = [];
  for (const e of events) {
    if (e.method === "Runtime.exceptionThrown") {
      const d = e.params?.exceptionDetails || {};
      out.push({ msg: String(d.exception?.description || d.text || "uncaught exception").split("\n")[0], src: d.url || "" });
    } else if (e.method === "Runtime.consoleAPICalled" && (e.params?.type === "error" || e.params?.type === "assert")) {
      const msg = (e.params.args || []).map(a => a.value !== undefined ? String(a.value) : (a.description || "")).join(" ") || "console error";
      out.push({ msg, src: "" });
    } else if (e.method === "Log.entryAdded" && e.params?.entry?.level === "error") {
      const ent = e.params.entry;
      out.push({ msg: ent.text || "error", src: ent.url || "" });
    }
  }
  return [...new Set(out
    .filter(({ msg, src }) => !noise.test(msg) && !/\/@vite\/client|\/__webpack_hmr|\/sockjs-node\/|favicon\.ico/i.test(src))
    .map(({ msg }) => msg.slice(0, 160)))];
};

const collectNetFailures = () => {
  const urls = new Map();
  const out = [];
  for (const e of events) {
    if (e.method === "Network.requestWillBeSent") {
      urls.set(e.params.requestId, e.params.request?.url || "");
    } else if (e.method === "Network.loadingFailed") {
      const url = urls.get(e.params.requestId) || "";
      const err = e.params.errorText || "failed";
      if (/ERR_ABORTED/i.test(err)) continue;
      if (!url || /favicon\.ico/i.test(url) || noise.test(url)) continue;
      out.push(`${url.slice(0, 80)} (${err})`);
    } else if (e.method === "Network.responseReceived") {
      const status = e.params.response?.status;
      const url = e.params.response?.url || "";
      if (status >= 400 && url && !/favicon\.ico/i.test(url) && !noise.test(url)) out.push(`${url.slice(0, 80)} HTTP ${status}`);
    }
  }
  return [...new Set(out)];
};

const hardChecks = (p, errors, netFailures = []) => {
  const hard = [];
  if (p.sw > p.iw + 1) hard.push(`horizontal overflow ${p.sw}/${p.iw}`);
  if (errors.length) hard.push(`console errors: ${errors.join("; ")}`);
  if (p.noname?.length) hard.push(`unnamed controls: ${p.noname.slice(0, 3).join(" | ")}`);
  if (p.unfocusable?.length) hard.push(`unfocusable controls: ${p.unfocusable.slice(0, 3).join(" | ")}`);
  if (p.contrast?.length) hard.push(`low text contrast: ${p.contrast.slice(0, 4).join("; ")}`);
  const hs = p.headings || [];
  const h1n = hs.filter(h => h.level === 1).length;
  if (h1n !== 1) hard.push(`heading h1 count ${h1n} (need exactly 1)`);
  let prev = null;
  for (const h of hs) {
    if (prev != null && h.level > prev + 1) { hard.push(`heading order skipped h${prev} to h${h.level} (${h.text})`); break; }
    prev = h.level;
  }
  if (p.tiny?.length) hard.push(`text <12px: ${p.tiny.join("; ")}`);
  if (p.small?.length) hard.push(`small targets: ${p.small.slice(0, 4).join("; ")}`);
  if (p.broken?.length) hard.push(`broken images: ${p.broken.join(", ")}`);
  if (netFailures.length) hard.push(`failed network requests: ${netFailures.slice(0, 4).join("; ")}`);
  return hard;
};

// Heuristic taste checks: report-only, printed as `report ...` and never exit nonzero.
const reportChecks = p => {
  const report = [];
  if (p.bleed?.length) report.push(`art placement: full-bleed art not edge-to-edge or has padding/margin: ${p.bleed.slice(0, 3).join(" | ")}`);
  const halo = p.halo;
  if (halo) {
    const summary = `halo: primary=${halo.primary?.length || 0} secondary=${halo.secondary?.length || 0} badges=${halo.badges?.length || 0} chips=${halo.chips?.length || 0} dots=${halo.dots?.length || 0} nav=${halo.nav || 0} scope=${halo.scope}${halo.waived ? " waived" : ""}`;
    if (halo.waived || (halo.primary?.length || 0) > 1 || (halo.badges?.length || 0) || (halo.chips?.length || 0) || (halo.dots?.length || 0) || (halo.nav || 0) > 3) report.push(summary);
    if ((halo.primary?.length || 0) > 1 && !halo.waived && halo.scope === "hero") report.push(`halo: competing primary actions in first viewport: ${halo.primary.join(" | ")}`);
  }
  if (p.doubleLine?.length) report.push(`radius/divider family: double divider lines: ${p.doubleLine.slice(0, 4).join("; ")}`);
  if (p.mixedRadius?.length) report.push(`radius/divider family: mixed surface radius: ${p.mixedRadius.slice(0, 4).join("; ")}`);
  if (p.nestedRadius?.length) report.push(`radius/divider family: nested radius mismatch: ${p.nestedRadius.slice(0, 4).join("; ")}`);
  if (p.stickyUnderHeader?.length) report.push(`sticky header collision: ${p.stickyUnderHeader.slice(0, 4).join("; ")}`);
  if (p.offcenter?.length) report.push(`icon optical centering: ${p.offcenter.slice(0, 4).join("; ")}`);
  if (p.appHome?.length) report.push(`app home showcase: ${p.appHome.slice(0, 3).join("; ")}`);
  return report;
};

// Deterministic per-viewport metrics for --json and critique.py (measured proxies, not taste).
const metricsFor = (p, hard, report, errors, netFailures) => {
  const m = p.metrics || {};
  const headings = Array.isArray(m.headings) ? m.headings : [];
  return {
    headings,
    heading_count: m.heading_count ?? headings.length,
    ctas: { primary: m.ctas?.primary ?? 0, secondary: m.ctas?.secondary ?? 0 },
    sections: m.sections ?? 0,
    unique_type_sizes: m.unique_type_sizes || [],
    first_viewport_density: m.first_viewport_density ?? 0,
    motion_count: m.motion_count ?? 0,
    hard_count: hard.length,
    report_count: report.length,
    failure_counts: {
      overflow: p.sw > p.iw + 1 ? 1 : 0,
      console_errors: errors.length,
      unnamed_controls: p.noname?.length || 0,
      unfocusable_controls: p.unfocusable?.length || 0,
      contrast: p.contrast?.length || 0,
      tiny_text: p.tiny?.length || 0,
      small_targets: p.small?.length || 0,
      broken_images: p.broken?.length || 0,
      failed_network_requests: netFailures.length,
    },
  };
};

let failed = false;
const viewportReports = [];
const frameFiles = [];
for (const [name, width, height, mobile] of [["desktop", 1440, 900, false], ["mobile", 390, 844, true], ["narrow", 320, 568, true], ["zoom-200", 720, 450, false]]) {
  events.length = 0;
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
  await send("Page.navigate", { url });
  await waitReady();
  const r = await send("Runtime.evaluate", { expression: `(${probeInPage.toString()})()`, returnByValue: true });
  const p = r.result?.result?.value || {};
  const errors = collectErrors();
  const netFailures = collectNetFailures();
  const shot = await send("Page.captureScreenshot", { format: "png" });
  writeFileSync(`${outDir}/${name}-${scheme}.png`, Buffer.from(shot.result.data, "base64"));
  const hard = hardChecks(p, errors, netFailures);
  const report = reportChecks(p);
  if (hard.length) failed = true;
  console.log(`${name} ${width}x${height} ${scheme}: ` + (hard.length ? "FAIL " + hard.join(" | ") : "ok") +
    (!hard.length && p.overflowEls?.length ? ` (near-edge elements: ${p.overflowEls.join("; ")})` : ""));
  for (const line of report) console.log(`report ${name}: ${line}`);
  viewportReports.push({
    name, width, height, scheme, hard, report,
    metrics: metricsFor(p, hard, report, errors, netFailures),
  });
  if (name === "desktop" && frames.length) {
    let prev = 0;
    for (const ms of frames) {
      const delta = Math.max(0, ms - prev);
      if (delta) await sleep(delta);
      prev = Math.max(prev, ms);
      const fshot = await send("Page.captureScreenshot", { format: "png" });
      const fname = `desktop-${scheme}-frame-${ms}.png`;
      writeFileSync(`${outDir}/${fname}`, Buffer.from(fshot.result.data, "base64"));
      frameFiles.push(fname);
    }
  }
}

const stateReports = [];
const statePanels = (await send("Runtime.evaluate", {
  expression: `(() => [...document.querySelectorAll("[data-state-panel]")].map((el, i) => ({ i, name: el.getAttribute("data-state-panel") || el.id || ("state-" + (i + 1)), hidden: el.hasAttribute("hidden") })))()`,
  returnByValue: true,
})).result?.result?.value || [];
const hiddenStates = statePanels.filter(s => s.hidden);
const hiddenNames = new Set(hiddenStates.map(s => s.name));
const stateNames = [...new Set(statePanels.map(s => s.name))];
if (hiddenNames.size && !showStates) console.log(`note: ${hiddenNames.size} hidden [data-state-panel] state(s) not checked; pass --states to probe each`);
if (showStates && statePanels.length) {
  await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
  await send("Page.navigate", { url });
  await waitReady();
  const setState = name => send("Runtime.evaluate", {
    expression: `(() => { const target = ${JSON.stringify(name)}; [...document.querySelectorAll("[data-state-panel]")].forEach((el, j) => { const n = el.getAttribute("data-state-panel") || el.id || ("state-" + (j + 1)); if (n === target) el.removeAttribute("hidden"); else el.setAttribute("hidden", ""); }); })()`,
    returnByValue: true,
  });
  const restoreState = () => send("Runtime.evaluate", {
    expression: `(() => { const orig = ${JSON.stringify(statePanels.map(s => s.hidden))}; [...document.querySelectorAll("[data-state-panel]")].forEach((el, j) => { if (orig[j]) el.setAttribute("hidden", ""); else el.removeAttribute("hidden"); }); })()`,
    returnByValue: true,
  });
  for (const name of stateNames) {
    const hard = [];
    for (const [vp, width, height, mobile] of [["desktop", 1440, 900, false], ["mobile", 390, 844, true]]) {
      events.length = 0;
      await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
      await setState(name);
      await nextFrame();
      const r = await send("Runtime.evaluate", { expression: `(${probeInPage.toString()})()`, returnByValue: true });
      const p = r.result?.result?.value || {};
      const hs = hardChecks(p, collectErrors(), collectNetFailures());
      if (hs.length) hard.push(`${vp}: ${hs.join("; ")}`);
    }
    await restoreState();
    if (hard.length) failed = true;
    stateReports.push({ name, ok: !hard.length, hard });
    console.log(`state ${name}: ` + (hard.length ? "FAIL " + hard.join(" | ") : "ok"));
  }
}

console.log(`shots: ${outDir}/desktop-${scheme}.png ${outDir}/mobile-${scheme}.png`);
if (frameFiles.length) console.log(`frames: ${frameFiles.map(f => `${outDir}/${f}`).join(" ")}`);
const flowReports = [];
if (flowsFile) {
  let flowData;
  try { flowData = JSON.parse(readFileSync(flowsFile, "utf8")); }
  catch (e) { console.error(`flows: cannot read ${flowsFile}: ${e.message}`); process.exit(2); }
  const flows = Array.isArray(flowData) ? flowData
    : Array.isArray(flowData?.flows) ? flowData.flows
    : flowData && typeof flowData === "object" && Array.isArray(flowData.steps) ? [flowData] : [];
  if (!flows.length) { console.error("flows: JSON needs a non-empty flows array"); process.exit(2); }
  const FLOW_ACTIONS = new Set(["goto", "reload", "click", "fill", "select", "check", "press", "hover", "scroll", "wait", "screenshot", "expect", "viewport", "reducedMotion", "sleep", "expectNoConsoleErrors"]);
  const FLOW_FIELDS = {
    goto: new Set(["action", "url"]),
    reload: new Set(["action"]),
    click: new Set(["action", "selector"]),
    fill: new Set(["action", "selector", "value"]),
    select: new Set(["action", "selector", "value"]),
    check: new Set(["action", "selector", "checked"]),
    press: new Set(["action", "key", "count", "selector"]),
    hover: new Set(["action", "selector"]),
    scroll: new Set(["action", "y"]),
    wait: new Set(["action", "ms"]),
    screenshot: new Set(["action", "name"]),
    expect: new Set(["action", "selector", "visible", "hidden", "text", "textEquals", "value", "checked", "disabled", "attr", "equals"]),
    viewport: new Set(["action", "preset", "width", "height", "mobile"]),
    reducedMotion: new Set(["action", "value"]),
    sleep: new Set(["action", "ms"]),
    expectNoConsoleErrors: new Set(["action"]),
  };
  const flowFail = (msg) => { try { proc.kill(); } catch {} console.error(`flow ${flowsFile}: ${msg}`); process.exit(2); };
  const isPosNum = v => typeof v === "number" && Number.isFinite(v) && v > 0;
  const nonNegNum = v => typeof v === "number" && Number.isFinite(v) && v >= 0;
  const validateFlowStep = (step, idx) => {
    const where = `step ${idx + 1}`;
    if (!step || typeof step !== "object" || Array.isArray(step)) flowFail(`${where}: must be an object`);
    const action = step.action;
    if (typeof action !== "string" || !FLOW_ACTIONS.has(action)) flowFail(`${where}: unknown action ${JSON.stringify(action)}`);
    for (const k of Object.keys(step)) if (k !== "settle" && !FLOW_FIELDS[action].has(k)) flowFail(`${where}: unknown field "${k}" for ${action}`);
    if (step.settle !== undefined && !nonNegNum(step.settle)) flowFail(`${where}: settle must be a non-negative number`);
    if (["click", "fill", "select", "check", "hover"].includes(action) && (typeof step.selector !== "string" || !step.selector.trim())) flowFail(`${where}: ${action} requires selector`);
    if (["fill", "select"].includes(action)) {
      if (!Object.hasOwn(step, "value")) flowFail(`${where}: ${action} requires value`);
      if (typeof step.value !== "string" && typeof step.value !== "number") flowFail(`${where}: value must be a string or number`);
    }
    if (action === "check" && step.checked !== undefined && typeof step.checked !== "boolean") flowFail(`${where}: checked must be boolean`);
    if (action === "press") {
      if (typeof step.key !== "string" || !step.key.trim()) flowFail(`${where}: press requires key`);
      if (step.count !== undefined && (!Number.isInteger(step.count) || step.count < 1 || step.count > 200)) flowFail(`${where}: count must be an integer 1..200`);
      if (step.selector !== undefined && (typeof step.selector !== "string" || !step.selector.trim())) flowFail(`${where}: selector must be a non-empty string`);
    }
    if (action === "scroll" && step.y !== undefined && !nonNegNum(step.y)) flowFail(`${where}: y must be a non-negative number`);
    if (action === "wait" || action === "sleep") {
      if (action === "wait" && step.ms === undefined) flowFail(`${where}: wait requires ms`);
      if (step.ms !== undefined && !nonNegNum(step.ms)) flowFail(`${where}: ms must be a non-negative number`);
    }
    if (action === "screenshot" && step.name !== undefined && (typeof step.name !== "string" || !step.name.trim())) flowFail(`${where}: name must be a non-empty string`);
    if (action === "expect") {
      if (step.selector !== undefined && (typeof step.selector !== "string" || !step.selector.trim())) flowFail(`${where}: selector must be a non-empty string`);
      const assertKeys = ["visible", "hidden", "text", "textEquals", "value", "checked", "disabled", "attr", "equals"];
      if (!assertKeys.some(k => Object.hasOwn(step, k))) flowFail(`${where}: expect needs at least one assertion field (${assertKeys.join(", ")})`);
      for (const k of ["visible", "hidden", "checked", "disabled"]) if (step[k] !== undefined && typeof step[k] !== "boolean") flowFail(`${where}: ${k} must be boolean`);
      for (const k of ["text", "textEquals"]) if (step[k] !== undefined && typeof step[k] !== "string") flowFail(`${where}: ${k} must be a string`);
      if (step.attr !== undefined) {
        if (typeof step.attr !== "string" || !step.attr) flowFail(`${where}: attr must be a non-empty string`);
        if (!Object.hasOwn(step, "equals")) flowFail(`${where}: attr requires equals`);
      } else if (Object.hasOwn(step, "equals")) flowFail(`${where}: equals requires attr`);
      if (step.value !== undefined && typeof step.value !== "string" && typeof step.value !== "number") flowFail(`${where}: value must be a string or number`);
    }
    if (action === "viewport") {
      if (step.preset !== undefined) {
        if (step.preset !== "desktop" && step.preset !== "mobile") flowFail(`${where}: preset must be "desktop" or "mobile"`);
        if (step.width !== undefined || step.height !== undefined) flowFail(`${where}: use preset or width/height, not both`);
      } else if (!isPosNum(step.width) || !isPosNum(step.height)) flowFail(`${where}: viewport requires preset or positive width and height`);
      if (step.mobile !== undefined && typeof step.mobile !== "boolean") flowFail(`${where}: mobile must be boolean`);
    }
    if (action === "reducedMotion" && ![true, false, "reduce", "no-preference"].includes(step.value)) flowFail(`${where}: value must be true, false, "reduce" or "no-preference"`);
    if (action === "goto" && step.url !== undefined && (typeof step.url !== "string" || !step.url.trim())) flowFail(`${where}: url must be a non-empty string`);
  };
  flows.forEach((f, fi) => {
    const where = flows.length > 1 ? `flow ${fi + 1}` : "flow";
    if (!f || typeof f !== "object" || Array.isArray(f)) flowFail(`${where}: must be an object`);
    for (const k of Object.keys(f)) if (!["name", "description", "viewport", "steps"].includes(k)) flowFail(`${where}: unknown field "${k}"`);
    if (f.name !== undefined && (typeof f.name !== "string" || !f.name.trim())) flowFail(`${where}: name must be a non-empty string`);
    if (f.viewport !== undefined) {
      if (typeof f.viewport === "string") {
        if (f.viewport !== "desktop" && f.viewport !== "mobile") flowFail(`${where}: viewport must be "desktop", "mobile" or {width,height,mobile}`);
      } else if (!f.viewport || typeof f.viewport !== "object" || !isPosNum(f.viewport.width) || !isPosNum(f.viewport.height)) {
        flowFail(`${where}: viewport must be "desktop", "mobile" or {width,height,mobile}`);
      } else if (f.viewport.mobile !== undefined && typeof f.viewport.mobile !== "boolean") flowFail(`${where}: viewport.mobile must be boolean`);
    }
    if (!Array.isArray(f.steps) || !f.steps.length) flowFail(`${where}: steps must be a non-empty array`);
    f.steps.forEach((s, i) => validateFlowStep(s, i));
  });
  const evalPage = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
    if (r.result?.exceptionDetails) {
      throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text || "page evaluation failed");
    }
    return r.result?.result?.value;
  };
  const q = (sel) => `document.querySelector(${JSON.stringify(sel)})`;
  const flowPreset = p => p === "desktop" ? { width: 1440, height: 900, mobile: false } : { width: 390, height: 844, mobile: true };
  const setMedia = rm => send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }, { name: "prefers-reduced-motion", value: rm }] });
  for (const flow of flows) {
    const fname = String(flow.name || "flow");
    events.length = 0;
    const vp0 = typeof flow.viewport === "string" ? flowPreset(flow.viewport)
      : flow.viewport ? { width: flow.viewport.width, height: flow.viewport.height, mobile: flow.viewport.mobile !== undefined ? flow.viewport.mobile : flow.viewport.width < 600 }
      : { width: 1440, height: 900, mobile: false };
    await send("Emulation.setDeviceMetricsOverride", { width: vp0.width, height: vp0.height, deviceScaleFactor: 1, mobile: vp0.mobile });
    await setMedia("no-preference");
    await send("Page.navigate", { url });
    await waitReady();
    const failures = [];
    const steps = Array.isArray(flow.steps) ? flow.steps : [];
    for (let i = 0; i < steps.length; i++) {
      const step = steps[i];
      try {
        const sel = step.selector;
        if (step.action === "goto") {
          const target = step.url === undefined ? url : new URL(step.url, url).href;
          await send("Page.navigate", { url: target });
          await waitReady();
        } else if (step.action === "reload") {
          await send("Page.reload", {});
          await waitReady();
        } else if (step.action === "click") {
          const ok = await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; el.click(); return true; })()`);
          if (!ok) throw new Error(`missing selector ${sel}`);
        } else if (step.action === "fill") {
          await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; const proto = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype; const set = Object.getOwnPropertyDescriptor(proto, "value")?.set; if (set) set.call(el, ${JSON.stringify(String(step.value ?? ""))}); else el.value = ${JSON.stringify(String(step.value ?? ""))}; el.dispatchEvent(new Event("input", { bubbles: true })); el.dispatchEvent(new Event("change", { bubbles: true })); return true; })()`);
        } else if (step.action === "select") {
          const set = await evalPage(`(() => {
            const el = ${q(sel)};
            if (!el) return { error: "missing selector " + ${JSON.stringify(sel)} };
            if (el.tagName !== "SELECT") return { error: "select requires a <select>, got " + el.tagName };
            const want = ${JSON.stringify(String(step.value))};
            if (!Array.from(el.options).some(o => o.value === want)) return { error: "option " + JSON.stringify(want) + " not found" };
            const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set;
            setter.call(el, want);
            el.dispatchEvent(new Event("input", { bubbles: true }));
            el.dispatchEvent(new Event("change", { bubbles: true }));
            return { value: el.value };
          })()`);
          if (set?.error) throw new Error(set.error);
          if (String(set?.value) !== String(step.value)) throw new Error(`select did not set value ${JSON.stringify(String(step.value))} (got ${JSON.stringify(set?.value)})`);
        } else if (step.action === "check") {
          const want = step.checked !== false;
          const ok = await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; if (el.checked !== ${want}) el.click(); return true; })()`);
          if (!ok) throw new Error(`missing selector ${sel}`);
        } else if (step.action === "press") {
          if (step.selector) {
            const ok = await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; el.focus(); return true; })()`);
            if (!ok) throw new Error(`missing selector ${sel}`);
          }
          const key = step.key || "Escape";
          await send("Input.dispatchKeyEvent", { type: "keyDown", key });
          await send("Input.dispatchKeyEvent", { type: "keyUp", key });
        } else if (step.action === "hover") {
          const rect = await evalPage(`(() => { const el = ${q(sel)}; if (!el) return null; const r = el.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
          if (!rect) throw new Error(`missing selector ${sel}`);
          await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: rect.x, y: rect.y });
        } else if (step.action === "scroll") {
          await evalPage(`window.scrollTo(0, ${Number(step.y || 0)})`);
        } else if (step.action === "wait" || step.action === "sleep") {
          await sleep(Number(step.ms || 0));
        } else if (step.action === "screenshot") {
          const shot = await send("Page.captureScreenshot", { format: "png" });
          const f = `${outDir}/flow-${fname.replace(/[^a-z0-9_-]/gi, "-")}-${i + 1}-${String(step.name || "shot").replace(/[^a-z0-9_-]/gi, "-")}.png`;
          writeFileSync(f, Buffer.from(shot.result.data, "base64"));
        } else if (step.action === "viewport") {
          const vp = step.preset ? flowPreset(step.preset) : { width: step.width, height: step.height, mobile: step.mobile !== undefined ? step.mobile : step.width < 600 };
          await send("Emulation.setDeviceMetricsOverride", { width: vp.width, height: vp.height, deviceScaleFactor: 1, mobile: vp.mobile });
          await sleep(120);
        } else if (step.action === "reducedMotion") {
          await setMedia(step.value === true || step.value === "reduce" ? "reduce" : "no-preference");
          await sleep(80);
        } else if (step.action === "expectNoConsoleErrors") {
          const errs = collectErrors();
          if (errs.length) throw new Error(`console exceptions: ${errs.join(" | ")}`);
        } else if (step.action === "expect") {
          const actual = await evalPage(`(() => {
            const el = ${sel ? q(sel) : "document.body"};
            if (!el) return { missing: true };
            const cs = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return {
              visible: r.width > 0 && r.height > 0 && cs.display !== "none" && cs.visibility !== "hidden" && !el.hidden && !(el.closest("details:not([open])") && !el.closest("summary")),
              text: (el.innerText || el.textContent || "").trim(),
              value: el.value ?? null,
              checked: typeof el.checked === "boolean" ? el.checked : null,
              disabled: !!el.disabled,
              attr: ${JSON.stringify(step.attr || "")} ? el.getAttribute(${JSON.stringify(step.attr || "")}) : null,
            };
          })()`);
          if (actual?.missing) throw new Error(`missing selector ${sel}`);
          if (step.visible !== undefined && actual.visible !== !!step.visible) throw new Error(`expected visible=${step.visible}, got ${actual.visible}`);
          if (step.hidden !== undefined && actual.visible === !!step.hidden) throw new Error(`expected hidden=${step.hidden}, got visible=${actual.visible}`);
          if (step.text !== undefined && !actual.text.includes(String(step.text))) throw new Error(`expected text containing ${JSON.stringify(step.text)}, got ${JSON.stringify(actual.text.slice(0, 120))}`);
          if (step.textEquals !== undefined && actual.text !== String(step.textEquals)) throw new Error(`expected text ${JSON.stringify(step.textEquals)}, got ${JSON.stringify(actual.text.slice(0, 120))}`);
          if (step.value !== undefined && actual.value !== String(step.value)) throw new Error(`expected value ${JSON.stringify(step.value)}, got ${JSON.stringify(actual.value)}`);
          if (step.checked !== undefined && actual.checked !== !!step.checked) throw new Error(`expected checked=${step.checked}, got ${actual.checked}`);
          if (step.disabled !== undefined && actual.disabled !== !!step.disabled) throw new Error(`expected disabled=${step.disabled}, got ${actual.disabled}`);
          if (step.attr && step.equals !== undefined && actual.attr !== String(step.equals)) throw new Error(`expected ${step.attr}=${JSON.stringify(step.equals)}, got ${JSON.stringify(actual.attr)}`);
        } else {
          throw new Error(`unknown action ${JSON.stringify(step.action)}`);
        }
        await sleep(Number(step.settle ?? (step.action === "click" || step.action === "check" || step.action === "fill" || step.action === "select" ? 120 : 30)));
      } catch (e) {
        failures.push(`step ${i + 1} ${step.action}: ${e.message}`);
        break;
      }
    }
    const flowErrors = collectErrors();
    if (flowErrors.length) failures.push(`console errors: ${flowErrors.join("; ")}`);
    if (failures.length) failed = true;
    flowReports.push({ name: fname, ok: !failures.length, failures });
    console.log(`flow ${fname}: ` + (failures.length ? "FAIL " + failures.join(" | ") : "ok"));
  }
}
if (jsonPath) {
  const report = {
    scheme,
    frames: frameFiles,
    viewports: viewportReports,
    states: stateReports,
    flows: flowReports,
    hard_count: viewportReports.reduce((n, v) => n + v.hard.length, 0) + stateReports.reduce((n, s) => n + s.hard.length, 0) + flowReports.filter(f => !f.ok).length,
    report_count: viewportReports.reduce((n, v) => n + v.report.length, 0),
    failed,
  };
  try {
    mkdirSync(dirname(jsonPath), { recursive: true });
    writeFileSync(jsonPath, JSON.stringify(report, null, 2) + "\n");
    console.log(`json: ${jsonPath}`);
  } catch (e) {
    console.error(`cannot write --json ${jsonPath}: ${e.message}`);
    process.exit(2);
  }
}
try { ws.close(); } catch {}
const exitedPromise = new Promise(r => { if (exited) r(); else proc.once("exit", r); });
proc.kill();
await Promise.race([exitedPromise, sleep(1000)]);
try { rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(failed ? 1 : 0);
