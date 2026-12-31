# Direction: user look, prompt coaching and brand brief

## Free input, enforced principles

The user decides how it should look; the skill turns that into a coherent one-off technical system and coaches vague prompts to a clear direction. Never offer a preset menu, named style list or exemplar gallery — those pull every project toward the same average. Accept any words, references, images, brands, moods or constraints; ask for specifics only where they change the outcome.

Sources: NN/g "Good from Afar, But Far from Good" (https://www.nngroup.com/articles/ai-prototyping), NN/g "Prompt to Design Interfaces" (https://nngroup.com/articles/vague-prototyping), Approve creative briefs (https://www.tryapprove.com/blog/how-to-get-better-creative-briefs), Stylescapes (https://weeklysop.substack.com/p/stylescapes-visual-direction-before), Figma Make tips (https://www.figma.com/blog/8-ways-to-build-with-figma-make), CHI 2025 prototyping-with-prompts (https://dl.acm.org/doi/full/10.1145/3706598.3713166).

## Intake: fast default, deep when it matters

**Fast mode (default).** Ask only three questions, then record `Intake: fast` and `Assumptions:` in `DESIGN.md` and proceed:

1. Who is it for, what is the one job, and what is the primary conversion action? (ask explicitly: star, install, sign up, buy, book a demo — never assume)
2. What 1–3 references (URLs, screenshots, brands) feel right, and what specifically do you like or hate about each?
3. What constraints and how much art/motion do you want?

State assumed colour/mood/medium in `DESIGN.md`; go deeper only if the user asks or the brief is high-risk.

**Deep mode.** Invoke installed `grill-me` as-is with any existing brief/code/references; present its questions through the host structured question form every round — in omp, call the `ask` tool with one `<form>`, one named field per question and the recommended option preselected; never print a numbered block alongside it. Record `Intake: deep`. Fallback questions when `grill-me` or a form tool is absent (one numbered batch):

1. **What is it?** Surface, audience, one job, real content/data and the primary conversion action.
2. **How should it feel/look?** 3–5 adjectives, 1–3 references and what specifically you like in each, what to avoid/hate. If vague ("modern", "clean", "premium"), ask what image or brand feels right and what would feel wrong; never translate words into a preset name.
3. **Colour and mode.** Preferred hex/role if any; propose 2–3 exact hexes only when asked, labelled *Proposed*, and wait. Light, dark or both; compact, comfortable or large. Never silently choose a colour or add a second theme.
4. **Constraints.** Existing brand/fonts/logo/assets, stack, platform, content facts with sources, legal/voice requirements, target devices.
5. **Retention stance.** `none` by default; `habit`, `social` or `combined` only when the brief asks. No points, streaks, leaderboards, notifications or gamification by default.
6. **Art.** Subject/world, mood, an explicit medium/visual language (ask the user; never assume a menu), palette relationship, light, focal area, negative space, what must not appear, how many theme images, and placement; say plainly what the skill can generate locally (simple procedural SVG) versus what needs owned assets or a host image tool.
7. **Motion.** How much motion (static/calm, subtle feedback, ambient + feedback, one signature moment, rich story), what it is about and why, and which part of the page moves; choose the technique later from `motion.md`. Never assume a canned animation.
8. **Success and rejection.** What does success mean in one concrete sentence? What would make the user reject the result?

If the harness cannot wait, ask and stop naming the blocking questions; never guess colour or style. If the user explicitly says "just build it"/"no questions", record that opt-out and your assumptions in `DESIGN.md`.

## Offer ideas without presets

Most people cannot name alignment, density, type pairing, colour roles, art medium or motion budget from memory. Ask for references first; when references are missing or vague, offer **2–3 concrete written options generated from their product and words** — describe outcomes, trade-offs, recommend one, and wait for the user to pick or combine. This is not a preset gallery or named style menu; do not pull options from a fixed catalogue.

Dimensions to consider when generating options (use only the few that matter): composition/reading order, density/rhythm, type voice, colour roles, art direction/placement, motion intent, icon/logo direction. Generate each option from the user's content and constraints; never label it with a preset name.

## Reference mining

1. Gather 1–3 references per project: live URLs, screenshots, images, existing brand, competitor names or disliked examples.
2. For each, record a compact line: what it is plus specific mechanisms noticed — composition, type pairing/scale, colour fields/contrast, art medium, density/whitespace, motion/interaction, copy tone.
3. Mark one primary reference/direction and the mechanism borrowed; list discarded references and why. Never reproduce a brand, illustration, layout or proprietary asset; extract principles only.
4. If a reference is a complex product (app UI, 3D, video, AI-generated gallery, native mobile), state honestly which parts the skill can build as a static prototype and which need a real product, asset pipeline or host tool. Put decisions in `DESIGN.md`.

## Prompt coaching

- **Restate before building:** "You want [who] to see [what] and do [action]; the look should feel [user words] and avoid [hates]. Is that right?" For vague asks, offer 2–3 concrete written directions with one recommendation.
- **Front-load precise requirements:** surface, audience, action, real copy/data, look words, constraints, states, devices and what to avoid. Specific beats verbose; do not pad with generic adjectives.
- **Turn words into decisions, not names:** translate "quiet and editorial" into spacing, measure, colour roles, type hierarchy and motion; translate "dense and technical" into tighter spacing, compact controls, tabular figures and data type. Record the translation and why in `DESIGN.md`.
- **Guide toward success:** after the prototype, show the rendered result and ask one focused question at a time; capture accepted changes in `DESIGN.md`; do not relitigate accepted style choices unless they break the floor.
- **Stop rules:** no approval handoff until the user says `final` or `build`; a redesign request rebuilds from facts and the new look words while preserving routes, accessible names, real content and user assets.
- **Critique before asking:** run lint/browser checks and the critique loop in `critique.md` first; fix failed floor/slop issues silently instead of sending broken work back.

## Brand worksheet (fill one line each before writing pages)

1. **Who:** one specific person in one situation.
2. **Pain:** the sentence they would actually say (from interviews, reviews, support).
3. **Alternative:** what they use today (often a spreadsheet or nothing).
4. **Difference:** what you do that the alternative cannot.
5. **Proof:** number, demo, name or guarantee (real only).
6. **Enemy:** what you are against (setup calls, hidden fees, busywork).
7. **Voice:** three pairs — e.g. "direct, not rude; expert, not academic; warm, not cute".
8. **Words:** 10 you use, 10 you ban.
9. **Look:** one colour role, one type direction, one image/art direction, one signature detail you repeat.

Positioning sentence: "For [who] who [pain], [name] is a [category] that [result]. Unlike [alternative], it [difference]." Put the result in the hero, not the company name.

## `DESIGN.md` template (small; expand only where a decision needs it)

```text
Product: [name, one line] · Stack: [repo stack / loop port target]
Style profile: standard | strict
Intake: fast | deep
Assumptions: [recorded assumptions when fast or opted out]
Audience / situation: [who, when, one job]
Conversion goal: [action; primary CTA label]
Look words / references / hates: [verbatim]
Directions considered: [2-3 generated directions + why chosen/rejected]
Direction: [composition, type voice, colour use, art, motion]; why: [reason]
Mode / density: [light/dark/both] / [compact/comfortable/large]
Tokens: [path to generated tokens.css or system]
Brand: who / pain / alternative / difference / proof / enemy / voice / words
Content facts: [fact | source | where]
Art: [none | owned asset | host image + fallback | procedural seed/prompt], placement/focal/contrast
Assets manifest: [path]
Retention: none (default) or [habit/social/combined]; why
States: [default, hover, press, focus, disabled, loading, empty, error, success, long-text/offline]
Critique: [rounds, two worst problems fixed, re-capture evidence]
Open decisions: [question / owner]
Decisions log: [choice — why, date]
```

A contract or `DESIGN.md` may also carry `allow: rule-id, rule-id` lines with a one-line reason for deliberate non-floor lint exceptions; `style-profile: strict` promotes taste warnings to failures. Floor accessibility and fake-proof rules cannot be waived.
