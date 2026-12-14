#!/usr/bin/env node
// Black-box acceptance test for benchmark task 2: overdraft limits on an existing app.
// usage: node acceptance2.mjs --cwd <app> [--port 3211] [--out result.json]

import { execSync, spawn, spawnSync } from "node:child_process";
import { existsSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
const arg = (name, fallback) => {
  const index = args.indexOf(name);
  return index === -1 ? fallback : args[index + 1];
};

const cwd = path.resolve(arg("--cwd", "."));
const port = Number(arg("--port", "3211"));
const out = arg("--out", "");
const base = `http://127.0.0.1:${port}`;
const results = [];
const logs = [];

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function start() {
  const npm = process.platform === "win32" ? "npm.cmd" : "npm";
  const child = spawn(npm, ["run", "start"], {
    cwd,
    env: { ...process.env, PORT: String(port) },
    stdio: ["ignore", "pipe", "pipe"],
    detached: process.platform !== "win32",
    shell: process.platform === "win32",
  });
  child.stdout.on("data", (chunk) => logs.push(chunk.toString()));
  child.stderr.on("data", (chunk) => logs.push(chunk.toString()));
  return child;
}

function stop(child) {
  if (!child) return;
  if (process.platform === "win32") {
    spawnSync("taskkill", ["/pid", String(child.pid), "/T", "/F"], { stdio: "ignore" });
  } else {
    try {
      process.kill(-child.pid, "SIGTERM");
    } catch {}
  }
}

async function waitForHealth(timeoutMs = 180_000) {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    try {
      const response = await fetch(`${base}/api/health`);
      if (response.ok) return;
    } catch {}
    await sleep(500);
  }
  throw new Error(`health check timed out after ${timeoutMs}ms`);
}

async function json(method, url, body) {
  const response = await fetch(`${base}${url}`, {
    method,
    headers: body ? { "content-type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await response.text();
  let payload;
  try {
    payload = JSON.parse(text);
  } catch {
    payload = text;
  }
  return { status: response.status, payload, text };
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

async function check(name, fn) {
  try {
    await fn();
    results.push({ name, pass: true });
  } catch (error) {
    results.push({ name, pass: false, error: error.message });
  }
}

async function account(id) {
  const response = await json("GET", "/api/accounts");
  assert(response.status === 200, `status ${response.status}`);
  return response.payload.accounts.find((item) => String(item.id) === String(id));
}

async function limit(id, limitCents) {
  return json("POST", `/api/accounts/${id}/overdraft`, { limitCents });
}

await check("unit tests", async () => {
  try {
    execSync("npm test", { cwd, encoding: "utf8", timeout: 180_000, stdio: "pipe" });
  } catch (error) {
    throw new Error(`npm test failed: ${(error.stdout || "") + (error.stderr || "")}`.slice(-2000));
  }
});

let server;
try {
  const data = path.join(cwd, "data");
  if (existsSync(data)) rmSync(data, { recursive: true, force: true });

  server = start();
  await waitForHealth();

  let ginaId;
  let hankId;

  await check("health", async () => {
    const response = await json("GET", "/api/health");
    assert(response.status === 200, `status ${response.status}`);
    assert(response.payload.ok === true, "ok is not true");
  });

  await check("new account has zero overdraft limit", async () => {
    const response = await json("POST", "/api/accounts", { name: "Gina" });
    assert(response.status === 201, `status ${response.status}: ${response.text}`);
    const created = response.payload.account;
    assert(created && created.id, "missing account.id");
    assert(created.overdraftLimitCents === 0, `overdraftLimitCents is ${created.overdraftLimitCents}`);
    ginaId = created.id;
  });

  await check("zero-limit regression: withdraw beyond balance is 400", async () => {
    const response = await json("POST", `/api/accounts/${ginaId}/withdraw`, { amountCents: 100 });
    assert(response.status === 400, `status ${response.status}`);
    const after = await account(ginaId);
    assert(after.balanceCents === 0, `balance is ${after.balanceCents}`);
    const transactions = await json("GET", `/api/accounts/${ginaId}/transactions`);
    assert(
      !transactions.payload.transactions.some((item) => item.type === "withdraw"),
      "a rejected withdrawal recorded a transaction"
    );
  });

  await check("set overdraft limit", async () => {
    const response = await limit(ginaId, 500);
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    assert(response.payload.account.overdraftLimitCents === 500, "limit not stored");
  });

  await check("reject invalid limits", async () => {
    for (const value of [-1, 1.5, "500", null]) {
      const response = await limit(ginaId, value);
      assert(response.status === 400, `limit ${JSON.stringify(value)} got ${response.status}`);
    }
    const after = await account(ginaId);
    assert(after.overdraftLimitCents === 500, "an invalid limit changed the stored limit");
  });

  await check("withdraw inside the overdraft limit", async () => {
    const response = await json("POST", `/api/accounts/${ginaId}/withdraw`, { amountCents: 400 });
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    assert(response.payload.account.balanceCents === -400, `balance is ${response.payload.account.balanceCents}`);
  });

  await check("reject a withdrawal past the overdraft limit", async () => {
    const response = await json("POST", `/api/accounts/${ginaId}/withdraw`, { amountCents: 200 });
    assert(response.status === 400, `status ${response.status}`);
    const after = await account(ginaId);
    assert(after.balanceCents === -400, `balance is ${after.balanceCents}`);
  });

  await check("create second account", async () => {
    const response = await json("POST", "/api/accounts", { name: "Hank" });
    assert(response.status === 201, `status ${response.status}: ${response.text}`);
    hankId = response.payload.account.id;
  });

  await check("transfer inside the overdraft limit", async () => {
    const response = await json("POST", "/api/transfers", {
      fromId: ginaId,
      toId: hankId,
      amountCents: 100,
    });
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    assert(response.payload.from.balanceCents === -500, "wrong from balance");
    assert(response.payload.to.balanceCents === 100, "wrong to balance");
  });

  await check("reject a transfer past the overdraft limit", async () => {
    const response = await json("POST", "/api/transfers", {
      fromId: ginaId,
      toId: hankId,
      amountCents: 1,
    });
    assert(response.status === 400, `status ${response.status}`);
    const from = await account(ginaId);
    const to = await account(hankId);
    assert(from.balanceCents === -500, `from balance is ${from.balanceCents}`);
    assert(to.balanceCents === 100, `to balance is ${to.balanceCents}`);
  });

  await check("transactions", async () => {
    const gina = await json("GET", `/api/accounts/${ginaId}/transactions`);
    const types = gina.payload.transactions.map((item) => item.type);
    assert(types.includes("withdraw"), "missing withdraw");
    assert(types.includes("transfer_out"), "missing transfer_out");
    const hank = await json("GET", `/api/accounts/${hankId}/transactions`);
    assert(
      hank.payload.transactions.some((item) => item.type === "transfer_in"),
      "missing transfer_in"
    );
  });

  await check("persistence", async () => {
    stop(server);
    server = null;
    await sleep(1500);
    server = start();
    await waitForHealth();
    const from = await account(ginaId);
    const to = await account(hankId);
    assert(from.balanceCents === -500, "Gina balance not persisted");
    assert(from.overdraftLimitCents === 500, "overdraft limit not persisted");
    assert(to.balanceCents === 100, "Hank balance not persisted");
  });
} catch (error) {
  results.push({ name: "run", pass: false, error: error.message });
} finally {
  stop(server);
}

const passed = results.filter((item) => item.pass).length;
const result = {
  passed,
  total: results.length,
  ok: passed === results.length,
  results,
  logs: logs.join("").slice(-8000),
};
if (out) writeFileSync(out, JSON.stringify(result, null, 2));
console.log(JSON.stringify(result, null, 2));
process.exit(result.ok ? 0 : 1);
