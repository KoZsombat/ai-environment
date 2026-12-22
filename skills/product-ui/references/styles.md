# Adapting to any style

This skill ships with a house style (the Linear, Vercel, Ramp, Notion, Revolut family in `brands.md`). It must also work for someone whose taste is different: editorial, playful, brutalist, luxury, glassy, soft, retro. The method is the same for every style; only the values change.

## 1. Pick the style source (first match wins)
1. **A style profile already exists** (`STYLE.md` in the project or the user's message). Load it; don't re-ask anything it answers.
2. **Existing codebase or design system.** Update mode: its tokens are the style. Run `scripts/inspect_styles.py` on the page or built output to extract the real values, then match them.
3. **The user supplies references** (apps, URLs, screenshots, a brand guide). Tear them down (section 3), merge with their constraints.
4. **The user answers the style question** (adjectives, references, hates). Translate it into a one-off system with section 4; never offer a preset menu or example-site gallery.
5. **Nothing given and the user explicitly says "just build" / "no questions".** Use the house style and say so in one line. Otherwise ask; never infer the main colour or style.

## 2. Style intake (mandatory on create; ask only what a profile still needs; max seven questions, one message)
Skip any question the brief, repo or profile already answers. Ask the rest before writing any file or code (see *First turn: the question gate* in `SKILL.md`). Use tappable options for the choice questions when a tool for that exists, plain text for the open ones. Give 2-4 options with one recommendation each. Mark each question and choice with its stakes: `decide carefully` when it is long-term or hard to reverse, `clear answer` or `low-stakes` otherwise. When more than ~5 material decisions are open, split into rounds of ≤3 questions, each with a recommendation and its stakes. Never fill a gap with taste: if the user says "you choose", propose one exact value, label it *Proposed*, and ask them to accept or change it. Never choose colour or style silently.

1. **What is it and who uses it?** (`decide carefully` for the job and surface; `clear answer` for audience/device details) Audience, device, how often, and the one job (verb plus object); surface type: marketing, in-app, both, or a multi-screen app/flow.
2. **Platform, stack and product data.** (`decide carefully`) Phone, desktop, both and which width comes first; framework/language, styling system, token format, existing components, dark/light mechanism, verify command, target devices and font scale. Product/app surfaces only: data shape and storage, accounts/sharing, offline/sync (skip for a simple landing). `clear answer` for the rest.
3. **Main colour.** (`decide carefully` — identity is hard to reverse once shipped) One hex the user picks (their brand colour). Never decide it silently: if they have none, propose 2-3 exact hexes labelled *Proposed* and wait. The rest is computed by the golden-angle rule: `scripts/palette.py --main "<hex>"` gives `--accent` (main hue - 137.5°), `--tone-light` (main saturation - 61.8 points at 81% lightness) and `--tone-dark` (main lightness x 0.382); for an existing brand colour the client keeps, `--tonal` keeps the hue (same hue ±10°, no golden-angle rotation) and softens tints/shades. Fixed fonts, logo, assets and tone words belong here too.
4. **Style question.** (`decide carefully` — sets the whole system) Ask in words: how should this feel and look? 3-5 adjectives, what it should avoid, any sites or brands you already like and what you like in each. Do not offer a preset menu, named style families or an example-site gallery; derive the style values yourself with section 4.
5. **What do you hate?** (`clear answer` — named constraints) Named patterns, previous designs, competitor moves, and any brand/fonts/assets that must match.
6. **Mode and size.** (`low-stakes` — easy to change later) Light, dark or system (and whether both must exist); text size and density: compact (12/14/16/18/20, body 14), comfortable (12/14/16/20/24, body 16), large (13/16/18/22/28, body 18).
7. **Recurrence and retention stance.** (`clear answer`; ask only when the brief/profile does not answer; default `none`) How often does someone return? Choose one recorded value: `none` / `habit` (loop + streak with agency + mastery, ≤2 layers) / `social` (community/leaderboard) / `combined` (both). Record the stance in `STYLE.md`; only `habit`, `social` or `combined` unlocks the matching rules (`surfaces.md` §14 habit/mastery/comparison, §17 community). Never add points, badges, streaks or leaderboards by default.
Turn vague words into choices, then record the answer:
- "Modern" → editorial type with a serif, a dense product UI with one accent, or a soft consumer app with large rounded controls?
- "Clean" → one idea per screen, or a compact work screen that shows more above the fold?
- "Like Apple" → which part: the type scale, the tab bar, the empty states, the motion?
- "Premium" → which device: material depth, type contrast, product crop, restraint?
"Modern", "clean", "minimal", "premium", "sleek" are not answers.

## 3. Tear down a reference (any app or site, quickly)
**Visual-direction stage (before reference discipline):** collect 8–10 references across the project's whole digital presence (product, site, emails, social, packaging) — not per-section inspo. Write one direction line in prose: three adjectives + one visual mechanism seen repeatedly across them. This is a direction board, not a preset menu. Only after that, pick ONE primary style reference for the teardown below. The one-lead rule governs teardown and blending, not the direction board.

Work from screenshots the user uploads (you can see images), a URL you can fetch, or a local page via `scripts/inspect_styles.py <page>` (computed fonts, sizes, weights, radii, colours, shadows, durations). If you can't see it, ask for screenshots at a desktop and a phone width instead of guessing from memory. Write eight lines, with numbers where you can:
**Reference discipline:** research several references, then commit to ONE primary style reference for this build. Write which one and the mechanism taken from it ("Nolana: centered headline over a horizon field; not its layout or colours"). Multiple style references produce drift — the model averages them like a brief to a junior with 15 example sites. When the user supplies several liked sites, pick the closest one as lead and list only supporting mechanisms from the others. Ground every pattern in a real shipped product and say why it works; never invent a reference from memory. Never copy a logo, layout, illustration, exact palette or proprietary font.

1. **Hierarchy:** what is the single dominant object and the one action?
2. **Core loop:** open, do the job, see the result; why do they return?
3. **Density:** body size, row heights, section padding.
4. **Type:** families, size scale, weights, tracking, numerals.
5. **Colour meaning:** neutrals, the accent and what it marks, semantic colours, how many accents.
6. **Shape and depth:** radius ladder, border vs shadow, surface steps.
7. **Motion:** durations, easing, what animates and what never does.
8. **Navigation and states:** nav model, empty/loading/error treatment.
Translate mechanisms, never pixels: take hierarchy, loop, density, type roles, colour behaviour, motion and states. Never copy a logo, illustration, exact palette, proprietary font, copy, or exact layout.

## 4. Style translation (the user's words → values; no menu)

Do not offer style families, preset names or an example-site gallery. Translate the style answer into one value per independent axis and write those values with the verbatim adjectives in `STYLE.md`:

| Axis | Choose from (derived from the answer, not a menu) |
|---|---|
| Type voice | grotesque / humanist / geometric / serif / mono-led / display-led; one family + optional mono; 3 weights max |
| Shape | sharp 0-2px / crisp 4-8px / soft 12-20px / pill; ≤4 radius tokens total |
| Surfaces | flat hairlines / quiet elevation / committed bands / paper rules / layered glass (only when depth is asked for) |
| Density | compact / comfortable / airy; one reading measure 65-75ch (hard cap 80ch; `check.mjs` flags estimated >85ch/line as tolerance) |
| Motion | state-only / quiet functional / one expressive product moment; reduced-motion safe |
| Colour use | neutral-first + main / committed ground + accent / bright named colours each with meaning / near-monochrome with main on action |

The axes are independent, so two projects can share a word like "calm" and still get different type, shape, density and motion. The style values set the style lock and the palette behaviour; page composition (hero family, argument order, section rhythm, shell, signature move) comes from the brief (`SKILL.md`, step 3b). Never reuse another project's layout, even with similar adjectives.

## 5. Floor vs defaults

**The floor never bends, in any style:** accessible contrast and focus, keyboard operation, reduced-motion path, semantic structure, real content and sourced numbers (no invented proof), no dark patterns (fake urgency, confirmshaming, pre-checked upsells, hidden exits), no leaking the build, every state designed, nothing that blocks the user from acting, one system (one accent logic, one radius family, one type voice, one motion rule per product).

**House defaults a profile may override with a stated reason:** gradients and glow, backdrop blur, uppercase and wide tracking, serif or mono use, large radii, shadows, motion amount, centred layouts, all-caps labels, big hero entrances, density, dark or light default, border-vs-shadow choice. The linter treats these as warnings; waive them for a style with `--style STYLE.md` or `--allow`.

If the user's taste conflicts with a floor item (for example "make the contrast lower"), do the closest version that passes and say what you changed.

## 6. Genre lens (internal research, never a user-facing menu)

Five genre lenses describe what kind of product this is and what its design language must do. Use this after the reference teardown to name the genre, learn its rules, and find the saturation gap. **Never offer these as a preset menu in the question gate**; the user's adjectives still derive the one-off style.

| Genre | Products | Rules | Stand out by |
|---|---|---|---|
| Quiet | Productivity, planners, finance, travel, tools | Neutral ground + one accent; type does the work; no decoration; big numbers, small labels, space | One signature moment (a live mode taking over, a colorful whole-day timeline), calm everywhere else |
| Character | Wellness, habits, learning, companions, kids | Character with real emotions, rounded shapes, bold owned colours, big celebrations; the character changes because of the user and has a job — delete it and the app breaks | Give the character a job and a story; state-driven expressions, not a corner mascot |
| Atmosphere | Sleep, meditation, focus, mood | Full-screen imagery/3D, dark or soft colours, slow motion, little text, sound as design | Own ONE material/object and repeat it across home, score, ads |
| Data | Fitness, health, sleep, money tracking | One hero number per screen; colour has meaning (green good, red warning); rings/gauges over tables; rolling numbers | Tell people what the number means in plain English beside it (a coach line) |
| Loud | Social, events, dating, creators | Huge expressive type; user content is the design; themes/effects users pick; controlled chaos — strict layout, loud skin | Let people make it theirs (every theme/sticker = a reason to share/pay) |

Cross-genre premium rules: one job per screen, one font family, one icon set, one spacing scale, motion settles like real objects, copy sounds like a person, and empty/error/win moments are designed with personality. 50 ms first impression: pick the genre before styling.

Drift: trackers moved dashboard → gamified pet → ambient (widget/lock screen/notification). If the product lives outside the app, design the widget first, notification second, app last — see `surfaces.md` §9.

Saturation gap: list the top apps in the category and extract their rules (colours, type, spacing, corners, motion, voice). What does EVERY ONE of them do the same way? That is the gap to stand out in. Record genre, rules, gap and "add you" (your colour/character/voice) in `STYLE.md` as the design language every screen reads.

Caveats (resolve the conflicts): character idle/reaction motion is allowed only for character-led products, state-triggered with static fallback under reduced motion; atmosphere imagery must be a real owned material, not generic AI orbs/stock 3D; the no-parallax rule keeps its default and a lone 3D scroll/pointer product moment is a `devices.md` exception. When owned imagery carries the palette (warm tonal art direction, 1-in-5 black-and-white rhythm), the UI steps back to a neutral/warm tonal ground with minimal bright accent — record this as a style override; contrast/focus and one meaningful accent still apply.

## 7. Style profile (`STYLE.md`)
Write it once per project (copy `assets/STYLE.template.md`; fast path: keep it ≤25 lines), load it on every later request, and update it when the user changes direction. It records the intake answers verbatim, the derived style values (not a preset name), the tokens (from `scripts/palette.py`), the style lock values, the allowed overrides, and the user's dos and don'ts. When a reference pattern conflicts with a user constraint, the constraint wins and the conflict is noted.
