# Product-ui backlog

Detailed open work for `skills/product-ui`. Summarized and linked from [`TODO.md`](../TODO.md). Last reviewed: 2026-12-28.

Goal: one brief + one stack declaration produces working UI in that stack with the same tokens, style gate, design floor and honest verification. Verified end to end in this repo: single-file HTML/CSS/JS, the Tailwind v4 plain multi-file fixture, and the design-board pipeline. Existing React/Next/Astro/Svelte/Vue projects get edit routing plus their own checks and `check.mjs --url`; Tailwind v3, Vue/Svelte runtimes, React Native, Jetpack Compose, SwiftUI and Flutter stay guidance-only until fixtures and evidence exist.

Verdict: strong style/verification skill for static HTML and Tailwind v4, not yet a proven universal/comparative best. Recent revisions closed skill-level gaps: Figma handoff phase, motion/sticky-header rules, brand-mark checker, conversion-goal plan gate, mode fidelity, colour restraint, numbered-label and external-link gates, and matching dev/tests/fixtures.

### Now / done (2026-12-28)

- [x] Product-ui gates landed with tests and negative fixtures: Figma handoff (`references/figma.md`, `scripts/figma_handoff.py`), motion/sticky (`references/motion.md`), brand mark (`references/brand-mark.md`, `scripts/brand_check.py`), landing lint gates (`sticky-header`, `landing-motion`, `markdown-download`, `unrequested-theme`, `accent-stripe`, `numbered-section-label`, `external-link-target`), conversion-goal `plan_check.py --new` requirement, and updated checklist/template/premium/build-guide docs.
- [x] Skill contract/docs/TODO/README/NOTICE updated; `dev/tests/product-ui-test.sh` proves the new phases and negative cases.

### Stack contract and parity (P0)

- [ ] Decide supported stacks and explicit non-goals in `references/stacks.md`: Web (Tailwind v3/v4, React/Next, Vue, Svelte) and Mobile (React Native/Expo, Jetpack Compose, SwiftUI, Flutter).
- [ ] One stack-profile section per stack: token mapping (CSS vars, Tailwind theme, TS theme, Compose MaterialTheme, SwiftUI Theme, Flutter ThemeData/ThemeExtension), output/file shape, component/state/routing conventions, focus/keyboard/a11y equivalents, reduced-motion API, icon set, font loading, exact verification command and local limits.
- [ ] `BUILD.md` output shape by stack; the single-file HTML rule applies only to static HTML. `SKILL.md` stack-first default (`HTML+CSS` only when unspecified) and no DOM/CSS-variable assumptions on native.
- [ ] Token emitter (`scripts/export_tokens.py` or `palette.py`) for Tailwind, TS/JS theme objects, Compose/SwiftUI/Flutter tokens; keep CSS + JSON in sync; `scripts/check_tokens.py` asserts identical main/accent/tone/semantic values and contrast thresholds.
- [ ] One type/spacing/radius scale mapped to iOS pt / Android dp/sp / Flutter logical px / RN dp supporting 200% font scaling.
- [ ] One minimal fixture per stack under `fixtures/stacks/<stack>/` (no `node_modules`/build output): token files, one real screen, one negative sample proving lint catches slop/raw colours/tiny text.
- [ ] Fresh prompt per stack; record pass/fail + screenshot paths in a repo-local `docs/stack-validation.md` once created; fix failures and repeat.
- [ ] Publish per-stack verification command in README/skill handout.

### Verification breadth (P0/P1)

- [ ] Confirm JSX/TSX/Vue/Svelte lint coverage: inline style objects (`fontSize`, `transition: 'all'`), Tailwind arbitrary values and default palette classes when project tokens exist; stack-aware lint profiles to avoid native false positives.
- [ ] Decide native lint scope (`.swift`, `.kt`, `.dart` or platform lint + manual checklist) and keep `--report`/`--baseline` working for non-HTML.
- [ ] Verify DOM-generic checks on real React/Vue/Svelte CSR fixtures via `check.mjs --url` (overflow, off-centre icons, tiny text, targets, unnamed controls); record in the stack-validation evidence.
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
- [ ] Re-run `design_lint.py` on all shipped exemplars after rule changes; regenerate previews/screenshots; keep this backlog synchronized with TODO and current state.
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
- Native fidelity, accessibility/performance audit failures and 5× cost/speed claims remain unproven; record audit evidence before claiming proof.

