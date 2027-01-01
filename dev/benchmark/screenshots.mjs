#!/usr/bin/env node
// Build a benchmark app from source and capture UI evidence with Playwright.
// usage: node screenshots.mjs --label both-1 [--app path] [--port 3410]

import { execSync, spawn, spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { chromium } from "playwright-core";

const args = process.argv.slice(2);
const arg = (name, fallback) => {
  const index = args.indexOf(name);
  return index === -1 ? fallback : args[index + 1];
};

const label = arg("--label", "both-1");
const app = path.resolve(arg("--app", `dev/benchmark/runs/${label}/app`));
const out = path.resolve(arg("--out", `dev/benchmark/runs/screens/${label}`));
const port = Number(arg("--port", "3410"));
const base = `http://127.0.0.1:${port}`;

const work = path.join(tmpdir(), `bank-shot-${label}-${Date.now()}`);
mkdirSync(out, { recursive: true });
cpSync(app, work, {
  recursive: true,
  filter: (source) => !/[\\/](node_modules|\.next|data|\.git)([\\/]|$)/.test(source),
});

function run(command) {
  execSync(command, { cwd: work, stdio: "pipe", timeout: 300_000 });
}

console.log("install");
try {
  run("npm ci");
} catch {
  run("npm install");
}
console.log("build");
run("npm run build");

const npm = process.platform === "win32" ? "npm.cmd" : "npm";
const server = spawn(npm, ["run", "start"], {
  cwd: work,
  env: { ...process.env, PORT: String(port) },
  stdio: ["ignore", "pipe", "pipe"],
  detached: process.platform !== "win32",
  shell: process.platform === "win32",
});
let logs = "";
let flowError;
server.stdout.on("data", (chunk) => (logs += chunk.toString()));
server.stderr.on("data", (chunk) => (logs += chunk.toString()));

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
async function waitForHealth() {
  const started = Date.now();
  let delay = 25;
  while (Date.now() - started < 120_000) {
    try {
      const response = await fetch(`${base}/api/health`);
      if (response.ok) return;
    } catch {}
    await sleep(delay);
    delay = Math.min(500, delay * 2);
  }
  throw new Error("health timeout");
}

function stop() {
  if (!server) return;
  if (process.platform === "win32") {
    spawnSync("taskkill", ["/pid", String(server.pid), "/T", "/F"], { stdio: "ignore" });
  } else {
    try {
      process.kill(-server.pid, "SIGTERM");
    } catch {}
  }
}

const chrome =
  process.env.CHROME_PATH ||
  (process.platform === "win32"
    ? "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
    : undefined);

try {
  await waitForHealth();
  const browser = await chromium.launch(
    chrome ? { executablePath: chrome, headless: true } : { channel: "chrome", headless: true }
  );
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    await page.goto(base, { waitUntil: "networkidle" });
    await page.screenshot({ path: path.join(out, "01-initial.png"), fullPage: true });

    let eve;
    let frank;
    try {
      async function create(name) {
        await page.fill('[data-testid="create-name"]', name);
        await page.click('[data-testid="create-submit"]');
        const row = page.locator('[data-testid="account-row"]', { hasText: name }).first();
        await row.waitFor({ state: "visible", timeout: 15_000 });
        return row.getAttribute("data-account-id");
      }

      eve = await create("Eve");
      frank = await create("Frank");
      await page.selectOption('[data-testid="deposit-account"]', eve);
      await page.fill('[data-testid="deposit-amount"]', "12.34");
      await page.click('[data-testid="deposit-submit"]');
      await page.waitForFunction(
        ({ id, text }) => {
          const row = document.querySelector(`[data-testid="account-row"][data-account-id="${id}"]`);
          return Boolean(row && row.textContent.includes(text));
        },
        { id: eve, text: "12.34" },
        { timeout: 15_000 }
      );
      await page.selectOption('[data-testid="transfer-from"]', eve);
      await page.selectOption('[data-testid="transfer-to"]', frank);
      await page.fill('[data-testid="transfer-amount"]', "2.34");
      await page.click('[data-testid="transfer-submit"]');
      await page.waitForFunction(
        ({ eve, frank }) => {
          const from = document.querySelector(`[data-testid="account-row"][data-account-id="${eve}"]`);
          const to = document.querySelector(`[data-testid="account-row"][data-account-id="${frank}"]`);
          return Boolean(from && to && from.textContent.includes("10.00") && to.textContent.includes("2.34"));
        },
        { eve, frank },
        { timeout: 15_000 }
      );
      await page.screenshot({ path: path.join(out, "02-after-transfer.png"), fullPage: true });
    } catch (error) {
      flowError = error;
      await page.screenshot({ path: path.join(out, "02-failure.png"), fullPage: true });
      writeFileSync(path.join(out, "flow-error.txt"), String(error.stack || error));
    }

    const accounts = await (await fetch(`${base}/api/accounts`)).json();
    const entries = await Promise.all(
      accounts.accounts.map(async (account) => [
        account.id,
        await (await fetch(`${base}/api/accounts/${account.id}/transactions`)).json(),
      ])
    );
    const transactions = Object.fromEntries(entries);
    writeFileSync(
      path.join(out, "api.json"),
      JSON.stringify({ accounts, transactions }, null, 2)
    );

    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(base, { waitUntil: "networkidle" });
    await page.screenshot({ path: path.join(out, "03-mobile.png"), fullPage: true });
  } finally {
    await browser.close();
  }
} finally {
  stop();
  writeFileSync(path.join(out, "server.log"), logs);
  rmSync(work, { recursive: true, force: true });
}
console.log(`evidence: ${out}`);
if (flowError) {
  console.error(`browser flow failed: ${flowError}`);
  process.exitCode = 1;
}
