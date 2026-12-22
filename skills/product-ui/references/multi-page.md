# Multi-page rollout from a locked design system

Start this only when the landing page is accepted and promoted changes are in the design system (`"status": "locked"` in `design-system.json`, locked sheet at `design-system/vN.html`). Earlier pages are not a template: each page below is composed for its own job from the shared tokens, components and rules.

## 1. `PAGES.md` inventory (write before building)

One file at project root. Every real route, one row, before any markup:

```markdown
# Pages — <project>

Locked design system: DS v2 (design-system/v2.html). Landing: index.html (landing v2).

| Route | Job (one line) | Real content source | States / interactions | DS version | Status |
|---|---|---|---|---|---|
| /rolunk | Explain who builds and runs the systems | Company facts, team roles, dates since 1999 | static; footer form? | v2 | planned |
| /fejlesztes | Show backend, data and frontend stack | Service descriptions, Java/Spring, Oracle/PostgreSQL | accordion details | v2 | planned |
| /devops-infrastruktura | Prove operations coverage | 96 690+ standby hours, 500+ projects, 7x24 | static proof rows | v2 | planned |
| /oktatas | List courses and certification path | Oracle Education Center since 2015, course catalog | catalog filter/list | v2 | planned |
| /kapcsolat | Open a first conversation | Office address, phone, email, contact form | form: default, error, success | v2 | planned |
```

Rules for the inventory:
- Derive routes from the real navigation and brief, not from a guessed sitemap; include legal/utility routes only if they exist. Every row names a real content source (facts already in the repo or on the live site); if content is missing, mark it and ask once before building.
- `Job` is the one thing the page must do; `States` lists only states that page actually has (forms, filters, empty/error, disclosure, auth). Static pages say "static".
- `DS version` records which locked sheet the page was built from; `Status` moves `planned` -> `built` -> `verified`. This table is the sweep base: when DS bumps to vN+1, every row below the locked version gets recompiled/rechecked and updated.
- The landing is already verified; don't rebuild it per page. New page needs not imply new tokens.

## 2. Build from the locked DS, each page bespoke

- Tokens: copy the locked token block from the DS sheet/shared token file (palette.py output for the project's `main`); use variables, never raw hex. Do not invent a second accent, font, radius family or button style for one page.
- Components: reuse the DS component state definitions (button, input, badge, link, disclosure) and the shared shell chosen in `STYLE.md` (header, nav, footer, theme toggle if the project has one). Layout and content objects are new for every page.
- Composition: each page gets its own plan before markup: hero family chosen for its job (product-first / split / centered / editorial / instrument / catalog-index), argument order from its real content, at least three distinct section layouts on a marketing page, shell decisions, and where the fold lands. Compare with the landing and the last page in `PAGES.md`: if three or more choices match, change at least two. Never repeat a 3-card grid or duplicate the landing's hero skeleton.
- Shared rules from DS: Rules, Feels, Swaps, Avoid apply to every page; chosen hero/type variants are where the system requires them, not a licence to clone the landing layout. Copy comes from the page's real content; no placeholder claims, invented stats, fake logos/testimonials.
- Compiled pages: `scaffold.py` derives tokens from the spec `main` via `palette.py`; for a locked system whose values differ, author against the shared token file, or compile then verify the token block matches the locked DS before edits (no silent re-derivation). Bespoke sites use their own build script or shared tokens. (Until `scaffold.py` accepts a locked style/token input, this manual token check is the bridge.)
- New page in an existing system: match the adopted tokens/components; the smallest change wins; no new accent, font, radius or primary-button style.

## 3. Responsive rollout

- Every page is verified at desktop 1440x900 and true phone 390x844 (`check.mjs`), and composed for phone as its own layout at <=760px, not a squeezed desktop. Touch targets at least 44px; one scroll direction per section; no horizontal overflow.
- Tablet 768px: the fast path is 1440 + 390; when the brief targets tablet, a page has a 768-dependent grid, or a table/catalog breaks between phone and desktop, add one tablet check: `python3 scripts/shot.py <page> --widths 768` (Playwright available) or a browser screenshot at 768x1024, then view it. Confirm no overflow, clipped controls or an empty band. Record the tablet check in the row's resolution; do not add a sweep of every width.
- Other widths (320, 1440) belong to the optional deep pass (`shot.py --widths 320 390 768 1440`) when a brief asks or a check fails; don't run them by habit.

## 4. Verify each page

```bash
python3 scripts/design_lint.py <page.html> [--baseline baseline.json]   # 0 failures, 0 avoidable warnings
bun scripts/check.mjs <page.html> --scheme light --out check-<page>     # desktop + mobile ok/ok
# compiled: python3 scripts/scaffold.py page.json --out page.html --verify --verify-out check-<page>
```

Then view both PNGs. Check: no overflow/clipping, filled first viewport on 1440 and 390, readable contrast (tokens carry AA), focus-visible and keyboard operation, reduced-motion path, real landmark structure (one `h1`, `main`, lang, title, favicon), every interactive control named, states for the controls that exist on that page. Update `PAGES.md` status to `verified` and DS version. If a shared token/component fails on a new page, treat it as DS feedback (bump DS version, sweep) rather than a local exception; local one-off fixes stay local until they repeat (see `references/feedback-loop.md`).

After all rows are `verified`: run a cross-page consistency pass: same header/footer shell and tokens, repeated patterns (forms, limits, empty/error) use one pattern with exact data, no near-identical duplicate pages. Record any remaining gaps honestly.

## 5. Cross-project reuse: values and rules, never templates

Portable from one project to another:
- Palette values: the user-chosen main colour and `palette.py` light/dark tokens, contrast pairs and role mapping (main/accent/tone/semantic).
- Type scale, weights, spacing, radii, motion tokens and state definitions.
- Style rules: Rules, Feels, Swaps, Avoid wording and density/mode preferences; the `STYLE.md` values plus DS sheet as a reusable reference.
- Accessible component patterns and their states (real `button`/`dialog`/`details`, focus, reduced motion).

Never portable (must be new):
- Site templates, page skeletons, section order, hero composition, grid/layout CSS copied from another site, shell markup as a layout template.
- Signature move, copy, brand name/logo/glyph, imagery, invented data, testimonials, URLs.
- The DS sheet layout itself (it is a specification document, not a page template).

Each new project still runs the question gate and own-world gate (SKILL.md), writes its own `STYLE.md` with a new composition plan and a signature move not present in the category default or the previous site, and then runs this same loop from DS v1. If the user asks to reuse a system for an unrelated product, reuse the values/rules/components above and derive a new composition; say in one line which structural choices differ from the previous site. Parallel style candidates (`styles/<candidate>/STYLE.md` + `design-system/v1.html`) follow the same limit: values/rules/components only, pick one candidate, archive the rest; never copy a candidate's page layout.
