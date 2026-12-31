# Production floor

A design is finished when it survives real content, a keyboard, a phone, a slow network and an
empty database. Each line is pass or fail, and this floor never bends. Run before shipping anything
real; `design_lint.py` and `check.mjs` cover part of it, `assets_check.py` guards media, and
`workflow.md` lists the exact commands. See `surfaces.md` for per-surface states and `critique.md`
for the review loop.

## Semantics and access

- One `h1` and headings in order; landmarks (`header`, `nav`, `main`, `footer`) are real elements.
- Controls are `<button>`, `<a>` or labelled form elements; icon-only buttons have an accessible
  name and decorative icons are hidden from assistive tech. Skip link where navigation repeats.
- Images have `alt` (empty when decorative); SVGs are either labelled or marked decorative.
- Visible focus on every interactive element; a sticky header never covers the focused element.
- Text 4.5:1, large text and UI boundaries 3:1, meaning never carried by colour alone; 320px width
  and 200% zoom reflow rather than clip.
- Live validation, toasts and status changes announce politely; reduced-motion path produces a
  composed static result.

## Forms

- Visible clickable label per field; correct `type`, `inputmode`, `autocomplete` and `enterkeyhint`;
  never block paste; spellcheck off for emails and codes; mobile inputs at 16px.
- Errors sit beside the field, name the problem and fix, and focus the first error on submit. Submit
  blocks duplicate clicks and shows progress inside the button.
- Ask once: never request data the product already knows; prefill, persist and allow editing.
- Consent and consequence microcopy sit beside the action where relevant, with real links.
- Warn before leaving with unsaved changes; preserve input across validation and network failure.

## Content stress

- Test with the worst real string: very long names/emails, one-letter names, huge numbers, empty
  strings, zero/one/many rows, right-to-left or accented text where the brief expects it.
- Wrap or truncate deliberately; truncating flex children get `min-width: 0`; never truncate
  decision-critical text without a tooltip, expand or detail route.
- Every empty state explains what belongs here and offers one next action plus a way out; filtered
  empty offers clear filters.
- No placeholder names, lorem, invented statistics, fake reviews, fake logos or unscoped "loved by
  teams" claims. Numbers carry unit, period and source; use `data-pending` only when data does not
  exist yet.

## Media and performance

- Every `<img>` has `width` and `height`; below-the-fold media is lazy; the hero image is prioritised;
  asset files are local and listed in `assets/manifest.json` with source, license, origin,
  dimensions and alt; remote image URLs are rejected by `assets_check.py`.
- Supply responsive crops or sizes for phone and desktop, compress to display size, keep aspect
  ratios and never send one wide hero asset uncropped to a phone.
- Video/GIF loops have a poster, muted defaults, a pause control when decorative and a static
  reduced-motion path; no autoplay sound.
- Self-host or safely link fonts with `font-display: swap` and a metric-compatible fallback; avoid
  layout shift from late fonts.
- Budgets: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1 on throttled mobile; no layout reads inside render loops.

## Navigation and state

- URLs reflect filters, tabs, pagination and open panels; back restores state and scroll position.
- Destructive actions have undo or a named confirmation; optimistic UI only for low-risk reversible
  actions, never for payments or deletion.
- Loading feedback follows the wait: instant result, pressed state under a second, skeleton or
  spinner for known/short waits, progress with cancel for long waits. Fix real speed first.
- Every screen has a visible return path and a sensible focus landing point on navigation.
- Offline, stale and partial data are stated honestly; retry is available and last known data stays
  readable where safe.

## Platform and locale

- Touch targets 44px with separation on touch; `touch-action: manipulation`; safe-area insets on
  full-bleed layouts; `overscroll-behavior` contained on sheets.
- `lang` matches content; dates, numbers, currency and relative times use the locale or are
  explicitly labeled; do not hard-code English-only pluralisation where locale varies.
- Dark themes set `color-scheme: dark`, match `theme-color` and avoid a flash of wrong theme.
- Keyboard shortcuts do not override browser or assistive-tech shortcuts and are discoverable.

## Failure probes

- Load with JavaScript disabled where content allows; block images, fonts and third-party scripts
  and confirm the page still communicates.
- Throttle the network and go offline: confirm the error, retry and preserved input.
- Submit forms empty, invalid, twice and with the back button; refresh mid-flow; open a deep link to
  each state.
- Zoom to 200% and shrink to 320px; tab through every interaction and confirm focus order and trap
  behaviour in dialogs.
- Probe empty, one-item, many-item and error datasets; confirm the same patterns hold across screens.

## Continuous checks

- `python3 scripts/design_lint.py` before and after each change; `--strict` when the project's
  `DESIGN.md` sets `style-profile: strict`; waive only non-floor rules with a recorded reason.
- `bun scripts/check.mjs` for 1440, 390, 320 and 200% proof with states and flows; keep its JSON or
  frames as evidence; optional Playwright/Pillow tools skip cleanly when absent.
- `python3 scripts/assets_check.py` for media manifest integrity and no remote URLs.
- `sh verify.sh` (or the repository's verify command) is the single gate; record evidence under
  `docs/evidence/<spec>/` when the workflow asks for it.
- Re-run the checklist after any copy, data, route or asset change; a green earlier run does not
  cover new content.
