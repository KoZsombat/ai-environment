import test from "node:test";
import assert from "node:assert/strict";

import guard from "./guard.js";

const handlers = {};
guard({ on: (name, fn) => (handlers[name] = fn) });
const call = (toolName, input, ctx = {}) =>
  handlers.tool_call({ toolName, input }, { cwd: "/work", hasUI: false, ...ctx });

const auto = (t) => {
  process.env.OMP_GUARD_PROFILE = "auto";
  t.after(() => delete process.env.OMP_GUARD_PROFILE);
};

test("blocks secret reads", async () => {
  const result = await call("read", { path: ".env" });
  assert.equal(result.block, true);
});

test("blocks shell access to .env", async () => {
  const result = await call("bash", { command: "cat .env.local" });
  assert.equal(result.block, true);
});

test("blocks destructive bash in the normal profile", async () => {
  const result = await call("bash", { command: "git push --force origin main" });
  assert.equal(result.block, true);
});

test("blocks absolute writes outside the project", async () => {
  const result = await call("write", { path: "/tmp/outside.txt" });
  assert.equal(result.block, true);
});

test("allows a safe read", async () => {
  const result = await call("read", { path: "README.md" });
  assert.equal(result, undefined);
});

test("allows a relative write", async () => {
  const result = await call("write", { path: "src/app.ts" });
  assert.equal(result, undefined);
});

test("auto profile allows destructive commands inside the project", async (t) => {
  auto(t);
  const result = await call("bash", { command: "rm -rf dist" });
  assert.equal(result, undefined);
});

test("auto profile allows force-push", async (t) => {
  auto(t);
  const result = await call("bash", { command: "git push --force origin main" });
  assert.equal(result, undefined);
});

test("auto profile blocks destructive commands outside the project without a UI", async (t) => {
  auto(t);
  const result = await call("bash", { command: "rm -rf /tmp/outside" });
  assert.equal(result.block, true);
});

test("auto profile asks before a destructive command outside the project", async (t) => {
  auto(t);
  const result = await call(
    "bash",
    { command: "rm -rf /tmp/outside" },
    { hasUI: true, ui: { confirm: async () => true } },
  );
  assert.equal(result, undefined);
});

test("auto profile denies a destructive command outside the project when refused", async (t) => {
  auto(t);
  const result = await call(
    "bash",
    { command: "rm -rf /tmp/outside" },
    { hasUI: true, ui: { confirm: async () => false } },
  );
  assert.equal(result.block, true);
});

test("asks before an outside write in the normal profile", async () => {
  const result = await call(
    "write",
    { path: "/tmp/outside.txt" },
    { hasUI: true, ui: { confirm: async () => true } },
  );
  assert.equal(result, undefined);
});

test("auto profile asks before an outside write", async (t) => {
  auto(t);
  const result = await call(
    "write",
    { path: "/tmp/outside.txt" },
    { hasUI: true, ui: { confirm: async () => true } },
  );
  assert.equal(result, undefined);
});

test("auto profile blocks an outside write when refused", async (t) => {
  auto(t);
  const result = await call(
    "write",
    { path: "/tmp/outside.txt" },
    { hasUI: true, ui: { confirm: async () => false } },
  );
  assert.equal(result.block, true);
});

test("auto profile still blocks .env reads", async (t) => {
  auto(t);
  const result = await call("read", { path: ".env" });
  assert.equal(result.block, true);
});
