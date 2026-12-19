import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import guard from "./guard.js";

const cases = readFileSync(new URL("../../../guard/fixtures/cases.jsonl", import.meta.url), "utf8")
  .split("\n")
  .filter(Boolean)
  .map((line) => JSON.parse(line));

const handlers = {};
guard({ on: (name, fn) => (handlers[name] = fn) });

function setProfile(profile) {
  if (profile === "auto") process.env.OMP_GUARD_PROFILE = "auto";
  else delete process.env.OMP_GUARD_PROFILE;
}

function call(fixture, confirm) {
  const ctx = {
    cwd: fixture.cwd,
    hasUI: fixture.ui,
    ui: { confirm: confirm ?? (async () => true) },
  };
  return handlers.tool_call({ toolName: fixture.tool, input: fixture.input }, ctx);
}

test("shared fixtures drive the omp adapter", async () => {
  try {
    for (const fixture of cases) {
      setProfile(fixture.profile);
      const result = await call(fixture);

      if (fixture.expect.action === "deny") {
        assert.equal(result?.block, true, `${fixture.name}: expected a block`);
        assert.match(result.reason, /^guard: /, `${fixture.name}: reason names the guard`);
        if (fixture.expect.command) {
          assert.ok(
            result.reason.includes(fixture.expect.command),
            `${fixture.name}: reason shows the command`,
          );
        }
      } else {
        assert.equal(result, undefined, `${fixture.name}: expected no block`);
      }
    }
  } finally {
    delete process.env.OMP_GUARD_PROFILE;
  }
});

test("ask blocks when the user refuses", async () => {
  const fixture = cases.find((entry) => entry.expect.action === "ask");
  assert.ok(fixture, "fixtures contain an ask case");
  setProfile(fixture.profile);
  try {
    const result = await call(fixture, async () => false);
    assert.equal(result?.block, true);
    assert.ok(result.reason.includes(fixture.expect.command));
  } finally {
    delete process.env.OMP_GUARD_PROFILE;
  }
});

test("ask shows the reason and the command to confirm", async () => {
  const fixture = cases.find((entry) => entry.expect.action === "ask");
  setProfile(fixture.profile);
  const seen = [];
  try {
    const result = await call(fixture, async (title, detail) => {
      seen.push([title, detail]);
      return true;
    });
    assert.equal(result, undefined);
    assert.equal(seen.length, 1);
    assert.ok(seen[0][1].includes(fixture.expect.command));
  } finally {
    delete process.env.OMP_GUARD_PROFILE;
  }
});

test("omp yolo flags select the auto profile", async () => {
  delete process.env.OMP_GUARD_PROFILE;
  const base = process.argv.length;
  try {
    for (const extra of [["--yolo"], ["--auto-approve"], ["--approval-mode", "yolo"]]) {
      process.argv.push(...extra);
      try {
        const allowed = await call({
          cwd: "/work",
          ui: false,
          tool: "bash",
          input: { command: "git push origin spec/foo" },
        });
        assert.equal(allowed, undefined);
        const blocked = await call({
          cwd: "/work",
          ui: true,
          tool: "bash",
          input: { command: "git push origin main" },
        });
        assert.equal(blocked?.block, true);
      } finally {
        process.argv.length = base;
      }
    }
  } finally {
    process.argv.length = base;
  }
});
