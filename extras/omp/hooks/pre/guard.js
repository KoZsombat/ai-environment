// Optional omp guard. Not installed by install.sh.
// Copy to ~/.omp/agent/hooks/pre/guard.js with the shared policy at
// ~/.omp/agent/guard/policy.js and restart omp.
//
// The policy lives in guard/policy.js; this file maps its decisions onto omp's
// hook protocol and selects auto from OMP_GUARD_PROFILE or omp yolo flags.

import { decide } from "../../../guard/policy.js";

function runtimeAuto() {
  if (process.env.OMP_GUARD_PROFILE === "auto") return true;
  const argv = process.argv.slice(1);
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--yolo" || arg === "--auto-approve") return true;
    if (arg === "--approval-mode" && argv[i + 1] === "yolo") return true;
    if (arg === "--approval-mode=yolo") return true;
  }
  return false;
}

export default function guard(pi) {
  pi.on("tool_call", async (event, ctx) => {
    const decision = decide({
      tool: String(event.toolName ?? "").toLowerCase(),
      input: event.input || {},
      cwd: ctx.cwd,
      ui: Boolean(ctx.hasUI),
      profile: runtimeAuto() ? "auto" : "normal",
    });

    if (decision.action === "allow") return;
    if (decision.action === "deny") return { block: true, reason: decision.reason };

    const allowed = await ctx.ui.confirm(`guard: ${decision.rule}`, decision.reason);
    if (!allowed) return { block: true, reason: decision.reason };
  });
}
