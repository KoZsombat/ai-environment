# Micro-details and polish

Read before the final pass on any UI, and while building interactive components. This is what separates "clean" from "crafted". Every item here is subtle by design: if a user consciously notices an effect, it is probably too strong. The rule from SKILL.md still holds: no decorative global motion (fade-up on every section, hover-lift on every card). Details answer the user's action or sharpen structure.

## Contents
1. Edges, borders, radius, shadows
2. Hover, press, focus
3. Animation fundamentals
4. Specific animation recipes
5. Typography and text details
6. Icons and alignment
7. Scroll, layout and overflow
8. Theming details
9. Forms and controls details
10. Mobile touch details
11. Loading and perceived speed
12. Instant feedback system (every action responds)
13. Icon micro-interactions
14. Polish pass checklist

## 1. Edges, borders, radius, shadows

- **Hairlines use alpha, not solid gray.** Borders as `color-mix(in srgb, var(--text) 10%, transparent)` or `rgba` of the text color, so they adapt over any surface. Light theme about 8-12%, dark theme about 10-14%.
- **One base radius, then concentric.** Use one flat base radius for every rounded rectangular surface and control on the site — cards, panels, inputs, buttons, chips, tags/status pills, tiles, popovers — never 8px here, 12px there, 20px/999px elsewhere. A pill/999px button next to a rounded rectangle is the same defect; only true circles (square avatars, dots, round icon controls), 0-radius structural bands, and nested panels/cards/media at a parent's padded corner may differ. **Nested inner radius = outer radius − padding** (outer 24 with 10 padding gives 14; card radius 12 with 8 padding gives 4). Standalone small controls/chips keep the base radius; a control inside a compact container (input row, segmented control, pill wrapper) uses the same outer − padding formula. Mismatched nested radii are the most visible amateur tell. `check.mjs` fails `mixed surface radius` and `nested radius mismatch`.
- **Skip decorative horizontal rules.** Separate groups with spacing or a tonal surface shift, not stacked lines; adjacent edges cannot be checked reliably for visual ugliness by lint. If a rule is genuinely required, use one per boundary, never a section rule under a list/FAQ rule or two `<hr>` rules, and view the rendered result. `check.mjs` fails `double divider lines`; adjacent `<hr>` fails `quality/double-divider`.
- **Sticky offsets:** any sticky element under a sticky top header uses `top` ≥ header height plus a gap; anchors use matching `scroll-margin-top`. `check.mjs` fails `sticky element parks under header` when a sticky element would park underneath it.
- **Image and avatar edges.** Add a 1px inset outline at low alpha (`outline: 1px solid rgb(0 0 0 / .08); outline-offset: -1px;` light, white at .1 in dark) so images with light edges don't bleed into the background.
- **Inner highlight on dark surfaces.** A 1px top inset light line (`box-shadow: inset 0 1px 0 rgb(255 255 255 / .05)`) gives raised surfaces a crisp edge without heavy shadow.
- **Layered shadows.** Floating layers use 2-3 stacked shadows with increasing blur and low opacity (e.g. `0 1px 2px / .06, 0 4px 8px / .06, 0 16px 32px / .08`), tinted toward the background hue. Never a single fat gray blur. Add a 1px ring (`0 0 0 1px border`) so the edge stays defined in both themes.
- **Shadow strength follows elevation:** cards get the lightest shadow (or a ring/tone step only); popovers and modals one step stronger; lower opacity + higher blur when a shadow looks heavy. If the shadow is the first thing you notice, it is wrong. Inner + outer shadow can make a raised tactile button.
- **Text over imagery:** never a flat full-screen overlay that dulls the image. Use a directional gradient scrim that converges into the text-readable zone (extra gradient weight under the text), optionally progressive blur; verify body contrast on the actual image.
- **Prefer a ring to a border for interactive elements** (`box-shadow: 0 0 0 1px var(--border)`) when changing state, to avoid layout shift. If you do change border width, compensate.
- **Rows:** use spacing or a subtle surface/tone step for grouping; avoid divider lines as the default tool. When one is unavoidable, inset lines at leading icons, full-bleed on cards/tables, and no line on the last row.
- **Pixel alignment.** Avoid half-pixel positions on 1x displays: use even heights/paddings so borders render crisp. Check that 1px lines don't blur due to fractional transforms.
- **Gradient borders** only through `mask`/`background-clip` technique and only for one hero element at most; otherwise a solid hairline.
- **Backdrop blur surfaces** (sticky headers, tab bars) pair blur with a semi-opaque background and a hairline bottom/top border that fades in only after scrolling.
- **Focus ring** is a ring outside the element, 2px, accent at ~50-60% alpha with 2px offset, rounded to match the element radius. Inputs can swap border to accent plus a soft 3px ring.
- **Selection color** (`::selection`) set to a tinted accent so text selection matches the brand.

## 2. Hover, press, focus

- Hover effects apply only on devices that hover: wrap in `@media (hover: hover) and (pointer: fine)`. Never rely on hover to reveal essential controls.
- **Hover is a tone step**, not a transform: background moves one step on the neutral scale (about 4-6% change), icon/text color moves from muted to primary. Buttons: background lighten/darken a step. Links: underline offset/thickness change or color shift.
- **Transition only the properties that change** (`transition: background-color 120ms, color 120ms, border-color 120ms, box-shadow 120ms, transform 120ms`). Never `transition: all`.
- **Timing asymmetry:** hover-in fast (80-120ms), hover-out slightly slower (150-200ms) for a calm feel. For toolbars and list rows, no delay on enter.
- **Press (active) state:** `transform: scale(0.97)` (buttons, tiles, icon buttons) with 80-100ms ease-out, or a background step darker. Releasing returns with a quick spring. Small elements (icons) can use 0.92-0.95. Large surfaces (cards) 0.99 at most.
- **Hit area padding:** extend small icon buttons with a pseudo-element or padding so the interactive area is at least 32px on desktop, 44px on touch, without changing the visual size.
- **Row hover:** list/table rows get a subtle background; row actions fade in (opacity, 100ms) and remain accessible by keyboard focus (`:focus-within` shows them).
- **Group hover:** hovering a card highlights only the element that is clickable; if the whole card is a link, the title underlines or arrow nudges 2px at most.
- **Cursor:** `pointer` on clickable non-link elements, `default` on buttons in apps is also acceptable if consistent. `not-allowed` on disabled, `text` on text, `grab/grabbing` on draggable. `cursor: pointer` never on non-interactive things.
- **Disabled** is 40-50% opacity, no hover change, with an explanation (tooltip or helper text) when not obvious. Prefer `aria-disabled` plus a message over silently disabled primary buttons.
- **Tooltips:** 300-500ms delay on first show, instant for adjacent tooltips within about 300ms after, 100ms fade, never block the trigger, include shortcut hint in muted `kbd`. Not on touch. Vary delay by urgency: everyday sidebar/nav controls appear fast (near-instant), rare/secondary controls wait ~600-1000ms.
- **Affordance audit:** every control reads without instructions — containers group what belongs together; selected/active has a visible state; disabled is muted and non-reactive; clickable things look clickable (cursor, hover/press); tooltips or hint labels for non-obvious icons. Signifiers are never color-only.
- **Picker selection stability:** toggling an item in a multi-select picker or menu keeps it in place while the menu is open (so mistakes can be undone in place); regroup selected items to the top only when the menu is reopened. Works the same when deselecting.
- **Submenu pointer corridor:** when a submenu opens diagonally, add an invisible hover triangle/corridor between trigger and panel so the pointer can travel diagonally without closing the menu; animate the submenu from the trigger direction.
- **Focus-visible** matches hover tone plus the ring. Focus never gets removed. After closing overlays, return focus to the trigger.
- **Text selection and drag:** `user-select: none` on UI chrome and buttons, allowed on content. Prevent accidental image drag on UI images.
- **Active nav item** uses background tone and text color, plus `aria-current`. No heavy colored bars unless it's the brand's chosen language.

## 3. Animation fundamentals

- **Frequency decides first.** 100+ times a day (command palette, keyboard actions): no animation. Tens a day (hover, list navigation): none, or a 100-160ms state change. Occasional (modal, drawer, toast): standard animation. Rare or first-run (onboarding, completion): can carry delight. Never animate a keyboard-initiated action, and never make a user wait through an entrance they have seen before.
- **Purpose test:** each animation must (a) show cause and effect, (b) preserve context (where did this come from), or (c) give feedback. Otherwise remove it.
- **Durations:** micro feedback 80-150ms, small UI transitions 150-220ms, panels/sheets/modals 220-320ms, page-level 300-450ms. Anything above 500ms in product UI feels slow. Exits are about 20-30% faster than entrances.
- **Easing:** entering = ease-out (decelerate), exiting = ease-in (accelerate), moving on screen = ease-in-out. Prefer custom curves over default `ease`: out `cubic-bezier(0.2, 0.7, 0.2, 1)`, in-out `cubic-bezier(0.65, 0, 0.35, 1)`. Never `linear` except for progress/loops.
- **Springs** for drag release, sheets, and layout shifts that follow a gesture (stiffness 300-500, damping 30-40, no visible overshoot for UI chrome, a little overshoot only for playful moments).
- **Origin-aware:** popovers, menus, and tooltips scale/fade from their trigger (`transform-origin` set to the anchor side/point), not from center. Modals from center, sheets from their edge.
- **Enter/exit pairs:** elements that animate in also animate out. Don't unmount instantly after an entrance animation.
- **Stable artifact frames:** when a panel swaps content by state (approval card → recorded outcome, results ⇄ error/empty/loading, preview ⇄ empty state, step list changes), reserve the frame: fixed height or `min-height` + internal scroll (e.g. `grid-template-rows` or absolute state layers), never let the surrounding layout jump or collapse. Size the artifact for its tallest common state; animate the content swap, not the frame height.
- **Disclosures open AND close:** FAQs, query plans, advanced settings and other expand/collapse elements animate both opening (200-260ms ease-out) and closing (about 160-200ms ease-in) with height/opacity via `grid-template-rows: 0fr ↔ 1fr` (or measured height) and rotate the plus/chevron with the same timing; native `<details>` needs a JS-assisted wrapper for closing animation (or a button + panel with `aria-expanded`/`aria-controls`), never a snap. Under `prefers-reduced-motion`, toggle instantly. Keyboard (Enter/Space), focus visibility and screen-reader state stay intact.
- **Animate only `transform` and `opacity`** (and `clip-path`, `filter` sparingly). For height changes, use `grid-template-rows: 0fr -> 1fr` or the Web Animations API with measured height; never animate `height: auto` directly or `top/left/width`.
- **Interruptible:** animations can reverse mid-way (hover out during hover in, toggling a menu quickly). CSS transitions retarget mid-flight; keyframes restart from zero, so use transitions for anything retriggerable. Test every animation halfway through with a second click: it must reverse or retarget, never jump or queue.
- **Never animate from `scale(0)`.** Start at 0.95 plus opacity; real objects have a shape before they arrive. Tooltips: delay the first, then open adjacent ones instantly with no animation. If a crossfade between two states still reads as two objects, add a 2px blur during the swap.
- **Stagger rarely and briefly:** list/menu item entrance stagger 20-30ms per item, max 6-8 items, total under 250ms. Only for first reveal after a user action, not on every render.
- **No animation on initial data render** of tables and lists unless it communicates something. No animation on content the user is trying to read or scan.
- **`will-change`** only transiently for heavy animated elements, never as a blanket rule. Avoid animating large blurs/box-shadows; animate opacity of a pseudo-element with the final shadow instead.
- **Reduced motion:** replace translate/scale with opacity fades or nothing; disable parallax, autoplay loops, and bouncy springs. Keep essential state-change feedback via color or instant swap.
- **Frame consistency:** if a page has one hero animation, everything else is still. One memorable motion moment at most per screen.

## 4. Specific animation recipes

- **Button loading:** label crossfades to spinner (opacity + 4px translate), button width locked so it doesn't jump, pointer events off.
- **Button success:** icon swap to check with a short scale-in (0.8 -> 1, 150ms), revert after ~1.5s.
- **Icon swaps** (copy to check, menu to close, play to pause): crossfade with slight scale (0.85-1) and optional 2-4px blur, 150-200ms.
- **Tabs / segmented control:** active indicator slides between tabs (transform + width, 200ms ease-in-out) rather than snapping; content crossfades.
- **Toggle/switch:** thumb translates with a quick spring and color transition 150ms; track color change, subtle press squish (thumb stretches ~10%) is allowed.
- **Checkbox:** check mark draws (stroke-dashoffset) in about 160ms, box fills with accent.
- **Accordion/disclosure:** grid-rows height animation 200ms plus content opacity; chevron rotates 90 or 180 degrees with the same timing.
- **Dropdown/popover:** scale from 0.96 and opacity 0 to 1, 120-160ms ease-out, origin at trigger; exit in 100ms.
- **Modal:** overlay fades 160ms; dialog fades and scales 0.97 to 1 plus 8px translate, 200ms; exit faster. Lock body scroll without layout shift (compensate scrollbar width).
- **Sheet (mobile/desktop drawer):** translate from edge with spring or ease-out 280ms; overlay opacity linked to drag progress; velocity-based dismiss.
- **Toast:** enter slide 12px + fade 200ms, stack with offset and slight scale for older toasts, swipe to dismiss, pause timer on hover.
- **Toast/undo timer:** thin progress line optional, subtle.
- **Number changes:** tabular figures plus a short vertical roll or crossfade (150-250ms) only for values that change because of an action. Count-up on first paint is banned unless it truly means something.
- **Tactile data:** scrubbing a chart moves a crosshair/value readout with a soft glow/tick (haptic tick on mobile); a card can turn/flip to catch light once as a tangible detail in high-stakes/fintech surfaces. Keep numbers readable and reduced-motion static.
- **List reorder / add / remove:** layout animation (FLIP) so rows glide, 180-240ms; removed rows collapse height after fade.
- **Skeleton to content:** crossfade 150ms, same dimensions, no jump.
- **Image load:** fade in 200ms from blurred/dominant-color placeholder; reserve aspect ratio.
- **Page/route transitions:** short crossfade or shared-element transition (View Transitions API) only when it explains navigation (list item to detail); otherwise instant.
- **Scroll-linked:** sticky header border/shadow fades in after 1-8px scroll; large title collapse on mobile; progress bars for long docs. A scroll-scrubbed video/image maps scroll progress to `currentTime`/frame in a `requestAnimationFrame` (never autoplay to hide it), a harmonica step list activates steps as progress passes beats, and an opening mosaic assembles once with transform/opacity (center grows, side tiles push out). No scroll-jacking; if JS or motion is disabled all content shows statically (poster, all steps open) and `prefers-reduced-motion` gives the static composition.
- **Drag:** element follows pointer 1:1, lifts slightly (shadow + scale 1.02) while dragging, drop target highlights, settle with spring.
- **Hover cards / link previews:** 400-600ms intent delay, fade 120ms.
- **Command palette:** opens in 120ms with scale 0.98 to 1 and fade; results update instantly with no list animation.
- **Loading bars/spinners:** top thin progress for route loads (2px, accent), small 16px spinner stroke 1.5-2px; never giant spinners. For waits over a few seconds, pair with text naming the current step ("Uploading 3 of 8 files"); uncertain waits feel longer.
- **Copy feedback:** button text or icon swaps to "Copied" for 1.5s; also announced to screen readers.
- **Success moments (real accomplishments only):** quick check-mark draw, subtle scale pulse; celebration (confetti or equivalent) only for rare milestones, ≤1.5s total, tap- or click-skippable, and static under reduced motion. Shared milestone definition: a real goal completion, a PR/rating, or a real-count milestone — never routine taps, app opens or day-1 habits. Keep earned progress deterministic; no random payout visuals in non-gambling products.
- **Staged reveal for earned outcomes:** 2-4 sequential beats of a real earned result (anticipation → progressive reveal → celebration), no fake randomness, each beat reveals real data; celebration ≤1.5s total; tap- or click-skip; `prefers-reduced-motion` shows the final state statically.
- **App home as showcase (used-weekly, not used-once):** a skeleton/empty shell or a generic header + equal cards/list is not a home design. The default home is the populated used-weekly state: one dominant hero object encoding the real value (ring/gauge, chart, large numeral, character or artifact) on a committed field, with real supporting modules and the primary action inside the same field. If the app has no such object, design one before laying out rows. `check.mjs` fails `app home not a showcase`.
- **Payoff and user-performed reveal:** a recurring real value delivery (recap, report, receipt, completed plan) is the peak-end surface: frame it as the real artifact and, where the tone fits, let the user perform the reveal (pull/peel/drag 1:1, spring release) instead of watching an autoplay animation. Always provide a visible button alternative, keyboard operation, tap-skip, and the final state statically under reduced motion; no fake randomness. Confetti is not required — a short reveal and subtle haptic carry it, and celebration stays milestone-only. Put the next real ask at the peak, not before value.

## 5. Typography and text details

- `-webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility;` on body; `font-optical-sizing: auto`.
- **Optical sizing of tracking:** negative tracking grows with size (about -0.01em at 24px, -0.02em at 32px, never tighter than -0.03em at display sizes; glyphs must not touch). Never apply display tracking to digits. Small caps text and tiny labels get slight positive tracking (0.01-0.02em).
- `text-wrap: balance` for headings, `pretty` for paragraphs; avoid widows and orphans in headlines.
- **Truncation:** one-line `text-overflow: ellipsis` with a tooltip or expand; multi-line `line-clamp` with "Show more" when content matters. Never truncate decision-critical text (amounts, dates, errors, legal names, action targets); keep the full value one tap/hover away.
- **Numerals:** `tabular-nums` for values aligned in columns or updating in place (tables, ledgers, timers, counters); proportional figures with normal tracking for a lone hero amount and for an editable currency field (tabular punctuation opens gaps around commas and periods); distinct zero in mono for IDs; proportional in prose.
- **Proper punctuation:** real apostrophes and quotes, en dash for ranges, minus sign for negatives (−), non-breaking space between number and unit (`4.5&nbsp;MB`), ellipsis character.
- **Letter-spaced uppercase** only for tiny, rare status labels; never as a default section label system.
- **Links in prose:** underline with `text-underline-offset: 0.2em` and `text-decoration-thickness: 1px`, low-alpha underline color that strengthens on hover.
- **Link cue is not colour alone:** nav and text links carry a non-colour cue (underline, arrow or icon) plus ≥3:1 contrast against surrounding text.
- **Font ink-box asymmetry:** some fonts carry unequal top/bottom glyph-box padding at `line-height: 1`. Measure computed top/bottom padding at 100% line-height and compensate with padding/line-box alignment, or pick another font, so vertical rhythm reads even.
- **Code and kbd:** mono at 0.9em with a subtle bg tint, 1px border, small radius; inline code never wraps awkwardly (`white-space: nowrap` for short tokens).
- **Optical alignment:** large headings and quote marks get slight negative margin-left so the visual edge aligns with the grid; text next to icons is aligned on x-height/center, not just box center.
- **Placeholder text** at lower contrast than values but still 4.5:1 where it carries meaning; never a label substitute.

## 6. Icons and alignment

- All icons in a set share stroke width, corner style, fill style (don't mix outline and filled randomly), optical size, and the surface treatment behind them (no scattering tinted circles). 16px icons paired with 13-14px text, 20px with 16px text; size to the adjacent line-height (a 24px line with a 24px icon), then tighten alignment.
- Standalone/ghost button padding: width roughly 2× height (e.g. 40px tall → 80px wide) as a starting guide; verify against the label.
- Align icon vertically with the first line's center; use `gap` of 6-8px. Icon-only buttons are square with equal padding, and have `aria-label` and a tooltip.
- Optical balance: play triangles and arrows are nudged 1px so they look centered. Circular icons in circles get consistent padding (icon is ~50-60% of the circle).
- Avatars: portrait imagery first (inline SVG or data URI, consistent crop/radius); initials on a muted tonal bg are the fallback only. Status dot with a 2px ring in the surface color; stacked avatars overlap with a ring.
- Badges/chips: height 20-24px, radius matching controls, text 12px weight 500, no all-caps, subtle tinted bg + text from the same hue, optional leading dot.
- Logos in a row are optically equalized (same visual weight and height), monochrome.
- Arrow or chevron icons point the correct direction in RTL (mirror horizontally).

## 7. Scroll, layout and overflow

- **Scrollbars:** thin, low-contrast on desktop (`scrollbar-width: thin; scrollbar-color`), only visible on hover/scroll for inner scroll areas, never default chunky gray bars in dark UI.
- **Scroll shadows/fades** at the edges of scrollable containers show that more content exists.
- **Sticky headers:** hairline border appears only when stuck (use scroll position or IntersectionObserver sentinel).
- **Whitespace before grid:** 12/8/4-column grids are guidelines, not laws; custom landing pages can break them. Use grids where content repeats (galleries, feeds, boards) and step columns by breakpoint (12 desktop → 8 tablet → 4 mobile). Whitespace and grouping do more for hierarchy than column alignment; the 4pt scale matters because it halves cleanly.
- `scroll-margin-top` for anchored headings under sticky bars; `scroll-behavior: smooth` only for anchor jumps and respecting reduced motion.
- `overscroll-behavior: contain` on modals, sheets, popovers and nested scrollers.
- `scrollbar-gutter: stable` to avoid layout shift when scrollbars appear.
- Full-height layouts use `100dvh`, not `100vh`, on mobile; sticky bottom bars use safe-area padding.
- No horizontal scroll on the page; wide tables scroll inside their container with a shadow cue.
- Reserve space for images, embeds, and async content (aspect-ratio, skeleton) to prevent layout shift.
- Use `min-width: 0` on flex/grid children that hold truncating text.
- Consistent gutter and max widths; align everything to the same left edge unless intentionally breaking the grid.
- Z-index scale as tokens (base, sticky, dropdown, overlay, modal, toast, tooltip); no 9999.

## 8. Theming details

- No flash of wrong theme: set the theme class/attribute in a tiny inline script in `<head>` before paint.
- Theme switching can crossfade colors in ~150-200ms, but disable transitions during the initial load and when toggling would cause every element to animate expensively.
- `color-scheme` is set so native controls, scrollbars and form fields match.
- Dark mode is its own design: lower border contrast, reduced shadow, desaturated accent, slightly lifted surfaces, image dimming optional, no pure white text (use 90-95%). Deep grounds can be tinted (purple/red/green), not only navy/gray. Chips: lower saturation/brightness in dark, flip text to the brighter step for hierarchy.
- Meta theme-color matches the page background; favicon works in both light and dark.
- Check every state (hover, focus, disabled, selected, error) in both themes.

## 9. Forms and controls details

- Input height equals button height in the same row; baseline and radius match.
- Hover on inputs raises border contrast a step; focus swaps to accent border plus soft ring; error shows danger border and message with an icon; transitions 100-120ms.
- Autofill styling overridden so browser yellow/blue fills match the theme.
- Caret color matches the accent (`caret-color`); `accent-color` set for native checkboxes/radios if used.
- Number inputs hide spinners unless useful; use `inputmode` and `autocomplete` attributes correctly; `enterkeyhint` on mobile.
- Select/dropdown menus match the app's popover style, with check marks for selected, type-ahead, and keyboard navigation.
- Checkbox/radio hit areas include the label; label click toggles.
- Character counters appear only when approaching the limit.
- Consequence helper text: under the field, say where the input goes / who sees it, not just format rules.
- Submit buttons show inline progress and success; on failure, scroll and focus the first error.
- Destructive buttons use the danger color only after a hover/press or when the destructive action is the main purpose; otherwise a neutral button that turns red in the confirm dialog.
- **Symmetric button padding:** vertical padding is equal top and bottom within 1px and never cramped — match the label and keep at least 10-12px vertical. Asymmetric control padding is a defect.

## 10. Mobile touch details

- Pressed state appears immediately on touch start (background step or scale 0.98), not on release; remove `-webkit-tap-highlight-color` flashes and replace with your own press state.
- `touch-action: manipulation` to eliminate double-tap zoom delay on controls; `user-select: none` on UI chrome.
- Haptics on selection, toggles, pickers, success, error, and long-press menu open (see `mobile.md`).
- Gestures track the finger; rubber-banding at scroll limits; velocity-based sheet dismissal; interactive back swipe.
- Long-press menus preview the item and give haptic feedback; show a visible alternative.
- Keyboard: input scrolls into view, CTA stays above the keyboard, `Done`/`Next` return keys wired, dismiss on scroll or tap outside where expected.
- Text inputs use 16px+ font to avoid iOS zoom on focus.

## 11. Loading and perceived speed

- Respond to every tap within 100ms, even if only with a pressed or loading state.
- Optimistic updates for reversible actions (toggle, reorder, archive) with rollback and error toast on failure.
- Prefetch on hover/intent (link hover, viewport near) so navigation feels instant.
- Skeletons mimic real layout; keep them visible at least ~300ms to avoid flicker (or delay showing for 150ms if the data is quick).
- Progress for long tasks: determinate bar with steps and time estimate; allow background and notification on completion. For jobs that outlive the screen, keep live OS presence (Live Activity / Dynamic Island / ongoing notification) with real named stages, a reachable stop/auto-stop, and a payoff-ready completion notification deep-linked to the result.
- Retain previous data while fetching new (stale-while-revalidate) with a subtle refreshing indicator.
- Debounce search 150-250ms, show results incrementally, keep the old results until new ones arrive.

## 12. Instant feedback system (every action responds)

**Law: no interaction is ever silent.** Every tap, click, keypress, drag, toggle and submit gets a visible (and on mobile, tactile) response within 100ms, even if the real work takes seconds. Feedback has three layers, and each action needs all that apply:

1. **Acknowledge (0-100ms):** the element itself reacts. Pressed state, icon motion, ripple/tone step, haptic on touch.
2. **Progress (100ms+):** if work isn't done, show it where the user's attention is: inline in the control (spinner replaces icon, button width locked), optimistic UI change, or a skeleton. Never freeze the screen.
3. **Result (on completion):** confirm the outcome in place first (icon becomes a check, row updates, number changes), then a toast only if the result is not already visible. Errors are shown at the source with a fix and a retry.

**Feedback matrix: use this for every control you build**

| Action | Acknowledge | Progress | Result |
|---|---|---|---|
| Button (instant action) | press scale + tone, icon nudge | none needed | state change in place |
| Button (async) | press scale, label stays | inline spinner swaps icon, width locked, pointer events off | icon becomes check 1.5s, or inline error + shake |
| Toggle / switch | thumb moves immediately | optimistic; rollback on fail | none if visible; toast on fail with retry |
| Checkbox / radio | check draws in, row tone step | optimistic | strike-through, count updates |
| Like / favorite / save | icon pop (scale 1.0 -> 1.25 -> 1.0), fills, count rolls | optimistic | persists; on fail revert with toast |
| Copy | icon swaps to check, label "Copied" | none | revert after 1.5s, announce to screen readers |
| Delete / archive | item collapses out, undo toast | optimistic | toast "Archived" with Undo for ~5s |
| Add item to list | row slides/fades in at its position, briefly highlighted (tone fades out over 1s) | optimistic row with pending style | pending style clears |
| Reorder / drag | lift (shadow + scale 1.02), neighbors glide | none | settle with spring |
| Form submit | button press + loading | fields locked | success state or focus first error |
| Field input | caret, focus ring, live formatting | validation after blur | inline check or error text |
| Navigation click | press state, active nav updates instantly | route progress bar or skeleton; keep old view until ready | new view fades in |
| Pull to refresh | rubber-band follow finger, spinner appears at threshold | spinner | "Updated just now" |
| Send message | message appears instantly (optimistic) with sending style | status dot | delivered tick / retry on fail |
| Menu / popover open | trigger shows pressed/open state, panel scales from trigger | none | focus moves into panel |
| Payment / irreversible | press + haptic, review step | processing screen with clear status | success screen + receipt, or failure with plain reason |
| Upload | file chip appears immediately | determinate progress bar, cancel | check + file ready |
| Search typing | results update as typed, previous results stay until new arrive | subtle top-bar loader | highlighted matches / empty state |
| Keyboard shortcut | the same visual feedback the click would give (+ toast naming the action if there's no visible change) | | |

**Implementation rules**
- Model every async control as a small state machine: `idle -> pending -> success | error -> idle`. Render each state explicitly. Pending locks re-entry (no double submit) but never blocks unrelated UI.
- **Minimum perceptible durations:** if an action finishes in under ~300ms, skip the spinner (just show the result). If a spinner is shown, keep it at least ~400ms so it doesn't flash. Success confirmations last ~1.2-1.8s then settle.
- **Optimistic by default** for reversible, high-success-rate actions; **pessimistic with clear progress** for money, deletes of unrecoverable data, and permissions.
- Buttons keep their size across idle/pending/success; swap content with crossfade (opacity + 4px translate, ~160ms), never resize.
- **Error feedback** is local: the failing control or row shows it (shake 2-3px for ~250ms or a danger tone flash, plus text), with a retry. Don't rely on a distant toast alone.
- **Keyboard and screen reader parity:** every visual confirmation also updates an `aria-live="polite"` region ("Copied to clipboard", "Project archived"). Focus moves sensibly after the action.
- **Haptics (mobile):** light on selection/toggle, medium on primary confirm, success/error patterns on results. Sound is off by default.
- If a visible result is already obvious (a row disappears, a number changes), don't add a toast. Toast only when feedback would otherwise be missing or the action is undoable.

## 13. Icon micro-interactions

Small icon motion makes the interface feel alive and confirms input. Rules: triggered by the user's hover, press or the action's result, never idle looping; 120-250ms; transform/opacity only; one motion per icon; subtle (2-4px translate, <= 15deg rotate, <= 1.25 scale); always disabled for reduced motion (fall back to an instant swap or fade). Use sparingly: primary actions and key moments, not every icon.

| Icon | Motion |
|---|---|
| Arrow in a link/CTA ("Continue", "View all") | nudges 2-3px in its direction on hover; returns on leave. (Only on arrows that already belong there; don't append arrows to everything.) |
| Chevron (disclosure / dropdown) | rotates 90 or 180deg with the content's open/close timing |
| Plus / add | rotates 90deg on press (becomes x for toggles) |
| Close (x) | rotates 90deg on hover, scales 0.9 on press |
| Send / submit (paper plane, arrow up) | on click translates up-right 4px and fades out, new icon (check) fades in |
| Copy | swaps to check with scale-in (0.8 -> 1); revert after 1.5s |
| Like / heart / star / bookmark | pop: scale 1 -> 1.25 -> 1 with spring, fill transitions to accent |
| Refresh / sync | rotates 360deg once on click; continuous while pending, stops on completion |
| Download | arrow dips down 3px, then returns; progress ring on long downloads |
| Upload | arrow lifts up 3px |
| Bell / notification | single small shake or swing only when a new notification arrives, plus badge pop-in |
| Settings / gear | rotates ~45deg on hover (once) |
| Eye (show/hide) | crossfade between eye and eye-off with 150ms scale |
| Menu (hamburger on desktop where it exists) | lines morph to x |
| Sort arrow | flips 180deg when direction changes |
| Check (success) | stroke draws in (dashoffset) ~200ms |
| Trash | lid lifts 2px on hover; item row collapses on click |
| External link | arrow nudges up-right 2px on hover |
| Loading (inside buttons) | 16px spinner, 1.5-2px stroke, replaces icon in the same slot |
| Toggle theme (sun/moon) | rotate and crossfade 200ms |
| Tab bar icon (mobile) | selected state fills the icon, tiny scale pulse (1 -> 1.1 -> 1) with light haptic |
| Pull-to-refresh arrow | rotates to indicate threshold crossed |

**Group hover:** icon motion triggers when the whole button/row is hovered (`.btn:hover .icon`), not only the icon.
**Don't:** bounce idle icons, spin decorative icons, animate more than one icon in a button, or add motion to every icon in a toolbar at once.

## 14. Polish pass checklist

Run this as a final pass after the main checklist. Walk through the UI with the mouse, keyboard, and (for mobile) touch:

- [ ] Nested radii are concentric; no mismatched corners
- [ ] Borders are low-alpha hairlines; images have inset edge outline; dark surfaces have subtle top highlight
- [ ] Shadows are layered, soft and only on floating layers; ring defines the edge
- [ ] Hover is a tone step on hover-capable devices only; transitions list specific properties; no `transition: all`
- [ ] Press states exist on all clickable elements (scale 0.97 or tone step)
- [ ] Focus ring visible, rounded to the element, consistent, and focus returns after overlays close
- [ ] Popovers/menus scale from their trigger; enter and exit both animate; exits are faster
- [ ] FAQs/disclosures animate open and close (height/opacity + icon rotation), reduced motion instant
- [ ] State-swapping artifacts keep a fixed/reserved frame height with no layout jump (approval→outcome, results⇄error, preview⇄empty)
- [ ] Durations 80-320ms; ease-out in, ease-in out; springs only for gestures; reduced motion handled
- [ ] Only transform/opacity animated; height uses grid-rows or measured animation
- [ ] Icon swaps, loading buttons, tab indicators, toggles, accordions, toasts have considered micro-animations
- [ ] Row actions appear on hover and on focus-within; touch has a visible alternative
- [ ] Tooltips have delay logic and shortcut hints; none on touch
- [ ] Tabular numbers, balanced headings, real punctuation, non-breaking spaces before units
- [ ] Truncation handled with tooltip or expand; flex children have `min-width: 0`
- [ ] Scrollbars styled; sticky header border appears on scroll; overscroll contained; no layout shift from scrollbars or images
- [ ] Theme loads without flash; both themes verified in every state
- [ ] Input and button heights match; autofill, caret and selection colors are on-brand
- [ ] Affordance audit passes without instructions; selected/disabled/clickable read clearly; picker selections stay in place when toggled; submenu corridor present
- [ ] Shadow strength steps with elevation; no overlay flattens imagery; icon fill/background consistent and sized to line-height
- [ ] Filters have Clear all; helper text states consequences; no decision-critical truncation; empty/error states offer an exit route
- [ ] Dark mode chips dimmed and text flipped; deep grounds may be tinted
- [ ] Touch: instant pressed state, `touch-action: manipulation`, haptics at meaningful moments, 16px+ inputs
- [ ] Every interactive element acknowledges within 100ms; async actions follow idle -> pending -> success/error with locked button size
- [ ] Feedback matrix applied: optimistic where safe, inline results before toasts, local error feedback with retry, aria-live announcements, haptics on mobile
- [ ] Key icons have purposeful micro-motion (arrow nudge, chevron rotate, copy-to-check, like pop, send fly-out), subtle and disabled under reduced motion
- [ ] Font ink-box asymmetry measured and compensated; headings and body sit optically even
- [ ] Button vertical padding symmetric within 1px and ≥10-12px; no asymmetric control padding
- [ ] Link cue is non-colour (underline, arrow or icon) with ≥3:1 contrast against surrounding text
- [ ] Earned outcomes use a 2-4 beat staged reveal of real data; celebration ≤1.5s and skippable; milestones are real goal/PR/rating/real count, never routine taps/app opens/day-1 habits
- [ ] Nothing animates that the user didn't cause, except at most one deliberate moment per screen
