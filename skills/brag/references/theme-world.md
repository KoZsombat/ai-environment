# Theme world

Turn the product's own visual identity into one world the whole video inhabits. The world is not a new brand; it is the product's existing theme made spatial.

## Find the theme cues

Use the project as evidence. Name a source path or section for each cue:

- name and product metaphor — a bamboo-named framework suggests bamboo material and a bamboo grove
- logo, mark, mascot, illustrations, patterns and textures already in the project
- palette, gradients, type, radius, border and shadow language from the stylesheet
- copy, tagline, docs, feature names and repeated metaphors
- real screenshots, demo apps and their visual language

No outside references, competitor visuals or invented symbols. If a useful cue is missing or ambiguous, it is a question for the pre-build round. A `--theme "direction"` answer is also a valid source; quote it in the plan.

## Derive one world

Write one sentence naming a concrete environment or physical system the product could inhabit, plus one master motif. Carry that world through every scene as stage, atmosphere, props, transitions, texture and motion; real UI, copy and readability stay in the foreground.

- Reuse the product's assets and CSS first.
- Build a missing world piece with CSS/SVG/canvas or media-use generation only when a named theme cue supports it; list it under `New assets`.
- Prefer 2D/CSS/SVG. Use canvas or 3D only when existing product assets or explicit cues justify it; do not add a 3D pipeline for its own sake.
- No usable cue: write `World: none — UI-derived look` and keep the current identity; do not invent a motif.
- The world must not lower contrast, crowd readable copy or cover real product UI. Keep it behind and around the product.
- `--theme "direction"` overrides the derived world; `--tone` still controls energy and pacing.

## Theme transitions

Every scene cut is a **shared-element morph**: one element persists across the cut and transforms into its counterpart in the next scene. Match the outgoing element's position, size, colour and shape at the start, keep it visible across the cut, and land exactly on the incoming element at the end before the local copies take over. No full-screen wash, shutter, flash, page cover, zoom blur or unrelated insert hides the cut.

Use product-grounded morphs when the two scenes share an element:

- ring -> ring — a hero percentage ring shrinks into the panel ring
- button -> button — Add meal shrinks and recolours into Paste
- character -> character — Pip grows and travels into the next Pip
- card -> tile — the Rest today card expands into the Today widget
- character -> character — the widget Pip grows into the outro Pip

Implement the morph in a root-level CSS/SVG overlay with GSAP: hide the outgoing local copy when the morph starts, hide the incoming local copy until it lands, match the real element's bounding box and style, and fade the overlay only when the copies are identical. Keep it about 0.35-0.7s; never cover readable UI or copy after the handoff.

## Plan and brief fields

Both `brag-plan.md` and `composition-brief.md` carry this section with these exact bullet labels:

```
## Visual world
- World: [one sentence + master motif]
- Theme sources: [named project cues; or the --theme answer]
- Palette: [exact values from the project]
- Type: [display and body fonts]
- Texture/motion: [material, grain, atmosphere, recurring motion]
- Continuity: [how the world appears in every scene without covering the UI]
- New assets: [none, or each built/generated asset + its cue]
- Pre-build confirmation: [confirmed | assumptions recorded | skipped per invocation]
- Assumptions: [none, or every inferred choice]
```

`New assets: none` is valid. `Theme sources` and `World` are never blank; `Assumptions` is never blank.

## Pre-build question round

After the plan draft and before writing the composition or generating any asset, ask one short round. Use the host's structured question form when available; otherwise use numbered questions. Show only:

1. the derived world in one sentence and its theme cues
2. every new asset or build
3. every claim or creative choice not grounded in the project

Ask only decisions the user must make. Skip the round only when the invocation says "no questions" or fully specifies the world; then write `skipped per invocation`. Do not ask again during composition. Record answers in the plan and brief.

If the round goes unanswered, infer from product cues, mark every inference under `Assumptions`, and write `assumptions recorded`. Never silently invent a claim, symbol or asset.

## Check

Write the plan and brief, then run `sh <skill-dir>/scripts/check-theme.sh <output-dir>`. Fix every failure before `npx hyperframes check` or building the video. The script validates the structure and labels; you still confirm the UI is real, readable and foregrounded.
