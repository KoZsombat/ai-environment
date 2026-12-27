# Build and update — one path

Use this for both new work and an existing site. The only route split is by **surface**, not by profile:
- **Standard marketing/landing page** → compile from JSON with `scripts/scaffold.py` (default, ~0.04 s).
- **Existing site, app, dashboard, multi-screen flow, AI chat, or bespoke landing** → update/author against `SKILL.md` + the relevant references.

Open deep references only when the brief needs them or a check fails. Do not read validator script source to infer rules — run the validators and read output; skip repo docs (e.g. roadmap) unless the brief needs a concrete fact from them. Never read exemplar HTML to copy layout. Decorative artifacts or demo tiles on a marketing page can be static proof visuals; they do not need to be clickable or wired unless the brief asks or the artifact is the page's signature interactive moment. Build real interactions only for real product controls and flows. For a versioned design system, feedback ledger/snapshots/promotion, or multi-page rollout after lock, use `references/design-system-loop.md`, `references/feedback-loop.md`, `references/multi-page.md` and `scripts/design_system.py`.

## 1. Inputs and system

**New work** — ask once in one message if missing, then wait: subject/audience/one job, real facts (differentiator, one idea, visitor 5-second job), surface, main colour hex (or 2-3 labelled Proposed), style words in the user's words (3-5 adjectives, avoids, references + what they like), mode (light/dark/system), density. Never pick colour/style silently or offer a preset menu.
Product/app work also asks platform/stack, data shape/storage, accounts/sharing, offline/sync and the Retention stance (`none|habit|social|combined`, default `none`); a simple landing skips those product-only questions. New apps/flows ask the product decisions in the gate, not just visual taste.

**Existing site/app/design system** — don't run the new-design questionnaire over an existing system; only ask for decisions the code cannot answer.
```bash
python3 scripts/design_lint.py <paths> --report baseline.json
python3 scripts/inspect_styles.py <page-or-url>
```
Read the token source + two nearest screens and **all copy including footer/about/metadata**. Run the Swap test (`premium.md` §8) and the claims audit. **Update or redesign?** Generic/slop (invented proof, placeholder/buzzword copy, fake chrome, no coherent token/type system, fails Swap test) or explicit redesign → **rebuild-from-facts**; **smallest-diff update** when the system holds and no concrete finding remains. Open-ended improve with no concrete target: audit first — generic/slop → rebuild; a designed system that holds → 1-3 concrete findings → numbered batch → stop.
- **Rebuild-from-facts:** mine the whole existing source/DOM for real facts with a source (`fact | source | where` in the `STYLE.md` facts inventory); carry the differentiator, one idea and the visitor's 5-second job; use only listed facts (no invented reviews/stats/awards); promote visitor-critical facts into the hero/first viewport, never bury footer facts; ask once for missing facts. Write a new composition plan; build bespoke with a fresh composition; keep routes/URLs, accessible names, real content contracts and user-owned assets; tell the user a wholesale rebuild is proposed.
- **Smallest-diff update:** record real tokens, type roles, radii, surface logic, motion, copy voice and what must not change in `STYLE.md` (≤25 lines; plain `design.md` sections fine); reuse existing components/tokens; fix the shared component/token, not one-screen special cases.
- **Claims audit (existing + rebuild):** list every stat, review, rating, logo and availability claim (`24/7`, `trusted by`, `50+ countries`); match each to a real source; unresolved → blocking question or `data-pending`/remove — never silently restyle a claim. `design_lint.py` honours `data-source`/`data-pending` and flags unsourced proof; record sourced facts in the `STYLE.md` facts inventory.
- **Open-ended improve (system holds):** audit → 1-3 concrete findings → numbered batch → stop (`references/feedback-loop.md` §3).
- **Existing-site design critique (not lint):** walk every screen against these checks; each is a pass or a failure with evidence:
  1. **Hierarchy:** one main thing per screen/viewport; removing the most prominent element changes the read.
  2. **Proximity and gap ratios:** within-group gaps are smaller than between-group gaps; section top gaps do not exceed inner group gaps.
  3. **Measure:** body text stays within ≤6 grid columns / 65-75ch (hard cap 80ch; `check.mjs` flags estimated >85ch/line as tolerance).
  4. **Colour vs category mood:** the palette fits the category and mood; soften or shift while respecting a fixed brand colour (`palette.py --tonal`).
  5. **Image use and cohesion:** real subject at real scale, one grade, no arbitrary crops or mixed stock looks.
  6. **Affordance visibility:** links and buttons read clickable without instructions, with a non-colour cue and ≥3:1 contrast.
  7. **One coherent style across all sections:** type roles, radii, spacing and surface logic match.
  8. **Footer present:** real contact/identity/legal facts, not a dead strip.
- **Verdict rule:** ≥2 critique failures, OR technically fine but coherent-and-generic / bland / wrong for the category → propose **rebuild-from-facts**. 1 failure → **smallest-diff update** fixing it. Only with 0 critique failures does the open-ended 1-3 findings cap apply.

## 2. Plan and tokens

Write a 6-line composition plan in `STYLE.md` before markup: hero family, argument order from the brief's real objects and listed facts inventory (carry the differentiator and one idea; copy uses only listed facts, no invented reviews/stats/awards), section rhythm (≥3 distinct layouts, never repeated 3-card grids), shell/nav/footer + fold, one signature move, and one content object → layout line (a real quote, value, number or attribute used as a layout element, not only a card). State the visitor's 5-second job (what they must see/do in the first viewport on the real facts) and promote visitor-critical facts into the hero, never only in the footer. Compare with the last page built here; if ≥3 choices match, change ≥2.
**Content object:** at least one real quote, value, number or attribute from the facts inventory becomes a layout element — a heading, a band, an arrangement around a product image — not only a card. If every fact ends up inside the same card/grid module, the plan is a template.

New/unowned colour: `python3 scripts/palette.py --main "#HEX"`. One token file; components use variables (`--main`, derived golden-angle `--accent` used with real visual area on atmosphere/surface/product layers, never as a second CTA; contrast-checked light/dark). At most four radii, three weights, five UI sizes + ≤3 display sizes. No raw hex in components.

## 3. Build

### Standard landing — compiled full build (latest A/B: ~19× faster than hand-written HTML; ~2.9× faster and 2.2× less model I/O than the previous compiled path)

```bash
python3 scripts/scaffold.py --schema     # compact schema + all section/panel/request keys
# write compact page.json: only your copy/data; omit optional keys (request defaults fill themselves)
python3 scripts/scaffold.py page.json --out page.html --style-out STYLE.md --verify --verify-out /tmp/ui-check
```
`scaffold.py` compiles the full page: palette tokens + contrast-checked light/dark, 4 hero families, 6 section types, schedule rows + selectable day chart + working request→Confirm console (or tabs panel), animated FAQ open/close, CTA validation, focus rings, 44px targets, keyboard arrows, reduced-motion, landmarks, skip link, glyph favicon, responsive mobile composition. `--verify` runs `design_lint.py`, `check.mjs` and `plan_check.py` and prints the two PNG paths. Existing `STYLE.md` mode: `--style-out` keeps an existing `STYLE.md` instead of overwriting it and validates it in default mode; `--verify` refuses a gate-less spec (`style.subject/audience/job/adjectives` required). View both PNGs, fix copy/data in `page.json`, recompile. Hand-edit CSS only for a one-off detail, keep tokens/classes and document with `design-allow`.

### Existing site update

Audit first (`design_lint --report`, `inspect_styles`, all copy incl. footer/about, Swap test, claims audit, and the §1 existing-site design critique checklist with its verdict rule), then pick smallest-diff update, rebuild-from-facts, or the open-ended findings batch per §1 (rebuild keeps routes/URLs, accessible names, content contracts, user assets and builds a fresh bespoke composition; open-ended improve with no concrete target: audit, 1-3 findings → numbered batch → stop). Same verification: baseline → `design_lint --baseline baseline.json` zero new failures + `check.mjs`. New pages inside an existing system follow the compiled route but match the adopted tokens/components.

### Bespoke/non-landing surfaces (hand-written)

Read `SKILL.md` and only the needed references (`details.md`, `premium.md`, `surfaces.md`, `mobile.md`, `components.md`, `styles.md`, `production.md`, `landing-references.md`, `ai-startups.md`). Apps and multi-screen flows run the throwaway clickable prototype route first (`SKILL.md` step 2c; `BUILD.md` §3; `surfaces.md` §13) and record accepted changes + open items in `STYLE.md`. Write the complete self-contained page/app once; no placeholder skeleton or iterative section building.

Hard floor (never bends): semantic landmarks, one `h1`, lang, title, meta, real favicon; inline CSS/JS, no remote images/framework CDNs; real content/data marked illustrative, no invented stats/logos/testimonials/urgency, unsourced claims (match every claim to a source; `data-source`/`data-pending` honoured); every state (default/hover/press/focus/disabled/loading/empty/error/success), real `<button>`/`<dialog>`/`<details>`, keyboard operable, visible focus, `prefers-reduced-motion`; mobile is its own composition at ≤760px (not squeezed desktop), 44px targets, no horizontal overflow, one scroll direction per section, no double-nested cards; stable frames for swapping states, FAQ/disclosures animate open+close; no `transition:all`, hover scale, loops, gradient text, tilted screenshot collages, fake chrome, raw fake-terminal hero, pill-eyebrow/sunburst, repeated 3-card grids or purple/cyan blobs; select `appearance:none` + positioned chevron inset 14px + `padding-right:40px` (`check.mjs` fails padding-right <40px or chevron inset <14px); SVG chart markers inside viewBox and never under `preserveAspectRatio="none"`; stacked controls ≥12-16px gaps; 3-7 word sentence-case headline, verb-first 1-3 word buttons, no banned filler (`seamless`, `supercharge`, `unleash`, `elevate`, `effortless`, etc.).

## 4. Verify and report

Both checks must pass, then view the two PNGs (1440×900 and true 390×844): no overflow, clipping, empty fold, unreadable contrast, broken layout or missing interaction. At most one edit pass, then re-run and view changed width if needed. Stop — no ad-hoc browser sweeps. Vague "make it better" with no concrete defect: audit first and stop if no floor failure or concrete request remains; findings → numbered rows; never reverse a done/rejected/promoted/reverted target without explicit user reason (cite prior row/version); one-line what-changed+why in the `STYLE.md` version log even locally; keep snapshot/revert (`references/feedback-loop.md` §3). `check.mjs` `second-wave?` is advisory (not a failure): cream/warm paper + serif + rust/terracotta + italic needs the brief's pin (or a recorded swap in `STYLE.md`).
- `python3 scripts/plan_check.py STYLE.md --new` (new work) exits 0 only when required sections and fields are filled: Product, Stack, 6-bullet Composition plan (incl. Content object), Tokens + Colour mode (golden-angle | tonal), Style lock, Retention stance (`none|habit|social|combined`), Decisions log with ≥1 filled row, Open decisions, Terms, Visual direction, Category conventions. Default mode checks the minimal headings.
- Existing sites: record the §1 existing-site design critique checklist pass/fail per item before choosing smallest-diff or rebuild; confirm the `premium.md` §6 category trust test conventions are present or replaced with a recorded reason in `STYLE.md`.
- `check.mjs` also reports the first-viewport halo (primary/secondary actions, badges, chips, dots and nav count) and fails more than one marketing primary action in the hero unless the brief has a documented `data-hero-waiver`; embedded product/demo shells (`[data-artifact]`, `.demo`, `.console`, app shells) are not counted as marketing CTAs. `design_lint.py` fails unknown/remote/missing local art assets (`quality/art-remote`, `quality/art-missing`) and missing focal/contrast contract on `data-art` backdrops (`quality/art-contract`); see `references/art-backdrops.md`.
- `check.mjs --states` when the page has hidden `[data-state-panel]` panels (iterates each at desktop + mobile); long-paragraph measure and `<p><br>` manual-break checks run in the default pass.
- `check.mjs --url http://127.0.0.1:3000/path [--wait-for selector]` for dev-server / CSR pages (preflight reachability, readyState + network settle + fonts, HMR noise filtered; start the project dev server first, then view both PNGs and run `design_lint.py`).
- `check.mjs --flows flow.json` (repeatable; e.g. `bun scripts/check.mjs <file|--url url> --scheme light --flows fixtures/flows/lexi.json`; fixtures in `fixtures/flows/`: `lexi.json`, `form-dialog.json` + `form-dialog.html`): runs opt-in click-through flows after the standard checks. Actions: goto, reload, click, fill, select, check, press, wait, expect, viewport, reducedMotion, sleep, expectNoConsoleErrors. Click verifies a visible element centre via hit-test (covered = fail) and rejects disabled targets; select uses the native setter plus input/change events; fill/check/press drive real inputs; assertions with text/value/attr/state need a visible target; uncaught exceptions and console errors fail the run automatically. Not supported: hover/mouseMoved, drag, file upload, iframe internals and shadow DOM.
- `design_lint.py` → 0 failures, 0 avoidable warnings (`--baseline` for updates)
- `check.mjs` → ok / ok (or `scaffold.py --verify` for compiled pages)
- Report: files written, composition plan summary, verification results, any honest gap.
