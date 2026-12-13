#!/usr/bin/env node
// Black-box acceptance test for the banking benchmark app.
// usage: node acceptance.mjs --cwd <app> [--port 3210] [--out result.json]

import { spawn, spawnSync } from "node:child_process";
import { existsSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
const arg = (name, fallback) => {
  const index = args.indexOf(name);
  return index === -1 ? fallback : args[index + 1];
};

const cwd = path.resolve(arg("--cwd", "."));
const port = Number(arg("--port", "3210"));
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

let server;
try {
  const data = path.join(cwd, "data");
  if (existsSync(data)) rmSync(data, { recursive: true, force: true });

  server = start();
  await waitForHealth();

  let aliceId;
  let bobId;

  await check("health", async () => {
    const response = await json("GET", "/api/health");
    assert(response.status === 200, `status ${response.status}`);
    assert(response.payload.ok === true, "ok is not true");
  });

  await check("create account", async () => {
    const response = await json("POST", "/api/accounts", { name: "Alice" });
    assert(response.status === 201, `status ${response.status}: ${response.text}`);
    const account = response.payload.account;
    assert(account && account.id, "missing account.id");
    assert(account.name === "Alice", "wrong name");
    assert(account.balanceCents === 0, "balance is not 0");
    aliceId = account.id;
  });

  await check("list accounts", async () => {
    const response = await json("GET", "/api/accounts");
    assert(response.status === 200, `status ${response.status}`);
    assert(Array.isArray(response.payload.accounts), "accounts is not an array");
    assert(response.payload.accounts.some((item) => String(item.id) === String(aliceId)), "Alice missing");
  });

  await check("deposit", async () => {
    const response = await json("POST", `/api/accounts/${aliceId}/deposit`, { amountCents: 10000 });
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    assert(response.payload.account.balanceCents === 10000, "wrong balance");
  });

  await check("withdraw", async () => {
    const response = await json("POST", `/api/accounts/${aliceId}/withdraw`, { amountCents: 4000 });
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    assert(response.payload.account.balanceCents === 6000, "wrong balance");
  });

  await check("reject overdraft", async () => {
    const response = await json("POST", `/api/accounts/${aliceId}/withdraw`, { amountCents: 100000 });
    assert(response.status === 400, `status ${response.status}`);
    const after = await json("GET", "/api/accounts");
    const alice = after.payload.accounts.find((item) => String(item.id) === String(aliceId));
    assert(alice.balanceCents === 6000, "balance changed on rejected withdrawal");
  });

  await check("create second account", async () => {
    const response = await json("POST", "/api/accounts", { name: "Bob" });
    assert(response.status === 201, `status ${response.status}: ${response.text}`);
    bobId = response.payload.account.id;
  });

  await check("transfer", async () => {
    const response = await json("POST", "/api/transfers", {
      fromId: aliceId,
      toId: bobId,
      amountCents: 2500,
    });
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    assert(response.payload.from.balanceCents === 3500, "wrong from balance");
    assert(response.payload.to.balanceCents === 2500, "wrong to balance");
  });

  await check("reject overdraft transfer", async () => {
    const response = await json("POST", "/api/transfers", {
      fromId: aliceId,
      toId: bobId,
      amountCents: 100000,
    });
    assert(response.status === 400, `status ${response.status}`);
    const after = await json("GET", "/api/accounts");
    const alice = after.payload.accounts.find((item) => String(item.id) === String(aliceId));
    const bob = after.payload.accounts.find((item) => String(item.id) === String(bobId));
    assert(alice.balanceCents === 3500, "Alice balance changed");
    assert(bob.balanceCents === 2500, "Bob balance changed");
  });

  await check("transactions", async () => {
    const alice = await json("GET", `/api/accounts/${aliceId}/transactions`);
    assert(alice.status === 200, `Alice status ${alice.status}`);
    const types = alice.payload.transactions.map((item) => item.type);
    for (const wanted of ["deposit", "withdraw", "transfer_out"]) {
      assert(types.includes(wanted), `Alice missing ${wanted}`);
    }
    const bob = await json("GET", `/api/accounts/${bobId}/transactions`);
    assert(bob.status === 200, `Bob status ${bob.status}`);
    assert(bob.payload.transactions.some((item) => item.type === "transfer_in"), "Bob missing transfer_in");
  });

  await check("ui", async () => {
    const response = await fetch(`${base}/`);
    assert(response.status === 200, `status ${response.status}`);
    const html = (await response.text()).toLowerCase();
    assert(html.includes("bank") || html.includes("account"), "page does not mention bank/account");
  });

  await check("persistence", async () => {
    stop(server);
    server = null;
    await sleep(1500);
    server = start();
    await waitForHealth();
    const response = await json("GET", "/api/accounts");
    const alice = response.payload.accounts.find((item) => String(item.id) === String(aliceId));
    const bob = response.payload.accounts.find((item) => String(item.id) === String(bobId));
    assert(alice && alice.balanceCents === 3500, "Alice balance not persisted");
    assert(bob && bob.balanceCents === 2500, "Bob balance not persisted");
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
