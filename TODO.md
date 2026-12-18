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
3. **Runtime verification and evidence (shared).** Ship the reusable browser driver, screenshot/video/trace artifacts the user can actually see (before/after screenshots, short videos for interactions, logs/traces), accessibility/Core Web Vitals/performance/load/security checks, mutation on changed code, opt-in formal verification where risk justifies it, and the spec-risk-to-tier mapping. CI retains and requires evidence for the mapped layers; the PR evidence table links the artifacts. Acceptance: a UI feature cannot pass without runtime evidence.
4. **Landing loop (shared).** Add `tracker.sh start <issue>` branch and worktree creation, claim, labels, required checks, auto-merge on green gates plus evidence, a human hold for `one-way` issues, a merged-PR sampling report, and the CI-fix/rebase loop. Acceptance: a green agent PR lands without a human opening the diff; a bad or `one-way` PR cannot.
5. **Executable orchestrator (shared).** Turn `docs/program.md` into a queue: start worktrees, enforce one heavy build/test lease, schedule waves, integrate and merge in order, and recover completed sessions. Acceptance: several ready specs run in one session with no path collisions or lost updates.
6. **Existing-repo refactor tooling (optional).** Add `doctor`/audit and the in-place wave runner, frozen-oracle ownership checks, and baseline cleanup verification. Acceptance: a deliberately messy fixture repo is brought green before issues open, with oracle tests unchanged.
7. **Older open items.** Second benchmark model family, host matrix (Claude Code per-subagent model choice and one unknown host), `npx skills add` once, scheduled adherence, measured cards in `models.md`, the architecture audit scan, and a multi-session map (`<slug>.map.md`) only when the orchestrator shows session-boundary pain.
8. **Branch-aware autonomy guard.** Replace the blanket push approval with a branch-aware policy: allow normal pushes to agent feature branches (`spec/*`, worker branches), but ask/block pushes to `main`, release branches/tags, force-push, history rewrite, and merges. Protect `main` locally and in CI, keep evidence of what was pushed, and keep human approval for irreversible actions.
9. **Keep this file current.** Record each measured result, decision and dropped item; remove the stale line it replaces.

## Upstream gaps (research 2026-12-18)

Adjacent to the backlog above; sources read from current pstack, Matt Pocock skills, Addy Osmani agent-skills, ChromeDevTools MCP and devtools-frontend.

1. **Skill evaluation and structural discipline (Addy Osmani).** Add CI structural validators (YAML frontmatter parse, required sections, reference/command/manifest parity, artifact paths, shared-reference sync), deterministic trigger/routing eval with positive and negative owner-pair prompts and a rank floor, on-demand behavioral fixture evals with pressure cases and record/regrade, and plugin evals. Standardize skill sections: When to Use, Core Process, Common Rationalizations, Red Flags, Verification.
2. **Browser/runtime verification and visible artifacts (Addy + ChromeDevTools).** Ship a Chrome DevTools MCP/browser verification skill with profile-isolation, untrusted-content and read-only-JS boundaries; a reusable driver; per-scenario evals (navigation, console/network, CSS, emulation, a11y/Lighthouse, performance, cookies, input); and always retain user-visible proof — screenshots, short videos, traces and logs in CI evidence and the PR so the human can see what the agent actually did. Fold a11y/performance/security/observability/testing checklists into existing verify/code-review skills first.
3. **Specialized engineering checklists and skills (Addy).** Fold shared definition-of-done, testing, accessibility, performance, security, observability and orchestration checklists into existing skills, then add standalone coverage only for distinct jobs such as API design, frontend UI, CI/CD, deprecation/migration, documentation/ADRs, code simplification, context engineering and repository-derived git workflow conventions. Keep runtime-neutral rules and skip stack-specific assumptions.
4. **Current Matt Pocock workflow pieces.** Add or fold `grill-with-docs` (stateful grilling + glossary/ADRs), `to-spec`/`to-tickets` with blocking edges, `implement-spec` (task graph, fresh-context implementers, worktrees, integration branch), `wayfinder` (multi-session decision map), `wizard` (interactive human-only setup steps), tracker/labels/docs setup, and an explicit flow map/router. Adopt the invocation convention (explicit Skill-tool calls, user-invoked vs model-invoked) and fresh-context subagent rule; refresh stale adapted copies (tdd seam notes, diagnosing-bugs mutation diff, code-review standards files, PR visual/one-way risk).
5. **Landing, decision trail and formal verification (pstack).** Add a reviewable decision-log TSV with cross-model audit (`show-me-your-work`), and playbooks for babysit, shipping, autonomous runs, autopilot full/stack, session pickup, safe pause, worktree cleanup and opening a PR. Add `maintain-verification-skill`; keep formal verification opt-in per task risk (`statechart` TLA+/Lean outputs, create/maintain formal-verification skills) for state machines, concurrency, money and permissions. Do not copy Cursor-only model routing or no-ask autonomy; use the branch-aware guard from Open item 8.
6. **Distribution, invocation policy and validation infrastructure.** Add plugin manifests and slash-command wrappers for the supported hosts, user/model-invocation metadata, changesets/version sync, per-skill docs pages, tested session-start/shared-reference/hook scripts, persona agents where they add value, and a verified `npx skills add` path. Keep `install.sh` as the zero-network fallback and verify the host matrix on real runs.

## Keep

- Feature addition stays the primary path.
- Checks beat prose; a repeated mistake becomes the strongest gate that prevents it: architecture, type, lint, test, hook, then docs.
- State lives in `docs/` and git, never in chat.
- The human signs product decisions and `one-way` changes and samples merged history.
