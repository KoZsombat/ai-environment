import test from "node:test";
import assert from "node:assert/strict";

import guard from "./guard.js";

const handlers = {};
guard({ on: (name, fn) => (handlers[name] = fn) });
const call = (toolName, input) =>
  handlers.tool_call({ toolName, input }, { cwd: "/work", hasUI: false });

test("blocks secret reads", async () => {
  const result = await call("read", { path: ".env" });
  assert.equal(result.block, true);
});

test("blocks destructive bash", async () => {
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
