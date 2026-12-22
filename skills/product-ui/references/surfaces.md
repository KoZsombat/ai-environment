# Surface patterns beyond landing pages

Read when designing flows or non-marketing surfaces. All rules from SKILL.md still apply; these add patterns per surface. Mobile versions: combine with `mobile.md`.

## Contents
0. Flow spec (before any multi-screen work)
1. Onboarding and sign-up
2. Auth and security
3. Checkout and payments
4. Home/dashboard and analytics
5. Lists, tables, detail pages
6. Forms and settings
7. Search and command palette
8. AI chat and agent interfaces
9. Notifications, toasts, emails
10. Data visualization
11. Empty, error, and loading states
12. Design systems and components
13. Prototypes and mockups
14. Engagement without manipulation
15. Invite, share, and referral
16. Character, mascot, and emotional feedback
17. Community, peer comparison and social proof

## 0. Flow spec (before any multi-screen work)

Write 7 lines before markup or composition; one flow per block:

1. **Entry:** what triggers it (button, deep link, notification) and where the user comes from.
2. **Steps:** ordered screens/sheets with the one job of each.
3. **States:** per step, default / loading / empty / error / success, plus partial or stale.
4. **Failure and exit:** cancel, back, validation, network, permission denied; input is preserved.
5. **Handoff and notification:** what the other person sees, the toast/email/push, per-recipient status, expiry/revoke.
6. **Return:** what the user sees when they come back (pending state, result, undo).
7. **First-session value and activation:** first real action → the core output visible in place in the same session; name the first observable value event and when it must happen; never target session length. When multiple entry paths exist (widget, share link, referral, campaign, promo), name each path's entry-specific first screen and its own activation event; one generic welcome for every path is a gap.

A single page needs this only if it contains a flow; a full app also writes the screen map and state matrix (`mobile.md` §14). Never design one hero screen and call it a flow.

## 1. Onboarding and sign-up
- Get to first value fast. Ask only what's needed now; defer the rest to later, in context.
- Contextual welcome: when the user arrives for a known reason (shared item, widget, referral, campaign, in-app promo), the first screen reflects that reason and routes to the matching first value; measure activation per entry path, not one generic onboarding funnel.
- One question per step on mobile, grouped related fields on desktop. Visible progress, back always available, answers preserved.
- Prefill, autofill, and smart defaults. Social/passkey sign-in when appropriate. Never ask again for data you already have.
- High-stakes domains (finance, crypto, health, insurance): warm visuals, plain-language explanations, flows for non-experts, smooth feedback in security/onboarding steps; polish is the trust signal.
- Where legal consent applies, keep the quiet terms line beside the action.
- A checklist of setup tasks in-product beats a tour. Tooltips only for non-obvious features and only once.
- **Personalization intake (conditional):** only for habit, learning, wellness or recommendation products whose default depends on the user. 2-4 skippable questions, one per screen on mobile, with progress and back; the screen after the last answer visibly reflects the answers ("Your 10-minute plan"); answers editable in Settings. Not a tour. Everything else keeps "Ask only what's needed now".
- Flow spec: name the core output produced on first run; onboarding ends when that real output is on screen, never on a celebration screen.
- End onboarding on the real product with a populated or helpfully empty state, not a congratulations screen.
- **Core-feature proof in onboarding:** when the core feature has a test, recording, or minimum-input gate, move the first successful run into onboarding while intent is highest. Never end a first attempt on "not enough" or a spinner that gives up: preserve the attempt, state the real minimum, and show a real sample or interactive demo of the output so "does this work" and "what will it give me" are answered before the user lands in the app.
- **App home is a showcase:** the landing/home screen inside an app shows the populated used-weekly value state — one dominant hero object (ring/gauge, chart, large numeral, character or artifact) on a committed field with real modules — never a skeleton/empty shell or a generic header + equal list. Populate accrued value and place the primary action in the same field.

## 2. Auth and security
- Email first, then method (password, magic link, passkey). Error text states what is wrong without leaking whether an account exists.
- OTP: 6 boxes or one field with `autocomplete="one-time-code"`, paste support, resend timer, clear expiry.
- Show password toggle, password rules shown up front and ticked live, not after failure.
- Session and device management screen, 2FA setup with recovery codes, destructive actions re-authenticate.

## 3. Checkout and payments
- Single clear summary (items, fees, taxes, total, currency) always visible; never add fees at the last step.
- Minimum fields; address autocomplete; wallet buttons (Apple Pay, Google Pay) at top when available; card input with formatting and brand detection; inline validation on blur.
- One primary "Pay 49.00 EUR" button stating the amount. Secure and legal text small and quiet. No countdown timers or fake scarcity.
- Review, then confirm, then a success page with receipt, next steps and a way to get help. Failures say why and keep entered data.
- Subscriptions: state price, renewal date, how to cancel, before purchase.

## 4. Home/dashboard and analytics
- Answer "what do I need to know and do right now?" first. Top row: 3-4 key metrics with delta and period. Then the thing the user acts on (table, queue, chart).
- Personalize by role; allow reorder/hide of modules where useful. Date range and filter controls are persistent and obvious; the state of filters is visible and clearable.
- Real numbers feel real: consistent totals, plausible variance, locale formatting.
- Avoid 12 equally weighted widgets. Establish a hierarchy: one primary module, supporting modules smaller.

## 5. Lists, tables, detail pages
- Choose table (compare rows, many attributes), list (scan and act), board/kanban (workflow state), or cards (visual items like photos) based on the task, not looks.
- Table: sticky header, resizable/sortable columns, row hover, bulk select with a floating action bar, density toggle, column chooser, pagination or virtual scroll, export, saved views.
- Detail page: title with status and primary action at top; key properties in a compact grid or sidebar; activity/history timeline below; breadcrumb back to list; keyboard next/prev item.
- Inline editing preferred over edit pages; autosave with visible state.

## 6. Forms and settings
- Single column, labels above, grouped sections with headings, logical order, required marked only if most fields are optional (or the reverse; be consistent).
- Field types match data: date pickers for dates, steppers for small ints, segmented controls for 2-4 choices, selects for 5-15, search/combobox beyond.
- Validate on blur and submit; summary of errors at top for long forms with anchors; never wipe input on error.
- Settings: sections in left nav (or grouped list on mobile), each row = label + description + control, changes take effect clearly (toggle immediate with toast; text fields with Save), destructive "danger zone" at bottom with a confirm dialog naming the action (typed confirmation only for high-stakes irreversible actions).
- User-created data: progress, preferences and history are visible, editable and pausable in Settings; one-tap export; delete via confirmation reachable in ≤2 taps; no delete-guilt, intercept or exit friction.
- Helper text under a field predicts the consequence ("Shown on the client's invoice", "Only your team can see this"), not just format rules.

## 7. Search and command palette
- Trigger: Cmd/Ctrl+K or a visible search field. Results grouped by type, with recent items and suggestions when empty, keyboard navigation, highlighted matches, empty state with suggestions.
- Commands show shortcut hints. Support fuzzy match and typo tolerance. Show scope chips (in project, everywhere).
- Any filter set gets a visible `Clear all filters` control at the top of results/empty state; never require unchecking one by one.

## 8. AI chat and agent interfaces
Relevant for AI products. Many AI UIs look generic; this is where slop is thickest.
- **No sparkle emoji or glowing orb as the AI's identity.** Use the product name or a simple, neutral mark. No "thinking" blobs with gradients.
- Layout: single conversation column about 680-760px, user messages as subtle bubbles or simple blocks, assistant responses as clean flowing text (no bubble required), generous line-height, markdown rendered well (code blocks with copy and language label, tables scrollable, lists tight).
- Streaming: render tokens progressively without layout jumps; keep scroll anchored unless the user scrolls up; show a "scroll to latest" button.
- Controls: Stop while generating, Retry, Copy, Edit user message, feedback thumbs (subtle, on hover/focus, always visible on touch). Disabled send while empty.
- Composer: auto-growing textarea, Enter to send, Shift+Enter newline, attachment button, model/mode selector as a compact menu, character or context indicators only when relevant. On mobile, composer above keyboard.
- Transparency: show sources/citations as numbered or inline chips linking to the source; show tool use as compact, collapsible steps ("Searched 3 sources", "Ran query") with status, not noisy logs. Reveal reasoning only as collapsed, optional detail.
- Agents: show a plan or progress list, current step, ability to pause/stop/approve, and a clear diff or result view for actions taken. Require explicit confirmation for destructive or external actions and say exactly what will happen.
- Errors: plain language for rate limits, failures, content limits, with a retry. Never show raw stack traces or model names unless the user is a developer.
- Empty state: 3-4 concrete, real starter prompts for this product's domain, not generic "Write a poem" chips.
- Honest disclaimers in one quiet line where needed; no repeated warning banners.

- **Components:** AI surfaces use these specs, not hand-built log walls or sparkle orbs: streaming text with anchored scroll/stop, approval card with exact action + Approve/Deny + recorded outcome, diff view with line numbers and add/remove markers, agent run screen with per-step status + pause/stop + result diff, collapsible tool-use rows, and domain-specific empty prompts. Library options and the don't-hand-build rules: `references/components.md`.
- **Multi-session agents:** multiple sessions/threads live as toolbar tabs or a sidebar list, each with status (waiting for you / running / done / in progress); opening one keeps its context; queue messages while it runs, show suggestions, and surface agent changes with a summary/approval before applying.
- **Intent-first code review:** group a diff into logical topics/sections by intent ("touches billing retry logic") instead of alphabetical files; lead with meaningful-changed-lines vs PR size and a distinct marker that the count is curated, not the raw diff; label when you are seeing a subset; let reviewers read the story of intent, then drill into files.

## 9. Notifications, toasts, emails
- Notification center: grouped by time, unread indicator, actionable inline, mark all read, per-type settings.
- Push: one idea, specific, includes the object and the outcome ("Maria sent you 25 EUR"), deep links to exact screen, never marketing disguised as a system alert. Notification copy sounds like a person: specific, timed, human ("You've been on Instagram for 15 min — let's cool down"), not "Don't forget to log today".
- **Payoff-ready notification:** when an async job produces a result the user came for, notify when that payoff is actually ready (not on submit), put the outcome in the copy, and deep-link to the exact result screen. Ask permission at the action, not first launch.
- **Live OS presence:** for jobs that outlive the screen, keep progress in the OS (iOS Live Activity / Dynamic Island, Android ongoing progress notification) with named stages that are actually implemented, a reachable stop/auto-stop, and a completion notification that lands on the result.
- Reminders name the action, not the loss ("Log today's session", "Your 7-day streak is saved"), and are opted into at the time the reminder is set. Banned generic re-engagement copy: "We miss you", "It's been a while", "Come back", "Don't forget to log today".
- **Ambient surface primacy:** for products whose job happens outside the app (streaks, alerts, lock-screen progress, home widgets), design the widget/notification first, the app last. Widget: one number, one action, readable in two seconds at a few centimetres; the widget is the product, the app is its settings.
- Toasts: bottom-center or bottom-left on web, above tab bar on mobile, 4-6s, action-named, undo when reversible, stack max 3.
- **Email (HTML):** single column 560-600px, inline-styled, table-based layout for client compatibility, system font stack, 16px body, one primary button (bulletproof, 44px high, solid), plain-text alternative, dark-mode-safe colors (avoid pure transparent PNG logos on dark), meaningful preheader, subject states the point, footer with address and unsubscribe, no image-only emails, no more than one CTA, tabular alignment for receipts. Same slop rules apply: no gradient banners, no stock hero images, no hype copy.

## 10. Data visualization
- Choose the chart for the question: trend (line), comparison (bar), composition (stacked bar or a few-slice donut), distribution (histogram/box), relationship (scatter), single metric (big number with delta).
- Minimal ink: light gridlines, no chart borders, no 3D, no shadows; direct labels instead of legends when possible; axis labels with units; zero baseline for bars.
- Color: neutral for context, one accent for the focus series, a categorical palette of at most 5-6 colorblind-safe hues only when needed; direction colors only with sign/icon.
- Interaction: tooltip with exact values, crosshair, range selector, legend toggle; keyboard focus and a data-table alternative.
- Always show timeframe, last updated, and sample size where relevant. Handle empty, loading, and "not enough data" states with explanation.
- Numbers formatted compactly on axes (1.2k, 3.4M) and exactly in tooltips.
- **One hero number per screen**; rings/gauges/rolling numbers over spreadsheet tables. Pair the number with a plain-English interpretation line ("You slept badly — take it easy today"), not just the raw metric. Color means something (green good, red warning), never decoration. Charts respond to finger scrubbing with a soft glow/tactile cue (with haptics on mobile).

## 11. Empty, error, and loading states
- **Empty (first use):** one sentence explaining what lives here, the single action to start, optionally a template or import. First-run onboarding variant: dominant empty state that points at the primary add button plus one small popover explaining the gesture or first step; no fake content cards. **Empty (no results):** says what was searched, offers to clear filters and typo fixes, and provides an exit action.
- **Error:** what happened, what it affects, what to do, a retry button; keep user input; log details for support with a short reference code.
- **Loading:** skeleton for known layout, progress bar for determinate tasks with remaining time estimates when long, inline spinner for button submits only. Name what is happening ("Generating 4 of 12 scenes", "Syncing 180 files") — uncertain waits feel longer than explained ones.
- **Continuity:** repeated limit/quota/billing/error states across screens use ONE pattern with exact data ("2 of 2 sessions used · refreshes 1 Jan"), never two similar screens with generic copy. Audit screen 1 beside screen 80.
- **Exit routes:** every empty/error state has an exit action (back, clear filters, start over) so the user is never at a dead end.
- **Partial failure:** show what loaded, mark what failed with a local retry.
- **Offline:** banner and cached data.
- **Permission denied:** say who can grant access and offer a request button.

## 12. Design systems and components
- Tokens first (color, type, space, radius, motion, elevation, z-index), then primitives (Button, Input, Select, Checkbox, Radio, Switch, Badge, Avatar, Tooltip, Popover, Dialog, Sheet, Tabs, Table, Toast), then patterns (Form, Empty state, Page header, Sidebar).
- Every component documents: anatomy, variants, sizes, states, keyboard behavior, accessibility notes, do/don't.
- Naming by role (`--text-muted`, `--surface-hover`), not by value (`--gray-500`) at the component layer.
- Build on accessible primitives (Radix, React Aria, native elements); style with tokens; avoid leaving library defaults.
- Variants kept few. If a component needs more than ~5 variant props, it is two components.

## 13. Prototypes and mockups
- Prototype with real HTML/CSS or components with believable data, not flat gray wireframes, unless the user asked for wireframes.
- When showing a mobile app on the web, render at a real viewport (e.g. 390x844) inside a simple, clearly neutral frame (a plain rounded rectangle at most) rather than a photoreal device with fake status bar.
- Make key interactions work (tabs, sheet open/close, form validation, list navigation) so it feels like a product, not a picture.
- Label assumptions in one line outside the design, not inside it.

## 14. Engagement without manipulation

Engagement mechanics below (habit, streak, mastery, comparison, community) apply only when the brief/gate records a `habit`, `social` or `combined` stance; otherwise skip them and write `Retention stance: none` in `STYLE.md`. Never add points, badges, streaks, leaderboards or community by default; the default is `none`, and `habit`, `social` or `combined` must be recorded deliberately. **Value that accumulates** applies to any product that stores user data, whatever the stance; community rules live in §17.

Useful and satisfying, never coercive. Engagement is a property of the loop, not decoration added at the end.

Write the loop explicitly: **Trigger** (what brings the user back: a due invoice, a real notification), **Action** (the one job, reachable in one tap), **Reward** (the visible state change, e.g. safe-to-spend updates), **Return** (why tomorrow is different). **Return** names the recurring real-world event that regenerates the value; never fabricate daily updates — show the last real state plus its timestamp when nothing new happened. Pick the smallest counted completion unit so the first run can succeed. If the loop needs a dark pattern to work, fix the value, not the pressure.

Before adding any mechanic, find the **natural return moment**: where users already show up on their own (from analytics, behavior, or the real-world recurring event), its timing, and the **payoff screen** that delivers the value. Design that payoff first; if no natural moment exists, start from the real-world event that regenerates value, not from points or reminders. Write `Natural return moment`, `Payoff moment` and `Peak-end ending` in `STYLE.md` (required for `habit`/`social`/`combined`, optional for `none`).

**Peak-end payoff:** the highest-value delivery (weekly recap, report, receipt, completed plan) gets the craft budget: a committed surface, the result framed as the real artifact, a staged or user-performed reveal of real data (visible button alternative, keyboard, tap-skip, static under reduced motion), and an ending that rests. A text block plus a primary button at the payoff is a gap. Put the next real ask at the peak (book the next session, schedule the check-in, save/export); upgrade asks stay declinable and at a value boundary. Confetti is not required — the reveal and artifact framing carry it; celebration stays ≤1.5s for rare milestones only.

Encouraged: instant legible feedback, visible progress toward a real goal the user can pause without shame, a glanceable home value, smart remembered defaults the user can see and change, undo instead of confirm dialogs, short completion motion (120-240ms), personalisation from the user's own data. Sticky-vs-useful review: would removing this element make the product less useful, or only less sticky? If only stickier, remove it. Measure the user's metric (job done), not time in app. Never A/B test a dark pattern; test clarity, default order and copy.

- **Habit and streak mechanics** (`habit` or `combined` stance only): anchor and cadence (when the action fits the user's day), against a user-set goal. Streak states are active / grace-rest / recovered / missed; support pause, freeze or rest. Recovery is one tap and non-shaming. Missed-day copy is neutral ("Pick up whenever you're ready"). Reminders name the action, not the loss, and are opted into when the reminder is set (§9). No un-pausable streak.
- **Mastery evidence:** every reward, badge or level names the real count or outcome it represents ("100 rides", "3 of 5 sessions"). PRs, new skills and ratings are auto-flagged. Hero numeral = the outcome metric; never points for app opens.
- **One loop, few mechanics:** at most two gamification layers; never stack streak + points + badges + challenges + leaderboards.
- **Comparison and acknowledgement** (`social` or `combined` stance only): a leaderboard states its cohort (friends / team / local / league), the real measured metric and a winnable scope; never a global all-user board on a vanity metric. Peer acknowledgement ties to a real completed activity, has one recipient and an opt-out.
- **Rings and progress:** name the target, show the exact amount remaining, end in a single completion state that rests, keep paused goals shown as complete, and use no "so close" pressure.
- **Value that accumulates** (any product storing user data): home and return show accrued objects — history, saved items, running totals — never an empty feed. Day-one import; one-tap export; delete via confirmation reachable in ≤2 taps; no hostage data.
- **Post-completion:** offer the next real action beside a visible stop/pause; never auto-start media or a task.
- **Forbidden:** fake urgency or countdowns, confirmshaming, hidden or disguised close and unsubscribe, pre-checked upsells, notification-badge inflation, fabricated social proof, loss-framed streak copy or guilt, random payouts / loot boxes / spin-to-win / mystery drops in non-gambling products (chance is the product only), endless scroll where the data has an end, un-pausable autoplay, no way out, hidden exit, equal weight for the primary and a destructive or secondary action.

Review question: does this loop do the user's job, or only keep them in the app? If only the latter, cut it. Measure job done and activation, never time in app.

## 15. Invite, share, and referral

A share flow is a lifecycle, not one screen. Design all of it before drawing:

- **Create:** the object shared (invite link, file, board, referral code), who can use it (one person, team, anyone with link), expiry, and revoke.
- **Send:** share sheet or copyable link + QR code; customizable message so the invite does not read as spam; channel options (message, email, link) with the same object underneath.
- **Sent state:** in-place confirmation (link copied / invite sent) + per-recipient status list (sent, opened, accepted, expired) with resend/revoke.
- **Accept:** preview of the inviting person/object before sign-in ("Sam invited you to Project Atlas"), then minimal sign-up (or existing-account path), then the shared object opens at the right place.
- **Joined notification:** notify the inviter when someone joins (in-app row + optional email/push), naming the person and object; no confetti.
- **Errors and edges:** expired/revoked link, already a member, wrong account, full seat; each names what happened and the next action.

## 16. Character, mascot, and emotional feedback

Conditional (never default): only for character-led products where a character is core to the loop (habits, learning, wellness, companions, kids) and the brief/gate records a character direction (style/genre lens `character`) or a `habit`/`social`/`combined` retention stance. Retention stance governs streaks, leaderboards and community, not whether a character may exist; a character is never required by a retention stance, and quiet/work tools get none.

- **The character has a job and a story.** It must change because of the user's action (grows, reacts, evolves) and deleting it must break the app. A mascot sitting in a corner as decoration is slop.
- **Real emotions, state-driven:** happy, neutral, worried, celebrating correspond to real state (active streak, task done, a fixable in-progress step). Expression swaps are instant and meaningful; celebrate small wins with a small, budgeted moment (character reaction, progress/streak movement, level-up), not confetti on routine taps.
- **After a missed day or broken streak** the character is neutral or welcoming — never sad, guilty or disappointed. Recovery is one tap with no penalty. Worry or discouragement only for a fixable in-progress state (e.g. a failed step the user can retry), never for the user being absent.
- **Idle motion exception:** character-led products may show one character's state-triggered reaction/idle life (facial reaction, idle breath, small bounce) — state-triggered, one character, no particle systems, and `prefers-reduced-motion` falls back to static expressions. Quiet/data/atmosphere products stay motion-light.
- **Tactile polish in high-stakes spaces:** in finance/crypto/health, smooth transitions on security/onboarding, charts that respond when scrubbed, a 3D card turn that catches light — polish builds trust and confidence. Keep data readable first.
- **Approachability:** plain words, warm visuals, flows designed for non-experts; never assume domain knowledge.

## 17. Community, peer comparison and social proof

Conditional: only when `STYLE.md` records `Retention stance: social` or `combined`; otherwise skip this section and leave the recorded stance unchanged. Never fake members, posts, ranks or activity in a new community.

- **Seed before shipping:** a new community launches with real starter prompts, advice or content, or the tab does not ship. Never a "coming soon" shell.
- **Leaderboards:** state cohort (friends / team / local / league), its size, the period, and the real measured metric; show rank or percentile within a winnable scope. No global all-user board on a vanity metric (opens, clicks, time in app). Leagues are time-bounded and reset.
- **Identity and privacy:** display name and participation are opt-in; a user can hide from or leave a board; never expose a name or avatar to a wider audience than was chosen. No pay-to-win or paid boosts.
- **QOTD, advice and posts:** moderation, report and block exist before the first post; replies attach to a real question or object. Notifications follow §9 discipline — event-named, opt-in, never a generic "someone posted".
- **Ghost-town empty state:** names the first real action ("Ask the first question", "Invite a teammate") plus an exit route; never a fake feed of seeded strangers.
- **Social proof:** counts, logos, testimonials and ratings must be real and sourced; follow `SKILL.md`'s claims audit and the `data-source`/`data-pending` rules. Omit rather than fabricate.


