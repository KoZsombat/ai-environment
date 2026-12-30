# Direction: user look, prompt coaching and brand brief

## Free input, enforced principles

The user decides how it should look; the skill turns that into a coherent technical system and guides vague prompts to a clear direction. Never offer a preset menu, named style list or exemplar gallery — those pull every project toward the same average. Accept any words, references, images, brands, moods or constraints. Ask for specifics only where they change the outcome.

Sources: NN/g “Good from Afar, But Far from Good” (https://www.nngroup.com/articles/ai-prototyping), NN/g “Prompt to Design Interfaces” (https://nngroup.com/articles/vague-prototyping), Approve creative briefs (https://www.tryapprove.com/blog/how-to-get-better-creative-briefs), Stylescapes (https://weeklysop.substack.com/p/stylescapes-visual-direction-before), Figma Make tips (https://www.figma.com/blog/8-ways-to-build-with-figma-make), CHI 2025 prototyping-with-prompts (https://dl.acm.org/doi/full/10.1145/3706598.3713166).

## Look intake (one batch, skip known answers)

Ask the installed `grill-me` workflow as-is with any existing brief/code/references. Present its questions through the host structured question form every round — in omp, call the `ask` tool with one `<form>`, one named field per question and the recommended option preselected; never print a numbered block alongside it. Fallback questions when `grill-me` or a form tool is absent:

1. **What is it?** Surface, audience, one job, real content/data and the **primary conversion action** (ask explicitly: star, install, sign up, buy, book a demo — never assume).
2. **How should it feel/look?** 3–5 adjectives, 1–3 references and **what specifically** you like in each (composition, type, colour, art, motion), and what to avoid/hate. If the answer is vague (“modern”, “clean”, “premium”), ask what image or brand feels right and what would feel wrong; never translate words into a preset name.
3. **Colour and mode.** Preferred hex or role if any; propose 2–3 exact hexes only when asked, labelled *Proposed*, and wait. Light, dark or both; compact, comfortable or large. Never silently choose a colour or add a second theme.
4. **Constraints.** Existing brand/fonts/logo/assets, stack, platform, content facts with sources, legal/voice requirements, target devices.
5. **Retention stance.** `none` by default; `habit`, `social` or `combined` only when the brief asks. No points, streaks, leaderboards, notifications or gamification by default.
6. **Art.** Any illustration/photo/scene direction and **medium** (flat vector, pixel art, hand-drawn, cut-paper, photographic, 3D, or watercolor only if explicitly chosen)? What must not appear? How many theme images do you want — type-only, a few theme icons, art drops between some sections, or illustrated background bands in hero + some sections? Should theme art be a full-bleed hero/section background with scrim (never framed beside a copy block), full-width image drops, or none? **Only when the user chooses pixel art, ask how fine the pixels should be** (fine dense pixels with visible detail, medium, or chunky 8-bit blocks — default fine) and whether full-bleed bands keep detail at the top/bottom edges with no flat empty strip that reads as padding. For every other medium, adapt the artwork and edge coverage to that medium instead of forcing pixel rules. Is a host image tool available, or should local deterministic SVG be the fallback? Never default to watercolor/painterly art.
7. **Motion, what it is about and decoration amount.** How much motion do you want: calm (entrance + feedback only), subtle (adds ambient art motion, sprig sway, value pop), one signature moment, or rich scroll story? **Ask what the motion should be about and why.** Examples, not defaults: wind moving leaves/bamboo boughs, drifting leaves/petals/seed fluff, passing clouds or mist, fireflies/glow, water ripples, sun/light shift, **game-like ambient pixel life (pulsing sun halo/rays, twinkling fireflies, tiny drifting birds)**, UI feedback only, or none. Adapt the motion, medium and motif to whatever visual style the user gave — never push pixel art, bamboo, leaves or wind onto a different style. **For landscape scenes, keep ground/horizon/sun fixed; wind moves only leaves/boughs/particles, never the whole scene.** **For pixel art, ask whether motion is crisp integer-pixel stepping on a low-res canvas (default for pixel art — redraw only sun-halo/firefly/leaf/bird pixels at ~10–15fps; never smooth CSS transform/opacity tweens on pixel sprites) or smooth CSS transforms for a non-pixel illustration style.** Ask where it appears (hero, art drops, signature section) and whether it must read within ~2 seconds or be ultra-subtle ambient. Ask how many theme images the page should carry; don’t assume. Motion menu, limits and wind/leaf pattern in `systems.md` and `art.md`.
8. **Prompt goal.** What does success mean in one concrete sentence? What would make the user reject the result?

If the harness cannot wait, ask and stop naming the blocking questions; never guess colour or style. If the user explicitly says “just build it”/“no questions”, record that opt-out and your assumptions in `DESIGN.md`.

## Offer ideas without presets

Most people cannot name alignment, density, type pairing, colour roles, illustration medium or motion budget from memory. Ask for references first; when references are missing or vague, offer **2–3 concrete written options generated from their product and words**, with what changes and why. This is not a preset gallery or named style menu: describe outcomes, show trade-offs, recommend one, and wait for the user to pick/combine.

Dimensions to offer (pick the few that matter; do not dump all at once):

- **Composition / alignment:** editorial left-aligned text-led; centred statement with one product artifact; asymmetric split (copy left, real product/art right); data-led proof columns; full-bleed art with copy on a calm field; bento/mosaic for multiple product surfaces.
- **Density / rhythm:** airy and spacious; comfortable product marketing; compact technical dashboard; long-form story with alternating media; single-screen utility.
- **Type voice:** one warm sans across display/body; serif/editorial display + clean sans body; geometric sans + mono data/labels; wide all-caps display only if the user asks; mono-heavy technical look. One of each can be proposed with a reason.
- **Colour roles:** light and warm; deep dark and one bright accent; neutral paper with one saturated action colour; two-tone duotone art with a quiet UI; existing brand tokens if the user has them.
- **Art medium:** none (type and product only); flat procedural SVG backdrop/mark; pixel-art procedural SVG (fine dense pixel grids, dithered bamboo groves, stepped terrain, blocky suns/leaves); generated illustration/photo via a connected host image tool or owned assets; watercolor/painterly SVG only when the user explicitly asks for a painted medium; 3D render/video only when a real tool/asset exists. Say plainly when the skill can only generate simple vector art or a prompt, not a finished illustration.
- **Pixel detail (when pixel art):** fine dense pixels with many small leaves/stalks/dither marks and edge-to-edge detail on drops (recommended); medium grid; chunky 8-bit blocks. Never ship sparse giant blocks or a flat blank band at the top of a full-bleed strip.
- **Art placement:** full-bleed background art in the hero and one or two section bands with scrim (not a framed hero illustration beside copy), plus full-width art drops between some sections (`composition: "band"`, dense detail to both edges); not wallpaper on every section.
- **Logo:** one specific metaphor, flat single ink, transparent, no badge/gradients/glow; test 16/32/96px light/dark; consider a pure typographic wordmark (often lowercase) when a symbol adds nothing. See modern AI-startup research in `art.md`.
- **Motion budget and subject:** ask explicitly — static/calm; subtle enter/feedback; ambient + feedback (wind-swayed leaves/boughs, drifting leaves, sprig sway, value pop); one signature moment; cinematic scroll story (requires owned assets and extra QA). Ask what the motion is about: wind through leaves/bamboo, drifting leaves/petals/seeds, clouds/mist, fireflies/glow, water, sun shift, UI feedback only, none. Motion must read within ~2 seconds; a tiny 20–30s drift alone reads static. See the animation menu in `systems.md` and wind pattern in `art.md`.
- **Art intensity:** type-only; a few theme sprigs/icons; art drops between a few sections; full-bleed illustrated hero/bands + more theme images throughout (still not every section). Ask how many the user wants.
- **References:** ask for URLs, screenshots, brands or moods **even if the user is unsure** — “send anything you like or hate; I will extract the specific principles and never copy the assets.” Ask what specifically they like in each: layout, type, colour, illustration/photo style, motion, density, tone. Point to references as the best clue rather than asking abstract design vocabulary.

When the user says “I don’t know” or gives only an adjective (“modern”, “clean”, “premium”, “fun”), reply with 2–3 options that differ in structure, not just colour, state one line of trade-off each, recommend one, and ask which feels closest or what to combine. Never silently pick a preset or copy a reference site.

## Reference mining (best clue/resource)

1. Gather 1–3 references per project: live URLs, screenshots, images, existing brand, competitor names, or even disliked examples.
2. For each, record a compact line: what it is + **specific mechanisms** noticed — composition/alignment, type pairing and scale, colour fields/contrast, art/photo/illustration medium, density/whitespace, motion and interaction, copy tone.
3. Mark one primary reference/direction and what mechanism you are borrowing; list discarded references and why. Never reproduce a brand, illustration, layout or proprietary asset; extract principles only.
4. If a reference is a complex product (app UI, 3D, video, AI-generated gallery, native mobile), state honestly which parts the skill can build as a static web prototype and which need a real product, asset pipeline or host image/video tool. Put the decisions in `DESIGN.md`.

## Prompt coaching

- **Restate before building:** “You want [who] to see [what] and do [action]; the look should feel [user words] and avoid [hates]. Is that right?” For vague asks, offer 2–3 concrete written directions: composition, type voice, colour use, art and motion, with one recommendation. No names or preset labels.
- **Front-load precise requirements:** mention the surface, audience, action, real copy/data, look words, constraints, states, devices and what to avoid. Specific beats verbose; do not pad with generic adjectives.
- **Turn words into decisions, not names:** e.g. “quiet and editorial” → generous spacing, measured prose width, restrained colour roles, one type family with clear hierarchy, little motion; “dense and technical” → tighter spacing scale, compact control heights, tabular figures, mono for data, subtle borders. Record the translation and why in `DESIGN.md`.
- **Guide toward success:** after the first prototype, show the rendered result and ask one focused question at a time (“Does the hero feel closer to the reference — what should move?”); capture each accepted change in `DESIGN.md`; do not relitigate style choices already accepted unless they break the floor.
- **Stop rules:** no production build until the user says `final` or `build`; if they request a redesign, rebuild from facts and the new look words, preserving routes, accessible names, real content and user assets.
- **Critique before asking:** run lint/browser checks first; fix failed floor/slop issues silently instead of sending broken work back to the user.

## Brand worksheet (fill one line each before writing pages)

1. **Who:** one specific person in one situation.
2. **Pain:** the sentence they would actually say (from interviews, reviews, support).
3. **Alternative:** what they use today (often a spreadsheet or nothing).
4. **Difference:** what you do that the alternative cannot.
5. **Proof:** number, demo, name or guarantee (real only).
6. **Enemy:** what you are against (setup calls, hidden fees, busywork).
7. **Voice:** three pairs — e.g. “direct, not rude; expert, not academic; warm, not cute”.
8. **Words:** 10 you use, 10 you ban.
9. **Look:** one colour role, one type direction, one image/art style, one signature detail you repeat.

Positioning sentence: “For [who] who [pain], [name] is a [category] that [result]. Unlike [alternative], it [difference].” Put the result in the hero, not the company name.

## `DESIGN.md` template (≤30 lines)

```text
Product: [name, one line] · Stack: [repo stack]
Audience / situation: [who, when, one job]
Conversion goal: [action; primary CTA label]
Look words / references / hates: [verbatim]
Direction: [composition, type voice, colour use, art, motion]; why: [reason]
Mode / density: [light/dark/both] / [compact/comfortable/large]
Tokens: [path to generated tokens.css or system]
Brand: who / pain / alternative / difference / proof / enemy / voice / words
Content facts: [fact | source | where]
Art: [none | local SVG seed/prompt | host image + fallback], layout/focal/contrast
Retention: none (default) or [habit/social/combined]; why
States: [default, hover, press, focus, disabled, loading, empty, error, success, long-text/offline]
Open decisions: [question / owner]
Decisions log: [choice — why, date]
```

A contract or `DESIGN.md` may also carry `allow: rule-id, rule-id` lines with a one-line reason for deliberate non-floor lint exceptions; floor accessibility and fake-proof rules cannot be waived.
