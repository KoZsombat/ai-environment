# Reference leans

Read this when choosing which aesthetic lean to use. Five leans: Linear, Vercel, Ramp, Notion, Revolut. These describe *principles observed in public product design*, not exact specs. Don't reproduce logos, brand illustrations, or copy. Values are starting points; tune with the token sheet.

## Linear lean: dense, dark, keyboard-first tools

Use for: issue trackers, project tools, admin and ops apps, developer tools, anything used all day.

- **Surface:** dark by default (very dark cool neutral, not pure black), light theme equally polished. Elevation by slightly lighter surfaces plus 1px low-contrast borders.
- **Accent:** a single desaturated indigo/violet-leaning or blue accent, used sparingly for selection, focus, and primary action. Status uses small colored icons (circle, half circle, check) rather than big colored badges.
- **Type:** Inter-class sans, 13px UI base, weights 400/500, tight tracking on headings, small muted secondary text. Mono for IDs.
- **Density:** 28-32px rows, compact controls, small icons (14-16px), generous hit areas via padding not size.
- **Interaction:** Cmd+K palette, single-key shortcuts shown inline, instant optimistic updates, hover row actions, drag to reorder, subtle 100ms transitions.
- **Marketing:** dark hero with a large, precise product screenshot built from real UI, thin borders, faint gradient or grid glow used once, concise headline, sections that each show one capability with a bespoke visual.
- **Copy:** terse, confident, concrete. Short sentences.

## Vercel lean: stark, developer, monochrome

Use for: developer platforms, infra, docs, CLIs, anything technical.

- **Surface:** pure-ish black and white with a gray scale between; hairline borders; subtle grid or dot patterns as structure. Both themes first-class.
- **Accent:** almost none. Color appears only as status (blue for info/link, green for ready, red for error, amber for warning) and the occasional focused highlight.
- **Type:** Geist-class sans and mono, large tight headlines (weight 600, tracking about -0.04em), mono for code, commands, timestamps, and deployment IDs.
- **Components:** crisp 6px radius, outlined secondary buttons, black/white primary, code blocks with copy buttons, command snippets (`npx ...`) as CTAs, status dots, tabs with underline indicator.
- **Marketing:** big headline, one install command or deploy button, real dashboards and logs as visuals, bento layouts with varied cell sizes.
- **Copy:** technical, specific, numbers backed by something real.

## Ramp lean: confident fintech, numbers-forward

Use for: finance, payments, B2B ops, analytics, anything where trust and clarity of numbers matter.

- **Surface:** light, clean, warm-leaning off-white or white; strong dark text; one bold brand accent (a bright yellow-lime in the real brand; pick your own) applied with discipline on key CTAs or highlights, balanced by lots of neutral.
- **Type:** crisp grotesque sans, big confident headlines, tabular numerals in tables and aligned columns (proportional for a lone hero figure), large metric figures with small labels and deltas.
- **Components:** clean tables with strong alignment, receipts/transaction rows, status chips, inline charts, approvals flows, card visuals built from real UI.
- **Marketing:** outcomes with numbers ("how much was saved") only when sourced; product UI front and center; short punchy sections; strong, simple CTA.
- **Copy:** direct, business-literate, benefit stated in money, time, or error reduction.

## Notion lean: warm, document-like, friendly neutral

Use for: docs, notes, wikis, content tools, onboarding, consumer-friendly productivity.

- **Surface:** white or warm off-white with soft gray text hierarchy; dark theme is a soft charcoal. Minimal borders, hover backgrounds reveal structure.
- **Accent:** a restrained blue for links and selection; a palette of soft tinted backgrounds + matching text colors (gray, brown, orange, yellow, green, blue, purple, pink, red) for tags and callouts only.
- **Type:** clean sans for UI, optional serif or mono page style for content, comfortable 16px body, 1.5+ line-height, 680-720px reading column.
- **Components:** block handles that appear on hover, slash menu, inline databases, callouts, toggles, breadcrumbs, simple sidebar tree.
- **Marketing:** friendly, a little playful illustration is acceptable here but must be hand-drawn style and sparingly used; strong product screenshots; real template examples.
- **Copy:** warm, plain, second person, short.

## Revolut lean: mobile-first money app, bold and fast

Use for: fintech, banking, wallets, trading, crypto, budgeting, any consumer app where money moves and the phone is the main device.

- **Surface:** often dark-first with a light theme equally supported; large flat blocks of neutral, soft-rounded tiles (radius about 16-20px on mobile) grouped into clear modules. Depth from tone steps, not shadows.
- **Accent:** one saturated colour reserved for primary actions and key highlights (choose your own; don't assume the category colour). Green/red appear only for money direction and status, and always with a sign or icon, never color alone. Note the marketing site is different from the app: per measurements in the user's own reference library (Dec 2026), Revolut's site is near-monochrome (white and near-black ink), with one oversized display line (about 88px, weight 500), a single near-black pill as the action, and the product render behind the text rather than in a card, with no saturated accent above the fold. Treat that as the marketing lean and the density/quick-action/transaction patterns above as the in-app lean.
- **Type:** a confident geometric/grotesque sans with a very bold weight for money. The account balance is the largest thing on the home screen (about 40-48pt, weight 600-700, proportional figures with normal tracking; tabular only where amounts align in a list), with the currency and small secondary text in muted tone.
- **Home pattern:** balance block at the top, then a row of 3-5 round quick actions (add money, move/transfer, details, more) with labels beneath, then modules: cards, accounts, savings, analytics, then a recent transactions list. Modules are reorderable and collapsible, so each one is self-contained.
- **Transaction rows:** merchant logo or category glyph in a circle on the left, merchant name plus a muted subline (category, time, status) in the middle, amount right-aligned on the right with currency, and a muted treatment for pending. Grouped under date headers.
- **Flows:** one decision per screen, big amount input with a custom keypad, a review screen showing recipient, amount, fee and total, biometric confirm, then a clear success state with the next action. Always shows fees and exchange rate before confirming.
- **Interaction:** bottom sheets for secondary choices, haptics on confirm and error, pull to refresh, swipe back always works, skeletons for loading, long-press on a balance to hide it, subtle number roll animations only when the balance changes.
- **Delight, controlled:** celebratory moments are allowed after a real accomplishment (first top-up, goal reached) and kept short. Everything else is quiet.
- **Copy:** short, direct, human. "Money's on its way" beats "Transaction initiated successfully". Plain explanations of fees and limits.

## Fintech field notes (from the user's own reference library; qualitative unless stated)

- **Monzo:** the balance is the hero; a 48px weight-800 headline with one pill; calm white field, coral used for action and category only; tabular amounts; bottom tabs in the app.
- **Wise:** a huge factual headline (about 100px) and one green action; flat colour bands; the fee and quote are shown before confirming, and that is the meaningful transition.
- **Cash App:** one committed colour field, a giant handle and one action; no cards, no feature grid; quick press feedback and one success state.
- **Robinhood:** the chart and price are the hero (one number, one range, one action); green for positive and action, red only for negative; chart draw and a short count-up on value change; back preserves the chart range.
- **Apple Wallet:** the stack is the product, one pass at a time on a black stage, detail as a layer, back reverses the depth.

## Blending

- Linear + Vercel: dark developer tool. Use Vercel's mono and stark palette, Linear's density and keyboard model.
- Revolut + Ramp: consumer fintech plus business spend tools. Revolut's mobile patterns and number typography, Ramp's tables and approvals on the web side.
- Revolut + Linear: dense but friendly pro-trader or power-user mobile app.
- Ramp + Notion: friendly finance/ops tool. Ramp's number typography and tables, Notion's warmth and softer neutrals.
- Avoid blending more than two. Pick one for the surface and type, the other for interaction or content patterns.

## Things all five share (the real "secret")

1. Real product UI is the hero visual.
2. Neutrals dominate; one accent.
3. Tight, consistent type and spacing systems.
4. Thin borders, minimal shadow, small radii.
5. Concrete, plain copy.
6. Obsessive interaction polish: states, focus, keyboard, speed.
7. Every section is different because the content is different.
