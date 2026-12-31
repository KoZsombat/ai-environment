# Critique: visual judgment, not a checklist

Critique is the human look at the rendered page. Automated tools measure proxies and the unwaivable floor; they never tell you whether the page looks good. The host/user makes the visual judgment from the captured screenshots.

## Rubric

Score each dimension on your own 1–5 scale after looking at the captures. Judge the page against its brief, not against a house style.

| Dimension | Question to answer in the captures |
| --- | --- |
| Hierarchy | Does the eye land on the right thing first, then follow one clear order? Is there one dominant action, and is secondary content visibly quieter? |
| Clarity | Can a first-time reader tell what this is, who it is for and what to do next, without decoding decoration? |
| Distinctiveness | Does the look follow this brief's world and references, or could it belong to any product? Would a different brief produce a different page? |
| Consistency | Do spacing, radius, stroke, type scale, color roles and component states feel like one system across sections and breakpoints? |
| Copy | Is the text specific, human, sourced and free of filler, placeholders, fake proof and formulaic patterns? Does each label say what it does? |
| Motion and pacing | Does motion explain a state change or guide attention, and stop under reduced motion? Does the page breathe between dense bands instead of dragging or stalling? |

## Capture protocol

Capture before judging; never critique only the HTML or a single desktop frame.

- Run `check.mjs` across the standard widths: 1440x900 desktop, 390x844 mobile, 320x568 narrow and 720px (200% zoom). The PNGs land in the output directory (`desktop-<scheme>.png`, `mobile-<scheme>.png`, `narrow-<scheme>.png`, `zoom-200-<scheme>.png`).
- For anything with motion, entrance, scroll-film, sticky header or timed state, add `--frames 0,250,750` (or offsets that match the page's timing) so you see sequential desktop frames: `desktop-<scheme>-frame-<ms>.png`. Judge whether the motion settles, overlaps or leaves a blank frame.
- Capture both light and dark when the page claims both schemes; judge each on its own contrast and hierarchy.
- Probe hidden states with `--states` and exercise real interactions with `--flows`; a state that is not captured is not reviewed.

## Deterministic proxies

```sh
bun skills/product-ui/scripts/check.mjs prototype/index.html --scheme light --out proof/ --states --json proof/check.json
python3 skills/product-ui/scripts/critique.py --check proof/check.json --lint proof/lint.json --out proof/critique.md
```

`check.mjs --json` records headings, CTA counts, section count, unique type sizes, first-viewport density proxy, motion count, hard/report findings and failure counts per viewport. `critique.py` prints that scorecard; its `--lint` input adds lint fail/warn counts. These are measurements to point your eyes at: they do not rank beauty, do not assign a taste score, and a clean proxy report never replaces looking. The report-only heuristics (first-viewport halo, radius/divider family, art placement, sticky-header collision, icon centering, app-home showcase) are hints for your eye, not hard failures.

## Loop

1. Capture and score all six dimensions from the screenshots and frames.
2. Fix the two worst problems first; do not polish a third while the two worst remain.
3. Re-capture the affected views and re-score; at most two re-capture rounds. If a problem persists after two rounds, note it as an open issue instead of looping forever.
4. Record the result in `DESIGN.md` on a `Critique:` line (dimensions scored, the two worst problems, fixes and remaining issues). Archive the scorecard and screenshots/frames under the proof or evidence folder so the judgment is traceable. Floor checks and lint must still be clean after the fixes.

No canned layouts, presets or example scores are supplied: the rubric is the question set, and each brief gets its own judgment.
