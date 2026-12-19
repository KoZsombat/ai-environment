# TODO

Current state, gaps and ordered next work. Nothing here is committed to; each item lands with tests and `sh verify.sh` green. Last reviewed: 2026-12-19.

## Goal

Feature addition from request to verified done in a high-trust workplace, with no human line-by-line diff review (at most a small sample). Trust comes from the environment: architecture, deterministic checks, runtime verification and a landing loop. Humans still sign product decisions and `one-way` changes and sample merged history.

## Now

Thirty-two skills: eighteen adapted from four MIT-licensed packs and fourteen original. The set has no skill count cap; each skill still needs one job and a test. `ship` and `handoff` now cover post-PR watching/merge-gate and old-work takeover/cleanup; the bounded review loop lives in `code-review` and PR filing/comment rules in `loop/references/pr.md` and `contribute`.

Shipped operating kit: the request-to-verified loop (`grill-me` → spec → `planning-and-task-breakdown` → `tdd`/`split-build`/`swarm` → `code-review` → `verify` → PR), `loop`, `auto-route`, notes-backed context, `workplace` plan-only generation, tracked specs, release automation, pre-commit + CI gate, eval harness, benchmark v2, guards and the starter.

Launch focus (2026-12-19): webapp creation, feature implementation and open-source contributions trusted by runtime evidence instead of diff review. The incoming `design` skill is being authored by the user.

Runtime verification stays stack-neutral: one driver contract over surfaces, with stack mechanics kept as adapters and fixtures, never in skill rules.

`workplace` reads any repo (empty or not), classifies `create`/`refactor`/`operate`, writes `docs/workplace-plan.md` with exact steps and stops with the `grill-me` handoff prompt. It does not create or refactor a workplace itself.

The v2 benchmark compares vanilla prompting with the installed rules + skills on a Next.js + SQLite banking app; task 2 requires `npm test` and a Playwright browser flow. DeepSeek `deepseek-v4.1-flash`, n=3 both tasks: 3/3 acceptance both arms, token ratio 0.80 and 0.65, no overbuild. The second model family is unmeasured.

## Not doing

- No production-grade scaffold/create template and no 0-to-prod benchmark (decided 2026-12-18). `workplace` stays plan-only: for a new product it writes the Markdown of what is needed to reach the trust environment, based on the product, then hands off to `grill-me`/`loop`; it never scaffolds or initialises by default.
- No single skill that claims to do everything; compose focused skills, scripts and templates instead.
- No automatic preparation of remote, branch protection, 2FA or CI secrets; those stay with the human.
- Never weaken `verify.sh` to fit a new skill.
- Never add a second state place; `docs/` is state and policy lives in `docs/security.md` and `AGENTS.md`.

## Open

Ordered by importance for the webapp and OSS-contribution launch. Each item names the expected release bump after its PR merges.

Beta status (2026-12-19): `v1.0.0-beta.1` released. Open 1 gates stable `v1.0.0` (website with human visual sign-off plus one OSS PR approved/merged); Open 2–11 are post-stable.

1. **Launch trials.** Build the website in this repo through the loop with ACCEPT, browser evidence and PR body and no diff review; log every human intervention; then run several OSS PR trials through `contribute`, track CI, review and merge outcomes, and turn each failure into a gate or skill fix. Acceptance: one website PR and several OSS PRs land without diff review and every failed trial maps to a landed change. Release: patch.
2. **Design skill integration.** Integrate the incoming `design` skill with rendered screenshot proof at 1440 and 390 plus an accessibility/contrast check; keep it composable with `browser-verify`. Acceptance: a page passes the design checklist with runtime evidence. Release: minor.
3. **Web engineering checklists and skills (Addy).** Fold a shared definition-of-done/testing checklist into existing skills and add or fold API design, CI/CD, observability, docs/ADRs, deprecation/migration, code simplification, context engineering and orchestration coverage; add a standalone skill only where it names a distinct job. Keep runtime-neutral rules and skip stack assumptions. Acceptance: a feature touching an API, CI config or docs finds its checklist in one existing skill. Release: minor.
4. **Spec, ticket and fresh-context execution flow (Matt Pocock).** Add `grill-with-docs` (stateful grilling that writes glossary/ADRs), `to-spec`/`to-tickets` with blocking edges, and `implement-spec` (task graph, fresh-context implementers, worktrees, integration branch); adopt explicit Skill-tool calls and the fresh-context subagent rule; refresh stale adapted copies (tdd seam notes, diagnosing-bugs mutation diff, code-review standards files, PR visual/one-way risk). Acceptance: a fixture spec produces blocked tickets and a fresh-context implementer builds without hidden chat state. Release: minor.
5. **Decision trail and delivery playbooks (pstack).** Add a reviewable decision-log TSV with cross-model audit (`show-me-your-work`), delivery playbooks (babysit, shipping, autonomous runs, autopilot full/stack, session pickup, safe pause, worktree cleanup, opening a PR), and `maintain-verification-skill`. Acceptance: a taken decision appears once in the TSV with audit evidence and session pickup resumes from the spec log. Release: minor.
6. **Scenario matrix with fault and restore.** Run named roles across several instances against shared state, assert cross-instance consistency, inject a state fault, observe every instance, restore and assert recovery, retaining replayable evidence. Acceptance: a deliberately inconsistent shared state fails the scenario and replay reproduces the verdict on a clean environment. Release: minor.
7. **Behavioral surface map and agent handoff.** Probe an artifact's reachable states and actions (routes, commands, endpoints or passes), emit a revision diff and instance comparison, link a regression to its source, and hand the machine-readable report to the agent without human translation. Acceptance: a regression maps to source and the report is consumable by the agent as input. Release: minor.
8. **Executable orchestrator (shared).** Turn `docs/program.md` into a queue: start worktrees, enforce one heavy build/test lease, schedule waves, integrate and merge in order, and recover completed sessions. Acceptance: several ready specs run in one session with no path collisions or lost updates. Release: minor.
9. **Event-triggered remediation and re-runnable proof.** Trigger a bounded agent run from a failure, telemetry condition or human signal, emit a proof page plus the exact session spec to replay it against any revision or fresh instance, and fold this into the landing loop. Acceptance: replaying a proof reproduces its verdict on a clean environment. Release: minor.
10. **Older open items.** Second benchmark model family, host matrix (Claude Code per-subagent model choice and one unknown host), scheduled adherence, measured cards in `models.md`, the architecture audit scan, and a multi-session map (`<slug>.map.md`) only when the orchestrator shows session-boundary pain. Release: minor.
11. **Keep this file current.** Record each measured result, decision and dropped item; remove the stale line it replaces. Release: patch.

## Universal across stacks

The kit must work for any project (compiler, library, CLI/TUI, API, desktop, mobile, web app), not only webapps. The webapp launch path is the first adapter, not the definition of the kit.

1. **Non-web eval and benchmark coverage.** Add deterministic eval cases and one benchmark fixture on a non-web project (CLI/library or compiler-like) so routing, verification and evidence are not tuned to webapps. Acceptance: those cases pass and their acceptance check exercises the real CLI/API/library artifact. Release: minor.
2. **Generated layers stay product-derived.** Project-local verification skill, feature map, behavioral map, conventions and `workplace` trust-environment plan are generated from the product and stack; the same workflow yields different outputs for different stacks and no generated file carries kit framework assumptions. Acceptance: two fixture repos of different stacks produce different generated files from the same skill flow. Release: minor.
3. **Portable docs and install.** README and quickstart present web as one adapter example, not the model; install stays zero-network and host-neutral; the host matrix is verified on real runs. Acceptance: a reader of the docs can start the loop on a non-web repo without web-specific steps. Release: patch.

## Upstream gaps (research 2026-12-18)

Adjacent to the backlog above; sources read from current pstack, Matt Pocock skills, Addy Osmani agent-skills, ChromeDevTools MCP and devtools-frontend.

1. **Skill evaluation and authoring extras (Addy Osmani).** Add on-demand behavioral fixture evals with pressure cases and record/regrade, plugin evals, and standardized skill sections: When to Use, Core Process, Common Rationalizations, Red Flags, Verification. Structural validators and routing eval shipped in beta.1.
2. **Specialized engineering checklists and skills (Addy).** Fold shared definition-of-done, testing, accessibility, performance, security, observability and orchestration checklists into existing skills, then add standalone coverage only for distinct jobs such as API design, frontend UI, CI/CD, deprecation/migration, documentation/ADRs, code simplification, context engineering and repository-derived git workflow conventions. Keep runtime-neutral rules and skip stack-specific assumptions.
3. **Current Matt Pocock workflow pieces.** Add or fold `grill-with-docs` (stateful grilling + glossary/ADRs), `to-spec`/`to-tickets` with blocking edges, `implement-spec` (task graph, fresh-context implementers, worktrees, integration branch), `wayfinder` (multi-session decision map), `wizard` (interactive human-only setup steps), and tracker/labels/docs setup. Adopt the invocation convention (explicit Skill-tool calls, user-invoked vs model-invoked) and fresh-context subagent rule; refresh stale adapted copies (tdd seam notes, diagnosing-bugs mutation diff, code-review standards files, PR visual/one-way risk).
4. **Landing, decision trail and formal verification (pstack).** Add a reviewable decision-log TSV with cross-model audit (`show-me-your-work`), and playbooks for babysit, shipping, autonomous runs, autopilot full/stack, session pickup, safe pause, worktree cleanup and opening a PR. Add `maintain-verification-skill`; keep formal verification opt-in per task risk (`statechart` TLA+/Lean outputs, create/maintain formal-verification skills) for state machines, concurrency, money and permissions. Do not copy Cursor-only model routing or no-ask autonomy.
5. **Distribution remaining.** Add per-skill docs pages, changesets/version sync, persona agents where they add value, and host-matrix verification on real runs. Keep `install.sh` as the zero-network fallback.

Skills planned by the launch path: `design` (Open item 2, incoming from the user). `browser-verify`, `contribute` and `security-review` shipped in beta.1; no new skill for web app planning, CI-fix, PR response, git conventions, host distribution or web checklists; those extend `workplace`, `loop`, `code-review` and `verify` or generated repo-local content.

## Keep

- Feature addition stays the primary path.
- Checks beat prose; a repeated mistake becomes the strongest gate that prevents it: architecture, type, lint, test, hook, then docs.
- State lives in `docs/` and git, never in chat.
- The human signs product decisions and `one-way` changes and samples merged history.
