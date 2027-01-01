# Hyperframes Composition Brief: Fernway

## Objective
Create a short, quiet launch-style brag video for Fernway.

## Output
- Composition directory: `brag-output/composition/`
- Rendered video: `brag-output/brag.mp4`
- Format: landscape — 1920x1080
- Duration: 20 seconds

## Source Material
- Project root: `dev/tests/fixtures/brag-theme/app`
- Primary files read: `index.html`, `styles.css`, `README.md`, `assets/fern-mark.svg`
- Product name: Fernway
- Tagline / strongest claim: Grow a living windowsill.
- Key UI or visual moment to recreate: the calm plant-care hero and CTA
- Copy that must appear verbatim:
  - Grow a living windowsill.
  - Mist, light, and water — one quiet rhythm.

## Creative Direction
- Tone preset: polished
- Creative direction: quiet glasshouse product film
- Interpretation: slow holds, soft light and restrained motion; the world breathes behind the UI.
- Angle: a quiet glasshouse grows out of the app's own fern mark.
- Hook: the frond mark opens and mist clears onto the hero.
- Outro / punchline: Fernway. Grow a living windowsill.
- Avoid:
  - Generic SaaS language
  - Abstract filler visuals
  - Unrelated visual redesign

## Visual Identity
- Background: #f4f1e4
- Text: #173b2a
- Accent: #4f6f3a, #c76b3f
- Display font: Georgia
- Body font: system-ui
- Visual references from the project: fern frond mark, cream paper, terracotta tag

## Visual world
Use the plan's world; keep these exact labels for `scripts/check-theme.sh`.
- World: A close, humid fern glasshouse that grows outward from the product's frond mark, with one slow breathing mist as its master motif.
- Theme sources: README.md "Fernway", "calm plant-care app" and "living greenhouse"; styles.css --fern, --moss, --cream and --terra; assets/fern-mark.svg; index.html "Grow a living windowsill."
- Palette: #173b2a, #4f6f3a, #e8f0df, #c76b3f, #f4f1e4
- Type: Georgia display, system-ui body
- Texture/motion: soft paper grain, backlit frond shadows, slow breathing mist, tiny fronds unfurling at cuts.
- Continuity: Every scene sits inside the same glasshouse; frond silhouettes frame the edges and trellis lines carry the layout, while real app cards stay crisp and foreground.
- New assets: none
- Pre-build confirmation: confirmed
- Assumptions: none — every world choice traces to the listed project cues

## Storyboard
Use the storyboard in `brag-output/brag-plan.md` as the creative contract.

Scene summary:
1. Frond opens — 4s — mark opens to the hero, "Grow a living windowsill."
2. Quiet rhythm — 6s — care cards and trellis line, "Mist, light, and water — one quiet rhythm."
3. Living windowsill — 6s — CTA press and windowsill turns green.
4. Fernway — 4s — wordmark settles in the breathing glasshouse.

## Audio
- Audio role: sparse, warm ambient bed
- Audio arc: one breath in, steady care rhythm, quiet payoff, soft landing
- Music: warm ambient, 72 BPM
- Music treatment: low bed; soften under final wordmark
- Music cue guidance: unavailable; detect at composition time
- Audio-reactive treatment: subtle; glasshouse light breathes with RMS energy
- Audio-coupled moments:
  - Scene 1 — frond unfurl
  - Scene 2 — soft mist ticks
  - Scene 3 — CTA click then gentle chime
  - Scene 4 — final logo land
- SFX selection guidance: soft organic and UI sounds only; no hard impacts
- SFX analysis guidance: use SFX after the visual animation exists
- Exact SFX choice: Hyperframes chooses filenames, timestamps, density and volume.
- Audio files: copy chosen music and SFX into `brag-output/composition/assets/`

## Hyperframes Instructions
Load the composition-building Hyperframes skills — `hyperframes`, `hyperframes-registry`, `media-use`, and `hyperframes-cli`. Keep the composition in 2D/CSS/SVG; no 3D pipeline.

Requirements:
- Show at least one real UI, copy or visual element from the source project.
- Carry the visual world through every scene as stage, atmosphere, props, transitions and motion; real UI, copy and readability stay foreground.
- Keep all text readable in the final render.
- Keep the video within 15-25 seconds.
- Include the planned music/SFX layer unless audio was explicitly disabled or documented as intentionally silent.
- Run `check-theme.sh` before build and `hyperframes check` before render.
- Keep creation and rendering local.

The brief is the boundary: if a detail belongs to product positioning, copy, tone, source material, or selection of moments, `/brag` should specify it. If a detail belongs to composition implementation, Hyperframes should decide it.
