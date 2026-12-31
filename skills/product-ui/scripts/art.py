#!/usr/bin/env python3
"""Free, deterministic product-ui procedural SVG generator + SVG checker.

No external APIs, no fixed motif or style list: brief words, palette, size,
composition, density and seed hash into a generic geometric SVG. Same input +
seed = same bytes. Procedural output is a simple geometric fallback, not a
claimed illustration medium.

Usage:
  python3 art.py backdrop --brief art.json --out art/ --seeds 1,2,3
  python3 art.py backdrop --prompt "quiet dusk walk" --palette "#3A4A5A,#F4F1EB,#D9A441,#F7F5EF" --out art/
  python3 art.py mark --brief brand.json --out mark.svg --seed 7
  python3 art.py logo --brief brand.json --out brand/ --seed 7
  python3 art.py check mark.svg [--json]
  python3 art.py check favicon.svg --kind favicon
  python3 art.py check logo.svg --kind logo
  python3 art.py check wordmark.svg --kind wordmark
  python3 art.py check backdrop.svg --kind backdrop [--json]
"""
import argparse, colorsys, hashlib, html, json, math, os, random, re, sys
import xml.etree.ElementTree as ET

FORBIDDEN = {'image', 'script', 'foreignobject', 'iframe', 'video', 'audio', 'use'}
NO_TEXT_KINDS = {'mark', 'favicon', 'backdrop'}
SHAPES = {'path', 'circle', 'ellipse', 'polygon', 'polyline', 'line', 'rect'}
HEX_RE = re.compile(r'^#[0-9a-fA-F]{3,8}$')
SOURCE = 'procedural'
LICENSE = 'project-owned'


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def rgb_from(v):
    v = v.strip().lower()
    if not HEX_RE.match(v):
        return None
    h = v[1:]
    if len(h) in (3, 4):
        h = ''.join(c * 2 for c in h[:3])
    if len(h) == 8:
        h = h[:6]
    if len(h) != 6:
        return None
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def to_hex(rgb):
    return '#' + ''.join(f'{max(0, min(255, round(c * 255))):02X}' for c in rgb)


def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, clamp(l), clamp(s))
    return to_hex((r, g, b))


def luminance(v):
    rgb = rgb_from(v)
    if not rgb:
        return 0
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def is_chromatic(v):
    rgb = rgb_from(v)
    if not rgb:
        return False
    h, s, val = colorsys.rgb_to_hsv(*rgb)
    return s >= 0.18 and 0.08 <= val <= 0.98


def seeded(text):
    return int(hashlib.sha256(str(text).encode('utf-8')).hexdigest()[:16], 16)


def _ensure_chromatic(cols, rng):
    base = rng.random() * 360
    extras = [hsl(base, 0.55, 0.45), hsl((base + 137.5) % 360, 0.6, 0.58), hsl((base + 65) % 360, 0.5, 0.36)]
    need = 2 - sum(1 for c in cols if is_chromatic(c))
    for extra in extras:
        if need <= 0:
            break
        if len(cols) < 6:
            cols.append(extra)
            need -= 1
        else:
            for i in range(len(cols) - 1, -1, -1):
                if not is_chromatic(cols[i]):
                    cols[i] = extra
                    need -= 1
                    break
    return cols[:6]


def brief_palette(data, rng):
    raw = data.get('palette') or []
    if isinstance(raw, str):
        raw = [x.strip() for x in re.split(r'[,\s]+', raw) if x.strip()]
    cols = []
    for c in raw:
        if isinstance(c, str) and HEX_RE.match(c.strip()):
            cols.append(c.strip().upper() if len(c.strip()) in (4, 7) else c.strip())
    if len(cols) < 2:
        base = rng.random() * 360
        cols = [hsl(base, 0.35, 0.16), hsl(base, 0.55, 0.5), hsl((base + 137.5) % 360, 0.6, 0.62), hsl(base, 0.18, 0.93)]
    while len(cols) < 4:
        cols.append(hsl(seeded(str(cols) + str(len(cols))) % 360, 0.35, 0.35 + 0.15 * len(cols)))
    cols = cols[:6]
    if sum(1 for c in cols if is_chromatic(c)) < 2:
        cols = _ensure_chromatic(cols, rng)
    return cols[:6]


def parse_size(value, default=(1440, 640)):
    m = re.match(r'^\s*(\d{3,5})\s*[xX×]\s*(\d{2,5})\s*$', str(value or ''))
    if m:
        return int(m.group(1)), int(m.group(2))
    return default


def words(data):
    parts = []
    for key in ('prompt', 'motifs', 'mood', 'style', 'idea', 'subject', 'brand', 'name', 'look', 'headline', 'description'):
        v = data.get(key)
        if isinstance(v, list):
            parts.extend(str(x) for x in v)
        elif v:
            parts.append(str(v))
    return ' '.join(parts).lower()


def word_tokens(data):
    out = []
    for key in ('prompt', 'motifs', 'mood', 'style', 'idea', 'subject', 'brand', 'name', 'look'):
        v = data.get(key)
        items = [str(x) for x in v] if isinstance(v, list) else (str(v).split() if v else [])
        for item in items:
            clean = re.sub(r'[^a-z0-9]+', '', item.lower())
            if len(clean) > 2 and clean not in out:
                out.append(clean)
    return out


def esc(value):
    return html.escape(str(value), quote=True)


def poly(points):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)


def _stable(data):
    return {k: v for k, v in data.items() if k != 'seed'}


def _rng(data, seed, extra=''):
    return random.Random(seeded(json.dumps(_stable(data), sort_keys=True, default=str) + ':' + str(seed) + extra))


def backdrop_svg(data, seed):
    """Generic procedural backdrop: deterministic geometric composition from brief + seed."""
    rng = _rng(data, seed)
    w, h = parse_size(data.get('size'), (1440, 640))
    cols = brief_palette(data, rng)
    prompt = str(data.get('prompt') or data.get('idea') or data.get('subject') or '')
    alt = str(data.get('alt') or prompt or 'Procedural backdrop')
    density = str(data.get('density') or 'medium').lower()
    n = {'sparse': 1, 'medium': 2, 'dense': 3}.get(density, 2)
    comp = str(data.get('composition') or 'free').strip() or 'free'
    ink = cols[1] if len(cols) > 1 else cols[0]
    accent = cols[2] if len(cols) > 2 else cols[-1]
    light = cols[3] if len(cols) > 3 else cols[-1]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(alt)}">',
        '<defs>',
    ]
    gap = 8 + 8 * n + rng.randint(0, 7)
    angle = rng.randint(-35, 35)
    parts.append(f'<pattern id="hatch" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})"><path d="M 0 {gap} L {gap} 0" stroke="{ink}" stroke-width="1" opacity=".45"/></pattern>')
    dots = 10 + 6 * n + rng.randint(0, 5)
    parts.append(f'<pattern id="stipple" width="{dots}" height="{dots}" patternUnits="userSpaceOnUse"><circle cx="{dots / 3:.1f}" cy="{dots / 3:.1f}" r="1.2" fill="{ink}" opacity=".4"/></pattern>')
    parts.append('</defs>')
    parts.append(f'<rect width="{w}" height="{h}" fill="{cols[0]}"/>')

    # Layered generic forms: curved bands, ellipses, polygons and blocks selected by seed.
    layers = 5 + 2 * n
    for i in range(layers):
        col = cols[(i + 1) % len(cols)]
        op = round(rng.uniform(0.28, 0.72), 2)
        form = rng.randrange(4)
        if form == 0:
            base = h * rng.uniform(0.18, 0.86)
            c1 = base - rng.uniform(0.03, 0.14) * h
            c2 = base + rng.uniform(0.03, 0.14) * h
            parts.append(
                f'<path d="M 0 {base:.1f} C {w * 0.22:.1f} {c1:.1f}, {w * 0.43:.1f} {c2:.1f}, {w * 0.62:.1f} {base + rng.uniform(-0.08, 0.08) * h:.1f} '
                f'S {w * 0.9:.1f} {base + rng.uniform(-0.06, 0.06) * h:.1f} {w} {base:.1f} L {w} {h} L 0 {h} Z" fill="{col}" opacity="{op}"/>'
            )
        elif form == 1:
            cx, cy = rng.uniform(0.05, 0.95) * w, rng.uniform(0.1, 0.9) * h
            rx, ry = rng.uniform(0.08, 0.34) * w, rng.uniform(0.1, 0.36) * h
            parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" opacity="{op}"/>')
        elif form == 2:
            cx, cy = rng.uniform(0.1, 0.9) * w, rng.uniform(0.15, 0.85) * h
            count = 3 + rng.randrange(3)
            pts = []
            for k in range(count):
                a = 2 * math.pi * k / count + rng.uniform(-0.3, 0.3)
                rr = rng.uniform(0.8, 1.9) * min(w, h) * 0.13
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            parts.append(f'<polygon points="{poly(pts)}" fill="{col}" opacity="{op}"/>')
        else:
            x, y = rng.uniform(0.02, 0.8) * w, rng.uniform(0.08, 0.8) * h
            rw, rh = rng.uniform(0.08, 0.3) * w, rng.uniform(0.06, 0.24) * h
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="{col}" opacity="{op}"/>')

    # Focal motif: one of three generic constructions chosen by seed.
    fx, fy = w * rng.uniform(0.18, 0.82), h * rng.uniform(0.18, 0.75)
    fr = min(w, h) * rng.uniform(0.06, 0.16)
    focal = rng.randrange(3)
    if focal == 0:
        parts.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr:.1f}" fill="{light}" opacity=".9"/>')
        parts.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr * rng.uniform(1.6, 2.2):.1f}" fill="none" stroke="{accent}" stroke-width="2" opacity=".55" stroke-dasharray="{6 + n * 4} {8 + n * 5}"/>')
    elif focal == 1:
        pts = [(fx, fy - fr), (fx + fr * rng.uniform(1.0, 1.6), fy), (fx, fy + fr), (fx - fr * rng.uniform(1.0, 1.6), fy)]
        parts.append(f'<polygon points="{poly(pts)}" fill="{accent}" opacity=".85"/>')
        parts.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr * rng.uniform(1.8, 2.4):.1f}" fill="none" stroke="{light}" stroke-width="2" opacity=".6"/>')
    else:
        bar_w = fr * rng.uniform(2.2, 3.4)
        for k in range(3):
            bw = bar_w * (1 - 0.22 * k)
            by = fy - fr + k * fr * 0.8
            parts.append(f'<rect x="{fx - bw / 2:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{max(4.0, fr * 0.42):.1f}" fill="{accent if k % 2 else light}" opacity="{0.85 - 0.12 * k:.2f}"/>')

    # Word-driven gestures: arbitrary brief words each seed their own generic marks.
    for idx, token in enumerate(word_tokens(data)[:5]):
        wr = random.Random(seeded(token + ':' + str(seed)))
        col = cols[(idx + 2) % len(cols)]
        for _ in range(1 + n):
            x, y = wr.uniform(0.05, 0.95) * w, wr.uniform(0.15, 0.85) * h
            r = min(w, h) * wr.uniform(0.03, 0.12) * (1 + 0.15 * (idx % 3))
            if wr.random() < 0.5:
                rx, ry = r * wr.uniform(1.0, 2.0), r * wr.uniform(0.6, 1.4)
                parts.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" opacity="{wr.uniform(0.3, 0.6):.2f}"/>')
            else:
                bend = wr.uniform(-r, r)
                parts.append(f'<path d="M {x - r:.1f} {y:.1f} Q {x:.1f} {y - bend:.1f} {x + r:.1f} {y:.1f} T {x + bend:.1f} {y + r * 0.5:.1f}" fill="none" stroke="{col}" stroke-width="{r * 0.12 + 1.5:.1f}" opacity="{wr.uniform(0.45, 0.8):.2f}"/>')

    # Generic texture field + a few foreground strokes.
    ty = h * rng.uniform(0.4, 0.58)
    parts.append(f'<rect x="0" y="{ty:.1f}" width="{w}" height="{h - ty:.1f}" fill="url(#stipple)"/>')
    for _ in range(n):
        x = rng.uniform(0.05, 0.95) * w
        parts.append(f'<path d="M {x:.1f} {h:.1f} Q {x + rng.uniform(-90, 90):.1f} {h * 0.62:.1f} {x + rng.uniform(-140, 140):.1f} {h * 0.34:.1f}" fill="none" stroke="{light}" stroke-width="1.5" opacity=".35"/>')
    parts.append('</svg>')

    meta = {
        'kind': 'backdrop',
        'source': SOURCE,
        'license': LICENSE,
        'origin': f"art.py procedural SVG (prompt: {prompt or 'none'}; seed {seed})",
        'width': w,
        'height': h,
        'alt': alt,
        'prompt': prompt,
        'seed': seed,
        'palette': cols,
        'composition': comp,
        'density': density,
        'style': 'procedural',
    }
    return '\n'.join(parts) + '\n', meta


def _contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _pick_ink(data, cols):
    """One flat ink colour for mark + wordmark, chosen for contrast with the brand ground."""
    ink = data.get('ink')
    if isinstance(ink, str) and HEX_RE.match(ink.strip()):
        return ink.strip()[:7].upper()
    bg = cols[0]
    pool = cols[1:] or cols
    return max(pool, key=lambda c: _contrast(c, bg))


def mark_svg(data, seed):
    """Generic procedural mark: parametric ring/arc + stroke + accent + satellites in one ink."""
    rng = _rng(data, seed)
    cols = brief_palette(data, rng)
    ink = _pick_ink(data, cols)
    name = data.get('name') or data.get('brand') or data.get('headline') or 'Prototype'
    idea = data.get('idea') or data.get('prompt') or data.get('motifs') or data.get('subject') or 'procedural mark'
    label = f'{name} — {idea}'
    wr = random.Random(seeded(words(data) + ':' + str(seed)))
    fg = []
    if wr.random() < 0.5:
        r = 20 + wr.randint(0, 11)
        a0 = wr.randint(0, 360)
        sweep = wr.randint(150, 290)
        a1 = a0 + sweep
        x0, y0 = 48 + r * math.cos(math.radians(a0)), 48 + r * math.sin(math.radians(a0))
        x1, y1 = 48 + r * math.cos(math.radians(a1)), 48 + r * math.sin(math.radians(a1))
        large = 1 if sweep > 180 else 0
        sw = 6 + wr.randint(0, 4)
        fg.append(f'<path d="M {x0:.1f} {y0:.1f} A {r} {r} 0 {large} 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linecap="round"/>')
    else:
        r = 19 + wr.randint(0, 12)
        sw = 6 + wr.randint(0, 4)
        fg.append(f'<circle cx="48" cy="48" r="{r}" fill="none" stroke="{ink}" stroke-width="{sw}"/>')
    ang = wr.uniform(-1.2, 1.2)
    length = wr.uniform(14, 32)
    ox, oy = wr.uniform(-10, 10), wr.uniform(-10, 10)
    x0, y0 = 48 + ox - math.cos(ang) * length, 48 + oy - math.sin(ang) * length
    x1, y1 = 48 + ox + math.cos(ang) * length, 48 + oy + math.sin(ang) * length
    sw = 6 + wr.randint(0, 4)
    fg.append(f'<path d="M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linecap="round"/>')
    ax, ay = 48 + wr.uniform(-16, 16), 48 + wr.uniform(-16, 16)
    ar = 6 + wr.uniform(0, 7)
    if wr.random() < 0.5:
        fg.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{ar:.1f}" fill="{ink}"/>')
    else:
        rot = wr.uniform(0, 2 * math.pi)
        pts = [(ax + ar * math.cos(rot + k * 2 * math.pi / 3), ay + ar * math.sin(rot + k * 2 * math.pi / 3)) for k in range(3)]
        fg.append(f'<polygon points="{poly(pts)}" fill="{ink}"/>')
    for _ in range(1 + wr.randint(0, 2)):
        sx, sy = 48 + wr.uniform(-33, 33), 48 + wr.uniform(-33, 33)
        fg.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{wr.uniform(2.0, 4.5):.1f}" fill="{ink}"/>')
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" role="img" aria-label="{esc(label)}">',
        f'<title>{esc(label)}</title>',
        *fg,
        '</svg>',
    ]
    meta = {
        'kind': 'mark',
        'source': SOURCE,
        'license': LICENSE,
        'origin': f'art.py procedural mark for {name} (seed {seed})',
        'width': 96,
        'height': 96,
        'alt': f'{name} mark',
        'palette': cols,
        'background': 'none',
        'ink': ink,
        'seed': seed,
        'name': name,
    }
    return '\n'.join(parts) + '\n', meta


def _mark_inner(data, seed):
    svg, meta = mark_svg(data, seed)
    m = re.search(r'<svg[^>]*>(.*)</svg>', svg, re.S)
    inner = m.group(1) if m else ''
    inner = re.sub(r'<title>.*?</title>\s*', '', inner, flags=re.S)
    return inner.strip(), meta


def _wordmark_setup(data, seed):
    rng = _rng(data, seed)
    cols = brief_palette(data, rng)
    ink = _pick_ink(data, cols)
    name = data.get('name') or data.get('brand') or data.get('headline') or 'Prototype'
    wordmark = str(data.get('wordmark') or data.get('name') or data.get('brand') or 'Prototype')
    if str(data.get('wordmark_case') or '').lower() == 'lower':
        wordmark = wordmark.lower()
    font = data.get('font') or data.get('font_family') or 'system-ui, sans-serif'
    size = int(data.get('wordmark_size') or 40)
    weight = int(data.get('font_weight') or 600)
    spacing = str(data.get('letter_spacing') or '-0.02em')
    width = max(220, int(len(wordmark) * size * 0.62) + 48)
    return cols, ink, name, wordmark, font, size, weight, spacing, width


def wordmark_svg(data, seed=1):
    cols, ink, name, wordmark, font, size, weight, spacing, width = _wordmark_setup(data, seed)
    label = f'{name} wordmark'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 96" width="{width}" height="96" role="img" aria-label="{esc(label)}">\n'
        f'<title>{esc(label)}</title>\n'
        f'<text x="24" y="62" font-family="{esc(font)}" font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}" fill="{ink}">{esc(wordmark)}</text>\n'
        f'</svg>\n'
    )
    meta = {
        'kind': 'wordmark',
        'source': SOURCE,
        'license': LICENSE,
        'origin': f'art.py procedural wordmark for {name} (seed {seed})',
        'width': width,
        'height': 96,
        'alt': f'{name} wordmark',
        'palette': cols,
        'font': font,
        'fill': ink,
        'name': name,
        'wordmark': wordmark,
        'seed': seed,
    }
    return svg, meta


def logo_svg(data, seed=1):
    inner, _ = _mark_inner(data, seed)
    cols, ink, name, wordmark, font, size, weight, spacing, width = _wordmark_setup(data, seed)
    width = max(320, width + 108)
    label = f'{name} logo'
    tagline = data.get('tagline')
    extra = ''
    if tagline:
        extra = f'\n<text x="108" y="84" font-family="{esc(font)}" font-size="14" font-weight="400" fill="{ink}">{esc(tagline)}</text>'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 96" width="{width}" height="96" role="img" aria-label="{esc(label)}">\n'
        f'<title>{esc(label)}</title>\n'
        f'<g transform="translate(4 4) scale(0.92)">{inner}</g>\n'
        f'<text x="108" y="62" font-family="{esc(font)}" font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}" fill="{ink}">{esc(wordmark)}</text>{extra}\n'
        f'</svg>\n'
    )
    meta = {
        'kind': 'logo',
        'source': SOURCE,
        'license': LICENSE,
        'origin': f'art.py procedural logo for {name} (seed {seed})',
        'width': width,
        'height': 96,
        'alt': f'{name} logo',
        'palette': cols,
        'font': font,
        'name': name,
        'seed': seed,
    }
    return svg, meta


def favicon_svg(data, seed=1):
    """Rounded brand tile favicon: mark scaled inside a rounded, contrasting background."""
    inner, meta = _mark_inner(data, seed)
    ink = meta.get('ink') or (data.get('ink') or '#1F2937')
    cols = meta.get('palette') or brief_palette(data, random.Random(seeded(str(seed))))
    pool = [c for c in cols if str(c).lower() != str(ink).lower()] or list(cols)
    accent = cols[2] if len(cols) > 2 and str(cols[2]).lower() != str(ink).lower() else None
    if accent and _contrast(accent, ink) >= 3.0:
        bg = accent
    else:
        bg = max(pool, key=lambda c: _contrast(c, ink))
    if str(bg).lower() == str(ink).lower():
        bg = cols[0]
    name = meta.get('name') or data.get('name') or data.get('brand') or 'Prototype'
    label = f'{name} icon'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" role="img" aria-label="{esc(label)}">\n'
        f'<title>{esc(label)}</title>\n'
        f'<rect x="4" y="4" width="88" height="88" rx="22" fill="{bg}"/>\n'
        f'<g transform="translate(48 48) scale(0.8) translate(-48 -48)">{inner}</g>\n'
        f'</svg>\n'
    )
    fmeta = {
        'kind': 'favicon',
        'source': SOURCE,
        'license': LICENSE,
        'origin': f'art.py procedural favicon for {name} (seed {seed})',
        'width': 96,
        'height': 96,
        'alt': f'{name} icon',
        'palette': cols,
        'background': bg,
        'ink': ink,
        'name': name,
        'seed': seed,
    }
    return svg, fmeta


def logo_bundle(data, seed=1):
    mark, m_meta = mark_svg(data, seed)
    wordmark, w_meta = wordmark_svg(data, seed)
    logo, l_meta = logo_svg(data, seed)
    favicon, f_meta = favicon_svg(data, seed)
    assets = {
        'mark.svg': {k: m_meta[k] for k in ('kind', 'source', 'license', 'origin', 'width', 'height', 'alt')},
        'favicon.svg': {k: f_meta[k] for k in ('kind', 'source', 'license', 'origin', 'width', 'height', 'alt')},
        'wordmark.svg': {k: w_meta[k] for k in ('kind', 'source', 'license', 'origin', 'width', 'height', 'alt')},
        'logo.svg': {k: l_meta[k] for k in ('kind', 'source', 'license', 'origin', 'width', 'height', 'alt')},
    }
    meta = {
        **m_meta,
        'favicon_bg': f_meta.get('background'),
        'assets': assets,
    }
    return {'mark.svg': mark, 'favicon.svg': favicon, 'wordmark.svg': wordmark, 'logo.svg': logo}, meta


def local(tag):
    return tag.rsplit('}', 1)[-1].lower()


def num(v, default=0.0):
    try:
        return float(re.sub(r'[^0-9.\-]', '', v or ''))
    except ValueError:
        return default


def colour_list(el):
    out = []
    for attr in ('fill', 'stroke', 'stop-color', 'flood-color', 'color'):
        v = (el.attrib.get(attr) or '').strip()
        if v:
            out.append(v)
    style = el.attrib.get('style') or ''
    for m in re.finditer(r'(?:fill|stroke|stop-color)\s*:\s*([^;]+)', style):
        out.append(m.group(1).strip())
    return out


def check_svg(path, kind='mark'):
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as e:
        return [f'cannot read SVG: {e}'], {}
    errors = []
    if local(root.tag) != 'svg':
        return ['root element must be <svg>'], {}
    vb = (root.attrib.get('viewBox') or '').replace(',', ' ').split()
    if len(vb) != 4:
        errors.append('missing or invalid viewBox')
        w = h = 0
    else:
        w, h = num(vb[2]), num(vb[3])
        if w < 32 or h < 32:
            errors.append('viewBox must be at least 32x32')
    named = bool((root.attrib.get('aria-label') or '').strip())
    hidden = (root.attrib.get('aria-hidden') or '').strip().lower() == 'true'
    shapes = 0
    texts = 0
    colours = set()
    paints = set()
    background = False
    rounded_bg = False
    for el in root.iter():
        tag = local(el.tag)
        if tag in FORBIDDEN:
            errors.append(f'forbidden element <{tag}>')
        if tag == 'text':
            texts += 1
            if kind in NO_TEXT_KINDS:
                errors.append('forbidden element <text> (use paths for marks and backdrops)')
        if tag == 'title' and (el.text or '').strip():
            named = True
        if tag == 'svg' and (el.attrib.get('role') or '').strip().lower() == 'img' and not ((el.attrib.get('aria-label') or '').strip()):
            if not any(local(c.tag) == 'title' and (c.text or '').strip() for c in el):
                errors.append('needs role="img" with aria-label or a non-empty <title>')
        for attr in ('href', 'src'):
            v = el.attrib.get(attr) or el.attrib.get('{http://www.w3.org/1999/xlink}' + attr) or ''
            if v and not v.startswith('#'):
                errors.append(f'external {attr} is not allowed: {v[:60]}')
        if tag in SHAPES:
            shapes += 1
            if tag in ('rect', 'circle', 'ellipse'):
                if tag == 'rect':
                    ratio = len(vb) == 4 and num(el.attrib.get('width')) >= w * 0.6 and num(el.attrib.get('height')) >= h * 0.6
                elif tag == 'circle':
                    ratio = len(vb) == 4 and num(el.attrib.get('r')) * 2 >= w * 0.6
                else:
                    ratio = len(vb) == 4 and num(el.attrib.get('rx')) * 2 >= w * 0.6 and num(el.attrib.get('ry')) * 2 >= h * 0.6
                if ratio and (el.attrib.get('fill') or '') not in ('none', ''):
                    background = True
                    if tag == 'rect' and num(el.attrib.get('rx')) > 0:
                        rounded_bg = True
                    elif tag in ('circle', 'ellipse'):
                        rounded_bg = True
            for c in colour_list(el):
                cl = c.strip().lower()
                if cl and cl not in ('none', 'transparent', 'currentcolor') and not cl.startswith('url('):
                    paints.add(cl)
                if is_chromatic(c):
                    colours.add(c.lower())
    if kind == 'backdrop' and hidden:
        named = True
    if not named:
        errors.append('needs role="img" with aria-label or a non-empty <title> (or aria-hidden="true" for decorative backdrops)')
    if kind == 'favicon':
        if not background:
            errors.append('favicon needs a deliberate background tile')
        if not rounded_bg:
            errors.append('favicon needs a rounded-corner background tile')
        if shapes < 3:
            errors.append(f'favicon needs a rounded tile plus at least two mark shapes (found {shapes})')
        if len(paints) < 2:
            errors.append('favicon needs a contrasting tile colour plus mark ink')
    if kind == 'mark':
        if background and shapes < 4:
            errors.append('generic badge mark: background tile plus one glyph. Use a transparent, subject-led silhouette or stroke (flat one-ink modern AI logo style).')
        if shapes < 2:
            errors.append(f'needs at least 2 shapes for a recognisable silhouette (found {shapes})')
        if len(paints) < 1:
            errors.append('needs at least one visible flat ink colour')
    if kind == 'backdrop':
        if shapes < 4:
            errors.append(f'needs at least 4 shapes (found {shapes})')
        if len(colours) < 2:
            errors.append(f'needs at least 2 chromatic colours, found {len(colours)}')
    if kind == 'logo':
        if texts < 1:
            errors.append('logo lockup needs a wordmark <text> element with the brand name')
        if shapes < 2:
            errors.append(f'logo needs at least 2 mark shapes (found {shapes})')
        if len(paints) < 1:
            errors.append('logo needs visible mark/wordmark ink')
    if kind == 'wordmark':
        if texts < 1:
            errors.append('wordmark needs a <text> element with the brand name')
    return errors, {'kind': kind, 'shapes': shapes, 'texts': texts, 'colours': len(colours), 'paints': len(paints), 'background': background, 'rounded_background': rounded_bg, 'named': named}


def load_brief(a):
    data = {}
    if getattr(a, 'brief', None):
        try:
            data = json.load(open(a.brief, encoding='utf-8'))
        except (OSError, ValueError) as e:
            print(f'art: cannot read brief: {e}', file=sys.stderr)
            sys.exit(2)
        if not isinstance(data, dict):
            print('art: brief must be a JSON object', file=sys.stderr)
            sys.exit(2)
    for key in ('prompt', 'palette', 'motifs', 'mood', 'composition', 'density', 'size', 'style', 'seed', 'idea', 'name', 'brand', 'font', 'font_family', 'tagline', 'font_weight', 'letter_spacing', 'wordmark_size', 'wordmark_case', 'ink', 'alt'):
        val = getattr(a, key, None)
        if val is not None:
            data[key] = val
    if data.get('palette') and isinstance(data['palette'], str):
        data['palette'] = [x.strip() for x in re.split(r'[,\s]+', data['palette']) if x.strip()]
    return data


def main():
    ap = argparse.ArgumentParser(description='Deterministic product-ui procedural art generator and SVG checker.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--brief')
    common.add_argument('--prompt')
    common.add_argument('--palette', help='comma-separated hex colours')
    common.add_argument('--motifs', help='keywords folded into the generation hash')
    common.add_argument('--mood')
    common.add_argument('--composition', help='free-form composition words folded into the generation hash')
    common.add_argument('--density', help='sparse, medium or dense (other words use the medium count)')
    common.add_argument('--size', help='WxH, e.g. 1440x640')
    common.add_argument('--style', help='optional style words folded into the generation hash')
    common.add_argument('--idea')
    common.add_argument('--name')
    common.add_argument('--brand')
    common.add_argument('--font', help='font family for wordmark/logo lockup')
    common.add_argument('--tagline')
    common.add_argument('--ink', help='wordmark text hex colour')
    common.add_argument('--seed')
    common.add_argument('--alt', help='accessible description for the backdrop')
    b = sub.add_parser('backdrop', parents=[common], help='generate brief/seed-driven procedural SVG backdrop(s)')
    b.add_argument('--out', default='art')
    b.add_argument('--seeds', help='comma-separated seeds; overrides --seed')
    m = sub.add_parser('mark', parents=[common], help='generate a procedural brand mark SVG')
    m.add_argument('--out', default='mark.svg')
    lg = sub.add_parser('logo', parents=[common], help='generate mark, wordmark, logo lockup and favicon')
    lg.add_argument('--out', default='brand')
    c = sub.add_parser('check', help='validate an SVG mark, backdrop, logo or wordmark')
    c.add_argument('file')
    c.add_argument('--kind', choices=['mark', 'favicon', 'backdrop', 'logo', 'wordmark', 'auto'], default='auto')
    c.add_argument('--json', action='store_true')
    a = ap.parse_args()

    if a.cmd == 'check':
        kind = a.kind
        if kind == 'auto':
            base = os.path.basename(a.file).lower()
            if base.startswith('backdrop') or base.startswith('art-'):
                kind = 'backdrop'
            elif base.startswith('favicon'):
                kind = 'favicon'
            elif 'wordmark' in base:
                kind = 'wordmark'
            elif base.startswith('logo'):
                kind = 'logo'
            else:
                kind = 'mark'
        errors, info = check_svg(a.file, kind)
        if a.json:
            print(json.dumps({'ok': not errors, 'kind': kind, **info, 'errors': errors}, indent=2))
        elif errors:
            for e in errors:
                print(f'art check: FAIL {e}', file=sys.stderr)
        else:
            print(f"art check: OK ({kind}, {info['shapes']} shapes, {info['colours']} chromatic colours)")
        return 2 if errors else 0

    data = load_brief(a)
    if a.cmd != 'logo' and not data.get('prompt') and not data.get('motifs') and not data.get('idea'):
        print('art: provide --brief or at least --prompt/--motifs/--idea', file=sys.stderr)
        return 2
    if a.cmd == 'logo':
        seed = a.seed if a.seed is not None else data.get('seed', 1)
        out_dir = a.out or 'brand'
        os.makedirs(out_dir, exist_ok=True)
        bundle, meta = logo_bundle(data, seed)
        kinds = {'mark.svg': 'mark', 'favicon.svg': 'favicon', 'wordmark.svg': 'wordmark', 'logo.svg': 'logo'}
        failed = False
        for fn, svg in bundle.items():
            path = os.path.join(out_dir, fn)
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(svg)
            errors, _ = check_svg(path, kinds[fn])
            for e in errors:
                print(f'art check: FAIL {path}: {e}', file=sys.stderr)
                failed = True
            print(f'art: logo {path} ({kinds[fn]}, seed {seed})', file=sys.stderr)
        with open(os.path.join(out_dir, 'meta.json'), 'w', encoding='utf-8') as fh:
            json.dump({
                'brief': {k: v for k, v in data.items() if k != 'seed'},
                'seed': seed,
                'source': meta.get('source'),
                'license': meta.get('license'),
                'origin': meta.get('origin'),
                'background': meta.get('background'),
                'favicon_bg': meta.get('favicon_bg'),
                'ink': meta.get('ink'),
                'palette': meta.get('palette'),
                'font': data.get('font') or data.get('font_family') or 'system-ui, sans-serif',
                'files': sorted(bundle),
                'assets': meta.get('assets'),
            }, fh, indent=2, sort_keys=True)
        return 2 if failed else 0
    if a.cmd == 'mark':
        seed = a.seed if a.seed is not None else data.get('seed', 1)
        svg, meta = mark_svg(data, seed)
        out = a.out or 'mark.svg'
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as fh:
            fh.write(svg)
        print(f'art: mark {out} (seed {seed})', file=sys.stderr)
        errors, _ = check_svg(out, 'mark')
        for e in errors:
            print(f'art check: FAIL {e}', file=sys.stderr)
        return 2 if errors else 0

    seeds_raw = a.seeds if a.seeds is not None else str(data.get('seed', 1))
    seeds = [s.strip() for s in str(seeds_raw).split(',') if s.strip()]
    if not seeds:
        seeds = ['1']
    out_arg = a.out or 'art'
    out_dir = out_arg if not out_arg.lower().endswith('.svg') else os.path.dirname(os.path.abspath(out_arg))
    os.makedirs(out_dir, exist_ok=True)
    metas = []
    for seed in seeds:
        svg, meta = backdrop_svg(data, seed)
        path = out_arg if out_arg.lower().endswith('.svg') else os.path.join(out_dir, f'backdrop-{seed}.svg')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(svg)
        meta['file'] = os.path.basename(path)
        metas.append(meta)
        print(f'art: backdrop {path} ({meta["composition"]}, seed {seed}, {meta["width"]}x{meta["height"]})', file=sys.stderr)
    meta_path = os.path.join(out_dir, 'meta.json' if not out_arg.lower().endswith('.svg') else os.path.basename(os.path.splitext(out_arg)[0]) + '.meta.json')
    with open(meta_path, 'w', encoding='utf-8') as fh:
        json.dump({'brief': {k: v for k, v in data.items() if k != 'seed'}, 'seeds': seeds, 'assets': metas}, fh, indent=2, sort_keys=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
