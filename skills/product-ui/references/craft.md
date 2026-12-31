# Craft: UX psychology, ethics, copy and ship checklist

This is the quality bar for generation and review. It explains why the workflow and lint rules exist; it does not prescribe a visual style. Technical specs live in `systems.md`.

Sources: Nielsen Norman Group 10 usability heuristics (https://www.nngroup.com/articles/ten-usability-heuristics), NN/g cognitive load in forms (https://www.nngroup.com/articles/4-principles-reduce-cognitive-load), NN/g AI prototyping (https://www.nngroup.com/articles/ai-prototyping), Laws of UX (https://lawsofux.com/), Baymard inline validation (https://baymard.com/blog/inline-form-validation), CMS error validation (https://design.cms.gov/patterns/Forms/error-validation), loading/empty/error states (https://rohullah.me/blog/loading-empty-error-states-ux), Deceptive Design (https://www.deceptive.design/), WCAG 2.2 (https://www.w3.org/TR/WCAG22/), EU Digital Fairness proposal COM(2026) 1100 (https://eur-lex.europa.eu/legal-content/EN/TXT/HTML?uri=CELEX:52026PC1100), EDPB deceptive design guidelines (https://www.edpb.europa.eu/system/files/documents/2023-02/edpb_03-2022_guidelines_on_deceptive_design_patterns_in_social_media_platform_interfaces_v2_en_0.pdf), CHI dark-pattern ontology (https://dl.acm.org/doi/full/10.1145/3613904.3642436).

## UX psychology: what to apply

| Principle | Rule for the page |
| --- | --- |
| Jakob’s law | Behave like patterns people already know for navigation, forms and controls; invent only where it helps. |
| Hick’s law | Fewer choices per step; recommend one option; hide irrelevant actions behind disclosure. |
| Fitts’s law | Big targets; main action close to where the eye or thumb already is. |
| Doherty threshold | Acknowledge input within ~400ms; show immediate pressed/progress state. |
| Chunking | Group long forms/lists; one idea per group; progressive disclosure. |
| Von Restorff | The one important thing looks different; keep other surfaces quiet. |
| Serial position | Put key items first and last; place primary action at decision points. |
| Goal gradient | Show progress; make the final step feel near. |
| Zeigarnik | Save drafts; offer to resume unfinished work; never wipe input. |
| Peak-end | Make the success moment and ending clear and satisfying. |
| Aesthetic-usability | Polish buys patience but never fixes broken flows. |
| Defaults | Set defaults in the user’s favour; most people keep them. |
| Recognition over recall | Keep options and needed context visible; do not make users remember from another step. |
| Error prevention | Remove error-prone conditions; confirm only irreversible/expensive actions. |
| User control | Undo, cancel, close, escape hatch and export where relevant. |

NN/g heuristics to check: visibility of system status; match between system and real world; user control and freedom; consistency and standards; error prevention; recognition rather than recall; flexibility and efficiency; aesthetic and minimalist design; help users recognise/recover from errors; help and documentation.

## States and feedback

Write every state before styling: default, hover, press, focus, disabled, loading, empty, error, success; add selected, long-text and offline where relevant. Reserve layout height so swaps do not jump. Skeleton loaders echo content shape (rows, cards, text lines), not a spinning logo. Empty states say what appears here, why it matters and one next action. Errors name the field, the problem and the fix inline; never colour-only. Success confirms what changed; toasts name the action and offer undo when safe. Reactive controls acknowledge input immediately and block double-submit while pending.

**Feedback/loading contract:** under 0.1s just result; 0.1–1s pressed state, delay loader ~300ms; 1–10s skeleton for known layout or spinner for one action; over 10s percent/step progress + cancel + notify. Optimistic UI only low-risk reversible actions, rollback on failure, never payments. Destructive actions prefer Undo over confirm unless irreversible. Disabled controls explain why nearby or stay enabled and explain on click. Full details in `systems.md`.

## Motion and disclosure

Motion explains orientation, state change, feedback or one signature moment; never decoration per section. Thumb zone: press scale ~0.97, 100–160ms; tooltips 125–200ms; dropdowns 150–250ms; modals/drawers 200–500ms; ease-out for enter/leave, ease-in-out on-screen, avoid ease-in, exits slightly faster. Animate transform/opacity (colour/border fine); never `transition: all`; little/no animation for keyboard-heavy repeated actions. Every animation/transition has a `prefers-reduced-motion: reduce` path that keeps the composed static result.

Animated FAQ/disclosure open and close: native `<details>` snaps; animate height + padding-bottom + opacity smoothly on **every** item in both directions (open grows to scrollHeight; close collapses height and padding to zero, exits faster ≤180ms), interruptible, never fade-only and never conditional on one item. Instant only under `prefers-reduced-motion`. Disclosure buttons carry `aria-expanded`/`aria-controls`, stay keyboard reachable and do not trap focus.

## Accessibility floor (WCAG 2.2 AA)

- Text contrast 4.5:1; large text (24px, or ~19px bold) 3:1; control borders/icons/focus 3:1; meaning never colour-only.
- Targets at least 24×24px (WCAG 2.5.8 AA); aim 44×44px on touch with spacing.
- Complete keyboard operation; visible focus ring (WCAG 2.4.13 focus appearance) and focus not obscured by sticky bars (2.4.11); drag has a click alternative.
- Real HTML elements, labelled controls, real alt text, headings in order, landmarks, table headers, inline errors.
- Works at 200% zoom and 320px wide; no horizontal page overflow.
- Test with keyboard only, reduced motion, slow network and a real phone. Tools: axe, WAVE, PageSpeed Insights; sources: WAI WCAG 2.2.

## Ethical engagement, retention and dark patterns

- State clear value and audience in the first viewport; one explicit primary action; minimise time-to-value (show product/command/example/real data before commitment).
- First win fast; let people try before signup where possible; templates/sample data instead of empty screens; 3–5 step checklist beats a long tour; ask for notifications/permissions at the moment they help; bring people back with useful results/deadlines, not “We miss you”; let work/history build up and export it.
- Measure activation, day-1/7/30 retention and drop-off; watch five real users do the main task and say nothing while they do.
- Rewards, streaks, leaderboards, notifications, social proof and habit loops appear only when the brief asks; default retention stance is `none`.
- **Fine:** real reviews/counts, true deadline, recommended plan, clear total price, easy cancel. **Not fine:** fake reviews/counts, resetting countdown, pre-ticked extras, fees revealed at checkout, phone-only cancellation, confirmshaming/guilt buttons, roach motel, random rewards, streak guilt, hidden costs.
- EU: misleading claims/pre-ticked paid extras are already illegal under consumer law; the Commission proposed the Digital Fairness Act on 11 Nov 2026 (COM(2026) 1100) — a proposal, not law yet — to ban dark patterns, allow switching off addictive features, require consent before a free trial becomes paid, and make cancelling as easy as signing up. Build that way now. See deceptive.design and EDPB guidance.
- Lint catches deterministic tells (`fake-stat`, `fake-urgency`, `confirmshaming`, `prechecked-upsell`, `streak-guilt`, `random-reward`, etc.); cancellation/decline clarity is a manual floor check.

## Copy that sells

Page order for a landing: 1 headline (result, for whom) → 2 subline (how it works, one sentence) → 3 button + risk remover only if true → 4 product in action → 5 proof → 6 3–5 benefits each with the feature → 7 objections/FAQ → 8 price → 9 repeat the same CTA.

Rules: specific beats big; numbers, nouns and verbs beat adjectives; write “you” more than “we”; buttons name what happens (“Create invoice”, not “Submit”); one idea per sentence; read it aloud; one main action per page; competitor-paste test — if a competitor could paste the line on their site, rewrite it. Use a measured claim like “under a minute” only after measuring.

Ban list: unlock, elevate, seamless, effortless, supercharge, revolutionise, empower, cutting-edge, game-changer, next-level, “in today’s fast-paced world”, “it’s not just X, it’s Y”, automatic groups of three.

Examples: “Unlock seamless productivity” → “Send an invoice in under a minute”; “Empowering teams to do more” → “See who is late on payment, without a spreadsheet”; “Get started” → “Make your first invoice”; “Something went wrong” → “We couldn’t save. Your draft is still here. Try again.” Preserve every fact, name, number, claim, quote and citation through the humanizer pass.

## Ship checklist (all must be true; inspect real artifact)

- [ ] A stranger can say what it does after 5 seconds.
- [ ] One clear main action per screen/view; one primary button per view.
- [ ] Uses the project’s type, spacing, colour and motion tokens with a deliberate radius preference and no raw hex outside token blocks; taste deviations are recorded or justified in `DESIGN.md` (strict profile or `design-allow` for non-floor).
- [ ] Art follows the asset ladder in `art.md`; images are in `assets/manifest.json` with source/license/dimensions/alt and pass `assets_check.py`; chosen art is a full-bleed hero/section background or full-width drop (marked `data-bleed="full"`, zero padding/margin) where the brief earns it; motion and art amount match the user's ask and have a reduced-motion path.
- [ ] Look matches the user’s chosen words and references; logo-swap test fails (specific to this product); no copied assets or template reuse.
- [ ] Checked on a real phone and at 320px/390px and 200% zoom; no overflow; 24px minimum / 44px touch targets.
- [ ] Full keyboard pass; visible focus not hidden behind sticky bars; reduced-motion pass; drag alternatives.
- [ ] Tried on a slow network; LCP ≤2.5s, INP ≤200ms, CLS ≤0.1; run PageSpeed Insights/axe/WAVE.
- [ ] Loading, empty, error, long-text and offline states seen (hidden panels probed with `--states`).
- [ ] Contrast checked (text 4.5:1 / large 3:1 / UI 3:1); no colour-only signals.
- [ ] Every claim is true and sourced; no invented stats, quotes, logos, urgency or fake chrome.
- [ ] Cancelling and declining are as easy as signing up; no dark patterns; rewards only if asked.
- [ ] Metadata share image/description, canonical, OG/Twitter, robots, sitemap, JSON-LD, heading order and performance checked.
- [ ] Floor lint clean; taste warnings fixed or justified with `design-allow` (or strict profile clean when opted in); `check.mjs` proof and `critique.py` proxies generated; `Critique:` recorded; browser proof green.
