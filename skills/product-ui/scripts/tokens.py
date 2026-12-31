#!/usr/bin/env python3
"""Derive a contrast-checked product UI token set from user input.

Usage:
  python3 tokens.py --main "#0B5D4F" --out tokens.css
  python3 tokens.py --direction design.json --json
  python3 tokens.py --main "#0B5D4F" --mode dark --surface marketing \
      --density comfortable --radius friendly --font-sans "Söhne" --font-display "Fraunces"
  python3 tokens.py --main "#0B5D4F" --tailwind        # Tailwind v4 @theme inline bridge
  python3 tokens.py --main "#0B5D4F" --tonal           # same-hue accent/tone set

Offline, stdlib only. Emits semantic CSS variables (or JSON). Light/dark are
separate palettes, not inversions; requested mode only. Design decisions:
  --mode light|dark|both (default both)
  --surface app|marketing (type scale: 5 app sizes / 6 marketing sizes)
  --density compact|comfortable|large (control heights, section/card padding, body size)
  --radius sharp|friendly|pill (one radius value for the whole page)
  --font-sans/--font-display/--font-mono names; --font-reason records why.
  --tailwind emits a Tailwind v4 @theme inline bridge on the semantic --color-* vars.
  --tonal keeps accent and tone-light/tone-dark in the main hue (no golden-angle accent).
Contrast failures exit 2. See skills/product-ui/references/systems.md.
"""
import argparse, colorsys, json, os, re, sys

GOLDEN_ANGLE = 137.5
HEX_RE = re.compile(r'^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$')
SPACING = [(1, 4), (2, 8), (3, 12), (4, 16), (6, 24), (8, 32), (12, 48), (16, 64), (24, 96)]
RADIUS = {
    'sharp': 4,
    'friendly': 12,
    'pill': 999,
}
DENSITY = {
    'compact': {'body': 14, 'control_sm': 32, 'control_md': 32, 'control_lg': 40, 'card_pad': 16, 'section': 48},
    'comfortable': {'body': 16, 'control_sm': 32, 'control_md': 40, 'control_lg': 48, 'card_pad': 16, 'section': 64},
    'large': {'body': 16, 'control_sm': 40, 'control_md': 48, 'control_lg': 48, 'card_pad': 24, 'section': 96},
}
TYPES = {
    'app': [('xs', 12), ('sm', 14), ('base', 16), ('lg', 20), ('xl', 28)],
    'marketing': [('xs', 12), ('sm', 14), ('base', 16), ('lg', 20), ('xl', 32), ('2xl', 56)],
}
MOTION = [
    ('duration-press', '140ms'), ('duration-fast', '160ms'), ('duration-enter', '220ms'),
    ('duration-exit', '160ms'), ('duration-modal', '280ms'),
    ('ease-out', 'cubic-bezier(0.2, 0, 0, 1)'), ('ease-in-out', 'cubic-bezier(0.65, 0, 0.35, 1)'),
]


def hex_to_rgb(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    elif len(h) == 4:
        h = ''.join(c * 2 for c in h[:3])
    if len(h) == 8:
        h = h[:6]
    if len(h) != 6:
        raise ValueError('hex colour must be #rgb, #rrggbb or #rrggbbaa')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return '#' + ''.join(f'{max(0, min(255, round(c * 255))):02X}' for c in rgb)


def hsl(h, s, l):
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
    for _ in range(100):
        c = hsl(h, s, l)
        if contrast(c, against) >= target:
            return c
        l = max(0.0, min(1.0, l + 0.01 * direction))
    return hsl(h, s, l)


def pick_on(fill, candidates):
    return max(candidates, key=lambda c: contrast(c, fill))


def tune_role(h, s, l, against, bg_target, on_candidates, on_target, direction):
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


def build_colors(main_hex, tonal=False):
    H, S, L = hls(main_hex)
    ns = 0.05
    if tonal:
        # Same-hue derivatives: no golden-angle rotation. Floors keep the hue
        # legible after RGB rounding instead of collapsing to grey/black.
        AH, AS = H, S
        AL = min(max(L + 0.20, 0.38), 0.62)
        tone_light = hsl(H, max(S * 0.45, 0.18), 0.81)
        tone_dark = hsl(H, max(S, 0.25), min(max(L * 0.382, 0.12), 0.45))
    else:
        AH, AS, AL = (H - GOLDEN_ANGLE) % 360, S, L
        tone_light = tone_dark = None
    out = {}
    # Light palette
    Lm = {
        'bg': hsl(H, ns, 0.985), 'bg-subtle': hsl(H, ns, 0.965), 'surface': hsl(H, ns * 0.4, 1.0),
        'surface-hover': hsl(H, ns, 0.955), 'surface-active': hsl(H, ns, 0.925),
        'line-subtle': hsl(H, ns, 0.93), 'line': hsl(H, ns, 0.895), 'line-strong': hsl(H, ns, 0.80),
        'text': hsl(H, ns + 0.03, 0.09),
    }
    Lm['text-muted'] = tune(H, ns, 0.42, Lm['bg'], 4.8, -1)
    Lm['text-faint'] = tune(H, ns, 0.58, Lm['bg'], 3.0, -1)
    main = tune_role(H, max(S, 0.5), min(max(L, 0.30), 0.55), Lm['bg'], 4.5, ['#FFFFFF', Lm['text']], 4.5, -1)
    Lm['action'] = main
    mh, ms, ml = hls(main)
    Lm['action-hover'] = hsl(mh, ms, max(ml - 0.06, 0.12))
    Lm['action-subtle'] = hsl(H, min(max(S, 0.3) * 0.7, 0.5), 0.95)
    Lm['on-action'] = pick_on(main, ['#FFFFFF', Lm['text']])
    accent = tune_role(AH, max(AS, 0.5), min(max(AL, 0.30), 0.55), Lm['bg'], 3.0, ['#FFFFFF', Lm['text']], 4.5, -1)
    Lm['accent'] = accent
    Lm['on-accent'] = pick_on(accent, ['#FFFFFF', Lm['text']])
    Lm['accent-subtle'] = hsl(AH, min(max(AS, 0.3) * 0.6, 0.5), 0.95)
    Lm['focus'] = Lm['action']
    Lm['success'] = tune(152, 0.65, 0.34, Lm['bg'], 4.5, -1)
    Lm['warning'] = tune(36, 0.95, 0.34, Lm['bg'], 4.5, -1)
    Lm['danger'] = tune(356, 0.70, 0.46, Lm['bg'], 4.5, -1)
    Lm['info'] = tune(214, 0.75, 0.42, Lm['bg'], 4.5, -1)
    out['light'] = Lm

    # Dark palette (its own palette, not an inversion)
    D = {
        'bg': hsl(H, ns, 0.055), 'bg-subtle': hsl(H, ns, 0.075), 'surface': hsl(H, ns, 0.095),
        'surface-hover': hsl(H, ns, 0.125), 'surface-active': hsl(H, ns, 0.155),
        'line-subtle': hsl(H, ns, 0.12), 'line': hsl(H, ns, 0.165), 'line-strong': hsl(H, ns, 0.235),
        'text': hsl(H, ns, 0.94),
    }
    D['text-muted'] = tune(H, ns, 0.66, D['bg'], 4.8, +1)
    D['text-faint'] = tune(H, ns, 0.46, D['bg'], 3.0, +1)
    dmain = tune_role(H, max(S * 0.9, 0.5), max(min(L + 0.12, 0.72), 0.55), D['bg'], 4.5, [D['bg'], '#FFFFFF'], 4.5, +1)
    D['action'] = dmain
    dh, ds, dl = hls(dmain)
    D['action-hover'] = hsl(dh, ds, min(dl + 0.06, 0.88))
    D['action-subtle'] = hsl(H, min(max(S, 0.3) * 0.7, 0.5), 0.16)
    D['on-action'] = pick_on(dmain, [D['bg'], '#FFFFFF'])
    daccent = tune_role(AH, max(AS * 0.9, 0.5), max(min(AL + 0.12, 0.72), 0.55), D['bg'], 3.0, [D['bg'], '#FFFFFF'], 4.5, +1)
    D['accent'] = daccent
    D['on-accent'] = pick_on(daccent, [D['bg'], '#FFFFFF'])
    D['accent-subtle'] = hsl(AH, min(max(AS, 0.3) * 0.6, 0.5), 0.16)
    D['focus'] = D['action']
    D['success'] = tune(152, 0.55, 0.60, D['bg'], 4.5, +1)
    D['warning'] = tune(38, 0.85, 0.62, D['bg'], 4.5, +1)
    D['danger'] = tune(356, 0.85, 0.68, D['bg'], 4.5, +1)
    D['info'] = tune(214, 0.85, 0.68, D['bg'], 4.5, +1)
    if tonal:
        Lm['tone-light'] = tone_light
        Lm['tone-dark'] = tone_dark
        D['tone-light'] = tone_light
        D['tone-dark'] = tone_dark
    out['light'] = Lm
    out['dark'] = D
    out['derived'] = {
        'input': main_hex.upper(),
        'accent_rule': (
            'tonal: accent = same-hue lighter/deeper contrast tone; tone-light = same-hue desaturated tint; '
            'tone-dark = same-hue shade' if tonal else
            'golden-angle accent (main hue - 137.5deg), contrast-tuned; one accent only'
        ),
        'shadow_raised': '0 1px 2px rgba(16,18,24,.08)',
        'shadow_overlay': '0 12px 32px rgba(16,18,24,.18)',
    }
    if tonal:
        out['derived']['tone_light'] = tone_light
        out['derived']['tone_dark'] = tone_dark
    return out


def report(pal, themes=('light', 'dark')):
    checks = []
    for theme in themes:
        t = pal[theme]
        pairs = [
            ('text on bg', t['text'], t['bg'], 4.5), ('text-muted on bg', t['text-muted'], t['bg'], 4.5),
            ('action on bg', t['action'], t['bg'], 4.5), ('on-action on action', t['on-action'], t['action'], 4.5),
            ('accent on bg', t['accent'], t['bg'], 3.0), ('on-accent on accent', t['on-accent'], t['accent'], 4.5),
            ('danger on bg', t['danger'], t['bg'], 4.5), ('focus on bg', t['focus'], t['bg'], 3.0),
        ]
        for name, fg, bg, need in pairs:
            c = contrast(fg, bg)
            checks.append({'theme': theme, 'pair': name, 'ratio': round(c, 2), 'need': need, 'ok': c >= need})
    return checks


COLOR_KEYS = ['bg', 'bg-subtle', 'surface', 'surface-hover', 'surface-active', 'line-subtle', 'line', 'line-strong',
              'text', 'text-muted', 'text-faint', 'action', 'action-hover', 'action-subtle', 'on-action',
              'accent', 'accent-subtle', 'on-accent', 'focus', 'success', 'warning', 'danger', 'info']


def tailwind_theme(pal):
    """Tailwind v4 bridge: each --color-* utility resolves to the live --ui-* source variable from tokens.css."""
    keys = COLOR_KEYS + [k for k in ('tone-light', 'tone-dark') if k in pal['light']]
    lines = [
        '/* Tailwind v4 theme bridge from tokens.py; each --color-* maps to the live --ui-* source variable from tokens.css. */',
        '@theme inline {',
    ]
    for key in keys:
        lines.append(f'  --color-{key}: var(--ui-{key});')
    lines.append('}')
    return '\n'.join(lines)


def tokens_css(pal, mode, surface, density, radius, fonts):
    themes = ['light', 'dark'] if mode == 'both' else [mode]
    def color_block(t):
        keys = COLOR_KEYS + [k for k in ('tone-light', 'tone-dark') if k in t]
        source = '\n'.join(f'    --ui-{k}: {t[k]};' for k in keys)
        alias = '\n'.join(f'    --color-{k}: var(--ui-{k});' for k in keys)
        return source + '\n' + alias
    d = DENSITY[density]
    sizes = TYPES[surface]
    header = [f'/* product-ui tokens; generated by tokens.py from user input. Mode: {mode}; surface: {surface}; density: {density}; radius: {radius}. */',
              f'/* Font rationale: {fonts.get("reason") or "record why in DESIGN.md"} */',
              ':root {']
    header.append(f'  color-scheme: {mode if mode != "both" else "light dark"};')
    header.append(f'  --font-sans: {fonts["sans"]};')
    header.append(f'  --font-display: {fonts["display"]};')
    header.append(f'  --font-mono: {fonts["mono"]};')
    header.append('  --font-weight-regular: 400; --font-weight-medium: 500; --font-weight-strong: 600;')
    for name, px in sizes:
        header.append(f'  --text-{name}: {px}px;')
    header.append('  --leading-tight: 1.2; --leading-body: 1.5; --tracking-tight: -0.01em;')
    header.append('  --reading-max: 65ch; --content-max: 1200px;')
    for n, px in SPACING:
        header.append(f'  --space-{n}: {px}px;')
    header.append(f'  --radius: {RADIUS[radius]}px; /* One corner radius for every rounded control and surface. */')
    header.append(f'  --control-sm: {d["control_sm"]}px; --control-md: {d["control_md"]}px; --control-lg: {d["control_lg"]}px;')
    header.append(f'  --card-pad: {d["card_pad"]}px; --section-space: {d["section"]}px;')
    for name, val in MOTION:
        header.append(f'  --motion-{name}: {val};')
    header.append('  --shadow-raised: ' + pal['derived']['shadow_raised'] + ';')
    header.append('  --shadow-overlay: ' + pal['derived']['shadow_overlay'] + ';')
    if mode == 'light' or mode == 'both':
        header.append('  /* light domain */')
        header.append(color_block(pal['light']))
    if mode == 'dark':
        header.append('  /* dark domain (requested only) */')
        header.append(color_block(pal['dark']))
    header.append('}')
    css = '\n'.join(header)
    css += '\n\n:focus-visible {\n  outline: 2px solid var(--color-focus);\n  outline-offset: 2px;\n}'
    if mode == 'both':
        css += ('\n\n@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"]) {\n' +
                '\n'.join('  ' + ln for ln in color_block(pal['dark']).split('\n')) +
                '\n  }\n}\n\n:root[data-theme="dark"] {\n' + color_block(pal['dark']) + '\n}')
    if mode == 'dark':
        css += '\n\n/* Dark-only: no light CSS, theme toggle or prefers-color-scheme swap. */'
    return css.rstrip() + '\n'


def main():
    ap = argparse.ArgumentParser(description='Derive contrast-checked product-ui tokens from user input.')
    ap.add_argument('--direction', help='JSON brief with main, mode, surface, density, radius, font_sans/display/mono, reason')
    ap.add_argument('--main')
    ap.add_argument('--mode', choices=['light', 'dark', 'both'])
    ap.add_argument('--surface', choices=['app', 'marketing'])
    ap.add_argument('--density', choices=['compact', 'comfortable', 'large'])
    ap.add_argument('--radius', choices=['sharp', 'friendly', 'pill'])
    ap.add_argument('--font-sans')
    ap.add_argument('--font-display')
    ap.add_argument('--font-mono')
    ap.add_argument('--font-reason')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--tailwind', action='store_true', help='emit a Tailwind v4 @theme inline bridge on the semantic variables')
    ap.add_argument('--tonal', action='store_true', help='keep accent and tone derivatives in the main hue (no golden-angle rotation)')
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.json and a.tailwind:
        print('tokens: --json and --tailwind cannot be combined', file=sys.stderr)
        return 2
    d = {}
    if a.direction:
        try:
            d = json.load(open(a.direction, encoding='utf-8'))
        except (OSError, ValueError) as e:
            print(f'tokens: cannot read direction: {e}', file=sys.stderr)
            return 2
    main_hex = a.main or d.get('main')
    if not main_hex or not HEX_RE.match(str(main_hex)):
        print('tokens: --main or direction.main must be a hex colour like #0B5D4F', file=sys.stderr)
        return 2
    mode = a.mode or d.get('mode', 'both')
    surface = a.surface or d.get('surface', 'app')
    density = a.density or d.get('density', 'comfortable')
    radius = a.radius or d.get('radius', 'friendly')
    if mode not in ('light', 'dark', 'both') or surface not in TYPES or density not in DENSITY or radius not in RADIUS:
        print('tokens: invalid mode/surface/density/radius', file=sys.stderr)
        return 2
    fonts = {
        'sans': a.font_sans or d.get('font_sans') or 'system-ui, sans-serif',
        'display': a.font_display or d.get('font_display') or a.font_sans or d.get('font_sans') or 'system-ui, sans-serif',
        'mono': a.font_mono or d.get('font_mono') or 'ui-monospace, monospace',
        'reason': a.font_reason or d.get('font_reason') or '',
    }
    tonal = a.tonal or bool(d.get('tonal'))
    pal = build_colors(str(main_hex), tonal=tonal)
    themes = ['light', 'dark'] if mode == 'both' else [mode]
    checks = report(pal, themes)
    low = [c for c in checks if not c['ok']]
    css = tailwind_theme(pal) if a.tailwind else tokens_css(pal, mode, surface, density, radius, fonts)
    data = {
        'input': {'main': main_hex.upper(), 'mode': mode, 'surface': surface, 'density': density, 'radius': radius, 'fonts': fonts},
        'colors': {t: pal[t] for t in themes}, 'derived': pal['derived'],
        'space': {str(n): f'{px}px' for n, px in SPACING},
        'type': {name: f'{px}px' for name, px in TYPES[surface]},
        'radius': f'{RADIUS[radius]}px',
        'motion': {name: val for name, val in MOTION},
        'contrast': checks,
    }
    payload = json.dumps(data, indent=2) if a.json else css
    if a.out and not a.json:
        with open(a.out, 'w', encoding='utf-8') as fh:
            fh.write(payload)
    else:
        print(payload)
    print(f'tokens: {len(checks) - len(low)}/{len(checks)} contrast pairs ok' + (f', {len(low)} low' if low else ''), file=sys.stderr)
    if low:
        for c in low:
            print(f'tokens: LOW {c["theme"]} {c["pair"]} {c["ratio"]:.2f} < {c["need"]}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
