# Mobile app design rules

Read before designing any iOS, Android, React Native, Flutter, SwiftUI, or Jetpack Compose screen. Default lean for consumer and fintech apps is Revolut (see `brands.md`). A mobile app is not a shrunken website: it is thumb-driven, interrupted, one-handed, and judged in two seconds.

## 1. Platform stance

- **Pick native conventions per platform, then add brand on top.** Use the system navigation model, back gesture, share sheet, pickers, haptics, permission dialogs, and system fonts' scaling behavior. Brand lives in color, type, iconography, and motion tone, not in reinventing the back button.
- **Cross-platform (RN/Flutter):** one design language is fine, but respect the platform gestures: iOS edge-swipe back, Android system back and predictive back, safe areas, status bar style, keyboard behavior.
- iOS: large titles collapse on scroll in top-level lists, tab bar at the bottom, sheets slide up with a grabber, SF Symbols style icons. Android (Material 3): top app bar, bottom navigation bar or rail on tablets, FAB only for the single main create action, dynamic color optional.
- Never bake a fake status bar, notch, home indicator, or device bezel into a real screen.

## 2. Layout and ergonomics

- **Safe areas:** respect top and bottom insets, the home indicator, and the keyboard. Primary content never sits under system UI. Sticky bottom CTAs sit above the home indicator with padding.
- **Thumb zone:** primary actions in the bottom third. Destructive or rare actions are farther away. Don't put the only way out of a screen in the top corner on a tall phone, and also support back-swipe.
- **Touch targets:** minimum 44x44pt (iOS) and 48x48dp (Android), with at least 8pt between adjacent targets. A small visual icon can have a larger hit area.
- **Spacing:** 4pt base, 16pt screen margins (20-24 on large phones), 8pt within groups, 24-32pt between groups. List rows 56-72pt tall for rich rows, 44-52 for simple ones.
- **Screen scaffold:** title (or large title) at top, a single scrolling content area, optional sticky bottom action bar. One primary action per screen.
- **Tablets and foldables:** don't stretch phone layouts. Cap content width, use two panes (list and detail) for iPad and large Android.
- **Orientation:** support portrait by default; support landscape where content demands it (video, charts, tablets).

- **Mobile scale is not desktop scale.** iOS base body is 17pt vs macOS 13px: phone type and spacing stay the same or get *larger*, never shrink the desktop scale to fit. Never inherit a compact desktop type ramp on a phone.
- **One screen, one job** (home is the only exception). Settings is only settings; the editor is only the editor. Do not add "recent items", suggested templates, or promo chrome to a focused screen; a new need gets a new screen or a bottom sheet, not extra layout.
- **One direction per section.** A desktop dashboard can be 2D (rows × columns); mobile picks ONE direction per section — vertical stack OR horizontal scroll off-page. Never both. Convert desktop 2D grids this way before laying out the phone.
- **Art-directed mobile media & motion:** give media its own phone composition — vertical video/image crops (`<picture>`/`<source media>`), hide side tiles in a mosaic opening and keep tiles above/below the center, replace a scroll-linked sideways carousel with a finger-drag carousel as the page scrolls down, and use a full-screen menu when a desktop category menu has image previews. Keep the opening moment but simplify it for the phone.
- **Four building blocks:** cards, text/links, images, inputs. Group content with whitespace in place of containers. Never double-nest cards (padding on padding) — if a card must hold a card, drop the outer container or replace it with a section heading + spacing.
- **Portraits, not initials:** where a screen shows people (invites, collaborators, approvals), use portrait imagery; initials are the fallback only.

## 3. Navigation

- **Bottom tab bar** for 3-5 top-level destinations, always visible at the root level, labels always shown with icons. State of each tab is preserved when switching.
- **Stack navigation** inside tabs, with the back gesture always working. No hamburger drawer for primary navigation.
- **Sidebar-as-home** when there are more important destinations than 3-5: turn the menu into a page (recent items at top, counts/actions on the right, big search or primary action at the bottom), Notion-style, instead of crowding the tab bar.
- **Contextual action bars:** root screens keep the tab bar; detail and editing screens hide it and reveal screen-specific actions (formatting, share, confirm + close), animating the swap. Always keep a visible way back. Sheets and pickers show only their two actions.
- **Sheets** (bottom sheets) for secondary choices, pickers, filters, and short forms. Sheets have a grabber, can be swiped down, and have a detent (half, full). Full-screen modals only for self-contained tasks (compose, camera, multi-step flows) with an explicit close or cancel.
- **Deep links:** every meaningful screen is addressable. Notifications open the exact screen.
- **Search:** pull-down or top search field on list screens; recent searches; instant results.
- Tab bar badges only for real, actionable counts.

## 4. Typography (mobile)

- Use the platform font or one brand sans with solid fallbacks. Define roles, not sizes: largeTitle, title, headline, body, callout, subheadline, footnote, caption, and a dedicated `amount` role for money.
- Rough sizes: body 16-17pt, secondary 14-15, caption 12-13, title 22-28, large title 32-34, hero amount 40-56. Weights 400/500/600/700, bold reserved for money and key numbers.
- **Support Dynamic Type (iOS) and font scale (Android) up to at least 200%:** layouts wrap or reflow, nothing truncates critical info, no fixed-height text containers. Test at the largest accessibility size.
- Tabular figures for values that align in columns or update in place (lists of amounts, timers, counters); right-align amounts in lists. A lone hero amount and an editable currency field use proportional figures with normal tracking (tabular punctuation opens gaps like `$4 , 280 . 00`).
- Sentence case. Max 2 lines for titles in lists; use ellipsis only where full text is available elsewhere.

## 5. Color, surfaces and depth (mobile)

- Support light and dark following system. Dark uses dark neutrals (not pure black unless the brand wants OLED black with elevated gray tiles), light uses soft off-white backgrounds with white tiles, or the reverse; choose one grouping approach.
- Group content in **tiles/cards** with 12-20pt radius, 16pt padding, subtle tone difference from the background; no heavy shadows, no borders unless needed for contrast.
- One accent color for primary action and selection. Semantic colors (green gain/in, red loss/out, amber warning) always paired with sign, icon, or text.
- User personalization, when offered: 2-5 curated accent/theme presets, never free-form colours; every preset passes contrast in the active mode; save the choice with the user's data and include it in export.
- Never convey state by color alone. Minimum contrast 4.5:1 for text, 3:1 for icons and controls.
- Scrim behind sheets at about 40% black. Blur materials only where the platform uses them (navigation bars, tab bars), never as decoration.

## 6. Components

**Primary button:** full-width in a sticky bottom bar, 52-56pt height on mobile, radius matching tiles or fully rounded (pick one and keep it), verb-first label, loading state inside the button (spinner replaces label, width unchanged), disabled state with reason when not obvious.

**Quick action row (home):** 3-5 circular or rounded-square buttons (56-64pt) with icon and one-word label beneath. Order by frequency. Top-level, always visible.

**List row:** leading visual (avatar, merchant logo, or icon in a tinted circle), title, optional subline in muted text, trailing value or chevron. Whole row is the tap target. Swipe actions are shortcuts only; each must also exist in a visible place (detail screen or long-press menu).

**Section header:** sticky, sentence case, muted, with optional "See all" on the trailing edge.

**Segmented control / chips:** for switching views or filtering. 2-4 segments, labels short. Chips scroll horizontally with edge peek showing more exists.

**Input:** 52-56pt height, visible label (floating or above), appropriate keyboard type (numeric, email, phone), autofill and content type hints, inline error text below, clear button when useful. Never block the keyboard with the CTA; the CTA rides above the keyboard.

**Custom amount keypad:** for money entry, a large amount at the top (proportional figures and normal tracking since it is an editable currency field; scales down as digits grow), currency selector beside it, a 3x4 keypad (digits, decimal, delete) at the bottom, live validation (balance, limits) in a muted line under the amount, and the continue button above the keypad or in the sticky bar.

**Toggle / switch:** immediate effect with feedback; label states what it controls, not on/off.

**Bottom sheet:** title, optional close, content, one primary action. Don't stack sheets on sheets.

**Toasts/snackbars:** short, with optional Undo, auto-dismiss in about 4s, don't cover the primary action.

**Empty state:** first run is onboarding: make the empty state dominate the screen, point at the primary add button (arrow/callout), and teach the flow with one small popover — not cards inviting content. A no-results state says what was searched, suggests fixes/clear filters, and offers an exit action. One icon or simple illustration max.

**Skeletons:** match the final layout; shimmer subtly or not at all with reduced motion.

**Pull to refresh:** on any list showing remote data. Show last-updated time in dense data screens.

## 7. Money and number screens

- Amount hierarchy: the number is the hero. Currency symbol smaller than the figure; decimals smaller or muted. Format by locale (grouping and decimal separators, symbol placement). Show the sign for outgoing amounts, plus for incoming; never rely on color alone.
- Use consistent minor-unit math (never floats) in logic; display is separate from storage.
- **Review step before irreversible actions:** recipient, amount, fee, exchange rate, total, arrival time. Then biometric or PIN. Then a success or failure screen that states what happened, with a receipt and a next action.
- **States everywhere:** pending, processing, completed, failed, reversed. Each has a distinct label and icon, a muted treatment for pending, and a plain explanation with an action for failed.
- **Privacy:** long-press or tap to hide balances; mask card numbers by default with a reveal that requires auth; hide sensitive content in the app switcher; don't put amounts in lock-screen notifications unless the user opts in.
- Limits, fees and FX rates are shown before commitment, in plain language.
- Never use dark patterns: no hidden fees, no pre-checked upsells, no confirm-shaming.
- Charts: sparkline or simple area on home, interactive scrubbing on detail with haptic ticks, period chips (1D, 1W, 1M, 1Y, All), clear current value and change vs period, color for direction with sign.

## 8. Onboarding and auth

- Show value in the first screen, not a 5-slide tour. At most 3 intro screens, always skippable, or none.
- Ask for the minimum at each step; one question per screen; progress indicator for multi-step; allow back.
- **Personalization intake (exception):** only for habit, learning, wellness or recommendation products whose default depends on the user: 2-4 skippable questions, one per screen, answers change the next screen ("Your 10-minute plan"), answers editable in Settings. Distinct from intro/tour slides, which stay ≤3 or none.
- **Contextual entry onboarding:** if the app can open from a widget, share link, referral, campaign or in-app promo, the first screen reflects that entry reason and routes to the matching first value in the fewest steps; each entry path names its own activation event. One generic welcome for every entry path is a gap.
- **First-run states:** design and test the loading skeleton, load-error retry, offline banner (local-only scope named plainly) and blocked-action explanation as real states, not only in prose.
- First-session value is a real generated or logged output in place on the product screen — no tour recap and no congratulations screen.
- **Core-feature proof in onboarding:** if the core feature has a test, recording, or minimum-input gate, run its first success inside onboarding while intent is high; never end on "not enough" or a spinner that gives up. Preserve the attempt, state the real minimum, and show a real sample output/demo so the user sees it works and what they get before entering the app.
- Permissions: ask in context, right when the feature needs them, with a one-line pre-prompt explaining why. Never ask for notifications on first launch.
- Auth: support passkeys/biometrics, social/system sign-in where relevant, OTP with auto-fill and paste, "resend in 30s" timer, clear error copy. Don't clear forms on error.
- KYC/ID flows: explain why, show what you'll need up front, camera overlays with live guidance, retry without restarting, and clear status after submission.

## 9. Motion and haptics

- Motion has a job: show where something came from or went, confirm an action, or preserve continuity. 150-350ms, ease-out for entering, spring for sheets and drags. Gestures track the finger 1:1.
- **Gesture recipes:** back-swipe moves the outgoing screen ~35% while the background slides/fades (cancel below threshold, commit past it); a bottom sheet zooms the background slightly out and back in on dismiss; swipe up to search; long-press dims/blurs the rest of the screen and gives a slight zoom or peek preview with a light haptic. Hidden gestures are never the only path — give a visible alternative and a first-run hint teaching the gesture.

- Shared-element transitions for tile to detail are good when they clarify; otherwise a standard push.
- Number change: brief roll or crossfade, only when value changes due to an action.
- Haptics: light impact on selection and toggles, medium on confirm, success pattern on completed payment, error pattern on failure. Never haptic spam.
- Respect Reduce Motion: replace movement with fades.
- No looping decorative animation. Celebration animation (confetti/lottie) only after a real milestone, capped at **≤1.5s**, tap-skippable, and a static frame under `prefers-reduced-motion`. A milestone is first completion of a real goal, a new PR/rating, or a real-count milestone (e.g. 100 sessions); routine taps, app opens and day-1 habits do not qualify.
- **Payoff reveal:** for recurring real value (recap, report, receipt), make the payoff artifact worth opening — user-performed peel/drag or a 2-4 beat reveal of real data, subtle haptic, framed as the real record; always offer a visible button alternative, keyboard operation, tap-skip and a static reduced-motion state. Confetti is not required; celebration stays milestone-only.

## 10. Performance and resilience

- Perceived speed first: render cached content immediately, then refresh; optimistic updates for low-risk actions; skeletons not spinners.
- Offline and poor network: show last known data with a "last updated" label and a clear offline banner; queue safe actions; block unsafe ones with explanation; retry button on errors.
- Images: sized to display, cached, blurhash or color placeholders.
- Lists: virtualized, stable keys, pagination or infinite scroll with end-of-list state.
- Avoid layout shift when data loads.
- **Async jobs that outlive the screen:** keep real OS presence while the user leaves — iOS Live Activity / Dynamic Island (`ActivityKit`) or Android foreground-service ongoing notification progress; show only real implementable stages ("Transcribing → Anonymizing → Summarizing"), never a mockup promise. Keep stop/cancel reachable and auto-stop runaway jobs (e.g. a recording hard cap). Send the completion notification when the payoff is ready (not at submit) and deep-link to the exact result screen; ask notification permission at the action, never first launch.

## 11. Accessibility (mobile)

- Every control has an accessibility label, role, and state (VoiceOver/TalkBack). Group row elements into one focus item with a sensible spoken order ("Coffee shop, Food, minus 4.50 euros, pending").
- Decorative images hidden from assistive tech; meaningful images have descriptions.
- Support Dynamic Type/font scaling, Bold Text, Increase Contrast, Reduce Motion, Reduce Transparency, and screen readers. Don't rely on gestures alone; offer a visible alternative.
- Focus order logical; modals trap focus; announce dynamic changes (toasts, errors).
- Touch targets and spacing as above; avoid time-limited interactions or provide extension.

## 12. Platform code notes

- **SwiftUI:** use semantic colors and `Font.TextStyle`, `.dynamicTypeSize`, `safeAreaInset(edge: .bottom)` for sticky CTAs, `NavigationStack`, `.sheet` with `presentationDetents`, `sensoryFeedback`, `monospacedDigit()` for numbers; for async jobs that outlive the screen use an `ActivityKit` Live Activity / Dynamic Island with real named stages and a stop intent, and deep-link the completion notification to the result. Define a `Theme` with color/spacing/radius tokens, no magic numbers in views.
- **Jetpack Compose (Material 3):** `MaterialTheme` with custom `ColorScheme`, `Typography`, `Shapes`; `WindowInsets` for edge-to-edge; `ModalBottomSheet`; `Modifier.semantics`; `TextUnit` in sp so fonts scale; tabular figures via `fontFeatureSettings = "tnum"`; for async jobs use an ongoing foreground-service/notification progress with named stages, a stop action and a completion deep link.
- **React Native:** one `theme.ts` with tokens; `SafeAreaView`/`react-native-safe-area-context`; `KeyboardAvoidingView`; `Pressable` with `hitSlop` and pressed styles; `allowFontScaling` left on; `accessibilityLabel/Role/State`; `FlatList` with `getItemLayout` when possible; platform navigation via React Navigation or Expo Router; `fontVariant: ['tabular-nums']`; haptics via `expo-haptics`. Prefer native tab bars and platform materials where the runtime provides them (e.g. Expo native tabs, iOS 26 liquid-glass tab bar) over rebuilding them in JS; keep gesture-driven sheets, press feedback, haptics and reduced motion native.
- **Flutter:** `ThemeData` + `ThemeExtension` for custom tokens; `SafeArea`; `MediaQuery.textScalerOf`; `Semantics`; `FontFeature.tabularFigures()`; `showModalBottomSheet`; use platform-adaptive widgets where it matters.
- Single token source: see `assets/tokens.json`, map it into each platform's theme.

## 13. Mobile slop audit (in addition to the main one)

Remove: web navbar on a phone, hamburger as the main nav, 6+ bottom tabs, cards with drop shadows stacked down a screen, gradient hero banners on app home, emoji icons, stock illustrations on every empty state, 5-slide onboarding before value, tiny gray text below 12pt, centered body text, tap targets under 44pt, fixed pixel layouts ignoring font scale, confetti on trivial actions, and a bottom tab bar that changes between screens.

## 14. Full apps: screen map and state matrix first

A landing page is one surface; an app is a shell, a screen map, a state matrix. Write them before any UI.

**Shell:** phone = bottom tab bar (3-5 equal cells, one active state, never a filled pill crossing the bar; a raised primary action is a circle above the bar), top bar, one primary action in thumb reach. Desktop = sidebar of 4-6 destinations, top bar with context and primary action. The shell paints immediately, screens show skeletons, the primary action is never blocked by a secondary fetch.

**Screen map** (one row per screen, add a screen only when it has a distinct job):

| Screen | Route | Purpose | Primary | Secondary | States |
|---|---|---|---|---|---|
| Home | `/` | the one number and the next action | open the main job | filter | empty, loading, error, success |
| List | `/items` | scan and act on records | open a record | create | empty, loading, error |
| Detail | `/items/:id` | act on one record | edit or complete | back | loading, error, deleted |
| Create/edit | `/items/new` | add or change | save | cancel | validation, saving, error |
| Settings | `/settings` | preferences, account | save | reset | loading, saved, error |

**State matrix:** for each screen write default, loading, empty, error, success and partial (stale data marker) before drawing it. Empty and error states name the recovery.

**Optional rows — only when the recorded stance matches:** for `habit`/`combined`, habit states active / grace-rest / recovered / missed with the one-tap recovery action; for `social`/`combined`, a community screen row with real-or-marked counts, an empty state first action and an exit route. Otherwise skip. See §15 and `surfaces.md` §14/§17.

**Overview hero (home):** one dominant object, not a dashboard of equal panels: the one numeral the user came for plus one visual that encodes it (a ring, arc or segmented bar with the exact legend beside it), on a committed surface (ink, accent, pale tint or deep tonal panel, never a flat white card with a highlighted number). The default home is the **populated used-weekly state**, not a skeleton/empty shell or a generic list: design a cool, memorable showcase (ring/gauge, chart, large value numeral, character or real artifact) with real modules around it; `check.mjs` fails `app home not a showcase` when the home lacks that anchor or is sparse. The primary action sits under the number inside the same field; secondary panels are quieter and start below. Ring/done semantics: name the target, show the exact amount remaining, end in a single completion state that rests (the ring completes and stops animating), keep paused goals shown as complete, and use no loss-focused "so close" push. The ring draws or the number counts once on entry, then rests. Test: remove everything else; the hero alone should say what the product is and what to do next. Populate the screen to its lower third with a real secondary state before the tabs; a screen that is 60% blank below the list is an unfinished demo.

**Navigation depth and return:** the primary job is one tap from home and at most two levels deep; back restores scroll, tab and filter; every screen reached from the top bar or a deep link has a visible way back.

**Reuse, don't reimplement:** when working logic exists (state model, routes, storage keys, handlers, validation), keep it and restyle. A design pass that rewrites business logic is out of scope.

## 15. Habit and retention, bounded (conditional)

Apply only when `STYLE.md` records `Retention stance: habit`, `social` or `combined`; the default is `none`. Never add points, badges, streaks, leaderboards or community by default — a marketing page, quiet work tool, utility or one-off flow stays `none` unless the brief explicitly asks otherwise.

- Before drawing screens, write in `STYLE.md`: the stance line — `Retention stance: none | habit | social | combined`; for `habit`/`social`/`combined`: `Natural return moment`, `Payoff moment` and `Peak-end ending` (required by `plan_check.py` for those stances); for `habit`/`combined`: the Trigger → Action → Reward → Return loop (see `surfaces.md` §14), anchor and cadence, streak style (none / heatmap / streak with pause-rest-freeze), notification stance (opt-in when set); for `social`/`combined`: community cohort and opt-in.
- Retention rules live in `surfaces.md` §14 and §17; don't restate them here. What mobile adds: the state matrix rows in §14 (active, grace-rest, recovered, missed; recovery action one tap, no penalty), the celebration cap and milestone definition in §9, the ring/done semantics above, and Settings rows for pausing goals, editing intake answers, one-tap export and delete via confirmation in ≤2 taps.
- No default points, badges, leaderboards or community; each appears only when its stance-specific rule in `surfaces.md` §14/§17 is satisfied.
