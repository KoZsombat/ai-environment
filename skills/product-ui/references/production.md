# Production floor

A design is finished when it survives real content, a keyboard, a phone, a slow network and an empty database. Each line is pass or fail. Run before shipping anything real; `design_lint.py` and `shot.py` cover part of it.

## Semantics and access
- One `h1`, headings in order, real landmarks (`header`, `nav`, `main`, `footer`). Every control is a `<button>`, `<a>`, or labelled form element. A skip link where there is repeated navigation.
- Icon-only controls have `aria-label`; decorative icons `aria-hidden`. Images have `alt` (empty if decorative).
- Focus visible on every interactive element; a sticky header never covers the focused element (`scroll-margin-top`, `scroll-padding-top`).
- Toasts and inline validation announce through `aria-live="polite"`.
- Text 4.5:1, large text and UI boundaries 3:1, meaning never colour alone.

## Forms
- A visible clickable `<label>` per field. Correct `type`, `inputmode`, `autocomplete`, `enterkeyhint`; never block paste; spellcheck off on emails and codes.
- Errors next to the field, naming the problem and the fix; focus the first error on submit. Submit stays enabled until the request starts, then shows progress. Warn before leaving with unsaved changes.
- **Ask once:** never request data the product already knows (name/address/email from profile or a previous step); prefill, persist across sessions and allow editing. Each extra re-entry reads as a bug.
- **Consent microcopy at data capture:** where legal/terms are required (sign-up, checkout, phone/email entry) place the small quiet line beside the action ("By continuing you agree to the Terms and Privacy Policy") with real links; its absence reads unfinished and untrustworthy.
- **Consequence helper text:** below an input or action, say where it leads/who sees it ("This note appears on the client's invoice"), not just format hints; users stall when they can't predict the effect.

## Content handling (test with the worst real string)
- Very long names and emails, one-letter names, huge numbers, empty strings, zero rows, one row, thousands of rows. Use `truncate`, `line-clamp` or `overflow-wrap: anywhere`; truncating flex children get `min-width: 0`.
- Every empty state names one next action and offers an exit route; no-result states offer Clear all/clear filters. Lists over about 50 rows are virtualised or use `content-visibility: auto`.
- Never truncate decision-critical text; if space forces truncation, keep the full value available via tooltip, expand or detail view.

## Media and performance
- Every `<img>` has `width` and `height` (no layout shift), `loading="lazy"` below the fold, `fetchpriority="high"` for the hero image. Prefer a muted inline video loop to a GIF, with a poster and reduced-motion handling; a decorative loop over 5s needs a pause control.
- **Responsive media:** supply `<picture>`/`<source media>` crops for desktop vs phone (vertical video/images for ≤600px); compress to display size, set aspect ratios, keep posters for videos, and never send one wide hero asset to a phone uncropped.
- **Scroll-linked media:** short clips (≤8s) may advance with scroll (`currentTime` tied to progress, no autoplay); respect reduced motion with a still poster, never scroll-jack, pause when off-screen, and expose the same information in text. Test iOS Safari and low-power mode.
- Self-host fonts with `font-display: swap` and a metric-compatible fallback; preconnect asset hosts; preload the critical font.
- Works at 320px and on throttled 3G. No layout reads inside render.

## Navigation and state
- URLs reflect filters, tabs, pagination and open panels; back returns to the previous state and restores scroll. Links are `<a>`; destructive actions have undo or confirmation.
- Every screen has a visible return path (mobile Settings closes in one tap).
- **One product across screens:** repeated states (quota/limit, billing, errors, permissions, empty) use one shared pattern/component with exact counts and dates; compare screen 1 with screen 80 and remove seams. Use the flow like a real user for an hour and note each break.
- **Instant data:** read from the local copy/cache immediately and write to the server in the background; never block navigation on a spinner when data can be shown stale, including a subtle refreshing marker. Core workspace actions should feel like pen-and-ink immediacy.
- **Local-first where architecture allows:** cache workspace data, optimistic writes, sync in background, reconcile conflicts visibly on failure.

## Platform and locale
- `touch-action: manipulation`; 44px targets with 8px separation; `overscroll-behavior: contain` on sheets; `env(safe-area-inset-*)` on full-bleed layouts.
- Dark themes set `color-scheme: dark`, style native selects, and match `theme-color` to the ground. No flash of wrong theme.
- Dates and numbers through `Intl.DateTimeFormat` / `Intl.NumberFormat`; brand names and code tokens `translate="no"`; `…` not `...`; curly quotes in prose; non-breaking spaces in units and shortcut keys.

## Break it on purpose
Run the failure pass as a feature, not an afterthought: turn off the network mid-flow, fail the payment, empty every list, expire/revoke an invite, remove permissions. Each failure state must say what happened, what it affects, and the recovery action beside it (retry, check balance, contact support), keeping all entered data. Recovering well can leave users happier than before (service recovery paradox); a mute spinner or generic "Something went wrong" fails this pass.

## Continuous quality
- **Dogfood:** use your own product as a user; fix the tiny friction you feel (resume/pause state, a key that should release, a label that confuses).
- **Quality sessions:** one small quality fix per engineer per week (menu timing, tooltip delay, ellipsis, focus return). Small fixes are a first-class as features; ship when proud, not only on a date.
- **Safe theming:** if users pick a theme, expose 2-3 safe inputs (accent, background, contrast) and derive the rest from the token ramp; never let raw colour freedom produce ugly/unreadable UI.

## The last look
Capture 1440, 390 and 320. Click every control, tab through the page, open every disclosure, submit every form empty, turn on reduced motion. A green static check with a broken interaction is still broken.
