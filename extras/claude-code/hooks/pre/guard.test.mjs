import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const HOOK = fileURLToPath(new URL("./guard.js", import.meta.url));
const cases = readFileSync(new URL("../../../guard/fixtures/cases.jsonl", import.meta.url), "utf8")
  .split("\n")
  .filter(Boolean)
  .map((line) => JSON.parse(line));

const CLAUDE_TOOLS = {
  bash: "Bash",
  read: "Read",
  write: "Write",
  edit: "Edit",
  glob: "Glob",
  grep: "Grep",
};

function claudeInput(fixture) {
  if (fixture.tool === "bash") return { command: fixture.input.command };
  const input = { ...fixture.input };
  if (input.path !== undefined) {
    input.file_path = input.path;
    delete input.path;
  }
  return input;
}

function run(payload) {
  const result = spawnSync(process.execPath, [HOOK], {
    input: JSON.stringify(payload),
    encoding: "utf8",
  });
  assert.equal(result.status, 0, `exits 0: ${result.stderr}`);
  const lines = result.stdout.trim().split("\n");
  assert.equal(lines.length, 1, "writes exactly one line");
  return JSON.parse(lines[0]);
}

test("shared fixtures drive the Claude Code adapter", () => {
  for (const fixture of cases) {
    const output = run({
      session_id: "test",
      hook_event_name: "PreToolUse",
      cwd: fixture.cwd,
      tool_name: CLAUDE_TOOLS[fixture.tool] ?? fixture.tool,
      tool_input: claudeInput(fixture),
      ui: fixture.ui,
      profile: fixture.profile,
    });

    assert.equal(output.hookSpecificOutput?.hookEventName, "PreToolUse", fixture.name);
    assert.equal(
      output.hookSpecificOutput.permissionDecision,
      fixture.expect.action,
      `${fixture.name}: permissionDecision`,
    );
    if (fixture.expect.command) {
      assert.ok(
        output.hookSpecificOutput.permissionDecisionReason.includes(fixture.expect.command),
        `${fixture.name}: reason shows the command`,
      );
    }
  }
});

test("bad input still exits 0 with one JSON object", () => {
  const result = spawnSync(process.execPath, [HOOK], { input: "not json", encoding: "utf8" });
  assert.equal(result.status, 0);
  const lines = result.stdout.trim().split("\n");
  assert.equal(lines.length, 1);
  const output = JSON.parse(lines[0]);
  assert.ok(["allow", "ask", "deny"].includes(output.hookSpecificOutput.permissionDecision));
});
