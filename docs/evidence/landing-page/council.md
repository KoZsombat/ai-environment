# Council (simulated)

## Artifact and question

Artifact: the single-file landing page at `website/index.html` with `website/logo.svg`, `website/assets/hero-field.svg`, `website/STYLE.md`, `docs/product-marketing.md`, and the committed proof under `docs/evidence/landing-page/` on branch `spec/program-all`.
Question: does the finished artifact hold up as a public landing page for ai-environment, before it is merged into PR 71? Scope: first-viewport understanding, install path, maintainability, accessibility, and cost of the visual treatment. This panel does not replace the two-axis diff review; it critiques the artifact as a whole.

## Seated critics

- **First-time user** — first run with no prior context — seated to test whether a developer can understand the kit and start without reading the source first.
- **Maintainer/operator** — day-two operation and repair — seated because the page is a static repo artifact that must stay in sync with facts, tokens and tests.
- **Accessibility critic** — keyboard, screen reader, contrast, motion — seated because the page makes visual and interactive claims (theme toggle, copy command, responsive proof).
- **Cost/performance critic (dissenter)** — tokens, latency, resource use, spend — seated as the designated dissenter against the emerging mostly-positive recommendation; asks whether the vector field and proof-heavy treatment earn their weight without conversion measurement.

## Takes

### First-time user

- [FACT] The first viewport names the product, says what it is, gives one headline, one lead and two actions; `website/index.html:312-326` shows the hero copy and actions and `website/index.html:330-333` shows the trust row.
- [FACT] Before this review, the install block showed `sh install.sh ~/.omp/agent/skills` (`website/index.html:468`) with only "Plain folders, no symlinks, no network" beside it; a visitor who arrived from a share link without the repo checkout could not tell where `install.sh` runs from.
- [FACT] The artifact now says "Run from a checkout of the repo." in `website/index.html:470`, and the quickstart/README links are present at `website/index.html:323` and `website/index.html:473-475`.
- [INFERENCE] With that context sentence, a visitor can choose Install or Quickstart without reading source.
- **Falsifier:** wrong if a fresh developer still cannot say where to run the install command after five seconds with the page alone.
- **Bottom line:** the path is clear after the checkout-context fix; no further first-run change required.

### Maintainer/operator

- [FACT] The page is one HTML file with inline CSS/JS and two local SVG assets; there is no build step or backend to operate (`website/index.html:1-11`; `website/assets/hero-field.svg`; `website/logo.svg`).
- [FACT] Token provenance was implicit before this review; the token block now carries `website/index.html:12` pointing at `skills/product-ui/scripts/palette.py` and `website/STYLE.md`.
- [FACT] `tests/landing-page-test.sh` is wired into `verify.sh:8`, checks the sourced facts, local assets, `plan_check.py --new`, `design_lint.py`, committed 1440/390 dark and light render proof, and runs the live render check when bun and Chrome exist.
- [FACT] `sh verify.sh` and `sh tests/landing-page-test.sh` both exited 0 after the style-lock normalization; the latest outputs are recorded under `docs/evidence/landing-page/`.
- [INFERENCE] A maintainer who updates a README fact must also update the matching page assertion in `tests/landing-page-test.sh` and regenerate render evidence; the test is the guard against silent drift.
- **Falsifier:** wrong if a README fact changes while `sh tests/landing-page-test.sh` still passes with a stale page claim.
- **Bottom line:** maintainable for a single-file artifact; the provenance comment and evidence tests close the two obvious drift holes.

### Accessibility critic

- [FACT] Dark and light `check.mjs` runs both report `desktop 1440x900 ...: ok` and `mobile 390x844 ...: ok` with zero failures (`docs/evidence/landing-page/render.txt`, `docs/evidence/landing-page/render-light.txt`), including small-target, overflow, divider, radius and text-size checks.
- [FACT] `website/index.html:85` defines `:focus-visible` with a 2px outline and 4px offset; `website/index.html:283-286` provides `prefers-reduced-motion`; the skip link targets `#main` (`website/index.html:290-291`); the theme button has constant visible text "Light mode" and only `aria-pressed` changes (`website/index.html:302`, `website/index.html:502-505`).
- [FACT] The browser interaction proof shows desktop width 1440 with document width 1440, mobile viewport 390 with document width 390, loaded local images, `console errors: []`, theme toggle reaching light with `aria-pressed=true`, and copy status `Copied` (`docs/evidence/landing-page/interactions.txt`).
- [FACT] The footer note now uses `--text-muted` instead of `--text-faint` (`website/index.html:253`), avoiding the 12px low-contrast token; the hero copy has a readability scrim in the local SVG (`website/assets/hero-field.svg:59-60`).
- [INFERENCE] The automated checks cover contrast tokens, keyboard focus CSS, reduced motion, target sizes and responsive reflow; a screen-reader run would still be useful for full announcement proof.
- **Falsifier:** wrong if a screen-reader user cannot determine the theme toggle state or cannot activate the copy button; the `aria-pressed` pattern and live status are the concrete claims to test.
- **Bottom line:** no blocking accessibility finding in the checked paths; manual screen-reader pass remains an explicit gap below.

### Cost/performance critic (dissenter)

- [FACT] The page ships zero remote assets and zero web-font requests; the hero backdrop is a 4.5KB local SVG and the logos are local SVGs; the evidence PNGs (≈900KB total) live under `docs/evidence/`, not in the page's network path (`docs/evidence/landing-page/ui-check/` sizes; `website/index.html:10`, `website/index.html:308-311`).
- [FACT] The page adds no analytics or conversion event; the landing-page spec explicitly lists analytics as a non-goal and the marketing evidence already records the conversion action as install plus `sh verify.sh` (`docs/product-marketing.md:60-64`; `docs/specs/landing-page.md` non-goals).
- [OPINION] The dissent is that a proof-heavy, vector-field page with no measurement cannot tell whether the craft pays for itself; the logical case is strong, but without click/install data the team cannot separate "the page looked credible" from "the page converted".
- [INFERENCE] Adding a tracker now would break the offline/no-tracking constraint and add privacy cost for an unproven channel; the honest move is to keep the page weight-light and decide measurement when a real host exists.
- **Falsifier:** wrong if real traffic shows the vector/evidence sections are ignored while the install link still converts; revisit only when a host or analytics decision exists.
- **Bottom line:** the artifact is cheap in bytes and dependencies; the only unresolved cost is unmeasured conversion, which stays contested by design.

## Disagreement map

1. **Conversion measurement vs no-tracker artifact** — First-time user and Accessibility value the local static page; Cost/performance says a landing page without any conversion event cannot prove its own ROI. The trade-off is privacy/offline simplicity vs learning. What would settle it: a future hosted page with an approved, privacy-conscious install-link event or a manual traffic check; not this PR.
2. **Visual atmosphere vs explanation density** — Maintainer/Accessibility accept the local vector field as cheap craft, while the dissenter warns that craft can mask weak sales proof; the page keeps the field behind a readability scrim and puts sourced numbers in a table rather than cards. What would settle it: a five-second comprehension test and an install-link click comparison against a plainer README-style page.

Where they align: the install command must name its checkout context; token provenance and render evidence must stay in the repo; no fake social proof or remote assets; the theme toggle must expose one coherent accessible state.

## Challenge round

1. **"Is the benchmark table too much for a first-time visitor?"** — [FACT] `website/index.html:419-453` labels the source date, the one-model directional limit and both arms' acceptance; [INFERENCE] a technical buyer who doubts "41 skills" can verify the number from the table, while the loop section above carries the plain-language path. Wrong if a five-second reader cannot state the product before reaching the table.
2. **"Should the landing page be linked from README or deployed?"** — [FACT] the spec's non-goals exclude deploy, hosting, GitHub Pages and CMS; the page is a repo artifact on PR 71. [OPINION] adding a README link can happen after merge if the team wants a public entry point; it is not required for this artifact's proof.

## Chair synthesis

The artifact holds up after two accepted low-cost fixes: the install context sentence and the token provenance comment. Accessibility and responsive proof are green in both themes; the maintainer path is a single file plus deterministic tests; no fabricated proof appears. The measurement gap is real but explicitly contested and stays outside this PR because analytics is a non-goal.

- **Do:** keep the current page, parsed light/dark render evidence and landing test; add no analytics, no remote dependency and no new section before merge.
- **Tripwire:** if a future copy edit adds a customer count, "trusted by", rating, guarantee or urgency phrase, or changes a README number without updating the test, stop and re-run the landing test plus this council. Signal: a new `FAKE_STAT`/proof value on the page without `data-source`, or a `tests/landing-page-test.sh` mismatch.
- **Next owner/check:** main loop thread owns final PR proof; `sh tests/landing-page-test.sh` and `sh verify.sh` are the confirming checks; a hosted page or analytics decision is a separate human call after merge.

## Revision 2 council (2026-12-28)

User review found the first page boring, static, generic-mark, non-sticky and inconsistent in padding, with Markdown download links and a repeated hero logo. Accepted changes:
- **Design quality / personality:** committed lime loop band, warm proof band and cobalt install band; large lime-blocked "real loop" headline; vivid local vector hero; slow orbit rings; consistent 18px radius, equal section top/bottom padding and aligned labels/captions.
- **Logo:** new loop-burst mark (lime squircle, ink loop arrow, cobalt core, coral spark) passes `brand_check.py`; shown only in sticky header and footer; hero has no repeat mark.
- **Motion / shell:** sticky header in flow with `data-stuck` hairline/shadow, full-page anchors offset; hero rise/stagger, scroll reveals, hover/press/copy feedback and reduced-motion static; `landing-flow.json` verifies motion and reduced motion.
- **In-page data:** no `.md` hrefs; quickstart, 41-skill searchable catalog, install contract and proof ledger live in the page; `quality/markdown-download` lint gate and landing tests enforce it.
- **Coherence:** the header stays clear of the hero (measured header bottom 73 == hero top 73 at 1440x900) and the dark hero field remains readable in both themes; all accepted items are implemented in revision 2. Still contested/non-goal: hosting/analytics and real-device accessibility testing.

## Revisions 3-4 council (2026-12-28)

- **Dark-only:** removed the light token block, meta `dark light`, theme toggle, theme JS, `?theme=light` switch, light screenshots and light render log. Landing lint `quality/unrequested-theme` rejects a dark-only page with an alternate theme/toggle/prefers-color-scheme; landing tests assert absence. Skill checklist/premium/verification state dark-only gets no second mode.
- **Professional restraint:** kept the hero the user likes; moved every other section to the dark ground or neutral tonal step (`--bg-subtle`/`--surface`), removed full-bleed lime/warm/cobalt bands, removed coloured top/left borders, coloured step circles and pill labels. Colour remains on hero field/highlight/primary CTA/logo and small data accents (ratio values/copy status). `quality/accent-stripe` rejects coloured stripes; tests verify no band tokens and no thick border stripes.
- **No decorative divider lines:** removed section/table/row horizontal rules and borders; grouping uses spacing and tonal surfaces; footer/table/code/prompt blocks use surface steps without lines. Skill guidance now says skip decorative horizontal rules/double dividers and doesn't rely on lint to judge adjacency aesthetics.
- **GitHub-star conversion goal:** the question gate now explicitly asks the site's primary conversion action; `STYLE.md` records `Conversion goal:` and `plan_check.py --new` fails without it. Hero primary CTA is "Star on GitHub" linking the real repo; install/quickstart stay secondary. No invented star counts.
- **Verification:** browser probe shows primaryText "Star on GitHub", primaryHref real GitHub URL, themeToggle false, lightCss false, accentStripes 0, mdLinks 0, header in flow (72 == 72), filters/search/copy working, console errors []; flow passes motion/reduced-motion/filter; dark 1440x900 and 390x844 pass. Light evidence removed.

## Unverified

- I did not run a screen reader (VoiceOver/NVDA) or a full manual keyboard traversal because the environment exposes browser automation, not assistive technology; CSS/semantics and `check.mjs` are the evidence used instead.
- I did not measure install-link conversion or traffic because the artifact has no analytics and no host by design.
- I did not test real iOS/Android devices; responsive proof is Chromium 1440x900 and 390x844 with emulated mobile metrics.
