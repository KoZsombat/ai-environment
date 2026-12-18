# TODO

Current state, gaps and ordered next work. Nothing here is committed to; each item lands with tests and `sh verify.sh` green. Last reviewed: 2026-12-18.

## Goal

Feature addition from request to verified done in a high-trust workplace, with no human line-by-line diff review (at most a small sample). Trust comes from the environment: architecture, deterministic checks, runtime verification and a landing loop. Humans still sign product decisions and `one-way` changes and sample merged history.

## Now

Twenty-seven skills: eighteen adapted from four MIT-licensed packs and nine original. The set has no skill count cap; each skill still needs one job and a test.

Shipped operating kit: the request-to-verified loop (`grill-me` → spec → `planning-and-task-breakdown` → `tdd`/`split-build`/`swarm` → `code-review` → `verify` → PR), `loop`, `auto-route`, notes-backed context, `workplace` plan-only generation, tracked specs, release automation, pre-commit + CI gate, eval harness, benchmark v2, guards and the starter.

`workplace` reads any repo (empty or not), classifies `create`/`refactor`/`operate`, writes `docs/workplace-plan.md` with exact steps and stops with the `grill-me` handoff prompt. It does not create or refactor a workplace itself.

The v2 benchmark compares vanilla prompting with the installed rules + skills on a Next.js + SQLite banking app; task 2 requires `npm test` and a Playwright browser flow. DeepSeek `deepseek-v4.1-flash`, n=3 both tasks: 3/3 acceptance both arms, token ratio 0.80 and 0.65, no overbuild. The second model family is unmeasured.

## Not doing

- No production-grade scaffold/create template and no 0-to-prod benchmark (decided 2026-12-18). `workplace` stays plan-only; feature addition remains the primary path.
- No single skill that claims to do everything; compose focused skills, scripts and templates instead.
- No automatic preparation of remote, branch protection, 2FA or CI secrets; those stay with the human.
- Never weaken `verify.sh` to fit a new skill.
- Never add a second state place; `docs/` is state and policy lives in `docs/security.md` and `AGENTS.md`.

## Open

1. **Commit, branch and PR conventions from the project's history.** No commit-message generator or validator exists today; history is only informally conventional (`feat(scope):`, `fix:`, `chore(release):`) and the changelog lists raw subjects under one `### Changes` heading. Inspect the repo's previous commits, infer its dominant format (types, scopes, imperative/other style, body usage), and generate or check new commit messages against that observed style without imposing a foreign convention; map changelog sections to the repo's actual history. Add a deterministic commit-msg hook/check only where the repo's history supports it.
2. **Deterministic guardrail pack (shared).** Ship strict compiler/lint configs, boundary-import lint, comment/Markdown allow-list, tautological-test detection, secret scan, mutation/coverage floor on changed code, and replay fixtures. CI fails on a feature map missing evidence, a `fix-agent-mistake` PR without a guardrail, and an owned-path escape. Acceptance: every rule fails on a bad fixture and passes on the exemplar.
3. **Runtime verification and evidence (shared).** Ship the reusable browser driver, screenshot/video/trace artifacts, accessibility/Core Web Vitals/performance/load/security checks, mutation on changed code, and the spec-risk-to-tier mapping. CI retains and requires evidence for the mapped layers. Acceptance: a UI feature cannot pass without runtime evidence.
4. **Landing loop (shared).** Add `tracker.sh start <issue>` branch and worktree creation, claim, labels, required checks, auto-merge on green gates plus evidence, a human hold for `one-way` issues, a merged-PR sampling report, and the CI-fix/rebase loop. Acceptance: a green agent PR lands without a human opening the diff; a bad or `one-way` PR cannot.
5. **Executable orchestrator (shared).** Turn `docs/program.md` into a queue: start worktrees, enforce one heavy build/test lease, schedule waves, integrate and merge in order, and recover completed sessions. Acceptance: several ready specs run in one session with no path collisions or lost updates.
6. **Existing-repo refactor tooling (optional).** Add `doctor`/audit and the in-place wave runner, frozen-oracle ownership checks, and baseline cleanup verification. Acceptance: a deliberately messy fixture repo is brought green before issues open, with oracle tests unchanged.
7. **Older open items.** Second benchmark model family, host matrix (Claude Code per-subagent model choice and one unknown host), `npx skills add` once, scheduled adherence, measured cards in `models.md`, the architecture audit scan, and a multi-session map (`<slug>.map.md`) only when the orchestrator shows session-boundary pain.
8. **Keep this file current.** Record each measured result, decision and dropped item; remove the stale line it replaces.

## Keep

- Feature addition stays the primary path.
- Checks beat prose; a repeated mistake becomes the strongest gate that prevents it: architecture, type, lint, test, hook, then docs.
- State lives in `docs/` and git, never in chat.
- The human signs product decisions and `one-way` changes and samples merged history.
