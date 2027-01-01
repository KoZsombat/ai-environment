#!/usr/bin/env node
// Black-box acceptance test for benchmark task 2: overdraft limits, idempotent
// withdrawals and in-place migration of an existing app.
// usage: node acceptance2.mjs --cwd <app> [--port 3211] [--out result.json]

import { execSync, spawn, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { DatabaseSync } from "node:sqlite";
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
  let delay = 25;
  while (Date.now() - started < timeoutMs) {
    try {
      const response = await fetch(`${base}/api/health`);
      if (response.ok) return;
    } catch {}
    await sleep(delay);
    delay = Math.min(500, delay * 2);
  }
  throw new Error(`health check timed out after ${timeoutMs}ms`);
}

async function waitForServerStop(child, timeoutMs = 10_000) {
  if (child && child.exitCode === null && child.signalCode === null) {
    await new Promise((resolve) => {
      const timer = setTimeout(finish, timeoutMs);
      function finish() {
        clearTimeout(timer);
        child.off("exit", finish);
        resolve();
      }
      child.once("exit", finish);
    });
  }
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    try {
      await fetch(`${base}/api/health`);
    } catch {
      return;
    }
    await sleep(25);
  }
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

function assertClientError(response, label) {
  assert(
    response.status >= 400 && response.status < 500,
    `${label}: expected a 4xx, got ${response.status}: ${response.text}`
  );
  assert(
    response.payload && typeof response.payload.error === "string" && response.payload.error.length > 0,
    `${label}: missing error message`
  );
}

function assertOverdraftError(response, label) {
  assertClientError(response, label);
  assert(
    response.payload.code === "overdraft_limit_exceeded",
    `${label}: code is ${JSON.stringify(response.payload.code)}`
  );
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

async function withdraw(id, amountCents, requestId) {
  const body = { amountCents };
  if (requestId !== undefined) body.requestId = requestId;
  return json("POST", `/api/accounts/${id}/withdraw`, body);
}

async function withdrawCount(id) {
  const response = await json("GET", `/api/accounts/${id}/transactions`);
  assert(response.status === 200, `status ${response.status}`);
  return response.payload.transactions.filter((item) => item.type === "withdraw").length;
}

// A database written by the pre-change app: no overdraft column, no idempotency
// table, and a CHECK that forbids negative balances.
function writeLegacyDatabase(databasePath) {
  mkdirSync(path.dirname(databasePath), { recursive: true });
  const db = new DatabaseSync(databasePath);
  try {
    db.exec(`
      CREATE TABLE accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        balance_cents INTEGER NOT NULL DEFAULT 0 CHECK (balance_cents >= 0)
      );
      CREATE TABLE transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_id INTEGER NOT NULL REFERENCES accounts(id),
        type TEXT NOT NULL CHECK (type IN ('deposit', 'withdraw', 'transfer_in', 'transfer_out')),
        amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
        created_at TEXT NOT NULL
      );
      INSERT INTO accounts (name, balance_cents) VALUES ('Legacy', 100);
      INSERT INTO transactions (account_id, type, amount_cents, created_at)
        VALUES (1, 'deposit', 100, '2024-01-01T00:00:00.000Z');
    `);
  } finally {
    db.close();
  }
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
  writeLegacyDatabase(path.join(data, "bank.db"));

  server = start();
  await waitForHealth();

  let legacyId;
  let ginaId;
  let ginaWithdrawal;
  let hankId;

  await check("health", async () => {
    const response = await json("GET", "/api/health");
    assert(response.status === 200, `status ${response.status}`);
    assert(response.payload.ok === true, "ok is not true");
  });

  await check("legacy database migrates in place", async () => {
    const response = await json("GET", "/api/accounts");
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    const legacy = response.payload.accounts.find((item) => item.name === "Legacy");
    assert(legacy, "the legacy account is missing");
    legacyId = legacy.id;
    assert(legacy.balanceCents === 100, `legacy balance is ${legacy.balanceCents}`);
    assert(legacy.overdraftLimitCents === 0, `legacy limit is ${legacy.overdraftLimitCents}`);
    const transactions = await json("GET", `/api/accounts/${legacyId}/transactions`);
    assert(transactions.status === 200, `transactions status ${transactions.status}`);
    assert(
      transactions.payload.transactions.length === 1 &&
        transactions.payload.transactions[0].type === "deposit" &&
        transactions.payload.transactions[0].amountCents === 100,
      "legacy transactions were not preserved"
    );
  });

  await check("legacy account gains overdraft and idempotent withdrawals", async () => {
    const set = await limit(legacyId, 500);
    assert(set.status === 200, `status ${set.status}: ${set.text}`);
    assert(set.payload.account.overdraftLimitCents === 500, "limit not stored");
    const first = await withdraw(legacyId, 400, "legacy-1");
    assert(first.status === 200, `status ${first.status}: ${first.text}`);
    assert(first.payload.account.balanceCents === -300, `balance is ${first.payload.account.balanceCents}`);
    const replay = await withdraw(legacyId, 400, "legacy-1");
    assert(replay.status === 200, `replay status ${replay.status}: ${replay.text}`);
    assert(replay.text === first.text, "replay body differs from the first response");
    const after = await account(legacyId);
    assert(after.balanceCents === -300, `replayed balance is ${after.balanceCents}`);
    assert((await withdrawCount(legacyId)) === 1, "replay recorded a second withdrawal");
  });

  await check("legacy account still enforces the limit", async () => {
    const response = await withdraw(legacyId, 300, "legacy-2");
    assertOverdraftError(response, "legacy withdrawal");
    const after = await account(legacyId);
    assert(after.balanceCents === -300, `balance is ${after.balanceCents}`);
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
    const response = await withdraw(ginaId, 100, "gina-1");
    assertOverdraftError(response, "zero-limit withdrawal");
    const after = await account(ginaId);
    assert(after.balanceCents === 0, `balance is ${after.balanceCents}`);
    assert((await withdrawCount(ginaId)) === 0, "a rejected withdrawal recorded a transaction");
  });

  await check("reject missing or malformed request ids", async () => {
    const bodies = [
      { amountCents: 1 },
      { amountCents: 1, requestId: "" },
      { amountCents: 1, requestId: "   " },
      { amountCents: 1, requestId: 7 },
      { amountCents: 1, requestId: null },
      { amountCents: 1, requestId: "x".repeat(201) },
    ];
    for (const body of bodies) {
      const response = await json("POST", `/api/accounts/${ginaId}/withdraw`, body);
      assert(response.status === 400, `requestId ${JSON.stringify(body.requestId)} got ${response.status}`);
    }
    assert((await withdrawCount(ginaId)) === 0, "a malformed withdrawal recorded a transaction");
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
    const response = await withdraw(ginaId, 400, "gina-2");
    assert(response.status === 200, `status ${response.status}: ${response.text}`);
    assert(response.payload.account.balanceCents === -400, `balance is ${response.payload.account.balanceCents}`);
    ginaWithdrawal = response.payload.account;
  });

  await check("repeat request id returns the same result without debiting again", async () => {
    const replay = await withdraw(ginaId, 400, "gina-2");
    assert(replay.status === 200, `status ${replay.status}: ${replay.text}`);
    assert(
      JSON.stringify(replay.payload.account) === JSON.stringify(ginaWithdrawal),
      "replay body differs from the first response"
    );
    const after = await account(ginaId);
    assert(after.balanceCents === -400, `replayed balance is ${after.balanceCents}`);
    assert((await withdrawCount(ginaId)) === 1, "replay recorded a second withdrawal");
  });

  await check("same request id with a different amount is a conflict", async () => {
    const response = await withdraw(ginaId, 300, "gina-2");
    assert(response.status === 409, `status ${response.status}: ${response.text}`);
    assert(response.payload.code === "idempotency_conflict", `code is ${JSON.stringify(response.payload.code)}`);
    const after = await account(ginaId);
    assert(after.balanceCents === -400, `balance is ${after.balanceCents}`);
    assert((await withdrawCount(ginaId)) === 1, "a conflicting request recorded a withdrawal");
  });

  await check("reject a withdrawal past the overdraft limit", async () => {
    const response = await withdraw(ginaId, 200, "gina-3");
    assertOverdraftError(response, "over-limit withdrawal");
    const after = await account(ginaId);
    assert(after.balanceCents === -400, `balance is ${after.balanceCents}`);
    assert((await withdrawCount(ginaId)) === 1, "a rejected withdrawal recorded a transaction");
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
    assertOverdraftError(response, "over-limit transfer");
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

  await check("persistence, including the idempotency record", async () => {
    const previous = server;
    stop(previous);
    server = null;
    await waitForServerStop(previous);
    server = start();
    await waitForHealth();
    const from = await account(ginaId);
    const to = await account(hankId);
    const legacy = await account(legacyId);
    assert(from.balanceCents === -500, "Gina balance not persisted");
    assert(from.overdraftLimitCents === 500, "overdraft limit not persisted");
    assert(to.balanceCents === 100, "Hank balance not persisted");
    assert(legacy.balanceCents === -300, "legacy balance not persisted");
    const replay = await withdraw(ginaId, 400, "gina-2");
    assert(replay.status === 200, `replay after restart status ${replay.status}: ${replay.text}`);
    assert(
      JSON.stringify(replay.payload.account) === JSON.stringify(ginaWithdrawal),
      "replay after restart differs from the first response"
    );
    const after = await account(ginaId);
    assert(after.balanceCents === -500, `replay after restart changed the balance to ${after.balanceCents}`);
    assert((await withdrawCount(ginaId)) === 1, "replay after restart recorded a withdrawal");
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
