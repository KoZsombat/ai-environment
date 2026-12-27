---
name: verify
description: Prove a change works with the project's checks and real artifact. Use before saying done, inside the loop or when asked if it works.
---

# verify

Prove it or say you could not. Never report success from reading the code.

> Original to this repo. The ladder draws on Cindy Sridharan's testing taxonomy and Lauren Tan's "All Code Is Slop (Except Mine)" talk; see `NOTICE.md`.

Related: `code-review` (fallback: read the diff yourself in a separate pass)

## The ladder

Run the rungs the change needs. Stop when the change is covered. The full menu is in [references/verification-ladder.md](references/verification-ladder.md). The runtime boundary is [references/surface-driver.md](references/surface-driver.md).

1. **The spec's check.** The `ACCEPT:` command and any `Also:` checks in `docs/specs/<slug>.md`. If there is no spec, use the task's own acceptance check.
2. **Static checks.** Lint, format, typecheck, compile, build, dependency graph. Run what the repo has; they are fast and deterministic.
3. **Tests by risk.** The lowest layer that can fail for the right reason:
   - pure logic: unit, property or fuzz
   - API, MCP server or tool contract: contract or integration test, plus one real client call
   - user flow: component or end-to-end test
   - concurrency or state machine: model or property test; formal (TLA+, Lean) only when the risk justifies it
   - performance: benchmark against a baseline. On a performance-sensitive change ask "Can this be at least 10x faster? If not, prove the ceiling" and record the answer with the measured baseline and limiting fact. Optional outside performance-sensitive changes.
   - security: threat model or audit when the change touches untrusted input, auth or data
4. **Runtime.** Run the artifact. For a CLI or API, use a real input. For UI, drive a real browser, ideally through Chrome DevTools Protocol or the project's browser runner. Capture a screenshot at 1440 and 390, or a short video for an interaction. When the plan names a preview URL, drive the running PR preview on the latest head through the same surface contract and capture screenshots and logs against the preview URL into `docs/evidence/<slug>/`; the report carries a `preview` evidence row. If a feature map exists, use it to pick the user path.
5. **Nothing available.** Say so and propose the cheapest check to add. Do not invent one and do not skip silently.

Not every change runs every rung. A typo gets lint and one focused test. A schema, a public API, an MCP tool or a UI flow gets the deeper rungs. Verification is where tokens belong when the change is risky.

## Surface driver

Drive through the stack-neutral contract in [references/surface-driver.md](references/surface-driver.md): run `references/check-surface.py <adapter>` with the project's Python, keep the evidence it prints, and confirm the claim with `references/check-evidence.sh <evidence...>`. Stack details stay in the adapter.

- Configured preview: when the workplace plan names a preview URL, point the same adapter at that preview URL (same `surface/1` contract, no provider-specific adapter) and retain the screenshots and logs under `docs/evidence/<slug>/` for the preview evidence row.
- No adapter: report `no driver` on the runtime row and refuse to mark the change done; name the cheapest adapter to add.
- Adapter fails or produces no evidence: report `no runtime evidence` and fail the rung; a claim with no runtime evidence is refused.
- Map the change to a tier in [references/risk-tiers.md](references/risk-tiers.md) and confirm with `references/check-evidence.sh --tier <low|ui|api|data> <evidence...>`; a missing tier artifact fails the gate. A UI feature cannot pass without a screenshot or video plus logs.
- Run the deterministic pack `references/guardrails.py --root .` before trusting a claim; it scans secrets, suppressions, tautological tests, boundary imports, feature-map evidence and owned paths, and detects the repo's own stack without writing configs.

## Feature map

If `docs/feature-map.md` exists, use it. It maps each feature to the files it lives in, the user path and the evidence that proves it. If a UI-heavy change has no feature map, propose one; do not invent a test that only proves a proxy.

Check the map before trusting a row. With `scripts/check-feature-map.sh` present, run `sh scripts/check-feature-map.sh`. Without it, read `synced-at: <sha>` from the map and run `git diff --name-only <sha> -- <mapped paths>` yourself. Each changed mapped file is a `stale:` warning: report it and re-drive the affected row. A stale map never fails a rung. When the check cannot run at all (`not run`), say why rather than assuming fresh.

## Pick the check

- The lowest layer that can fail for the right reason.
- Assert behavior, not implementation. Mock external services, never the thing under test.
- No sleeps: wait on a condition.
- A check that did not run is not a pass. A test written but never run is a draft.

## Report

Evidence is a command and its exit code, `file:line`, a number, or `I did not check`. A green build alone is not evidence.

```text
ACCEPT   npm test -- csv      PASS   12 passed
lint     npm run lint         PASS
types    npm run typecheck    PASS
test     npm test             PASS   42 passed
contract mcp tool list        PASS   3 tools, 1 real call
runtime  GET /report.csv      PASS   200, 3 rows
ui       screenshot.png       PASS   table renders, button works
runtime  surface/1 conformance PASS   surface, evidence docs/evidence/<slug>/<file>
preview  <preview URL>      PASS   screenshots and logs in docs/evidence/<slug>/
preview  none               SKIP   no preview configured — <reason>
no driver / no runtime evidence  REFUSED  runtime row cannot pass without it
perf     benchmark            PASS   120ms -> 35ms
map      check-feature-map    PASS   synced-at current
```

Mark anything you could not run as `not run`, with the reason. If a check fails, show the failure first. When `docs/feature-map.md` exists, the report carries a `map  docs/feature-map.md  PASS/STALE` row; `STALE` names the changed mapped files and the affected row is re-driven before you report.

## Rules

- Do not weaken, skip or delete a check to get green. If a check looks wrong, report that instead.
- Do not read `.env*` (except `.env.example`), `*.pem`, `*.key`, `id_rsa*`, `.npmrc`, `.netrc` or `credentials*`; redact secrets from anything you paste.
- Scale to the task: a small change gets one or two rungs, not all of them.
- When the same failure repeats, add a deterministic gate (test, lint, check) instead of another prose reminder.
- Verification is not code review. Review reads the diff; this skill runs the proof.
- A stale feature map is a `STALE` row in the report, never a silent pass and never a failed rung; the row it touches is re-driven.
