# Design-system loop

One versioned loop from style answers to every page. The design system is one static sheet plus a version log; pages are built from its locked tokens and rules; page feedback feeds back into the sheet before the other pages exist.

Companion references: `references/feedback-loop.md` (numbered ledger, snapshots, local vs global promotion), `references/multi-page.md` (inventory, locked-DS rollout, optional tablet width, cross-project reuse).

## 1. Loop at a glance

```
style + tokens (STYLE.md, palette.py)
  -> design-system/v1.html (+ design-system.json)
  -> landing v1
  -> feedback.md (numbered F1..Fn)
  -> landing v2
  -> DS v2 (promote accepted DS feedback, hero/type choice, rules)
  -> DS v3 (after the next landing iteration, if tokens/rules move again)
  -> landing accepted + DS locked
  -> PAGES.md inventory -> remaining pages built from locked DS -> verify each
```

Feedback is never applied directly to the sheet without a version: every sheet change bumps the version, adds a changelog row in the sheet, and adds a matching row in `STYLE.md` under `## Version log`. Keep the previous sheet HTML and spec on disk (see snapshots below).

## 2. Design-system artifact

`scripts/design_system.py` (stdlib only, reuses `palette.py`) compiles one compact JSON spec into one readable, script-free `design-system.html`:

```bash
python3 scripts/design_system.py --schema > design-system.json   # starter spec
python3 scripts/design_system.py design-system.json --out design-system/v1.html
python3 scripts/design_lint.py design-system/v1.html             # 0 failures, 0 warnings
bun scripts/check.mjs design-system/v1.html --scheme light --out /tmp/ds-check
```

The sheet contains: palette tokens for light and dark with a contrast table; font specimens and the type scale; spacing and radii; component state examples (button, input, badge, link, disclosure: default, hover, press, focus, disabled, loading, error, success); motion tokens with a reduced-motion sample; hero-family and typography variants with the chosen one marked; Rules, Feels, Swaps, Avoid; version, changelog and a next-version slot.

Spec keys (see `--schema` for a runnable starter):

| Key | Notes |
|---|---|
| `brand`, `main` | Required. `main` is the user's hex; palette tokens are derived by `palette.py`. |
| `version`, `status`, `lang`, `glyph`, `mode`, `density` | `v1`; `draft` or `locked`; BCP47 lang; favicon glyph; `light`, `dark` or `system`; `compact`, `comfortable` or `large`. |
| `fonts` | `{ "ui": "...", "mono": "..." }`, a single family, or a stack. No remote fonts. |
| `uiSizes`, `displaySizes`, `weights` | At most 5 UI sizes, 3 display sizes, 3 weights; every size at least 12px. Defaults follow density (comfortable: 12/14/16/20/24 + 32/48/64). |
| `spacing`, `radii` | Same scales as the style lock; at most 4 radii (`control`, `panel`, `pill` roles are aliased when names differ). |
| `components` | Subset of `button`, `input`, `badge`, `link`, `disclosure`. |
| `motion` | `fast`, `base`, `ease`. |
| `copy` | `summary`, `headline`, `sample`, `mono` in the site's real words. |
| `signature`, `rules`, `feels`, `swaps`, `avoid` | From `STYLE.md`. `swaps` entries are `{ "from", "to" }` or strings. |
| `heroVariants`, `chosenHero` | `[{ "id", "family", "headline", "note" }]`; family is one of split, product-first, centered, editorial, instrument, catalog-index. |
| `typeVariants`, `chosenType` | `[{ "id", "label", "sample", "font": "ui" or "mono", "weight", "size", "note" }]`. |
| `changelog` | `[{ "version", "date", "note", "feedback": ["F2"] }]`; the last slot in the sheet is where the next row goes. |

The sheet is a specification, not a page template: never copy its layout into a site page. Its CSS follows the house floor (one `h1`, `main`, favicon, focus-visible, reduced-motion, no raw hex outside token blocks, no gradients, no uppercase CSS) and the generated HTML must pass `design_lint.py` with 0 failures and 0 warnings. Keep rule wording free of lint triggers (emoji, middle-dot separators, the uppercase keyword; write "all caps"). `--version` overrides the version label; `--out` writes the file (or stdout by default).

## 3. Version and snapshot convention

- DS versions: `design-system/v1.html`, `v2.html`, ... with the spec that produced each as `design-system/v1.json`, `v2.json`, ...; `design-system.json` is the current working spec.
- Page iterations: `revisions/<page>-v1.html` (compiled snapshot) and, for compiled pages, `revisions/<page>-v1.json` (its spec) before any feedback edit. Landing and pages keep lower versions on disk for comparison.
- Each bump gets one row in the sheet changelog (with feedback IDs) and one row in `STYLE.md`:

```markdown
## Version log
- DS v1 (2026-12-17): initial sheet design-system/v1.html; palette.py tokens, fonts, radii, rules.
- Landing v1 (2026-12-17): index.html from DS v1; baseline design_lint + check PNGs.
- Landing v2 (2026-12-18): F1, F3 resolved (local); F2 hero B chosen.
- DS v2 (2026-12-18): hero family editorial locked (F2); F4 rule promoted; sheet rechecked.
- DS v2 locked (2026-12-18): landing accepted; PAGES.md opened for remaining routes.
```

- Revert: restore the snapshot file as the live page (or recompile the versioned spec), append a line to `feedback.md` and the version log ("reverted landing v2 to v1; reason"), and keep the rejected revision files. A DS revert is a migration: recompile/recheck every page built from the reverted sheet.

## 4. Landing v1, feedback, landing v2, DS v2/v3

1. Build landing v1 from DS v1: tokens and rules from the sheet, a new composition per the brief, never a reused skeleton. Verify with `design_lint.py`, `check.mjs`, and view the 1440 and 390 PNGs. Write `feedback.md` (template in `references/feedback-loop.md`).
2. Resolve feedback into landing v2 in numbered order with the smallest diff. Classify each item `local` (this page only) or `DS` (shared token, component, rule, or chosen hero/type variant). Snapshot landing v1 first.
3. Promote DS items into DS v2: update `design-system.json`, compile `design-system/v2.html`, record feedback IDs and the version log row. Hero and typography selections (`chosenHero`, `chosenType`) and any rule that future pages must follow go here, not in page comments.
4. After the next landing iteration, bump again to DS v3 if tokens or rules moved. Two fixes of the same kind on a second page (or the second time on one page) is a promotion trigger; repeated hand edits are not allowed to stay local.
5. Local vs global rule: a local tweak is a one-off CSS/HTML change with `design-allow: rule-id reason` when it waives a lint rule; the same tweak seen twice, or a change affecting more than one page, becomes a token/component/rule in DS vN, then every page is swept and rechecked. Token changes are migrations: touch every occurrence and recheck contrast with `palette.py`.
6. Snapshot, verify, then report: `design_lint.py <pages> --baseline baseline.json` must show zero new failures; `check.mjs` must be ok/ok; the PNGs must be viewed. At most one edit pass, then re-run.

## 5. Lock, multi-page gate, cross-project use

- Lock when landing v2 (or its revision) is accepted and DS items are promoted: set `"status": "locked"` in `design-system.json`, compile the locked version, add the log row. Untested future pages do not exist yet; do not start them at DS v1.
- Only after lock, write `PAGES.md` (route, job, real content source, states, DS version, status) and build the remaining pages one by one from the locked tokens and components. Every page stays bespoke: new composition per subject, at least three distinct layouts on a marketing page, no repeated skeleton or page template. Run the full verification per page; tablet width is an optional check (below).
- Tablet: the fast `check.mjs` path stays 1440x900 + true 390x844. When the brief targets tablet or a layout has a 768-dependent breakpoint, add a `shot.py --widths 768` check when Playwright is installed (or a browser check at 768x1024) and record it. Do not add ad-hoc sweeps; one tablet view is enough to confirm no overflow or clipped controls.
- Cross-project reuse: reuse values, rules and components only: palette main and derived tokens, type scale/weights/radii/spacing/motion, the Rules/Feels/Swaps/Avoid wording, and accessible component patterns. Never reuse a site template, page skeleton, hero composition, section order, signature move, copy, logos or assets. A new project runs the question gate, own-world gate and a new composition plan with its own signature move; it may start from a previous DS sheet's values with a new `STYLE.md`.
- Parallel style candidates (optional): `styles/<candidate>/STYLE.md` + `design-system/v1.html` per candidate; compare, pick one, archive the rest. Same rule: values and rules, never layouts.

## 6. What this requires from the repo

`design_system.py` is the only new script for the loop; it needs Python stdlib and the existing `palette.py`. `design_lint.py` and `check.mjs` verify the sheet and pages. `scaffold.py` still derives tokens from the spec `main`; until it accepts `--style/--tokens`, pages authored in the locked system use the shared token file (or a compiled page's token block is checked against the locked DS before edits). `STYLE.md` gains a `## Version log` section (the template is unchanged; add the section per project).

## 7. Agent handoff contract (real product builds)

When an agent or designer ships code into a real product beyond the verified single-file scope, the design system must be consumed as files, not only read as a sheet:

- **Component registry:** exported primitives/components with props, sizes, variants, every state (default, hover, press, focus, disabled, loading, empty, error, success), accessible name/role notes, and the token keys they use.
- **Token source of truth:** one machine-readable token file (colour for every mode, type roles, spacing, radii, motion, elevation, z-index) plus the generator command; never two hand-maintained token files.
- **State matrix and real-data fixtures:** loading skeletons shaped like content, empty, error with cause and next step + retry, offline banner with local-only scope, permission and quota states with exact counts and dates; fixtures use real-shaped data, not lorem.
- **PR and CI path:** an agent can generate a screen from the registry and fixtures, run the repo's lint, typecheck, render and accessibility checks, and open a PR; a human reviewer is named on the merge. Designers on this path ship production code, not just specs.
- **What stays human:** choosing what to build, saying no to prototypes, the signature move and the one-off bold moment that deliberately breaks the registry; every such break carries a `design-allow` note and is reviewed.
- Verify with the repo's own gates; until framework-specific checks exist, single-file HTML remains the only verified surface and the report says so.
