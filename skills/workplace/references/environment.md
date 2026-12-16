# Workplace environment

Trust comes from the environment, not from a reviewer reading every diff. A high-trust repo makes the wrong thing hard and proves the right thing worked.

## Two entry tracks

- **Create** (new project): generate from the starter, then add a few real exemplar files showing the one correct way to write a feature, a test, an API handler and a component. Every exemplar passes the repo's own lint, types and tests.
- **Refactor** (existing repo): audit first, human reads the audit before rules are locked, then bring the repo to a clean baseline before rules are locked. Follow [refactor.md](refactor.md) for the in-place incremental pass.

Both tracks end at the same gate: a fresh clone passes the base checks and the verification driver, and `main` is green before issues open.

## Design for agents

- Clear API and module design, small files, one convention for where code goes (for example, a directory per feature).
- The directory tree is context, not a suggestion: boundary rules forbid imports between top-level folders.
- Ban footguns by lint with a named replacement, never as advice. Examples: derived state in an effect, timers papering over a race, `any`, silent catches. The error message names the reason and the approved alternative because the agent reads it as instruction.
- Requesting a stack or lint pack is a separate question; do not inject project-specific skills into the kit.

## Static guardrails

Strict types and compiler settings, restrictive lint, tests and CI. Lint blocks unsolicited Markdown files and nearly all comments with an explicit allow-list (public API doc comments, `WHY:` notes, `CHANGELOG.md`, `README.md`, `AGENTS.md`, feature map). A rule flags tautological tests that assert nothing. Migration, auth, payment and data-deletion changes carry a `one-way` label.

Hooks: three or fewer. 1. Pre-commit secret scan then the repo's single verify command. 2. Owned-path check: a pull request touching paths outside its issue fails. 3. Destructive-command guard: secret reads, environment dumps, destructive database commands.

CI gate: one workflow runs lint, types, tests, acceptance, mutation on changed code and verification. It is the merge gate. A pull request labeled `fix-agent-mistake` fails unless it adds or updates a guardrail. `one-way` issues cannot auto-merge without human approval. A periodic report lists merged work for human sampling.

MCP servers: three or fewer by default (tracker, browser/devtools for verification, docs lookup, plus whatever the template needs). Project skills: at most eight plain `SKILL.md` folders, available in every session and worktree. Vendored copies must be reproducible; record their source and license in the notices file.

## Verification

A verification CLI and driver ship in the repo. Agents reuse them instead of rebuilding a harness for each task. The driver starts the app, drives it like a user, and returns pass/fail with evidence: screenshots, a video or trace, logs, debugger output. Use real user paths and capture the action and the resulting state.

`docs/feature-map.md` is the feature map from the user's point of view: each feature, the path a user takes, the files it lives in, the command that drives it and the evidence that proves it. It is shared vocabulary between human, spec and agent. A feature with no evidence fails CI. `scripts/check-feature-map.sh` reports drift as a warning; warnings never fail the build. Diagrams and artifacts are generated from the code or run, never hand-drawn, so they cannot drift.

Verification layers are a menu selected by the spec's risks, not a checklist:

- **Tier 1, always on:** static analysis, lint, strict types; unit, component, functional, acceptance, regression and smoke tests; contract tests at boundaries; coverage as a floor on changed code only; mutation tests on changed code with a floor; runtime verification CLI with evidence.
- **Tier 2, selected per task:** property-based and fuzz tests for parsers and input handling; formal verification (model checking or proof) for state machines, concurrency, money, permissions; benchmark and performance tests for speed or cost targets; load and soak tests for traffic targets; threat modeling and penetration testing for untrusted input, auth or user data; accessibility and usability checks for UI; integration and config tests for multi-service systems.
- **Tier 3, production safety nets:** feature flags, exception tracking, monitoring hooks, structured logs and events, tracing, real user monitoring, canary-ready deploy config. Generate only on opt-in, list them in `AGENTS.md`, and never operate production from this repo.
- **Documented, not generated:** tap compare, shadowing, teeing, traffic shaping, chaos testing, A/B tests, dynamic exploration, audits, on-call practice. They need real infrastructure or traffic.

Pre-production layers run in CI on every pull request. Deploy-stage layers run on a schedule or before release. Release and post-release layers are config the team switches on. Formal verification is opt-in per task (`verify: formal`), never applied everywhere.

## Correction loop

Every observed agent mistake becomes a guardrail: architecture, type, lint, test, hook, then docs, in that order. `docs/mistakes.md` entries name the guardrail and a runnable replay proof; a row without one is rejected. If several agents repeat a shortcut, change the environment, not the prompt. Prose rules that nothing enforces are candidates for deletion or conversion into lint. A pull request labeled `fix-agent-mistake` must include the guardrail, not only the code fix.

## The inverse pyramid

Weight effort from the top down: architecture and codebase design first, then deterministic checks (types, lint, compilers, regression tests), then verification (runtime evidence, fuzzing, formal methods), and prose last, only for judgment calls. Checks give the agent the same signal every time, drift less than notes, and can be reused across entry points. Build the rule into one shared interface and migrate callers off the old path so bad patterns cannot become copy-paste templates.
