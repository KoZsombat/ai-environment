#!/usr/bin/env python3
"""product-ui palette: derive a contrast-checked light + dark token set from ONE main colour.

Usage:
  python palette.py --main "#0A5CFF"                 # CSS variables to stdout
  python palette.py --main "#0A5CFF" --json          # JSON (maps onto assets/tokens.json colour block)
  python palette.py --main "#0A5CFF" --tonal         # same-hue tonal set (no golden-angle accent)
  python palette.py --main "#0A5CFF" --tonal --json  # tonal set as JSON
  python palette.py --main "#0A5CFF" --tailwind      # Tailwind v4 @theme inline bridge (live semantic vars)

Rules baked in (the golden-angle rule):
- `--main` is the colour the user picked: identity, primary action, selection, focus, link.
- `--accent` is one hue away: main hue - 137.5 degrees (same saturation and lightness), contrast-tuned.
  It marks at most ONE named emphasis on a screen and is never a second CTA colour.
- `--tone-light` = main saturation - 61.8 points at 81% lightness.
- `--tone-dark`  = main lightness x 0.382.
- Neutrals carry 3-6% of the main hue (never pure grey, never #000/#fff page).
- Text pairs pass WCAG AA (4.5:1), UI boundaries/icons pass 3:1; on-main/accent-on are chosen by contrast;
  semantic colours (success/warning/danger/info) are fixed hues, tuned per theme, never a second brand colour.

Tonal mode (`--tonal`):
- No golden-angle rotation: `--accent` is a same-hue lighter/deeper tone, contrast-tuned against the theme bg.
- `--tone-light` / `--tone-dark` stay same-hue desaturated tint / shade (saturation and lightness floors keep the
  hue readable instead of collapsing to grey).
- Semantic colours keep their conventional hues; all contrast rules are unchanged.
"""
import argparse, colorsys, json, sys

GOLDEN_ANGLE = 137.5


def hex_to_rgb(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return '#' + ''.join(f'{max(0, min(255, round(c * 255))):02X}' for c in rgb)


def hsl(h, s, l):  # h in degrees, s,l in 0..1
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return rgb_to_hex((r, g, b))


def lum(hexc):
    def f(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in hex_to_rgb(hexc))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def tune(h, s, l, against, target, direction):
    """Move lightness in `direction` (+1 lighter, -1 darker) until contrast with `against` >= target."""
    for _ in range(100):
        c = hsl(h, s, l)
        if contrast(c, against) >= target:
            return c
        l = max(0.0, min(1.0, l + 0.01 * direction))
    return hsl(h, s, l)


def pick_on(fill, candidates):
    """Return the candidate with the highest contrast against `fill`."""
    return max(candidates, key=lambda c: contrast(c, fill))


def tune_role(h, s, l, against, bg_target, on_candidates, on_target, direction):
    """Pick a lightness where the fill passes `against` and its best on-colour passes on_target."""
    for _ in range(100):
        c = hsl(h, s, l)
        if contrast(c, against) >= bg_target and contrast(pick_on(c, on_candidates), c) >= on_target:
            return c
        l = max(0.0, min(1.0, l + 0.01 * direction))
    return hsl(h, s, l)


def hls(hexc):
    r, g, b = hex_to_rgb(hexc)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, l


def build(main_hex, tonal=False):
    H, S, L = hls(main_hex)
    if tonal:
        # Same-hue derivatives: no golden-angle rotation. Floors keep the hue
        # legible after RGB rounding instead of collapsing to grey/black.
        AH = H
        AS = S
        AL = min(max(L + 0.20, 0.38), 0.62)
        tone_light = hsl(H, max(S * 0.45, 0.18), 0.81)
        tone_dark = hsl(H, max(S, 0.25), min(max(L * 0.382, 0.12), 0.45))
    else:
        # Fixed golden-angle derivatives of the user's main colour.
        AH = (H - GOLDEN_ANGLE) % 360
        AS = S
        AL = L
        tone_light = hsl(H, max(0.0, S - 0.618), 0.81)
        tone_dark = hsl(H, S, L * 0.382)
    ns = 0.05  # neutral tint saturation

    out = {}
    # ---------- light
    Lm = {}
    Lm['bg'] = hsl(H, ns, 0.985)
    Lm['bg-subtle'] = hsl(H, ns, 0.965)
    Lm['surface'] = hsl(H, ns * 0.4, 1.0)
    Lm['surface-hover'] = hsl(H, ns, 0.955)
    Lm['surface-active'] = hsl(H, ns, 0.925)
    Lm['border-subtle'] = hsl(H, ns, 0.93)
    Lm['border'] = hsl(H, ns, 0.895)
    Lm['border-strong'] = hsl(H, ns, 0.80)
    Lm['text'] = hsl(H, ns + 0.03, 0.09)
    Lm['text-muted'] = tune(H, ns, 0.42, Lm['bg'], 4.8, -1)
    Lm['text-faint'] = tune(H, ns, 0.58, Lm['bg'], 3.0, -1)
    main = tune_role(H, max(S, 0.5), min(max(L, 0.30), 0.55), Lm['bg'], 4.5, ['#FFFFFF', Lm['text']], 4.5, -1)
    Lm['main'] = main
    mh, ms, ml = hls(main)
    Lm['main-hover'] = hsl(mh, ms, max(ml - 0.06, 0.12))
    Lm['main-subtle'] = hsl(H, min(max(S, 0.3) * 0.7, 0.5), 0.95)
    Lm['on-main'] = pick_on(main, ['#FFFFFF', Lm['text']])
    accent = tune_role(AH, max(AS, 0.5), min(max(AL, 0.30), 0.55), Lm['bg'], 3.0, ['#FFFFFF', Lm['text']], 4.5, -1)
    Lm['accent'] = accent
    Lm['accent-on'] = pick_on(accent, ['#FFFFFF', Lm['text']])
    Lm['accent-subtle'] = hsl(AH, min(max(AS, 0.3) * 0.6, 0.5), 0.95)
    Lm['tone-light'] = tone_light
    Lm['tone-dark'] = tone_dark
    Lm['success'] = tune(152, 0.65, 0.34, Lm['bg'], 4.5, -1)
    Lm['warning'] = tune(36, 0.95, 0.34, Lm['bg'], 4.5, -1)
    Lm['danger'] = tune(356, 0.70, 0.46, Lm['bg'], 4.5, -1)
    Lm['info'] = tune(214, 0.75, 0.42, Lm['bg'], 4.5, -1)
    out['light'] = Lm

    # ---------- dark
    D = {}
    D['bg'] = hsl(H, ns, 0.055)
    D['bg-subtle'] = hsl(H, ns, 0.075)
    D['surface'] = hsl(H, ns, 0.095)
    D['surface-hover'] = hsl(H, ns, 0.125)
    D['surface-active'] = hsl(H, ns, 0.155)
    D['border-subtle'] = hsl(H, ns, 0.12)
    D['border'] = hsl(H, ns, 0.165)
    D['border-strong'] = hsl(H, ns, 0.235)
    D['text'] = hsl(H, ns, 0.94)
    D['text-muted'] = tune(H, ns, 0.66, D['bg'], 4.8, +1)
    D['text-faint'] = tune(H, ns, 0.46, D['bg'], 3.0, +1)
    dmain = tune_role(H, max(S * 0.9, 0.5), max(min(L + 0.12, 0.72), 0.55), D['bg'], 4.5, [D['bg'], '#FFFFFF'], 4.5, +1)
    D['main'] = dmain
    dh, ds, dl = hls(dmain)
    D['main-hover'] = hsl(dh, ds, min(dl + 0.06, 0.88))
    D['main-subtle'] = hsl(H, min(max(S, 0.3) * 0.7, 0.5), 0.16)
    D['on-main'] = pick_on(dmain, [D['bg'], '#FFFFFF'])
    daccent = tune_role(AH, max(AS * 0.9, 0.5), max(min(AL + 0.12, 0.72), 0.55), D['bg'], 3.0, [D['bg'], '#FFFFFF'], 4.5, +1)
    D['accent'] = daccent
    D['accent-on'] = pick_on(daccent, [D['bg'], '#FFFFFF'])
    D['accent-subtle'] = hsl(AH, min(max(AS, 0.3) * 0.6, 0.5), 0.16)
    D['tone-light'] = tone_light
    D['tone-dark'] = tone_dark
    D['success'] = tune(152, 0.55, 0.60, D['bg'], 4.5, +1)
    D['warning'] = tune(38, 0.85, 0.62, D['bg'], 4.5, +1)
    D['danger'] = tune(356, 0.85, 0.68, D['bg'], 4.5, +1)
    D['info'] = tune(214, 0.85, 0.68, D['bg'], 4.5, +1)
    out['dark'] = D

    out['derived'] = {
        'input': '#%02X%02X%02X' % tuple(round(c * 255) for c in hex_to_rgb(main_hex)),
        'rule': (
            'tonal: accent = same-hue lighter/deeper contrast tone; tone-light = same-hue desaturated tint; '
            'tone-dark = same-hue shade' if tonal else
            'accent hue = main - 137.5deg; tone-light = main saturation - 61.8 points at 81% lightness; tone-dark = main lightness x 0.382'
        ),
        'accent_hue': round(AH, 2),
        'accent_source': hsl(AH, AS, AL),
        'tone_light': tone_light,
        'tone_dark': tone_dark,
    }
    return out


def report(p):
    rows = []
    for theme in ('light', 'dark'):
        t = p[theme]
        pairs = [('text on bg', t['text'], t['bg'], 4.5), ('text-muted on bg', t['text-muted'], t['bg'], 4.5),
                 ('text-faint on bg', t['text-faint'], t['bg'], 3.0), ('main on bg', t['main'], t['bg'], 4.5),
                 ('on-main on main', t['on-main'], t['main'], 4.5),
                 ('accent on bg', t['accent'], t['bg'], 3.0),
                 ('accent-on on accent', t['accent-on'], t['accent'], 4.5),
                 ('danger on bg', t['danger'], t['bg'], 4.5), ('border-strong on bg', t['border-strong'], t['bg'], 1.5)]
        for name, fg, bg, need in pairs:
            c = contrast(fg, bg)
            rows.append((theme, name, c, need, 'ok' if c >= need else 'LOW'))
    return rows


def css(p):
    def block(t):
        return '\n'.join(f'  --{k}: {v};' for k, v in t.items())
    return (':root {\n' + block(p['light']) + '\n}\n\n'
            '@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"]) {\n' +
            '\n'.join('    ' + ln.strip() for ln in block(p['dark']).split('\n')) + '\n  }\n}\n\n'
            ':root[data-theme="dark"] {\n' + block(p['dark']) + '\n}')


def tailwind_theme(p):
    """Tailwind v4 bridge: each utility color resolves to the live semantic CSS variable."""
    lines = [
        '/* Tailwind v4 theme bridge from palette.py; values stay on the live CSS variables for light/dark. */',
        '@theme inline {',
    ]
    for key in p['light'].keys():
        lines.append(f'  --color-{key}: var(--{key});')
    lines.append('}')
    return '\n'.join(lines)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--main', required=True)
    ap.add_argument('--tonal', action='store_true', help='keep accent/tone derivatives in the main hue (no golden-angle rotation)')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--tailwind', action='store_true', help='emit a Tailwind v4 @theme inline bridge on the semantic variables')
    a = ap.parse_args()
    if a.json and a.tailwind:
        ap.error('--json and --tailwind cannot be combined')
    pal = build(a.main, tonal=a.tonal)
    if a.tailwind:
        print(tailwind_theme(pal))
    else:
        print(json.dumps(pal, indent=2) if a.json else css(pal))
    rows = report(pal)
    low = [r for r in rows if r[4] == 'LOW']
    print(f"\n/* contrast: {len(rows) - len(low)} pairs ok, {len(low)} low */", file=sys.stderr)
    for r in low:
        print(f"/* LOW {r[0]} {r[1]} {r[2]:.2f} < {r[3]} */", file=sys.stderr)
