# TODO

Current state, gaps and ordered next work. Nothing here is committed to; each item lands with tests and `sh verify.sh` green. Last reviewed: 2026-12-20.

MINIMIZE THE NUMBER OF SKILLS TOO MUCH CONTEXT USE

## Goal

Feature addition from request to verified done in a high-trust workplace, with no human line-by-line diff review (at most a small sample). Trust comes from the environment: architecture, deterministic checks, runtime verification and a landing loop. Humans still sign product decisions and `one-way` changes and sample merged history.

## Now

Forty-one skills: twenty-two adapted from eight MIT-licensed packs and nineteen original. The set has no skill count cap; each skill still needs one job and a test. `product-ui` now installs the incoming design skill with a style gate, token derivation, 1440/390 rendered screenshot proof and contrast/accessibility checks; revision 2 adds Figma handoff validation, a motion/sticky-header pass, brand-mark checks and landing gates (2026-12-27); `ship` and `handoff` now cover post-PR watching/merge-gate and old-work takeover/cleanup; the bounded review loop lives in `code-review` and PR filing/comment rules in `loop/references/pr.md` and `contribute`.

Shipped operating kit: the request-to-verified loop (`grill-me` → spec → `planning-and-task-breakdown` → `tdd`/`split-build`/`swarm` → `code-review` → `verify` → PR), `loop`, `auto-route`, notes-backed context, `workplace` plan-only generation, tracked specs, release automation, pre-commit + CI gate, eval harness, benchmark v2, guards and the starter.

Loop trust fixes (2026-12-20, updated 2026-12-22): a single task builds test-first in the main thread; subagents only for concurrent independent tasks, `swarm` mandatory for 2+ independent ready tasks, and explicit `split-build` uses two separate fresh sessions with printed role resolution or a serial-fallback reason; every grill round uses the structured question form when available and the first grill asks the role models and records `Models:`/`Cleanup:` in the spec; the final proof report before push/PR carries every task's full `Evidence` inline; cleanup uses first-grill consent with local-only spec/log/scratch, a committed `docs/evidence/<slug>/` PR exception and a post-merge cleanup commit; machine model roles are unified and notes-backed context is enabled globally without a cap.

Launch focus (2026-12-19): webapp creation, feature implementation and open-source contributions trusted by runtime evidence instead of diff review. The incoming design skill is installed as `skills/product-ui` (2026-12-22) from the user's `KoZsombat/design-skill` draft.

Runtime verification stays stack-neutral: one driver contract over surfaces, with stack mechanics kept as adapters and fixtures, never in skill rules.

`workplace` reads any repo (empty or not), classifies `create`/`refactor`/`operate`, writes `docs/workplace-plan.md` with exact steps and stops with the `grill-me` handoff prompt. It does not create or refactor a workplace itself.

The v2 benchmark compares vanilla prompting with the installed rules + skills on a Next.js + SQLite banking app; task 2 requires `npm test` and a Playwright browser flow. DeepSeek `deepseek-v4.1-flash`, n=3 both tasks: 3/3 acceptance both arms, token ratio 0.80 and 0.65, no overbuild. The second model family is unmeasured.

## Not doing

- No production-grade scaffold/create template and no 0-to-prod benchmark (decided 2026-12-18). `workplace` stays plan-only: for a new product it writes the Markdown of what is needed to reach the trust environment, based on the product, then hands off to `grill-me`/`loop`; it never scaffolds or initialises by default.
- No single skill that claims to do everything; compose focused skills, scripts and templates instead.
- No automatic preparation of remote, branch protection, 2FA or CI secrets; those stay with the human.
- Never weaken `verify.sh` to fit a new skill.
- Never add a second state place; `docs/` is state and policy lives in `docs/security.md` and `AGENTS.md`.

## Todos (most important first)

Ordered by importance to the goal and launch. Each item names its source: `open` is an existing planned item, `universal` keeps the kit stack-neutral, `upstream` is research from 2026-12-18 (Addy Osmani, Matt Pocock, pstack, distribution), and `post` is research from 2026-12-20 (the two X posts by @0xChaseTM and @k1rallik, including all eight images). Only `open` items carry a Release label; `universal`, `upstream` and `post` items have no Release label until promoted and scheduled by the user.

Beta status (2026-12-19): `v1.0.0-beta.1` released. Launch trials (item 1) gate stable `v1.0.0` (website with human visual sign-off plus one OSS PR approved/merged); the rest of the ordered backlog is post-stable unless the launch trial promotes it.

The kit must work for any project (compiler, library, CLI/TUI, API, desktop, mobile, web app), not only webapps. The webapp launch path is the first adapter, not the definition of the kit.

1. **Launch trials (open).** Build the website in this repo through the loop with ACCEPT, browser evidence and PR body and no diff review; log every human intervention; then run several OSS PR trials through `contribute`, track CI, review and merge outcomes, and turn each failure into a gate or skill fix. Acceptance: one website PR and several OSS PRs land without diff review and every failed trial maps to a landed change. Release: patch.
2. **Design skill integration (done 2026-12-22).** `product-ui` integrates the incoming design skill with rendered screenshot proof at 1440 and 390 plus an accessibility/contrast check; composable with `browser-verify`. Acceptance: `tests/product-ui-test.sh` verifies lint and contrast and runs `check.mjs` at 1440x900 + 390x844 when Bun/Chrome are present; the committed `docs/evidence/product-ui/` records the passing local runtime proof. Release: minor.
3. **Spec, ticket and fresh-context execution flow (Matt Pocock, open + upstream).** Add `grill-with-docs` (stateful grilling that writes glossary/ADRs), `to-spec`/`to-tickets` with blocking edges, and `implement-spec` (task graph, fresh-context implementers, worktrees, integration branch), plus `wayfinder` (multi-session decision map), `wizard` (interactive human-only setup steps) and tracker/labels/docs setup. Refresh stale adapted copies (tdd seam notes, diagnosing-bugs mutation diff, code-review standards files, PR visual/one-way risk). Acceptance: a fixture spec produces blocked tickets and a fresh-context implementer builds without hidden chat state. Release: minor.
4. **Original-vs-fixed proof pair and controlled boundary probes (post).** Extend `create-verification-skill` and `verify` so a proof replays the same input against original and patched builds with recorded build IDs and a reset checkpoint, probes both sides of the exact boundary under a controlled clock (for example 0/99/100/101 ms, not rounded to a video frame), pairs the new behavior assertion with one for unchanged behavior, and reports a missing control (debug/input overlay) as a blocker. Sources: @0xChaseTM replay loop; @k1rallik images 01, 03 and 05. Acceptance: a fixture bug passes only when both builds run the same input and record boundary values; a missing control yields `blocked`.
5. **Scenario matrix with fault and restore (open).** Run named roles across several instances against shared state, assert cross-instance consistency, inject a state fault, observe every instance, restore and assert recovery, retaining replayable evidence. Acceptance: a deliberately inconsistent shared state fails the scenario and replay reproduces the verdict on a clean environment. Release: minor.
6. **Component-state matrix for UI verification (post).** Add loading, error, empty and edge states to `verify`, `browser-verify` and `product-ui`, exercising each state with its named evidence artifact. Source: @0xChaseTM Storybook. Acceptance: a fixture component with loading/error/empty states yields evidence per state; a skipped state fails.
7. **Event-triggered remediation and re-runnable proof (open).** Trigger a bounded agent run from a failure, telemetry condition or human signal, emit a proof page plus the exact session spec to replay it against any revision or fresh instance, and fold this into the landing loop. Acceptance: replaying a proof reproduces its verdict on a clean environment. Release: minor.
8. **Reset-boundary and untested-path checks in blast radius (post).** Extend `interrogate/references/blast-radius.md` used by `code-review` to trace shared saved state across reset, restart and checkpoint-reload boundaries, name the shortest failing sequence with its event log as replay evidence, and list untested paths explicitly instead of only "cleared". Source: @k1rallik image 06. Acceptance: a review of a change touching saved state names the reset-boundary probe and untested paths; an eval fixture fails when either is omitted.
9. **Behavioral surface map and agent handoff (open).** Probe an artifact's reachable states and actions (routes, commands, endpoints or passes), emit a revision diff and instance comparison, link a regression to its source, and hand the machine-readable report to the agent without human translation. Acceptance: a regression maps to source and the report is consumable by the agent as input. Release: minor.
10. **Engineering checklists and skills (Addy Osmani, open + upstream).** Fold shared definition-of-done, testing, accessibility, performance, security, observability and orchestration checklists into existing skills, then add standalone coverage only for distinct jobs such as API design, frontend UI, CI/CD, deprecation/migration, documentation/ADRs, code simplification, context engineering and repository-derived git workflow conventions. Keep runtime-neutral rules and skip stack assumptions. Acceptance: a feature touching an API, CI config or docs finds its checklist in one existing skill. Release: minor.
11. **Non-web eval and benchmark coverage (universal).** Add deterministic eval cases and one benchmark fixture on a non-web project (CLI/library or compiler-like) so routing, verification and evidence are not tuned to webapps. Acceptance: those cases pass and their acceptance check exercises the real CLI/API/library artifact.
12. **Generated layers stay product-derived (universal).** Project-local verification skill, feature map, behavioral map, conventions and `workplace` trust-environment plan are generated from the product and stack; the same workflow yields different outputs for different stacks and no generated file carries kit framework assumptions. Acceptance: two fixture repos of different stacks produce different generated files from the same skill flow.
13. **Executable orchestrator (shared, open).** Turn `docs/program.md` into a queue: start worktrees, enforce one heavy build/test lease, schedule waves, integrate and merge in order, and recover completed sessions. Acceptance: several ready specs run in one session with no path collisions or lost updates. Release: minor.
14. **Chief-of-Staff dispatch and portfolio watch (post).** Decompose one triaged issue into role-scoped parallel slices (developer, design, QA) and keep one status view tracking CI and open PRs across agents and sessions. Source: @0xChaseTM Agent Orchestrator and the research/delegation loop. Acceptance: three role workers on one grouped issue report into one portfolio status; several open PRs show their CI state in one view.
15. **Decision trail, delivery playbooks and formal verification (pstack, open + upstream).** Add a reviewable decision-log TSV with cross-model audit (`show-me-your-work`), delivery playbooks (babysit, shipping, autonomous runs, autopilot full/stack, session pickup, safe pause, worktree cleanup, opening a PR), and `maintain-verification-skill`; keep formal verification opt-in per task risk (`statechart` TLA+/Lean outputs, create/maintain formal-verification skills) for state machines, concurrency, money and permissions. Do not copy Cursor-only model routing or no-ask autonomy. Acceptance: a taken decision appears once in the TSV with audit evidence and session pickup resumes from the spec log. Release: minor.
16. **Portable docs and install (universal).** README and quickstart present web as one adapter example, not the model; install stays zero-network and host-neutral; the host matrix is verified on real runs. Acceptance: a reader of the docs can start the loop on a non-web repo without web-specific steps.
17. **Skill evaluation and authoring extras (Addy Osmani, upstream).** Add on-demand behavioral fixture evals with pressure cases and record/regrade, plugin evals, and standardized skill sections: When to Use, Core Process, Common Rationalizations, Red Flags, Verification. Structural validators and routing eval shipped in beta.1.
18. **Reframe and sharpen before coding (post).** Verify and rank field vocabulary with primary links (8-12 terms), list competing problem framings with the observable sign that tells them apart (for example early vs late press, told apart by frame/input overlay), borrow a neighboring field's analogy and name where it breaks, name unmentioned concerns, rewrite the request; `sharpen` turns the best guess into a testable request. Source: @k1rallik image 02 `/reframe` and `/sharpen`. Acceptance: an ambiguous fixture complaint yields ranked linked terms, at least two causes each with a distinguishing observable test, and a rewritten testable request.
19. **Machine-evaluated action approval policy (post).** Give each repo a testable policy mapping action classes (edit, push, merge, deploy, delete, external write) to allow, ask or deny, with a decision record, above the host guard profiles and starter autonomy L0-L4. Source: @0xChaseTM Open Policy Agent. Acceptance: a fixture policy allows reversible edits, asks for merge/deploy/delete, writes a decision record, and needs no OPA dependency.
20. **Report intake, conversion and clustering (post).** Turn inbound specs, PDFs and support docs into Markdown briefs, then group and dedupe related bug reports and recurring complaints across channels (embedding or deterministic similarity), producing one grouped issue with linked evidence. Sources: @0xChaseTM MarkItDown, Sentence Transformers and "6 bug reports -> 1 search issue". Acceptance: a fixture PDF plus six noisy reports yields one grouped brief with every source linked, no item duplicated, zero-network.
21. **Arena bakeoff for competing implementations (post).** Run two or three conforming candidates under the same tests, harness, fixed seeds and inputs, vary one factor, compare outcomes with variance, and record the winner plus its replay command. Source: @k1rallik image 04 `/arena`; distinct from `swarm` (merge independent slices) and `prototype` (throwaway design variants). Acceptance: a fixture with two candidates produces same-harness measurements, one recorded verdict and a rerunnable comparison command.
22. **Remaining distribution, benchmark and older items (open + upstream).** Second benchmark model family, host matrix (Claude Code per-subagent model choice and one unknown host), scheduled adherence, measured cards in `models.md`, the architecture audit scan, a multi-session map (`<slug>.map.md`) only when the orchestrator shows session-boundary pain, per-skill docs pages, changesets/version sync, persona agents where they add value, and host-matrix verification on real runs. Keep `install.sh` as the zero-network fallback. Release: minor.
23. **Keep this file current (open).** Record each measured result, decision and dropped item; remove the stale line it replaces. Release: patch.
24. **Task-mode entry point and missing playbooks (post).** One classifier maps a task to a playbook (bug-fix/repro, feature, refactoring, perf-issue, investigate, runtime/trace forensics, hillclimb, visual parity, authoring a skill, eval, multi-phase plan) instead of only auto-routing skills. Source: @k1rallik `poteto-mode` and image 01. The 36 slash commands stay out because this kit has no slash commands. Acceptance: a fixture task routes to one named playbook with its todolist.
25. **Automate-me personal mode skill (post).** Mine workspace-scoped transcripts in time slices for repeated corrections and preferences (response style, autonomy, verification posture, subagent habits, process), elevate only signals confirmed across two or more slices, ask structured gap questions, draft a personal `-mode` skill, test it on a problem absent from the examples, and keep the reusable pattern while dropping one-off detail. Source: @k1rallik image 08 `/automate-me`. Acceptance: fixture transcripts produce a mode skill from cross-slice evidence, reject single-session noise and pass on an unseen example.

## Design skill (product-ui)

Goal: one brief + one stack declaration produces working UI in that stack with the same tokens, style gate, design floor and honest verification. Verified end to end in this repo: single-file HTML/CSS/JS, the Tailwind v4 plain multi-file fixture, and the design-board pipeline. Existing React/Next/Astro/Svelte/Vue projects get edit routing plus their own checks and `check.mjs --url`; Tailwind v3, Vue/Svelte runtimes, React Native, Jetpack Compose, SwiftUI and Flutter stay guidance-only until fixtures and evidence exist.

Verdict: strong style/verification skill for static HTML and Tailwind v4, not yet a proven universal/comparative best. Revision 2 (2026-12-27) closed the obvious quality gaps found by the landing-page review: Figma handoff phase, motion/sticky-header rules, brand-mark checker, landing motion and sticky-header lint gates, and section rhythm guidance. Revisions 3-4 (2026-12-28) added explicit conversion-goal questioning/plan gate, dark-only mode fidelity, colour restraint, removal of accent stripes/decorative horizontal rules, and in-page data/markdown-download enforcement.

### Now / done (2026-12-27)

- [x] Figma handoff phase: `references/figma.md`, `scripts/figma_handoff.py`, `fixtures/design/figma-handoff.json`, validator test and fallback rule when no Figma connection exists.
- [x] Motion pass: `references/motion.md`, required motion signature for `body[data-surface="landing"]`, sticky header with scroll state, reduced-motion path and interactions proof.
- [x] Brand mark standard: `references/brand-mark.md`, `scripts/brand_check.py` (background, 3+ foreground shapes, 2+ chromatic colours), negative fixture test.
- [x] Landing gates in `design_lint.py`: sticky-header check when `<header>` exists; landing motion check; existing-site verdict treats bland/no-motion/generic-mark pages as rebuild candidates.
- [x] Mode fidelity and colour restraint: dark-only briefs have no light CSS/toggle/`prefers-color-scheme` (`quality/unrequested-theme`); hero/one field carries colour, other sections reuse ground/neutral tone with accent on type/CTA/links/data only; no coloured stripes/pills (`quality/accent-stripe`); skip decorative horizontal rules and double dividers as default grouping.
- [x] Conversion goal gate: the first-turn questions explicitly ask the site goal/primary action (e.g. star on GitHub); `STYLE.md` records `Conversion goal:`; `plan_check.py --new` requires it; hero has one primary CTA matching it; update/checklist/premium templates carry the rule.
- [x] Unnumbered labels and spacious how-to: landing pages reject ordinal section/step labels (`01 / The loop`, step-number classes; `quality/numbered-section-label`), use plain names (`The loop`, `Proof`, `Quickstart`), and give quickstart/instruction sections spacious equal copy/artifact rows (consistent widths, 40px rows, 48px columns, 16-20px code padding, not a tall stack or 3 compressed columns); skill checklist/premium/build-guide and TODO updated.
- [x] External links open in a new tab: every `http(s)` link uses `target="_blank"` + `rel="noopener noreferrer"` with an external cue; landing lint `quality/external-link-target` rejects a missing target; checklist/premium/build-guide updated.
- [x] Product-ui tests cover the new phases and negative cases; landing review uses the updated gates (revision 2 and 3).

### Stack contract and parity (P0)

- [ ] Decide supported stacks and explicit non-goals in `references/stacks.md`: Web (Tailwind v3/v4, React/Next, Vue, Svelte) and Mobile (React Native/Expo, Jetpack Compose, SwiftUI, Flutter).
- [ ] One stack-profile section per stack: token mapping (CSS vars, Tailwind theme, TS theme, Compose MaterialTheme, SwiftUI Theme, Flutter ThemeData/ThemeExtension), output/file shape, component/state/routing conventions, focus/keyboard/a11y equivalents, reduced-motion API, icon set, font loading, exact verification command and local limits.
- [ ] `BUILD.md` output shape by stack; the single-file HTML rule applies only to static HTML. `SKILL.md` stack-first default (`HTML+CSS` only when unspecified) and no DOM/CSS-variable assumptions on native.
- [ ] Token emitter (`scripts/export_tokens.py` or `palette.py`) for Tailwind, TS/JS theme objects, Compose/SwiftUI/Flutter tokens; keep CSS + JSON in sync; `scripts/check_tokens.py` asserts identical main/accent/tone/semantic values and contrast thresholds.
- [ ] One type/spacing/radius scale mapped to iOS pt / Android dp/sp / Flutter logical px / RN dp supporting 200% font scaling.
- [ ] One minimal fixture per stack under `fixtures/stacks/<stack>/` (no `node_modules`/build output): token files, one real screen, one negative sample proving lint catches slop/raw colours/tiny text.
- [ ] Fresh prompt per stack; record pass/fail + screenshot paths in `docs/stack-validation.md`; fix failures and repeat.
- [ ] Publish per-stack verification command in README/skill handout.

### Verification breadth (P0/P1)

- [ ] Confirm JSX/TSX/Vue/Svelte lint coverage: inline style objects (`fontSize`, `transition: 'all'`), Tailwind arbitrary values and default palette classes when project tokens exist; stack-aware lint profiles to avoid native false positives.
- [ ] Decide native lint scope (`.swift`, `.kt`, `.dart` or platform lint + manual checklist) and keep `--report`/`--baseline` working for non-HTML.
- [ ] Verify DOM-generic checks on real React/Vue/Svelte CSR fixtures via `check.mjs --url` (overflow, off-centre icons, tiny text, targets, unnamed controls); record in `docs/stack-validation.md`.
- [ ] Document render verification limits per native stack (Compose Paparazzi/Roborazzi or emulator; SwiftUI xcodebuild/simulator; Flutter analyze/test/golden; RN tsc + Expo web) and never claim native pixel/a11y proof that was not run.
- [ ] Extend flow coverage to every exported surface (forms, dialogs/sheets, loading/empty/error/success/disabled, keyboard/focus, reduced motion); state the unsupported interactions (hover, drag, upload, iframes, shadow DOM).
- [ ] `shot.py` URL input (light+dark, 320px, focus ring, empty-viewport ratio); document Playwright requirement; measure fast-path context/turns/wall/cost.
- [ ] Offline/network-failure probe in `check.mjs --flows` or a manual failure-probe protocol.
- [ ] Add cognitive-load report (CTA count, bullets, headings, unique type sizes, nav count, density) and a "what can I remove" checklist pass.
- [ ] Peak-end flow gate: every exported flow ends with in-place confirmation naming what happened + next action, and an equally designed error/cancel ending, verified in `--flows`.
- [x] First-viewport halo report (`check.mjs`): primary/secondary CTA counts, badge/chip/dot/nav report, hero multiple-primary failure unless `data-hero-waiver`; kept manual for focal quality.

### Evidence and evaluation (P0/P1)

- [ ] Freeze the 10 design-eval briefs into `evals/briefs/<id>.md` + shared prompt template; record model, version, date, tools, budget.
- [ ] Run baseline arms (raw model, this skill, top competitors), version prompts/screenshots, run lint + `check.mjs`, and run an arm-blinded pairwise review with ≥2 independent reviewers; record wins, losses and failures.
- [ ] Fix open audit failures and re-audit: systemic border token contrast, Vela accent/placeholder contrast, Nutrition closing/url contrast and mobile details Escape, Lexi/Habit delete-dialog focus and decorative SVG aria-hidden, remote Google Fonts, performance budget misses; add throttled INP/real screen-reader audit.
- [ ] Add surface fixtures (auth, checkout, onboarding, AI chat, data viz, settings, dashboards, email) with multiple verified exemplars per surface; native fidelity review on simulator/device.
- [ ] Model-robustness cases: thin brief, "you choose", conflicting brand, large existing codebase; record pass/fail.
- [ ] Competitor research: 5-10 comparable products, capability matrix, 3 benchmark briefs against top 2 competitors; map gaps back to TODOs; quarterly re-audit.
- [ ] Independent designer/user reviews, adoption tracking and blind re-run after major changes.

### Gallery, docs and polish (P1/P2)

- [ ] Define generated-output convention (`outputs/<project>/index.html`), make root gallery discover new pages without manual refresh, and decide static-build links for dev-server projects; update `AGENTS.md` layout.
- [ ] Sync `references/mobile.md`, `production.md` and checklists with per-stack lint/verification equivalents.
- [ ] Re-run `design_lint.py` on all shipped exemplars after rule changes; regenerate `pages/` previews/screenshots and `website/build.py`; keep TODO/docs/current-state synchronized (`scripts/check_docs.py` catches drift).
- [ ] Add landing teardowns for Apple (single full-bleed product hero), Hermès/luxury whitespace and Stripe/Figma complex-product clarity alongside Revolut Business and Cursor.

### Honest limits (keep current)

- Lint scans `.html .htm .css .scss .jsx .tsx .js .ts .vue .svelte`; no `.swift`, `.kt`, `.dart`; `check.mjs` has no framework runtime fixture or native flow gate; Tailwind v4 is plain multi-file file/flow verified only.
- `palette.py` emits CSS/JSON + Tailwind v4 bridge only; no React/Vue theme object, Compose/SwiftUI/Flutter emitters yet.
- `design_board.py` is a local JSON/board editor, not a freeform drag/layer canvas; it does not fetch references or call image-generation APIs; `art generate` stores a prompt and falls back to deterministic scenes.
- Halo gate counts explicit marketing CTA classes; custom unclassed buttons need the contract; competing badges/chips/dots/nav are reported for manual judgement only.
- `check.mjs --flows` currently covers Lexi/form-dialog and board/site fixtures, not every surface; hover/drag/upload/iframe/shadow DOM/native flows unsupported.
- Tablet 768px is optional/manual; fast gate remains 1440×900 + 390×844. `scaffold.py` has no locked-DS token input yet.
- No independent benchmark, user study, competitor matrix or arm-blinded comparison proves comparative quality; the recorded 2-reviewer check covers 3 anonymized outputs and is not arm-blinded. Audit failures above remain open until fixed and re-audited.
- Premium psychology gates come from a creator explainer, Lindgaard et al. 2006 visual-appeal ratings and borrowed halo/peak-end literature; no website conversion/retention evidence exists; "no per-section scroll reveals" conflicts with the landing motion guidance (use one purpose-built signature reveal, not an automatic fade on every section).
- Geometry/radius and app-home gates are single-page heuristics; hidden states need `--states`; return/payoff/peak-end fields are enforced for habit/social/combined only; no automated peak-end flow gate yet.
- Native fidelity, accessibility/performance audit failures and 5× cost/speed claims remain unproven; see `docs/accessibility-audit.md`, `docs/perf.md`, `docs/design-eval.md`.

## Skill scope

`product-ui` is installed (item 2, done 2026-12-22, from the user's design-skill draft; revision 2 closed the Figma/motion/brand/sticky/rhythm gaps on 2026-12-27). `browser-verify`, `contribute` and `security-review` shipped in beta.1; no new skill for web app planning, CI-fix, PR response, git conventions, host distribution or web checklists; those extend `workplace`, `loop`, `code-review` and `verify` or generated repo-local content.

Covered by existing skills and not repeated as todos: `in-your-own-words`, `swarm`, `create-verification-skill`, `blast-radius`, `no-prose` (folded into `retro`), 24 principles (`principles`), Anthropic Skills authoring/validation, Agent Browser capture (`browser-verify`), Puppeteer performance traces (verify ladder + item 10 performance checklist), Nx boundary imports (`verify` guardrails + item 22 architecture audit), Aider CLI (host-specific; portable kit keeps no CLI dependency), merge approval gate (loop/ship).

## Keep

- Feature addition stays the primary path.
- Checks beat prose; a repeated mistake becomes the strongest gate that prevents it: architecture, type, lint, test, hook, then docs.
- State lives in `docs/`, never in chat; an active loop's spec, log and scratch are local-only and deleted after an explicit good before the PR, while code, tests and `docs/evidence/<slug>/` commit.
- The human signs product decisions and `one-way` changes and samples merged history.
- Items without a Release tag (universal, upstream, post) are unscheduled until the user decides what gets built and promotes them.
