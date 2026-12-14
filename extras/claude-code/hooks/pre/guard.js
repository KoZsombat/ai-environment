// Claude Code PreToolUse guard. Installed with the shared policy at
// ~/.claude/guard/policy.js; register it with the snippet install.sh prints.
//
// Reads one PreToolUse JSON object on stdin, runs guard/policy.js, and writes
// exactly one JSON object on stdout. Exits 0 even on bad input: anything else
// breaks the tool call it inspects. A runtime that cannot prompt resolves an
// `ask` to a deny on its own; the reason still carries the command.

import { decide } from "../../../guard/policy.js";

function readStdin() {
  return new Promise((resolve, reject) => {
    let data = "";
    process.stdin.setEncoding("utf8");
    process.stdin.on("data", (chunk) => (data += chunk));
    process.stdin.on("end", () => resolve(data));
    process.stdin.on("error", reject);
  });
}

function event(raw) {
  const tool = String(raw.tool_name ?? raw.tool ?? "").toLowerCase();
  const input = raw.tool_input ?? raw.input ?? {};
  return {
    tool,
    input,
    cwd: raw.cwd ?? process.cwd(),
    ui: raw.ui !== false,
    profile: raw.profile === "auto" ? "auto" : "normal",
  };
}

function emit(decision) {
  const output = {
    hookEventName: "PreToolUse",
    permissionDecision: decision.action,
  };
  if (decision.reason) output.permissionDecisionReason = decision.reason;
  process.stdout.write(`${JSON.stringify({ hookSpecificOutput: output })}\n`);
}

async function main() {
  let raw = {};
  try {
    const text = await readStdin();
    if (text.trim()) raw = JSON.parse(text);
  } catch (error) {
    process.stderr.write(`guard: could not read hook input: ${error?.message ?? error}\n`);
  }
  emit(decide(event(raw)));
}

main().catch((error) => {
  process.stderr.write(`guard: internal error: ${error?.message ?? error}\n`);
  emit({ action: "ask", reason: "guard: internal error, confirm manually" });
});
