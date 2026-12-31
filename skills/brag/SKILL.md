---
name: brag
description: Turn projects into launch videos with music, motion, their visual world and copy via Hyperframes. Use for /brag or "make a launch video".
---

# brag

> Adapted from [latent-spaces/brag](https://github.com/latent-spaces/brag/blob/51a7c5adb8d8dbd766882b12aa35dd167dfa358f/skills/brag/SKILL.md), MIT, (c) 2026 Shunit Haviv Hakimi. Changes: compressed to local description/body budgets, runtime-neutral skill path and invocation wording, bundled-tool check at invocation, vendor manifest, attribution rows, visual-world theme adoption and pre-build question contract. Media assets keep their own licenses; see `NOTICE.md`.

Related: `verify` (fallback: inspect the rendered video and poster and share copy yourself before saying done)

You built it. Now let's brag about it. Turn the current project into a short, polished, shareable launch video with music, motion and copy. Reads the project code directly; no live URL or screenshots needed.

## Invocation dispatch

**Tools first.** Before inspecting the project, run `sh <skill-dir>/scripts/check-tools.sh`. It needs Node 22+, FFmpeg and Hyperframes. If it reports a missing tool, stop that check and tell the user in one line what is missing and how to install it; this is a blocker for this run, not for installing this skill. These tools are needed only when `/brag` is invoked and are never required by install or verification.

**Slim handoff.** If your model is GPT-6.3 Astra, Claude Opus 5.5, Claude Sonnet 5.5, Claude Fable 5.2 or a later version of one of these, and the invocation does not ask for `--full` (the full workflow) or `--voice` (not supported by slim), say so in one line and follow [slim.md](slim.md) for the rest of this run instead of this file. Pass the user's input and options as plain-language direction. On an unrecognized model, continue with the full workflow.

Before inspecting the project, parse the complete invocation. `--voice` enables narration for that run only; never enable it automatically and never fall back to a no-voice run when the user asked for it.

## Options

```
/brag
/brag --tone chaotic
/brag --theme "sunlit workshop" --format vertical
/brag this. Make it feel like a ridiculous startup launch.
```

| Option | Values | Default |
|---|---|---|
| `--tone` | preset or freeform description | inferred |
| `--theme` | freeform world direction | derived from project cues |
| `--format` | `landscape`, `vertical`, `square` | `landscape` |
| `--duration` | seconds | auto (15-25s) |
| `--no-music` | flag | music on |
| `--no-sfx` | flag | sfx on |
| `--title` | string | inferred from project |
| `--voice` | flag | narration off |

Pixel size at 30fps: landscape 1920×1080, vertical 1080×1920, square 1080×1080. These are the same frames `slim.md` uses.

Voice is opt-in: with `--voice`, use Kokoro via Hyperframes only, no provider-selection logic. Tone is a preset (`default`, `polished`, `yc-parody`, `chaotic`, `deadpan`, `cinematic`, `app-store`) or a freeform direction such as "fake Series A launch from 2016"; map freeform to the nearest preset for pacing but preserve the user's direction in the plan and brief.

Narration (when `--voice`) complements the visuals, does not read visible text, matches scene pacing, sounds natural and conversational, moves smoothly between scenes, and stays concise and specific to the product.

`--theme` overrides the derived visual world; without it, derive one from the project's own cues. `--tone` still controls energy and pacing.

## Output directory

Default output goes to `brag-output/`. If it already exists, or the user asks for a fresh run without overwriting, use `brag-output-YYYY-MM-DD-HHmmss/`. Generate the timestamp at the start and use it for every output path in that run: plan, brief, composition, render and share copy.

## Skill directory

`<skill-dir>` is the directory containing this `SKILL.md`; it is wherever the skill was installed. Bundled assets live under `<skill-dir>/assets/`, scripts under `<skill-dir>/scripts/`, and the vendor file list is [assets/MANIFEST.md](assets/MANIFEST.md). Do not guess an install path.

## Step 1: Inspect the project

**Read:** [references/step-1-inspect.md](references/step-1-inspect.md), [references/theme-world.md](references/theme-world.md)

Scan the project directory and extract what the brag video needs, including the product's theme cues. **Gate:** you can answer all 9 questions in the planning rubric and name the theme cues, or write `none — UI-derived look`.

## Step 2: Plan and storyboard

**Read:** [references/step-2-plan.md](references/step-2-plan.md)

Write `<output-dir>/brag-plan.md`. Answer the planning rubric, commit to a creative angle, derive the [`## Visual world`](references/theme-world.md) section, and write the beat-by-beat storyboard with scenes, text, timing, transitions and SFX cues. When music is selected, add compact `Music cue guidance`: read the bundled track's cue preset under `<skill-dir>/assets/music/cues/` ([assets/music/README.md](assets/music/README.md)), otherwise note cues will be detected at composition time (see [references/audio.md](references/audio.md)). Cue metadata is optional timing guidance only; story, readability, pacing and product clarity stay primary.

**Pre-build question round:** after drafting the plan and before Step 3 or generating any asset, run the one short [theme-world question round](references/theme-world.md): show the derived world, every new asset and any ungrounded claim; use the host's structured question form when available, otherwise numbered questions. Skip only when the invocation says "no questions" or fully specifies the world. Record answers, or infer from product cues and mark assumptions.

**Gate:** `<output-dir>/brag-plan.md` exists with a full storyboard and a `## Visual world` section with a pre-build confirmation; scene durations sum to 15–25 seconds, or the explicit `--duration`.

## Step 3: Hand off to Hyperframes

**Read:** [references/step-3-compose.md](references/step-3-compose.md)
**Read:** [references/audio.md](references/audio.md)

Carry the plan's `## Visual world` into the composition brief and every scene; the world frames real UI and readable copy, never replaces them.

Use the Hyperframes workflow — `hyperframes` (contract, `references/format.md`, `references/motion.md`, `references/look.md`), `hyperframes-cli`, `hyperframes-registry`, and `media-use` for audio. Skip the Hyperframes storyline step: do not read `references/types/*` (except `references/types/3d.md` when the visual world calls for canvas/3D) or `references/story.md`, do not propose storylines, do not write `SPEC.md`; the brag plan and composition brief replace them, including the LOOK line `references/look.md` asks for. Also skip its `usage`, `history`, `feedback` and REVIEW.md steps; `check` is brag's gate. Do not route into its generic launch-video workflow.

Write the composition brief and use Hyperframes to create the video implementation in `<output-dir>/composition/`. `/brag` owns product angle, source material, storyboard, tone, format, audio selection, music cue guidance and delivery expectations. Hyperframes owns composition structure, exact animation timing, animation mechanics, runtime choices, linting rules and the render workflow. SFX planning guidance is [assets/sfx/sfx-analysis.md](assets/sfx/sfx-analysis.md).

Run `sh <skill-dir>/scripts/check-theme.sh <output-dir>` after writing the brief and fix every failure before the Hyperframes check.

**Gate:** `sh <skill-dir>/scripts/check-theme.sh <output-dir>` exits 0 and `npx hyperframes check` passes with zero errors inside `<output-dir>/composition/` (the single browser gate before render).

## Step 4: Validate, render and deliver

**Read:** [references/step-4-deliver.md](references/step-4-deliver.md)

Validate, preview, render to `<output-dir>/brag.mp4`, pick the best poster frame into `<output-dir>/brag.jpg`, bake that poster as video frame 0 so it is the idle thumbnail everywhere, and write `<output-dir>/share-copy.txt`.

**Gate:** `<output-dir>/brag.mp4` exists; a best-frame poster `<output-dir>/brag.jpg` is picked (not an arbitrary frame) and baked as frame 0, replacing that frame rather than adding one; share copy is written.

## Tone system

Seven tone presets ship with `/brag`; each changes scripting energy, pacing, typography personality and transition style. Presets are defaults, not limits. Full definitions: [references/tones.md](references/tones.md).

| Tone | Energy | One-liner |
|---|---|---|
| `default` | Playful, clean, postable | The good-vibes default |
| `polished` | Serious, elegant | For projects that are not jokes |
| `yc-parody` | Deadpan startup energy | Fake seriousness applied to absurd projects |
| `chaotic` | Fast, loud, aggressive | Over-the-top and unhinged |
| `deadpan` | Calm, dry, understated | The joke is that nothing is a joke |
| `cinematic` | Dramatic, trailer-scale | Big motion, bigger claims |
| `app-store` | Smooth, feature-card clean | Corporate but not boring |

Always allow a freeform creative direction to refine or override the preset.

## Creative laws

- **Short.** 15–25 seconds; not one second more without a reason. An explicit `--duration` is that reason: scenes sum to the number the user asked for, and the plan says so. Narration does not extend the window.
- **Readable.** Keep pace high through motion and cuts, never by flashing text. Every readable line holds long enough: a short label ~0.8s settled, a sentence ~0.3s per word. Fast-in, then hold; never fast-in, then gone.
- **Specific.** The video must feel made for this exact project, not any project.
- **Theme world.** The product's own visual world frames every scene; never a generic motif, unrelated reference or filler.
- **Show the thing.** At least one scene displays actual UI, copy or a key visual from the product; product-grounded world elements may frame it, but generic filler may not replace it. If the product displays data about people (messages, contacts, followers, customer, health or finance records), show the real interface with obviously placeholder records, never rows from the project's database or exports: the video is made to be shared, and those people never agreed to be in it.
- **No generic SaaS language.** "Streamline your workflow" is banned; use the project's actual copy and claims.
- **The hook is everything.** The first 2 seconds determine whether someone keeps watching; plan the hook first.
- **Funny earns its place.** Humor comes from the project's absurdity, not from trying to be funny.

Pattern: Hook (2-3s) → Reveal (2-4s) → 2-3 sharp highlights (5-12s) → Punchline/outro (2-4s). Adapt it; the pattern is a starting shape, not a template.
