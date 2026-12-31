# Surfaces beyond the landing page

Read when designing flows or non-marketing screens. The floor still holds: accessibility, keyboard
paths, real sourced content, no dark patterns, every state. These are principles for common
surfaces, not templates; choose layout, density, radius and art from the brief as `workflow.md`
describes. Pair with `systems.md` (type, tokens, controls, motion), `craft.md` (feedback, copy,
retention ethics) and `critique.md` (review loop).

## Write a flow spec before multi-screen work

For any flow, record seven lines in `DESIGN.md` or the prototype notes:

1. Entry: what triggers it and where the person comes from.
2. Steps: ordered screens or sheets with one job each.
3. States: per step default, loading, empty, error, success, plus stale or partial where real.
4. Failure and exit: cancel, back, validation, permission and network failures; typed input survives.
5. Handoff: what another person or system sees (toast, email, per-recipient status, expiry, revoke).
6. Return: what the user finds when they come back (pending result, undo, saved draft).
7. First value: the first real output the person sees, in the same session and at the place they acted.

## Onboarding and sign-up

- Reach first value in the fewest steps. Ask only for what is needed now; defer the rest in context,
  and say what the first action produces before asking for effort.
- Offer the lightest viable path (passkey, magic link, SSO) when the brief supports it; keep a
  password path with show/hide, paste and password-manager support.
- Consent and terms sit quietly beside the action with real links; never pre-tick extras. Success
  lands on the first useful screen with resend/change-address routes, not a dead-end.

## Auth and security

- Errors name the fix ("That email and password do not match. Reset password?") without revealing
  whether an account exists. Rate-limit and lockout copy explains what happened and when to retry;
  step-up verification keeps context, offers a fallback path and never loses the pending action.
- Session expiry warns before losing typed work; returning resumes the intended step. Sensitive
  values (codes, recovery keys) have copy, not just read, and never flash in screenshots.

## Checkout and payments

- Show total cost, taxes, fees and delivery before asking for payment details; no surprise line items.
  Preserve entered data when back-stepping; one primary action per step. Validate card fields inline
  without blocking paste or autofill; errors sit by the field and explain the fix.
- While processing, lock duplicate submit, show progress in the button and keep the order state
  recoverable if the browser closes.
- Failure states separate declined, expired, network and inventory problems and offer the right next
  action. Success shows receipt facts and a support route; cancellation is easy and honest, never
  countdowns, fake scarcity or confirmshaming. Subscriptions state renewal terms plainly.

## Dashboards and data

- Lead with the decision or task, not decoration. One primary action and one glanceable answer per
  view; secondary metrics sit below or behind a disclosure.
- Every number shows its unit, period, source and freshness (`updated 10:42`, not an undated total).
  Missing data reads as missing; never substitute zero for unknown.
- Charts need axis labels, units, a readable summary and a table or text alternative; colour never
  carries meaning alone; default to the fewest series that answer the question.
- Filters, ranges and comparisons survive reload and are reflected in the URL. Loading keeps layout
  stable (skeletons matching real structure, not spinners on quiet refreshes); empty explains what
  would appear; error preserves the last known view with a retry and timestamp.
- Dense tables and charts stay legible at 200% zoom and 320px by reflowing or stacking, not shrinking.

## Lists and tables

- Rows are scannable: name first, then status and the one number or date people compare; sortable
  columns say direction and sorting state.
- Selection has a clear count and bulk actions near it; disabled bulk actions say why. Pagination or
  virtualisation suits large sets; keep filters, search and sort in the URL.
- Row actions open a detail view or menu with keyboard access; destructive actions use undo or a
  confirmation naming what is removed. Long values wrap, or truncate with a way to read the whole
  value; numbers align with tabular figures; never truncate decision-critical text silently.
- Empty (no rows ever), filtered empty (clear filters), loading and error are distinct states.

## Forms and settings

- Labels visible and clickable, one column, grouped by the user's mental model; optional fields are
  marked. Validate after interaction or on blur, not on first keystroke; errors sit beside the
  field, name the fix, focus the first error on submit and never wipe typed input.
- Explain consequences beside the control ("Visible to your team"), not only format hints. Settings
  show the current value, who it affects and what changes immediately versus on save; destructive
  changes need a named confirmation or undo.
- Saving state is visible (saving, saved, failed with retry); leaving with unsaved changes warns;
  autofill, paste, password managers and 16px mobile inputs work.

## Search and command palette

- Search has a label or accessible name, clear button and recent items when empty; results show a
  match count. Support keyboard open, move, select and close; the palette is never the only path.
- Search across content and actions groups results by type and says what each result does. No-results
  copy suggests a shorter query or clear filters; errors keep the query; matches do not rely on colour.

## AI chat and agent interfaces

- Show what the assistant can do, its limits, what data it uses and how to correct it; suggestions
  are optional starting points. Streamed output keeps stop, edit, retry and copy; the input stays
  enabled where safe and pending sends are never lost. Separate assistant claims from product facts:
  label sources and uncertainty, never present guesses as cited truth.
- Tool actions and side effects are explicit before they run (what changed, where), show progress,
  and report success or failure with an undo or recovery path where possible.
- Failed, empty, rate-limited, long-conversation and context-limit states give plain-language next
  steps; never pretend an answer exists. Store and expose conversation history transparently.

## Notifications, toasts and emails

- Each message has one job, plain sender and subject/copy, and a route back to the exact object.
  Toasts are brief, non-critical confirmations; critical results stay in the page. Announce politely
  via live regions, allow dismissal and do not steal focus. Preferences let people choose channels
  and categories; unsubscribe works in one step.
- Emails survive images blocked and narrow widths: text alternative, meaningful subject, plain-text
  version, compliant footer and no dark-pattern pre-checked marketing. Never fake urgency or social
  proof; counts and deadlines must be true and sourced.

## Cross-surface content and state rules

- Write real content from the brief; avoid lorem, placeholder names and invented metrics, reviews or
  logos. Use `data-pending` only where real data does not exist yet. Stress every surface with long
  names, huge numbers, zero/one/many rows, empty strings and network failure.
- Every screen has a visible way back, a focus order that matches the reading order and a composed
  reduced-motion state.
- Ship one shared pattern per repeated state (limit, billing, permission, empty, error) so users
  learn it once; compare early screens with late ones in the prototype and remove seams.
