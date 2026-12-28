# Figma handoff phase

Use this phase when the brief has a Figma file or frame link, or the host exposes
a Figma MCP/plugin/exporter. Figma is a design source, not a shipped template.
If no Figma connection or file exists, record `Figma: unavailable — design board
used` in `STYLE.md` and continue with `design_board.py`; never claim a file was
read when it was not.

## 1. Connect and capture

1. Check the connected tools for a Figma capability first. If a file link is
   missing, ask once for the file or the desktop and mobile frame links; do not
   guess a file id.
2. Read the frames at their real breakpoints: desktop 1440x900 and mobile
   390x844 (or the brief's target sizes), plus any component sheet and motion
   notes.
3. Capture the handoff in `design/figma-handoff.json`: file/frame URLs or node
   ids, variables and styles, type families/roles, spacing and radii, motion
   specs, component states and real copy. Save exported reference images under
   `design/figma/`; keep them out of the shipped page.
4. Run the validator:

```bash
python3 scripts/figma_handoff.py --schema
python3 scripts/figma_handoff.py design/figma-handoff.json --out design/figma-report.md
```

The command exits 0 only when the manifest has real frames (desktop and
mobile), colour/type/spacing/radius variables, a motion spec with durations,
reduced-motion handling and component states.

## 2. Translate to the system

- Map Figma variables to the project token source: run `palette.py --main` when
  the colour is new, or `--tonal` when keeping an existing hue; never hard-code
  raw values in components.
- Keep component names and states in the handoff (default, hover, press, focus,
  disabled, loading, empty, error, success where relevant) and translate them
  into real HTML/CSS states.
- Turn Figma motion notes into the `Motion` line of `STYLE.md` and the recipe in
  `references/motion.md`; reduced motion is required.
- Keep real copy and sources; no invented metrics, customer names or logos even
  if a frame contains placeholder text (`data-pending` or remove).

## 3. Prove the translation

- Compare the built page against the Figma frame at 1440x900 and 390x844 in
  both themes, side by side; record the frame link and any deliberate deviation
  (for example a new brand mark or an accessibility fix) in `STYLE.md`.
- Run `design_lint.py`, `check.mjs` and, when a mark changed,
  `brand_check.py`; view both PNGs and confirm the fold, rhythm and motion.
- Do not ship exported Figma images as page templates, copy proprietary brand
  assets or pretend an absent Figma file was inspected.

## Checklist

- [ ] `STYLE.md` records the Figma file/frame source and connected tool, or the
      documented unavailable fallback.
- [ ] `design/figma-handoff.json` passes `figma_handoff.py`; tokens and motion
      map to project tokens and `STYLE.md`.
- [ ] Desktop/mobile frames compared at 1440x900 and 390x844; deviations named.
- [ ] Component states, motion and reduced-motion translated and verified.
