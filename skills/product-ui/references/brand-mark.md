# Brand mark and logo

Use this when a product needs a new logo, favicon or refresh, or the current
mark looks like a generic icon. The mark is the one owned symbol that carries
the subject's idea into the page, favicon and social preview.

## Standard

- **One idea, tied to the subject.** A loop arrow for an iterative system, a
  node for a network, a spark for generation; combine at most two ideas and
  keep one legible silhouette. The current repo's `docs/assets/logo.svg` is a
  reference for the existing loop-plus-check idea, not a stamp to copy into a
  new blue square.
- **Three quick directions before shipping.** Sketch at least three genuinely
  different marks (shape, not just palette swap), then pick by silhouette at
  16px, 32px and 96px on dark and light grounds; record the chosen direction
  and why in `STYLE.md` Decisions.
- **Background and colour.** Give the mark a deliberate background shape (a
  rounded square, disc or badge) and 2-4 colour roles (ground, primary ink,
  one accent, optional highlight) drawn from the product tokens. Avoid the
  default tells: a plain blue rounded square with a white checkmark, a generic
  gradient orb, sparkles/emoji, a circle holding initials, or a mark that
  disappears when the background does.
- **Scale and file contract.** Standalone SVG with `viewBox`, explicit
  `width`/`height`, `role="img"` plus `aria-label` or `<title>`, no baked-in
  text, no `<image>`/script/remote href. Keep strokes thick enough to survive
  16px; reuse the same file for the favicon and header. Pair with a clear-space
  wordmark; do not stretch, rotate or put it in a rounded shadow card.
- **Proof.** Run the checker, view the mark at 32px and 96px in dark and light
  (render/zoom a page screenshot) and record the path in evidence.

## Checker

```bash
python3 scripts/brand_check.py website/logo.svg
```

`brand_check.py` exits 0 only when the SVG is local and safe, declares an
accessible name, has a background shape, at least three foreground shapes and
at least two chromatic brand colours. A generic one-colour checkmark fails;
run it in tests whenever the mark changes.

## Checklist

- [ ] Subject idea is visible in the silhouette without the wordmark.
- [ ] Three directions considered; chosen concept and palette recorded.
- [ ] Reads at 16/32/96px on dark and light; background shape is intentional.
- [ ] `brand_check.py` passes; favicon/header/footer use the same local SVG.
- [ ] No copied brand assets, gradients-for-ornament or generic AI/check icons.
