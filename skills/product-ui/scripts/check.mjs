#!/usr/bin/env bun
// product-ui browser proof: generic render + accessibility/UX checks, zero deps.
// Usage: bun scripts/check.mjs <file.html> [--scheme dark|light] [--out DIR] [--states]
//        bun scripts/check.mjs --url http://127.0.0.1:3000/path [same options]
//        [--wait ms] [--wait-for selector] [--timeout ms]
// Proves 1440x900 desktop + true 390x844 mobile + 320x568 narrow + 720px (200% zoom)
// layouts (CDP device metrics), writes 1440/390 PNGs, reports horizontal overflow,
// console errors, text contrast, heading order, unnamed/unfocusable controls,
// <12px text, <24px desktop / <44px touch targets, broken images and
// [data-state-panel] hidden states.
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, existsSync, rmSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import os from "node:os";

const args = process.argv.slice(2);
const valueFlags = new Set(["--url", "--scheme", "--out", "--wait", "--wait-for", "--timeout", "--flows"]);
const opt = (name, def) => {
  const i = args.indexOf("--" + name);
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith("--") ? args[i + 1] : def;
};
const urlOpt = opt("url", null);
const file = args.find((a, i) => !a.startsWith("--") && !valueFlags.has(args[i - 1]));
if (urlOpt && file) { console.error("usage: pass either <file.html> or --url <url>, not both"); process.exit(2); }
if (!urlOpt && (!file || !existsSync(file))) {
  console.error("usage: bun scripts/check.mjs <file.html> | --url <url> [--scheme dark|light] [--out DIR] [--states] [--wait ms] [--wait-for selector] [--timeout ms]");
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

const port = 9410 + Math.floor(Math.random() * 400);
const profile = mkdtempSync(os.tmpdir() + "/ui-check-");
const proc = spawn(chrome, [
  "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--no-first-run",
  "--disable-extensions", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, "about:blank",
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
  const deadline = Date.now() + 30000;
  while (Date.now() < deadline) {
    if (spawnError || exited) throw new Error("Chrome stopped before DevTools started" + chromeDetail());
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (r.ok) {
        const list = await r.json();
        const page = list.find(t => t.type === "page");
        if (page) return page;
      }
    } catch {}
    await sleep(150);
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
    await sleep(100);
  }
  if (waitFor) {
    const r = await send("Runtime.evaluate", { expression: `!!document.querySelector(${JSON.stringify(waitFor)})`, returnByValue: true });
    if (!r.result?.result?.value) console.error(`warning: --wait-for not found: ${waitFor}`);
  }
  let last = -1, stable = 0;
  const netDeadline = Date.now() + 2500;
  while (stable < 2 && Date.now() < netDeadline) {
    const count = events.filter(e => e.method === "Network.requestWillBeSent").length;
    if (count === last) stable++; else { stable = 0; last = count; }
    await sleep(140);
  }
  try { await send("Runtime.evaluate", { expression: "document.fonts && document.fonts.ready", awaitPromise: true, timeout: 1500 }); } catch {}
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
  const out = { sw: document.documentElement.scrollWidth, iw: vw, overflowEls: [], bleed: [], small: [], tiny: [], noname: [], unfocusable: [], contrast: [], headings: [], broken: [], statePanels: [] };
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

const hardChecks = (p, errors) => {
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
  if (p.bleed?.length) hard.push(`full-bleed art not edge-to-edge or has padding/margin: ${p.bleed.slice(0, 3).join(" | ")}`);
  if (p.small?.length) hard.push(`small targets: ${p.small.slice(0, 4).join("; ")}`);
  if (p.broken?.length) hard.push(`broken images: ${p.broken.join(", ")}`);
  return hard;
};

let failed = false;
for (const [name, width, height, mobile] of [["desktop", 1440, 900, false], ["mobile", 390, 844, true], ["narrow", 320, 568, true], ["zoom-200", 720, 450, false]]) {
  events.length = 0;
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
  await send("Page.navigate", { url });
  await waitReady();
  const r = await send("Runtime.evaluate", { expression: `(${probeInPage.toString()})()`, returnByValue: true });
  const p = r.result?.result?.value || {};
  const errors = collectErrors();
  const shot = await send("Page.captureScreenshot", { format: "png" });
  writeFileSync(`${outDir}/${name}-${scheme}.png`, Buffer.from(shot.result.data, "base64"));
  const hard = hardChecks(p, errors);
  if (hard.length) failed = true;
  console.log(`${name} ${width}x${height} ${scheme}: ` + (hard.length ? "FAIL " + hard.join(" | ") : "ok") +
    (!hard.length && p.overflowEls?.length ? ` (near-edge elements: ${p.overflowEls.join("; ")})` : ""));
}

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
      await sleep(200);
      const r = await send("Runtime.evaluate", { expression: `(${probeInPage.toString()})()`, returnByValue: true });
      const p = r.result?.result?.value || {};
      const hs = hardChecks(p, collectErrors());
      if (hs.length) hard.push(`${vp}: ${hs.join("; ")}`);
    }
    await restoreState();
    if (hard.length) failed = true;
    console.log(`state ${name}: ` + (hard.length ? "FAIL " + hard.join(" | ") : "ok"));
  }
}

console.log(`shots: ${outDir}/desktop-${scheme}.png ${outDir}/mobile-${scheme}.png`);
if (flowsFile) {
  let flowData;
  try { flowData = JSON.parse(readFileSync(flowsFile, "utf8")); }
  catch (e) { console.error(`flows: cannot read ${flowsFile}: ${e.message}`); process.exit(2); }
  const flows = Array.isArray(flowData?.flows) ? flowData.flows : [];
  if (!flows.length) { console.error("flows: JSON needs a non-empty flows array"); process.exit(2); }
  const evalPage = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
    if (r.result?.exceptionDetails) {
      throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text || "page evaluation failed");
    }
    return r.result?.result?.value;
  };
  const q = (sel) => `document.querySelector(${JSON.stringify(sel)})`;
  for (const flow of flows) {
    const fname = String(flow.name || "flow");
    events.length = 0;
    await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
    await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
    await send("Page.navigate", { url });
    await waitReady();
    const failures = [];
    const steps = Array.isArray(flow.steps) ? flow.steps : [];
    for (let i = 0; i < steps.length; i++) {
      const step = steps[i];
      try {
        const sel = step.selector;
        if (step.action === "click") {
          const ok = await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; el.click(); return true; })()`);
          if (!ok) throw new Error(`missing selector ${sel}`);
        } else if (step.action === "fill") {
          await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; const proto = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype; const set = Object.getOwnPropertyDescriptor(proto, "value")?.set; if (set) set.call(el, ${JSON.stringify(String(step.value ?? ""))}); else el.value = ${JSON.stringify(String(step.value ?? ""))}; el.dispatchEvent(new Event("input", { bubbles: true })); el.dispatchEvent(new Event("change", { bubbles: true })); return true; })()`);
        } else if (step.action === "check") {
          const want = step.checked !== false;
          await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; if (el.checked !== ${want}) el.click(); return true; })()`);
        } else if (step.action === "press") {
          if (step.selector) await evalPage(`(() => { const el = ${q(sel)}; if (!el) return false; el.focus(); return true; })()`);
          const key = step.key || "Escape";
          await send("Input.dispatchKeyEvent", { type: "keyDown", key });
          await send("Input.dispatchKeyEvent", { type: "keyUp", key });
        } else if (step.action === "hover") {
          const rect = await evalPage(`(() => { const el = ${q(sel)}; if (!el) return null; const r = el.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
          if (!rect) throw new Error(`missing selector ${sel}`);
          await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: rect.x, y: rect.y });
        } else if (step.action === "scroll") {
          await evalPage(`window.scrollTo(0, ${Number(step.y || 0)})`);
        } else if (step.action === "wait") {
          await sleep(Number(step.ms || 100));
        } else if (step.action === "screenshot") {
          const shot = await send("Page.captureScreenshot", { format: "png" });
          const f = `${outDir}/flow-${fname.replace(/[^a-z0-9_-]/gi, "-")}-${i + 1}-${String(step.name || "shot").replace(/[^a-z0-9_-]/gi, "-")}.png`;
          writeFileSync(f, Buffer.from(shot.result.data, "base64"));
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
        await sleep(Number(step.settle ?? (step.action === "click" || step.action === "check" || step.action === "fill" ? 120 : 30)));
      } catch (e) {
        failures.push(`step ${i + 1} ${step.action}: ${e.message}`);
        break;
      }
    }
    const flowErrors = collectErrors();
    if (flowErrors.length) failures.push(`console errors: ${flowErrors.join("; ")}`);
    if (failures.length) failed = true;
    console.log(`flow ${fname}: ` + (failures.length ? "FAIL " + failures.join(" | ") : "ok"));
  }
}
try { ws.close(); } catch {}
proc.kill();
await sleep(150);
try { rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(failed ? 1 : 0);
