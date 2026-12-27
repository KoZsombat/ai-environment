#!/usr/bin/env bun
// product-ui one-shot render check: screenshots + runtime checks, zero deps.
// Usage: bun scripts/check.mjs <file.html> [--scheme dark|light] [--out /tmp/ui-check] [--states] [--flows flow.json ...] [--wait ms] [--wait-for selector] [--timeout ms]
//        bun scripts/check.mjs --url http://127.0.0.1:3000/path [same options]
// Checks 1440x900 desktop + true 390x844 mobile (CDP device metrics), writes PNGs, exits 1 on failure.
// --flows runs opt-in click-through flows after the standard checks; see skills/product-ui/fixtures/flows/*.json.
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, existsSync, rmSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import os from "node:os";

const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf("--" + name); return i >= 0 && args[i + 1] && !args[i + 1].startsWith("--") ? args[i + 1] : def; };
const valueFlags = new Set(["--url", "--scheme", "--out", "--wait", "--wait-for", "--timeout", "--flows"]);
const urlOpt = opt("url", null);
const file = args.find((a, i) => !a.startsWith("--") && !valueFlags.has(args[i - 1]));
if (urlOpt && file) { console.error("usage: pass either <file.html> or --url <url>, not both"); process.exit(2); }
if (!urlOpt && (!file || !existsSync(file))) { console.error("usage: bun scripts/check.mjs <file.html> | --url <url> [--scheme dark|light] [--out dir] [--states] [--flows flow.json ...] [--wait ms] [--wait-for selector] [--timeout ms]"); process.exit(2); }
const flowPaths = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] !== "--flows") continue;
  const next = args[i + 1];
  if (!next || next.startsWith("--")) { console.error("--flows requires a flow JSON path"); process.exit(2); }
  flowPaths.push(next);
}
if (urlOpt && !/^https?:\/\//i.test(urlOpt)) { console.error("--url must start with http:// or https://"); process.exit(2); }
const scheme = opt("scheme", "dark");
const outDir = opt("out", "/tmp/ui-check");
const showStates = args.includes("--states");
const waitParsed = Number(opt("wait", 900));
const waitMs = Number.isFinite(waitParsed) ? Math.max(0, waitParsed) : 900;
const timeoutMs = Math.max(1000, Number(opt("timeout", 15000)) || 15000);
const waitFor = opt("wait-for", "");
const url = urlOpt || ("file://" + resolve(file));
const sleep = ms => new Promise(r => setTimeout(r, ms));

const FLOW_ACTIONS = new Set(["goto", "reload", "click", "fill", "select", "check", "press", "wait", "expect", "viewport", "reducedMotion", "sleep", "expectNoConsoleErrors"]);
const FLOW_FIELDS = {
  goto: new Set(["action", "url"]),
  reload: new Set(["action"]),
  click: new Set(["action", "selector"]),
  fill: new Set(["action", "selector", "value"]),
  select: new Set(["action", "selector", "value"]),
  check: new Set(["action", "selector", "checked"]),
  press: new Set(["action", "key", "count"]),
  wait: new Set(["action", "selector", "text", "hidden", "exists", "ms", "timeout"]),
  expect: new Set(["action", "selector", "visible", "hidden", "text", "textEquals", "value", "checked", "disabled", "attr", "equals", "focused", "focusVisible", "noMotion"]),
  viewport: new Set(["action", "preset", "width", "height", "mobile"]),
  reducedMotion: new Set(["action", "value"]),
  sleep: new Set(["action", "ms"]),
  expectNoConsoleErrors: new Set(["action"]),
};
const flowFail = (urlOrPath, msg) => { console.error(`flow ${urlOrPath}: ${msg}`); process.exit(2); };
const isPosNum = v => typeof v === "number" && Number.isFinite(v) && v > 0;
function validateFlowStep(step, idx, fp) {
  const where = `step ${idx + 1}`;
  if (!step || typeof step !== "object" || Array.isArray(step)) flowFail(fp, `${where}: must be an object`);
  const action = step.action;
  if (typeof action !== "string" || !FLOW_ACTIONS.has(action)) flowFail(fp, `${where}: unknown action ${JSON.stringify(action)}`);
  for (const k of Object.keys(step)) if (!FLOW_FIELDS[action].has(k)) flowFail(fp, `${where}: unknown field "${k}" for ${action}`);
  if (["click", "fill", "select", "check", "expect"].includes(action) && (typeof step.selector !== "string" || !step.selector.trim())) flowFail(fp, `${where}: ${action} requires selector`);
  if (["fill", "select"].includes(action)) {
    if (!Object.hasOwn(step, "value")) flowFail(fp, `${where}: ${action} requires value`);
    if (typeof step.value !== "string" && typeof step.value !== "number") flowFail(fp, `${where}: value must be a string or number`);
  }
  if (action === "check" && step.checked !== undefined && typeof step.checked !== "boolean") flowFail(fp, `${where}: checked must be boolean`);
  if (action === "press") {
    if (typeof step.key !== "string" || !step.key.trim()) flowFail(fp, `${where}: press requires key`);
    if (step.count !== undefined && (!Number.isInteger(step.count) || step.count < 1 || step.count > 200)) flowFail(fp, `${where}: count must be an integer 1..200`);
  }
  if (action === "wait") {
    if (step.selector === undefined && step.text === undefined && step.ms === undefined) flowFail(fp, `${where}: wait needs selector, text or ms`);
    for (const k of ["selector", "text"]) if (step[k] !== undefined && (typeof step[k] !== "string" || !step[k].trim())) flowFail(fp, `${where}: ${k} must be a non-empty string`);
    if (step.ms !== undefined && (typeof step.ms !== "number" || !Number.isFinite(step.ms) || step.ms < 0)) flowFail(fp, `${where}: ms must be a non-negative number`);
    if (step.timeout !== undefined && !isPosNum(step.timeout)) flowFail(fp, `${where}: timeout must be a positive number`);
    for (const k of ["hidden", "exists"]) if (step[k] !== undefined && typeof step[k] !== "boolean") flowFail(fp, `${where}: ${k} must be boolean`);
  }
  if (action === "expect") {
    const assertKeys = ["visible", "hidden", "text", "textEquals", "value", "checked", "disabled", "attr", "equals", "focused", "focusVisible", "noMotion"];
    if (!assertKeys.some(k => Object.hasOwn(step, k))) flowFail(fp, `${where}: expect needs at least one assertion field (${assertKeys.join(", ")})`);
    for (const k of ["visible", "hidden", "checked", "disabled", "focused", "focusVisible", "noMotion"]) if (step[k] !== undefined && typeof step[k] !== "boolean") flowFail(fp, `${where}: ${k} must be boolean`);
    for (const k of ["text", "textEquals"]) if (step[k] !== undefined && typeof step[k] !== "string") flowFail(fp, `${where}: ${k} must be a string`);
    if (step.attr !== undefined) {
      if (typeof step.attr !== "string" || !step.attr) flowFail(fp, `${where}: attr must be a non-empty string`);
      if (!Object.hasOwn(step, "equals")) flowFail(fp, `${where}: attr requires equals`);
    } else if (Object.hasOwn(step, "equals")) flowFail(fp, `${where}: equals requires attr`);
    if (step.value !== undefined && typeof step.value !== "string" && typeof step.value !== "number") flowFail(fp, `${where}: value must be a string or number`);
  }
  if (action === "viewport") {
    if (step.preset !== undefined) {
      if (step.preset !== "desktop" && step.preset !== "mobile") flowFail(fp, `${where}: preset must be "desktop" or "mobile"`);
      if (step.width !== undefined || step.height !== undefined) flowFail(fp, `${where}: use preset or width/height, not both`);
    } else if (!isPosNum(step.width) || !isPosNum(step.height)) flowFail(fp, `${where}: viewport requires preset or positive width and height`);
    if (step.mobile !== undefined && typeof step.mobile !== "boolean") flowFail(fp, `${where}: mobile must be boolean`);
  }
  if (action === "reducedMotion" && ![true, false, "reduce", "no-preference"].includes(step.value)) flowFail(fp, `${where}: value must be true, false, "reduce" or "no-preference"`);
  if (action === "sleep" && (typeof step.ms !== "number" || !Number.isFinite(step.ms) || step.ms < 0)) flowFail(fp, `${where}: sleep requires non-negative ms`);
  if (action === "goto" && step.url !== undefined && (typeof step.url !== "string" || !step.url.trim())) flowFail(fp, `${where}: url must be a non-empty string`);
}
const flows = [];
for (const fp of flowPaths) {
  if (!existsSync(fp)) flowFail(fp, "file not found");
  let parsed;
  try { parsed = JSON.parse(readFileSync(fp, "utf8")); } catch (e) { flowFail(fp, `invalid JSON: ${e.message}`); }
  const items = Array.isArray(parsed) ? parsed : [parsed];
  if (!items.length) flowFail(fp, "no flows defined");
  const fallbackName = fp.split(/[\\/]/).pop().replace(/\.json$/i, "");
  items.forEach((f, fi) => {
    const where = items.length > 1 ? `flow ${fi + 1}` : "flow";
    if (!f || typeof f !== "object" || Array.isArray(f)) flowFail(fp, `${where}: must be an object`);
    for (const k of Object.keys(f)) if (!["name", "description", "viewport", "steps"].includes(k)) flowFail(fp, `${where}: unknown field "${k}"`);
    if (f.name !== undefined && (typeof f.name !== "string" || !f.name.trim())) flowFail(fp, `${where}: name must be a non-empty string`);
    if (f.viewport !== undefined) {
      if (typeof f.viewport === "string") { if (f.viewport !== "desktop" && f.viewport !== "mobile") flowFail(fp, `${where}: viewport must be "desktop", "mobile" or {width,height,mobile}`); }
      else if (!f.viewport || typeof f.viewport !== "object" || !isPosNum(f.viewport.width) || !isPosNum(f.viewport.height)) flowFail(fp, `${where}: viewport must be "desktop", "mobile" or {width,height,mobile}`);
      else if (f.viewport.mobile !== undefined && typeof f.viewport.mobile !== "boolean") flowFail(fp, `${where}: viewport.mobile must be boolean`);
    }
    if (!Array.isArray(f.steps) || !f.steps.length) flowFail(fp, `${where}: steps must be a non-empty array`);
    f.steps.forEach((s, i) => validateFlowStep(s, i, fp));
    flows.push({ name: f.name || fallbackName, viewport: f.viewport || "desktop", steps: f.steps, file: fp });
  });
}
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

const chrome = [process.env.CHROME_PATH, "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"].find(p => p && existsSync(p));
if (!chrome) { console.error("CHROME_PATH not set and no Chrome/Chromium found"); process.exit(2); }

const port = 9410 + Math.floor(Math.random() * 400);
const profile = mkdtempSync(os.tmpdir() + "/ui-check-");
const proc = spawn(chrome, ["--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--no-first-run", "--disable-extensions", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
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
async function targets() {
  const deadline = Date.now() + 30000; // CI runners can take >6s to open the DevTools port
  while (Date.now() < deadline) {
    if (spawnError || exited) throw new Error("Chrome stopped before DevTools started" + chromeDetail());
    try { const r = await fetch(`http://127.0.0.1:${port}/json/list`); if (r.ok) { const list = await r.json(); const page = list.find(t => t.type === "page"); if (page) return page; } } catch {}
    await sleep(150);
  }
  throw new Error("Chrome DevTools endpoint did not start within 30s" + chromeDetail());
}
let target;
try { target = await targets(); } catch (e) { try { proc.kill(); } catch {} try { rmSync(profile, { recursive: true, force: true }); } catch {} throw e; }
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0; const pending = new Map(); const events = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } else if (m.method) events.push(m); };
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });

await send("Page.enable");
await send("Runtime.enable");
await send("Log.enable");
await send("Network.enable");
const hmrNoise = /(\[vite\]|\[hmr\]|webpack|hot-update|react devtools|download the react devtools)/i;
async function waitReady(useWaitFor = true) {
  const wf = useWaitFor ? waitFor : "";
  const deadline = Date.now() + Math.max(5000, waitMs + 4000);
  const selExpr = wf ? JSON.stringify(wf) : "null";
  while (Date.now() < deadline) {
    const r = await send("Runtime.evaluate", { expression: `(() => ({ ready: document.readyState === "complete", sel: (${selExpr}) ? !!document.querySelector(${selExpr}) : true }))()`, returnByValue: true });
    const v = r.result?.result?.value;
    if (v && v.ready && v.sel) break;
    await sleep(100);
  }
  if (wf) {
    const r = await send("Runtime.evaluate", { expression: `!!document.querySelector(${JSON.stringify(wf)})`, returnByValue: true });
    if (!r.result?.result?.value) console.error(`warning: --wait-for not found: ${wf}`);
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

const probe = `(() => {
  const vw = innerWidth, vh = innerHeight;
  const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none"; };
  const out = { sw: document.documentElement.scrollWidth, iw: innerWidth, overflowEls: [], small: [], tiny: [], noname: [], broken: [] };
  for (const el of document.querySelectorAll("body *")) {
    if (!vis(el) || el.closest("svg") || el.classList.contains("skip") || el.closest(".skip")) continue;
    const r = el.getBoundingClientRect();
    if (r.right > vw + 2 || r.left < -2) { if (out.overflowEls.length < 4) out.overflowEls.push((el.tagName + "." + (el.className || "")).slice(0, 50) + " " + Math.round(r.left) + ".." + Math.round(r.right)); }
  }
  document.querySelectorAll("a,button,input,select,textarea,[role=button],[role=tab]").forEach(el => {
    if (!vis(el) || el.type === "hidden") return;
    const r = el.getBoundingClientRect();
    const label = (el.getAttribute("aria-label") || el.innerText || el.value || el.getAttribute("title") || "").trim() || (el.labels && el.labels.length) || el.getAttribute("aria-labelledby");
    if (!label) out.noname.push(el.outerHTML.slice(0, 80));
    if (vw < 500 && (Math.round(r.width) < 44 || Math.round(r.height) < 44) && !(el.tagName === "A" && el.closest("p,li") && getComputedStyle(el).display === "inline")) out.small.push((el.tagName + "." + (el.className || "")).slice(0, 40) + " " + Math.round(r.width) + "x" + Math.round(r.height));
  });
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const seen = new Set();
  while (walker.nextNode()) {
    const n = walker.currentNode; if (!n.textContent.trim()) continue;
    const el = n.parentElement; if (!el || !vis(el) || seen.has(el)) continue; seen.add(el);
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 12 && out.tiny.length < 6) out.tiny.push(el.tagName + " " + fs + "px: " + n.textContent.trim().slice(0, 30));
  }
  out.snapNoPad = [];
  for (const el of document.querySelectorAll("body *")) {
    const s = getComputedStyle(el);
    if (!vis(el) || !/(auto|scroll)/.test(s.overflowX)) continue;
    const snap = s.scrollSnapType || "";
    const pl = parseFloat(s.paddingLeft) || 0;
    const sp = parseFloat(s.scrollPaddingLeft) || 0;
    if (snap && snap !== "none" && pl > 0 && sp === 0) out.snapNoPad.push((el.className || el.tagName).toString().slice(0, 40) + " pad=" + pl + " scrollPad=0");
  }
  document.querySelectorAll("img").forEach(i => { if (i.complete && i.naturalWidth === 0) out.broken.push(i.src.slice(0, 80)); });
  out.wave = (() => {
    const parseRGB = c => { const m = /rgba?\\(([^)]+)\\)/.exec(c || ""); if (!m) return null; const p = m[1].split(/[,\\s\\/]+/).filter(Boolean).map(Number); if (p.length < 3 || p.slice(0, 3).some(isNaN)) return null; return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
    const toRGB = val => { if (!val) return null; const probe = document.createElement("span"); probe.style.position = "absolute"; probe.style.visibility = "hidden"; probe.style.color = val; (document.body || document.documentElement).appendChild(probe); const c = getComputedStyle(probe).color; probe.remove(); const p = parseRGB(c); return p && p[3] > 0.5 ? p : null; };
    const bgOf = el => el ? parseRGB(getComputedStyle(el).backgroundColor) : null;
    let ground = null;
    const bodyBg = bgOf(document.body), htmlBg = bgOf(document.documentElement);
    if (bodyBg && bodyBg[3] > 0.5) ground = bodyBg;
    else if (htmlBg && htmlBg[3] > 0.5) ground = htmlBg;
    else {
      let best = 0;
      for (const el of document.querySelectorAll("body *")) {
        if (!vis(el)) continue;
        const bg = bgOf(el); if (!bg || bg[3] < 0.5) continue;
        const r = el.getBoundingClientRect();
        const area = Math.min(r.width, vw) * Math.min(r.height, vh);
        if (area > best && area >= vw * vh * 0.4) { best = area; ground = bg; }
      }
    }
    const hd = [...document.querySelectorAll("h1, h2, h3, [class*='display'], [class*='hero-title'], [class*='headline']")].find(el => vis(el) && (el.textContent || "").trim());
    const headingFont = hd ? getComputedStyle(hd).fontFamily : "";
    const accents = [], seen = new Set();
    const addAccent = c => { if (c && c !== "rgba(0, 0, 0, 0)" && !seen.has(c)) { seen.add(c); if (accents.length < 40) accents.push(c); } };
    const propNames = ["--main", "--accent", "--primary", "--brand", "--main-color", "--accent-color", "--color-main", "--color-accent", "--color-primary", "--brand-color", "--primary-color"];
    for (const el of [document.documentElement, document.body]) {
      if (!el) continue;
      const cs = getComputedStyle(el);
      for (const name of propNames) {
        const v = cs.getPropertyValue(name).trim();
        if (v) { const c = toRGB(v); if (c) addAccent("rgb(" + c[0] + "," + c[1] + "," + c[2] + ")"); }
      }
    }
    for (const el of document.querySelectorAll("button, [role='button'], .btn, [class*='btn-main'], [class*='btn-primary'], [class*='btn--primary'], .primary, [class*='primary']")) {
      if (!vis(el)) continue;
      const cs = getComputedStyle(el);
      if (cs.backgroundColor) addAccent(cs.backgroundColor);
      if (cs.color) addAccent(cs.color);
    }
    for (const el of [...document.querySelectorAll("a")].slice(0, 12)) {
      if (vis(el)) addAccent(getComputedStyle(el).color);
    }
    return { ground, headingFont, accents };
  })();
  out.tightSelect = [];
  out.selectArrow = [];
  for (const el of document.querySelectorAll("select")) {
    const cs = getComputedStyle(el);
    const name = (el.id || el.className || el.tagName || "select").toString().slice(0, 40);
    const padR = parseFloat(cs.paddingRight) || 0;
    if (padR < 40) out.tightSelect.push(name + " padRight=" + padR);
    const visible = vis(el);
    if (cs.appearance !== "none") out.selectArrow.push(name + " native appearance (use appearance:none + positioned chevron)");
    const sr = visible ? el.getBoundingClientRect() : null;
    const hasBgArrow = cs.backgroundImage && cs.backgroundImage !== "none";
    let arrow = null;
    let wrap = el.parentElement;
    for (let depth = 0; wrap && depth < 3 && !arrow; depth++, wrap = wrap.parentElement) {
      if (wrap === document.body || wrap === document.documentElement) break;
      for (const cand of wrap.querySelectorAll("svg, [class*='chev'], [class*='arrow'], [class*='caret']")) {
        if (cand === el || cand.contains(el) || el.contains(cand)) continue;
        const st = getComputedStyle(cand);
        if (!/absolute|fixed/.test(st.position)) continue;
        if (visible) {
          if (!vis(cand)) continue;
          const r = cand.getBoundingClientRect();
          if (r.width > 28 || r.height > 28) continue;
          if (r.left < sr.left + sr.width * 0.6) continue;
          if (r.right > sr.right + 28) continue;
          if (Math.abs((r.top + r.height / 2) - (sr.top + sr.height / 2)) > 3) continue;
        } else {
          const isArrow = cand.tagName.toLowerCase() === "svg" || /chev|arrow|caret/i.test(cand.getAttribute("class") || "");
          if (!isArrow) continue;
        }
        arrow = cand; break;
      }
    }
    if (arrow) {
      if (visible) {
        const r = arrow.getBoundingClientRect();
        const inset = sr.right - r.right;
        if (inset < 13.5) out.selectArrow.push(name + " chevron inset=" + inset.toFixed(1) + "px");
      } else {
        const st = getComputedStyle(arrow);
        const inset = parseFloat(st.right);
        if (Number.isFinite(inset) && inset < 14) out.selectArrow.push(name + " chevron inset=" + inset + "px");
      }
    } else if (!hasBgArrow) {
      let pseudo = false;
      let pw = el.parentElement;
      for (let depth = 0; pw && depth < 3 && !pseudo; depth++, pw = pw.parentElement) {
        if (pw === document.body || pw === document.documentElement) break;
        for (const which of ["::before", "::after"]) {
          const pst = getComputedStyle(pw, which);
          if (pst.content && pst.content !== "none" && /absolute|fixed/.test(pst.position)) {
            pseudo = true;
            const inset = parseFloat(pst.right);
            if (Number.isFinite(inset) && inset < 14) out.selectArrow.push(name + " chevron inset=" + inset + "px");
          }
        }
      }
      if (!pseudo) out.selectArrow.push(name + " missing positioned chevron");
    }
  }
  // icon-only containers: a single icon inside a small styled box must be optically centred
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
  out.longMeasure = [];
  const isDesktop = /*__DESKTOP__*/false;
  if (isDesktop) {
    const cv = document.createElement("canvas");
    const cx = cv.getContext("2d");
    for (const el of document.querySelectorAll("p")) {
      if (!vis(el) || el.closest("svg")) continue;
      const txt = (el.textContent || "").replace(/\\s+/g, " ").trim();
      if (txt.length <= 80) continue;
      const cs = getComputedStyle(el);
      if ((parseFloat(cs.fontSize) || 0) < 15) continue;
      cx.font = cs.fontStyle + " " + cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
      const pl = parseFloat(cs.paddingLeft) || 0, pr = parseFloat(cs.paddingRight) || 0;
      const width = el.clientWidth - pl - pr;
      if (width <= 0) continue;
      const ch = cx.measureText("0").width;
      if (!ch) continue;
      const cpl = width / ch;
      if (cpl > 85 && out.longMeasure.length < 5) out.longMeasure.push((el.className || el.tagName || "p").toString().slice(0, 40) + " ~" + Math.round(cpl) + "ch/line");
    }
  }
  out.manualBreak = [];
  for (const br of document.querySelectorAll("p br")) {
    const p = br.closest("p");
    if (!p || !vis(p)) continue;
    if (out.manualBreak.length < 4) out.manualBreak.push((p.className || "p").toString().slice(0, 36) + ": " + (p.textContent || "").trim().replace(/\\s+/g, " ").slice(0, 60));
  }
  out.btnPad = [];
  for (const el of document.querySelectorAll("button, .btn, [role=button], input[type=button], input[type=submit]")) {
    if (!vis(el)) continue;
    const cs = getComputedStyle(el);
    const pt = parseFloat(cs.paddingTop) || 0, pb = parseFloat(cs.paddingBottom) || 0;
    if (Math.abs(pt - pb) > 2 && out.btnPad.length < 6) out.btnPad.push((el.tagName + "." + (el.className || "")).slice(0, 40) + " padTop=" + pt + " padBottom=" + pb);
  }
  const alphaOf = c => {
    if (!c) return 0;
    const rgb = /rgba?\\(([^)]+)\\)/.exec(c);
    if (rgb) { const p = rgb[1].split(/[,\\s\\/]+/).filter(Boolean).map(Number); return p.length > 3 ? p[3] : 1; }
    const srgb = /^color\\(srgb\\s+[\\d.]+\\s+[\\d.]+\\s+[\\d.]+\\s*\\/\\s*([\\d.]+)\\)$/.exec(c);
    return srgb ? Number(srgb[1]) : (c === "transparent" ? 0 : 1);
  };
  const labelOf = el => (el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (typeof el.className === "string" && el.className.trim() ? "." + el.className.trim().split(/\\s+/).slice(0, 2).join(".") : "")).slice(0, 48);
  const groundEl = document.body;
  const groundBg = getComputedStyle(groundEl).backgroundColor;
  const isCardLike = el => {
    const s = getComputedStyle(el);
    const bg = s.backgroundColor;
    return !!bg && alphaOf(bg) > 0.5 && bg !== groundBg;
  };
  const radOf = el => {
    const s = getComputedStyle(el);
    return parseFloat(s.borderTopLeftRadius) || 0;
  };
  // Two horizontal divider lines stacked right next to each other (section rule under an FAQ/list rule).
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
        if (a.y !== b.y) continue; // parent/child edges only double when coincident
      }
      const dy = Math.abs(a.y - b.y);
      if (dy > 12) continue;
      const overlap = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const minW = Math.min(a.right - a.left, b.right - b.left);
      const maxW = Math.max(a.right - a.left, b.right - b.left);
      if (overlap < minW * 0.75 || maxW - minW > Math.max(14, maxW * 0.12)) continue;
      if (isCardLike(a.el) && isCardLike(b.el)) continue; // adjacent card ends are fine
      const isCtl = el => /^(button|a|input|select|textarea|summary)$/i.test(el.tagName) || !!el.closest("button");
      if (isCtl(a.el) || isCtl(b.el)) continue;
      if (radOf(a.el) > 4 && radOf(b.el) > 4 && !["hr"].includes(a.kind) && !["hr"].includes(b.kind)) continue; // stacked pills/boxes, not divider lines
      if (out.doubleLine.length < 6) out.doubleLine.push(a.label + " + " + b.label + " gap=" + dy.toFixed(1) + "px");
      break;
    }
    if (out.doubleLine.length >= 6) break;
  }
  // One base radius family across every rounded surface; nested surfaces use inner = outer - padding.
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
    if (!(prec.height <= 96 || crect.width * crect.height >= 5000)) continue; // compact controls (input rows, segmented, pills) always follow the corner formula; cards only for panel-sized children
    if (Math.abs(crect.width - crect.height) <= Math.max(4, Math.min(crect.width, crect.height) * 0.12) && cr >= Math.min(crect.width, crect.height) / 2 - 0.5) continue; // true circle avatar/dot/round icon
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
      if (d >= pr - 1) continue; // padding at or beyond the outer curve: no concentric child corner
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
    if (el.closest(".skip") || el.closest("[aria-hidden='true']")) continue; // a11y skip link / decorative mockup frames
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (Math.min(r.width, r.height) < 24 || r.width < 28) continue;
    if (r.height >= vh * 0.8) continue; // full-height shells/sidebars, not rounded components
    if (el.closest("[role=tablist]") || el.getAttribute("role") === "tab") continue;
    const bw = ["Top", "Right", "Bottom", "Left"].filter(side => {
      const w = parseFloat(s["border" + side + "Width"]) || 0;
      const st = s["border" + side + "Style"];
      return w >= 0.5 && st !== "none" && st !== "hidden";
    }).length;
    const hasSurface = alphaOf(s.backgroundColor) > 0.4 || bw >= 2;
    if (!hasSurface) continue;
    const raw = parseFloat(s.borderTopLeftRadius) || 0;
    if (raw < 0.5) continue; // square structural bands/rows carry no rounding
    const nearSquare = Math.abs(r.width - r.height) <= Math.max(4, Math.min(r.width, r.height) * 0.12);
    if (nearSquare && raw >= Math.min(r.width, r.height) / 2 - 0.5) continue; // true circle (avatar, dot, round icon button), not a pill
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
  // App home must be a populated showcase (used-weekly state), not a skeleton or generic list.
  out.appHome = [];
  const tabPanelsAll = [...document.querySelectorAll("[role=tabpanel]")];
  const tabBarApp = [...document.querySelectorAll(".tabbar, .m-tabs, .tab-bar")].some(el => vis(el) && !el.closest("[aria-hidden='true']") && el.querySelectorAll("button, a, [role=tab]").length >= 3);
  const bottomNavApp = [...document.querySelectorAll("nav, [role=tablist]")].some(el => {
    if (!vis(el) || el.closest("[aria-hidden='true']") || el.querySelectorAll("button, a, [role=tab]").length < 3) return false;
    const r = el.getBoundingClientRect();
    if (r.bottom < vh - 140) return false; // bottom app bar, not header/marketing nav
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
        if (fs >= 30 && /\\d/.test((el.textContent || "").trim().slice(0, 24))) bigNum = true;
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
      const overlap = Math.min(r.right, vw) - Math.max(r.left, h.el.getBoundingClientRect().left);
      if (overlap < Math.min(r.width, h.el.getBoundingClientRect().width) * 0.5) continue;
      if (top < h.height + 2 && out.stickyUnderHeader.length < 4) out.stickyUnderHeader.push(labelOf(el) + " top=" + top + "px under " + h.height + "px header");
    }
  }
  // First-viewport halo: one marketing primary action; report competing badges/chips/dots/nav.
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
    const label = (el.getAttribute("aria-label") || el.innerText || el.value || "").replace(/\\s+/g, " ").trim().slice(0, 48);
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
  return out;
})()`;

const rgbHsv = rgba => {
  if (!rgba || rgba.length < 3) return null;
  const [r, g, b] = rgba.slice(0, 3).map(v => v / 255);
  const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min;
  let h = 0;
  if (d) {
    if (max === r) h = ((g - b) / d) % 6;
    else if (max === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
    if (h < 0) h += 360;
  }
  return { h, s: max ? d / max : 0, v: max, l: (max + min) / 2 };
};
const isCreamGround = rgba => {
  const c = rgbHsv(rgba);
  return !!c && rgba[3] > 0.5 && c.l >= 0.80 && c.l <= 0.98 && c.s >= 0.02 && c.s <= 0.16 && c.h >= 18 && c.h <= 65;
};
const hasSerifHeading = family => String(family || "").toLowerCase().split(",").map(t => t.trim().replace(/^["']|["']$/g, "")).some(t => {
  if (!t || t.includes("sans-serif")) return false;
  if (t === "serif" || t === "ui-serif" || t === "ms serif" || /\bserif\b/.test(t)) return true;
  return /\b(georgia|fraunces|playfair|garamond|baskerville|didot|bodoni|caslon|palatino|book antiqua|cambria|charter|spectral|newsreader|crimson|tiempos|recoleta|merriweather|lora|libre|cormorant|minion|sabon|utopia|iowan|hoefler|times)\b/.test(t);
});
const isRustAccent = rgba => {
  const c = rgbHsv(rgba);
  return !!c && rgba[3] > 0.5 && c.h >= 12 && c.h <= 38 && c.s >= 0.30 && c.l >= 0.24 && c.l <= 0.68;
};
const parseAccent = c => { const m = /rgba?\(([^)]+)\)/.exec(c || ""); if (!m) return null; const p = m[1].split(/[,\s\/]+/).filter(Boolean).map(Number); return p.length < 3 || p.slice(0, 3).some(isNaN) ? null : [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
const isSecondWave = wave => {
  if (!wave || !isCreamGround(wave.ground) || !hasSerifHeading(wave.headingFont)) return false;
  return (wave.accents || []).some(c => isRustAccent(parseAccent(c)));
};

const results = {}; let failed = false; let secondWave = false;
const collectErrors = () => events.filter(e => e.method === "Runtime.exceptionThrown" || (e.method === "Log.entryAdded" && e.params?.entry?.level === "error")).map(e => {
  const entry = e.params?.entry || {};
  const msg = e.params?.exceptionDetails?.text || entry.text || "error";
  const src = entry.url || "";
  return { msg, src };
}).filter(({ msg, src }) => !hmrNoise.test(msg) && !/\/@vite\/client|\/__webpack_hmr|\/sockjs-node\//i.test(src)).map(({ msg }) => msg.slice(0, 120));
const hardChecks = (p, errors) => {
  const hard = [];
  if (p.sw > p.iw + 1) hard.push(`horizontal overflow ${p.sw}/${p.iw}`);
  if (errors.length) hard.push(`console errors: ${errors.join("; ")}`);
  if (p.noname?.length) hard.push(`unnamed controls: ${p.noname.slice(0, 3).join(" | ")}`);
  if (p.tiny?.length) hard.push(`text <12px: ${p.tiny.join("; ")}`);
  if (p.broken?.length) hard.push(`broken images: ${p.broken.join(", ")}`);
  if (p.halo?.primary?.length > 1 && !p.halo.waived && p.halo.scope === "hero") hard.push(`competing primary actions in first viewport: ${p.halo.primary.join(" | ")}`);
  if (p.offcenter?.length) hard.push(`icons off-centre: ${p.offcenter.slice(0, 4).join("; ")}`);
  if (p.snapNoPad?.length) hard.push(`snap scroller hides leading padding: ${p.snapNoPad.slice(0, 3).join("; ")}`);
  if (p.tightSelect?.length) hard.push(`select chevron lacks right gap (padding-right <40px): ${p.tightSelect.slice(0, 4).join("; ")}`);
  if (p.selectArrow?.length) hard.push(`select arrow geometry (needs appearance:none, 14px inset, positioned chevron): ${p.selectArrow.slice(0, 4).join("; ")}`);
  if (p.doubleLine?.length) hard.push(`double divider lines: ${p.doubleLine.slice(0, 4).join("; ")}`);
  if (p.mixedRadius?.length) hard.push(`mixed surface radius (one base radius across rounded surfaces; nested = outer - padding): ${p.mixedRadius.slice(0, 4).join("; ")}`);
  if (p.nestedRadius?.length) hard.push(`nested radius mismatch (inner = outer - padding): ${p.nestedRadius.slice(0, 4).join("; ")}`);
  if (p.stickyUnderHeader?.length) hard.push(`sticky element parks under header: ${p.stickyUnderHeader.slice(0, 4).join("; ")}`);
  if (p.appHome?.length) hard.push(`app home not a showcase: ${p.appHome.slice(0, 3).join("; ")}`);
  if (p.longMeasure?.length) hard.push(`max ~80ch measure (est. >85ch): ${p.longMeasure.slice(0, 4).join("; ")}`);
  if (p.manualBreak?.length) hard.push(`manual break in <p>: ${p.manualBreak.slice(0, 4).join("; ")}`);
  return hard;
};
const btnPadNotes = [];
for (const [name, width, height, mobile] of [["desktop", 1440, 900, false], ["mobile", 390, 844, true]]) {
  events.length = 0;
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
  await send("Page.navigate", { url });
  await waitReady();
  const r = await send("Runtime.evaluate", { expression: probe.replace("/*__DESKTOP__*/false", String(width >= 1000)), returnByValue: true });
  const p = r.result?.result?.value || {};
  const errors = collectErrors();
  const shot = await send("Page.captureScreenshot", { format: "png" });
  writeFileSync(`${outDir}/${name}-${scheme}.png`, Buffer.from(shot.result.data, "base64"));
  const hard = hardChecks(p, errors);
  if (hard.length) failed = true;
  if (isSecondWave(p.wave)) secondWave = true;
  if (p.halo?.waived && p.halo.primary?.length > 1) console.log(`${name}: halo waived (${p.halo.primary.length} primary actions; documented brief waiver)`);
  else if (p.halo && !hard.some(h => h.startsWith("competing primary actions")) && p.halo.scope === "hero" && (p.halo.badges?.length || p.halo.chips?.length || p.halo.dots?.length || p.halo.nav > 3)) {
    console.log(`${name} halo report: primary=${p.halo.primary.length} secondary=${p.halo.secondary.length} badges=${p.halo.badges.length} chips=${p.halo.chips.length} dots=${p.halo.dots.length} nav=${p.halo.nav}`);
  }
  if (p.btnPad?.length) btnPadNotes.push(...p.btnPad.map(x => `${name}: ${x}`));
  results[name] = { ...p, errors, hard };
  console.log(`${name} ${width}x${height} ${scheme}: ` + (hard.length ? "FAIL " + hard.join(" | ") : "ok") + (p.overflowEls?.length ? ` (overflow els: ${p.overflowEls.join("; ")})` : "") + (p.small?.length ? ` (small targets: ${p.small.slice(0, 4).join("; ")})` : ""));
}
if (btnPadNotes.length) console.log(`(asymmetric button padding: ${btnPadNotes.slice(0, 6).join("; ")})`);
if (secondWave) console.log("second-wave? cream/serif/warm-accent — keep only if the brief pins it");

const statePanels = (await send("Runtime.evaluate", { expression: `(() => [...document.querySelectorAll("[data-state-panel]")].map((el, i) => ({ i, name: el.getAttribute("data-state-panel") || el.id || ("state-" + (i + 1)), hidden: el.hasAttribute("hidden") })))()`, returnByValue: true })).result?.result?.value || [];
const hiddenStates = statePanels.filter(s => s.hidden);
const hiddenNames = new Set(hiddenStates.map(s => s.name));
const stateNames = [...new Set(statePanels.map(s => s.name))];
if (hiddenNames.size && !showStates) console.log(`note: ${hiddenNames.size} hidden [data-state-panel] state(s) not checked; pass --states to probe each`);
if (showStates && statePanels.length) {
  await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }] });
  await send("Page.navigate", { url });
  await waitReady();
  const origHidden = statePanels.map(s => s.hidden);
  const setState = name => send("Runtime.evaluate", { expression: `(() => { const target = ${JSON.stringify(name)}; [...document.querySelectorAll("[data-state-panel]")].forEach((el, j) => { const n = el.getAttribute("data-state-panel") || el.id || ("state-" + (j + 1)); if (n === target) el.removeAttribute("hidden"); else el.setAttribute("hidden", ""); }); })()`, returnByValue: true });
  const restoreState = () => send("Runtime.evaluate", { expression: `(() => { const orig = ${JSON.stringify(origHidden)}; [...document.querySelectorAll("[data-state-panel]")].forEach((el, j) => { if (orig[j]) el.setAttribute("hidden", ""); else el.removeAttribute("hidden"); }); })()`, returnByValue: true });
  for (const name of stateNames) {
    const hard = [];
    for (const [vp, width, height, mobile] of [["desktop", 1440, 900, false], ["mobile", 390, 844, true]]) {
      events.length = 0;
      await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
      await setState(name);
      await sleep(200);
      const r = await send("Runtime.evaluate", { expression: probe.replace("/*__DESKTOP__*/false", String(width >= 1000)), returnByValue: true });
      const p = r.result?.result?.value || {};
      const hs = hardChecks(p, collectErrors());
      if (hs.length) hard.push(`${vp}: ${hs.join("; ")}`);
    }
    await restoreState();
    if (hard.length) failed = true;
    console.log(`state ${name}: ` + (hard.length ? "FAIL " + hard.join(" | ") : "ok"));
  }
}
if (flows.length) {
  const norm = s => String(s ?? "").replace(/\s+/g, " ").trim();
  const evalJs = async expression => {
    const r = await send("Runtime.evaluate", { expression, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text || "runtime evaluation failed");
    return r.result?.result?.value;
  };
  const visSnippet = `const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none" && parseFloat(s.opacity || "1") > 0; };`;
  const querySnippet = sel => `${visSnippet} const SEL = ${JSON.stringify(sel)}; let all; try { all = Array.from(document.querySelectorAll(SEL)); } catch (e) { return { error: "invalid selector: " + e.message }; }`;
  const flowErrorList = () => {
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
    return [...new Set(out.filter(({ msg, src }) => !hmrNoise.test(msg) && !/@vite\/client|\/__webpack_hmr|\/sockjs-node\//i.test(src)).map(({ msg }) => msg.slice(0, 160)))];
  };
  const flowPreset = p => p === "desktop" ? { width: 1440, height: 900, mobile: false } : { width: 390, height: 844, mobile: true };
  const flowClick = async selector => {
    const info = await evalJs(`(() => {
      ${querySnippet(selector)}
      const el = all.find(vis);
      if (!el) return { error: all.length ? "selector matched " + all.length + " element(s) but none is visible" : "selector not found: " + SEL };
      if (el.disabled) return { error: "matched element is disabled: " + (el.outerHTML || "").slice(0, 80) };
      if (getComputedStyle(el).position !== "fixed") el.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
      const r = el.getBoundingClientRect();
      const x = r.left + r.width / 2, y = r.top + r.height / 2;
      if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return { error: "element centre is outside the viewport: " + Math.round(x) + "," + Math.round(y) };
      const hit = document.elementFromPoint(x, y);
      if (!hit || !(hit === el || el.contains(hit) || hit.contains(el))) return { error: "element centre is covered by " + (hit ? hit.tagName + (hit.id ? "#" + hit.id : "") + (hit.className && typeof hit.className === "string" ? "." + hit.className.trim().split(/\\s+/)[0] : "") : "nothing") };
      return { x, y };
    })()`);
    if (info?.error) throw new Error(info.error);
    await sleep(30);
    const x = info.x, y = info.y;
    await send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", buttons: 1, clickCount: 1, pointerType: "mouse" });
    await send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", buttons: 0, clickCount: 1, pointerType: "mouse" });
    await sleep(30);
  };
  const flowFill = async (selector, value) => {
    const info = await evalJs(`(() => {
      ${querySnippet(selector)}
      const el = all.find(vis);
      if (!el) return { error: all.length ? "selector matched " + all.length + " element(s) but none is visible" : "selector not found: " + SEL };
      if (!["INPUT", "TEXTAREA"].includes(el.tagName)) return { error: "fill requires an <input> or <textarea>, got " + el.tagName };
      if (el.tagName === "INPUT" && ["checkbox", "radio", "file", "hidden", "submit", "button", "reset", "image", "range", "color"].includes(el.type)) return { error: "fill requires a text input, got type=" + el.type };
      if (el.disabled || el.readOnly) return { error: "matched element is disabled or read-only" };
      if (el.scrollIntoView) el.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
      el.focus();
      if (typeof el.select === "function") el.select();
      return { ok: true };
    })()`);
    if (info?.error) throw new Error(info.error);
    await sleep(30);
    await send("Input.insertText", { text: String(value) });
    await sleep(40);
  };
  const flowSelect = async (selector, value) => {
    const info = await evalJs(`(() => {
      ${querySnippet(selector)}
      const el = all.find(vis);
      if (!el) return { error: all.length ? "selector matched " + all.length + " element(s) but none is visible" : "selector not found: " + SEL };
      if (el.tagName !== "SELECT") return { error: "select requires a <select>, got " + el.tagName };
      if (el.disabled) return { error: "matched <select> is disabled" };
      const want = ${JSON.stringify(String(value))};
      if (!Array.from(el.options).some(o => o.value === want)) return { error: "option " + JSON.stringify(want) + " not found; available: " + Array.from(el.options).map(o => o.value).join(", ") };
      if (el.scrollIntoView) el.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
      el.focus();
      const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set;
      setter.call(el, want);
      el.dispatchEvent(new Event("input", { bubbles: true }));
      el.dispatchEvent(new Event("change", { bubbles: true }));
      return { value: el.value };
    })()`);
    if (info?.error) throw new Error(info.error);
    if (String(info.value) !== String(value)) throw new Error(`select did not set value ${JSON.stringify(String(value))} (got ${JSON.stringify(info.value)})`);
    await sleep(40);
  };
  const flowCheck = async (selector, desired) => {
    const read = async () => evalJs(`(() => {
      ${querySnippet(selector)}
      const el = all.find(vis);
      if (!el) return { error: all.length ? "selector matched " + all.length + " element(s) but none is visible" : "selector not found: " + SEL };
      if (el.tagName !== "INPUT" || !["checkbox", "radio"].includes(el.type)) return { error: "check requires a checkbox or radio input" };
      return { checked: !!el.checked, type: el.type, disabled: !!el.disabled };
    })()`);
    let info = await read();
    if (info?.error) throw new Error(info.error);
    if (desired && info.disabled) throw new Error("matched checkbox/radio is disabled");
    if (!desired && info.type === "radio" && info.checked) throw new Error("cannot uncheck a radio input");
    if (info.checked !== desired) {
      await flowClick(selector);
      info = await read();
      if (info?.error) throw new Error(info.error);
      if (info.checked !== desired) throw new Error(`check did not set checked=${desired} (got ${info.checked})`);
    }
    await sleep(30);
  };
  const KEY_ALIASES = { Space: " ", Esc: "Escape", Return: "Enter", Up: "ArrowUp", Down: "ArrowDown", Left: "ArrowLeft", Right: "ArrowRight" };
  const parseKey = spec => {
    const parts = String(spec).split("+");
    const raw = parts.pop();
    if (!raw) throw new Error(`invalid key: ${spec}`);
    let modifiers = 0;
    for (const m of parts.map(x => x.trim().toLowerCase())) {
      if (m === "shift") modifiers |= 8;
      else if (m === "ctrl" || m === "control") modifiers |= 2;
      else if (m === "alt" || m === "option") modifiers |= 1;
      else if (m === "meta" || m === "cmd" || m === "command") modifiers |= 4;
      else throw new Error(`unsupported modifier "${m}" in key ${spec}`);
    }
    const key = KEY_ALIASES[raw] || raw;
    const simple = {
      Tab: ["Tab", "Tab", 9], Enter: ["Enter", "Enter", 13], " ": [" ", "Space", 32], Escape: ["Escape", "Escape", 27],
      ArrowUp: ["ArrowUp", "ArrowUp", 38], ArrowDown: ["ArrowDown", "ArrowDown", 40], ArrowLeft: ["ArrowLeft", "ArrowLeft", 37], ArrowRight: ["ArrowRight", "ArrowRight", 39],
      Backspace: ["Backspace", "Backspace", 8], Delete: ["Delete", "Delete", 46], Home: ["Home", "Home", 36], End: ["End", "End", 35], PageUp: ["PageUp", "PageUp", 33], PageDown: ["PageDown", "PageDown", 34],
    };
    let def = simple[key];
    if (!def) {
      if (key.length !== 1) throw new Error(`unsupported key "${key}" (use Tab, Enter, Escape, Space, arrows, single chars or Mod+Key)`);
      const upper = key.toUpperCase();
      const code = /[A-Z]/.test(upper) ? "Key" + upper : /[0-9]/.test(key) ? "Digit" + key : key;
      def = [key, code, key.charCodeAt(0)];
    }
    const text = key.length === 1 ? key : key === "Enter" ? "\r" : undefined;
    return { key: def[0], code: def[1], keyCode: def[2], text, modifiers };
  };
  const flowPress = async (spec, count = 1) => {
    const k = parseKey(spec);
    for (let n = 0; n < count; n++) {
      const base = { key: k.key, code: k.code, windowsVirtualKeyCode: k.keyCode, nativeVirtualKeyCode: k.keyCode, modifiers: k.modifiers };
      await send("Input.dispatchKeyEvent", { type: k.text !== undefined ? "keyDown" : "rawKeyDown", ...base, ...(k.text !== undefined ? { text: k.text } : {}) });
      await send("Input.dispatchKeyEvent", { type: "keyUp", ...base });
      await sleep(25);
    }
    await sleep(30);
  };
  const flowWait = async step => {
    const timeout = step.timeout !== undefined ? step.timeout : timeoutMs;
    if (step.selector === undefined && step.text === undefined) { await sleep(step.ms || 0); return; }
    const deadline = Date.now() + timeout;
    const selJson = step.selector !== undefined ? JSON.stringify(step.selector) : "null";
    const textJson = step.text !== undefined ? JSON.stringify(step.text) : "null";
    const wantHidden = step.hidden === true || step.visible === false;
    const existsOnly = step.exists === true;
    let why = "condition not met";
    while (Date.now() < deadline) {
      const r = await evalJs(`(() => {
        ${visSnippet}
        const SEL = ${selJson}, TXT = ${textJson};
        const norm = s => String(s || "").replace(/\\s+/g, " ").trim();
        let all = [];
        if (SEL) { try { all = Array.from(document.querySelectorAll(SEL)); } catch (e) { return { ok: false, why: "invalid selector: " + e.message }; } }
        const visible = all.filter(vis);
        if (SEL && ${JSON.stringify(wantHidden)}) {
          if (visible.length) return { ok: false, why: "still visible" };
          return { ok: true };
        }
        if (SEL && ${JSON.stringify(existsOnly)}) {
          if (!all.length) return { ok: false, why: "no match" };
        } else if (SEL && !visible.length) {
          return { ok: false, why: all.length ? "matched but hidden" : "no match" };
        }
        if (TXT !== null) {
          const target = SEL ? (visible[0] || all[0]) : null;
          const hay = target ? norm(target.textContent) : norm(document.body.innerText);
          if (!hay.includes(norm(TXT))) return { ok: false, why: "text not found in " + (target ? "element" : "body") };
        }
        return { ok: true };
      })()`);
      if (r?.ok) { if (step.ms !== undefined) await sleep(step.ms); return; }
      why = r?.why || why;
      await sleep(50);
    }
    throw new Error(`wait timed out after ${timeout}ms${step.selector ? ` for ${step.selector}` : ""}${step.text !== undefined ? ` text ${JSON.stringify(step.text)}` : ""}: ${why}`);
  };
  const flowExpect = async step => {
    const r = await evalJs(`(() => {
      ${querySnippet(step.selector)}
      const visible = all.filter(vis);
      const el = visible[0] || all[0] || null;
      const active = document.activeElement;
      const out = {
        count: all.length,
        visibleCount: visible.length,
        visible: visible.length > 0,
        focused: !!(active && active.matches && active.matches(SEL)),
        activeEl: active ? active.tagName.toLowerCase() + (active.id ? "#" + active.id : "") + (active.className && typeof active.className === "string" && active.className.trim() ? "." + active.className.trim().split(/\\s+/)[0] : "") : "none"
      };
      if (active && out.focused) {
        const acs = getComputedStyle(active);
        out.focusVisible = active.matches(":focus-visible");
        out.outline = acs.outlineStyle + " " + acs.outlineWidth + " | shadow: " + acs.boxShadow;
        out.hasFocusRing = out.focusVisible && ((acs.outlineStyle !== "none" && (parseFloat(acs.outlineWidth) || 0) > 0) || (acs.boxShadow && acs.boxShadow !== "none"));
      }
      if (el) {
        out.text = (el.textContent || "").replace(/\\s+/g, " ").trim();
        if ("value" in el) out.value = el.value === null || el.value === undefined ? null : String(el.value);
        if ("checked" in el) out.checked = !!el.checked;
        if ("disabled" in el) out.disabled = !!el.disabled;
        const attrName = ${step.attr !== undefined ? JSON.stringify(step.attr) : "null"};
        if (attrName) { out.hasAttr = el.hasAttribute(attrName); out.attr = el.getAttribute(attrName); }
        const dur = v => String(v || "0s").split(",").map(x => { const t = x.trim(); const n = parseFloat(t) || 0; return /ms$/i.test(t) ? n / 1000 : n; });
        const sts = [getComputedStyle(el), getComputedStyle(el, "::before"), getComputedStyle(el, "::after")];
        let hasMotion = false;
        for (const st of sts) {
          const an = String(st.animationName || "none").split(",").map(x => x.trim());
          const ad = dur(st.animationDuration);
          if (an.some((n, i) => n && n !== "none" && (ad[i] ?? ad[0] ?? 0) > 0)) hasMotion = true;
          const tp = String(st.transitionProperty || "none").split(",").map(x => x.trim());
          const td = dur(st.transitionDuration);
          if (tp.some((p, i) => p && p !== "none" && (td[i] ?? td[0] ?? 0) > 0)) hasMotion = true;
        }
        const cs = sts[0];
        out.motion = { hasMotion, animationName: cs.animationName, animationDuration: cs.animationDuration, transitionProperty: cs.transitionProperty, transitionDuration: cs.transitionDuration };
      }
      return out;
    })()`);
    if (r?.error) throw new Error(r.error);
    const fails = [];
    if (step.visible === true && !r.visible) fails.push(`expected visible (${r.count ? r.visibleCount + " of " + r.count + " match(es) visible" : "no match"})`);
    if ((step.visible === false || step.hidden === true) && r.visible) fails.push(`expected hidden (${r.visibleCount} of ${r.count} match(es) visible)`);
    if (step.hidden === false && !r.visible) fails.push(`expected not hidden (${r.count ? r.count + " match(es), all hidden" : "no match"})`);
    const elAssert = ["text", "textEquals", "value", "checked", "disabled", "attr", "noMotion"].filter(k => Object.hasOwn(step, k));
    if (elAssert.length && !r.visible) {
      if (!(step.visible === false || step.hidden === true)) fails.push(`no visible element for ${elAssert.join("/")} (${r.count ? r.count + " hidden match(es)" : "no match"})`);
    } else if (r.visible || r.count) {
      if (step.text !== undefined && !norm(r.text).includes(norm(step.text))) fails.push(`text does not contain ${JSON.stringify(step.text)} (got ${JSON.stringify(r.text)})`);
      if (step.textEquals !== undefined && norm(r.text) !== norm(step.textEquals)) fails.push(`text is not ${JSON.stringify(step.textEquals)} (got ${JSON.stringify(r.text)})`);
      if (step.value !== undefined) {
        if (r.value === null || r.value === undefined) fails.push("element has no value property");
        else if (String(r.value) !== String(step.value)) fails.push(`value is ${JSON.stringify(r.value)}, expected ${JSON.stringify(String(step.value))}`);
      }
      if (step.checked !== undefined) {
        if (r.checked === null || r.checked === undefined) fails.push("element has no checked state");
        else if (r.checked !== step.checked) fails.push(`checked is ${r.checked}, expected ${step.checked}`);
      }
      if (step.disabled !== undefined) {
        if (r.disabled === null || r.disabled === undefined) fails.push("element has no disabled property");
        else if (r.disabled !== step.disabled) fails.push(`disabled is ${r.disabled}, expected ${step.disabled}`);
      }
      if (step.attr !== undefined) {
        if (!r.hasAttr) fails.push(`attribute ${JSON.stringify(step.attr)} is missing`);
        else if (String(r.attr) !== String(step.equals)) fails.push(`attribute ${JSON.stringify(step.attr)} is ${JSON.stringify(r.attr)}, expected ${JSON.stringify(String(step.equals))}`);
      }
      if (step.noMotion !== undefined) {
        const wantMotion = step.noMotion === false;
        if (!r.motion || r.motion.hasMotion !== wantMotion) {
          const m = r.motion || {};
          fails.push(`expected ${step.noMotion ? "no effective animation/transition" : "motion"} (animationName=${m.animationName}; animationDuration=${m.animationDuration}; transitionProperty=${m.transitionProperty}; transitionDuration=${m.transitionDuration})`);
        }
      }
    }
    if (step.focused !== undefined && r.focused !== step.focused) fails.push(`expected focused=${step.focused} (activeElement: ${r.activeEl})`);
    if (step.focusVisible !== undefined) {
      const ok = r.focused && !!r.focusVisible && !!r.hasFocusRing;
      if (step.focusVisible && !ok) fails.push(`expected focus-visible ring on active element (activeElement: ${r.activeEl}; matches :focus-visible=${!!r.focusVisible}; outline=${r.outline || "n/a"})`);
      if (!step.focusVisible && ok) fails.push(`expected no focus-visible ring (activeElement: ${r.activeEl})`);
    }
    if (fails.length) throw new Error(fails.join("; "));
  };
  const runFlow = async flow => {
    events.length = 0;
    const vp0 = typeof flow.viewport === "string" ? flowPreset(flow.viewport) : { width: flow.viewport.width, height: flow.viewport.height, mobile: flow.viewport.mobile !== undefined ? flow.viewport.mobile : flow.viewport.width < 600 };
    const setMedia = rm => send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }, { name: "prefers-reduced-motion", value: rm }] });
    await send("Emulation.setDeviceMetricsOverride", { width: vp0.width, height: vp0.height, deviceScaleFactor: 1, mobile: vp0.mobile });
    await setMedia("no-preference");
    await send("Page.navigate", { url });
    await waitReady(false);
    for (let i = 0; i < flow.steps.length; i++) {
      const step = flow.steps[i];
      try {
        if (step.action === "goto") {
          const target = step.url === undefined ? url : new URL(step.url, url).href;
          await send("Page.navigate", { url: target });
          await waitReady(false);
        } else if (step.action === "reload") {
          await send("Page.navigate", { url });
          await waitReady(false);
        } else if (step.action === "click") {
          await flowClick(step.selector);
        } else if (step.action === "fill") {
          await flowFill(step.selector, step.value);
        } else if (step.action === "select") {
          await flowSelect(step.selector, step.value);
        } else if (step.action === "check") {
          await flowCheck(step.selector, step.checked !== undefined ? step.checked : true);
        } else if (step.action === "press") {
          await flowPress(step.key, step.count || 1);
        } else if (step.action === "wait") {
          await flowWait(step);
        } else if (step.action === "expect") {
          await flowExpect(step);
        } else if (step.action === "viewport") {
          const vp = step.preset ? flowPreset(step.preset) : { width: step.width, height: step.height, mobile: step.mobile !== undefined ? step.mobile : step.width < 600 };
          await send("Emulation.setDeviceMetricsOverride", { width: vp.width, height: vp.height, deviceScaleFactor: 1, mobile: vp.mobile });
          await sleep(120);
        } else if (step.action === "reducedMotion") {
          await setMedia(step.value === true || step.value === "reduce" ? "reduce" : "no-preference");
          await sleep(80);
        } else if (step.action === "sleep") {
          await sleep(step.ms);
        } else if (step.action === "expectNoConsoleErrors") {
          const errs = flowErrorList();
          if (errs.length) throw new Error(`console exceptions: ${errs.join(" | ")}`);
        }
      } catch (err) {
        throw new Error(`step ${i + 1}/${flow.steps.length} ${step.action}${step.selector ? ` [${step.selector}]` : ""}: ${err?.message || err}`);
      }
    }
    const errs = flowErrorList();
    if (errs.length) throw new Error(`console exceptions: ${errs.join(" | ")}`);
    return flow.steps.length;
  };
  for (const flow of flows) {
    try {
      const count = await runFlow(flow);
      console.log(`flow ${flow.name}: ok (${count} steps)`);
    } catch (err) {
      failed = true;
      console.log(`flow ${flow.name}: FAIL ${err?.message || err}`);
    }
  }
}
console.log(`shots: ${outDir}/desktop-${scheme}.png ${outDir}/mobile-${scheme}.png`);
try { ws.close(); } catch {}
proc.kill();
await sleep(150);
try { rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(failed ? 1 : 0);
