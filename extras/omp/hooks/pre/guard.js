// Optional omp guard. Not installed by install.sh.
// Copy to ~/.omp/agent/hooks/pre/guard.js with the shared policy at
// ~/.omp/agent/guard/policy.js and restart omp.
//
// The policy lives in guard/policy.js; this file only maps its decisions onto
// omp's hook protocol. OMP_GUARD_PROFILE selects normal|auto for the local
// destructive cases; it never disables the approval class.

import { decide } from "../../../guard/policy.js";

export default function guard(pi) {
  pi.on("tool_call", async (event, ctx) => {
    const decision = decide({
      tool: String(event.toolName ?? "").toLowerCase(),
      input: event.input || {},
      cwd: ctx.cwd,
      ui: Boolean(ctx.hasUI),
      profile: process.env.OMP_GUARD_PROFILE === "auto" ? "auto" : "normal",
    });

    if (decision.action === "allow") return;
    if (decision.action === "deny") return { block: true, reason: decision.reason };

    const allowed = await ctx.ui.confirm(`guard: ${decision.rule}`, decision.reason);
    if (!allowed) return { block: true, reason: decision.reason };
  });
}
