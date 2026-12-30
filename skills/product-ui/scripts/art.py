#!/usr/bin/env python3
"""Free, deterministic product-ui art generator + SVG checker.

No external APIs, no fixed scene gallery; user brief words + palette + seed
drive a new vector composition each time. Same input + seed = same bytes.

Usage:
  python3 art.py backdrop --brief art.json --out art/ --seeds 1,2,3
  python3 art.py backdrop --prompt "quiet botanical dusk" --palette "#0B5D4F,#F4EDE1,#D6B992,#081213" --out art/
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
        cols.append(hsl((seeded(str(cols) + str(len(cols))) % 360), 0.35, 0.35 + 0.15 * len(cols)))
    return cols[:6]


def parse_size(value, default=(1440, 640)):
    m = re.match(r'^\s*(\d{3,5})\s*[xX×]\s*(\d{2,5})\s*$', str(value or ''))
    if m:
        return int(m.group(1)), int(m.group(2))
    return default


def words(data):
    parts = []
    for key in ('prompt', 'motifs', 'mood', 'style', 'idea', 'subject', 'brand', 'name'):
        v = data.get(key)
        if isinstance(v, list):
            parts.extend(str(x) for x in v)
        elif v:
            parts.append(str(v))
    return ' '.join(parts).lower()


def esc(value):
    return html.escape(str(value), quote=True)


def poly(points):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)


def ridge(rng, w, h, base_y, amp, steps=8):
    pts = [(0, h), (0, base_y)]
    for i in range(1, steps + 1):
        x = w * i / steps
        y = base_y + (rng.random() - 0.5) * amp
        y = max(h * 0.08, min(h * 0.92, y))
        pts.append((x, y))
    pts.extend([(w, h)])
    return poly(pts)


def leaf_path(cx, cy, r, angle, elong=1.8):
    a = math.radians(angle)
    dx, dy = math.cos(a) * r * elong, math.sin(a) * r * elong
    nx, ny = -math.sin(a) * r * 0.55, math.cos(a) * r * 0.55
    return f'M {cx - dx:.1f} {cy - dy:.1f} Q {cx + nx:.1f} {cy + ny:.1f} {cx + dx:.1f} {cy + dy:.1f} Q {cx - nx:.1f} {cy - ny:.1f} {cx - dx:.1f} {cy - dy:.1f} Z'


def pixel_unit(data, w, h):
    ps = str(data.get('pixel_size') or 'fine').lower().strip()
    if ps in ('coarse', 'chunky', 'large', '8-bit'):
        div, lo, hi, name = 64, 6, 12, 'coarse'
    elif ps in ('medium', 'standard'):
        div, lo, hi, name = 100, 5, 9, 'medium'
    else:
        div, lo, hi, name = 160, 4, 7, 'fine'
    return name, max(lo, min(hi, int(round(min(w, h) / div))))


def pixel_band_svg(data, seed, w, h, cols, tokens, motifs, density, comp):
    stable = {k: v for k, v in data.items() if k != 'seed' and k != 'ambient_pixels'}
    rng = random.Random(seeded(json.dumps(stable, sort_keys=True) + ':' + str(seed)))
    si = int(seed) if str(seed).lstrip('-').isdigit() else seeded(str(seed)) % 97
    ps, u = pixel_unit(data, w, h)
    def snap(v):
        return int(round(v / u)) * u
    def rect(x, y, ww, hh, fill, op=1.0):
        x, y, ww, hh = snap(x), snap(y), snap(ww), snap(hh)
        x = max(0, min(w, x)); y = max(0, min(h, y))
        ww = min(ww, w - x); hh = min(hh, h - y)
        if ww <= 0 or hh <= 0:
            return ''
        opa = '' if op >= 0.999 else f' opacity="{op:.2f}"'
        return f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{fill}"{opa}/>'
    def poly_snap(points):
        return ' '.join(f'{snap(x)},{snap(y)}' for x, y in points)
    base, mid, accent, light, tone1, tone2 = (cols + cols[:6])[:6]
    parts = []
    def pattern(pid, color):
        return (f'<pattern id="{pid}" width="{u * 2}" height="{u * 2}" patternUnits="userSpaceOnUse">'
                f'<rect width="{u}" height="{u}" fill="{color}"/></pattern>')
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(data.get("prompt") or "Pixel art band")}" shape-rendering="crispEdges">')
    parts.append('<defs>' + ''.join([pattern('px-dither-a', tone2), pattern('px-dither-b', tone1), pattern('px-dither-c', accent), pattern('px-dither-d', light)]) + '</defs>')
    parts.append(rect(0, 0, w, h, base))
    # Full-bleed ribbon: dither detail starts at the very top edge, never a flat empty band.
    parts.append(rect(0, 0, w, h, 'url(#px-dither-a)', 0.30))
    parts.append(rect(0, 0, w, snap(h * 0.28), 'url(#px-dither-a)', 0.92))
    parts.append(rect(0, 0, w, snap(h * 0.12), 'url(#px-dither-b)', 0.55))
    parts.append(rect(0, 0, w, snap(h * 0.05), tone2, 0.78))
    # Sun disc peeking through the foliage ribbon.
    fx = snap(w * (0.66 + rng.uniform(-0.07, 0.07)))
    fy = snap(h * (0.33 + rng.uniform(-0.03, 0.03)))
    fr = snap(max(u * 10, h * (0.25 + rng.uniform(0.0, 0.04))))
    parts.append(rect(fx - fr * 1.6, fy - fr * 1.6, fr * 3.2, fr * 3.2, 'url(#px-dither-c)', 0.35))
    yy = fy - fr
    while yy < fy + fr:
        dy = yy + u / 2 - fy
        if abs(dy) < fr:
            half = int(math.sqrt(max(0.0, fr * fr - dy * dy)) / u) * u
            if half > 0:
                parts.append(rect(fx - half, yy, half * 2, u * 2, accent))
        yy += u * 2
    parts.append(rect(fx - fr * 0.45, fy - fr * 0.5, max(u * 2, fr * 0.4), u * 2, light, 0.68))
    # Wavy horizon bands stacked top-to-bottom, each with a dither lip.
    layers = [(0.20, 0.045, tone2, 0.90, 0.5 + si * 0.13), (0.36, 0.060, mid, 1.0, 1.7 + si * 0.11),
              (0.52, 0.050, tone2, 1.0, 2.6 + si * 0.09), (0.68, 0.065, base, 1.0, 3.4 + si * 0.07),
              (0.82, 0.050, mid, 1.0, 4.1 + si * 0.05)]
    for frac, amp, color, op, phase in layers:
        base_y = snap(h * frac)
        pts = [(0, h)]
        prev = base_y
        x = 0
        while x <= w:
            wave = math.sin((x / w) * math.pi * 4.2 + phase) * 0.62 + math.sin((x / w) * math.pi * 9.1 + phase * 1.9) * 0.38
            y = snap(base_y + amp * h * wave)
            y = max(snap(h * 0.08), min(h - u, y))
            pts.extend([(x, prev), (x, y)])
            prev = y
            x += u * 2
        pts.extend([(w, prev), (w, h)])
        parts.append(f'<polygon points="{poly_snap(pts)}" fill="{color}" opacity="{op:.2f}"/>')
        parts.append(rect(0, base_y - u * 2, w, u * 3, 'url(#px-dither-b)', 0.42))
    def leaf(x, y, dx, dy, n, color, opacity=1.0, thick=2):
        out = []
        for i in range(n):
            cx = x + dx * i * u
            cy = y + dy * i * u
            out.append(rect(cx, cy, u * thick, u * thick, color, opacity))
            if 1 <= i <= n - 2 and dx != 0:
                out.append(rect(cx, cy + (-u * thick if dy <= 0 else u * thick), u * thick, u * thick, color, opacity * 0.72))
        return out
    def stalk(x, top, bottom, cells, color, shade, leaf_cols, gap_cells, leaf_density):
        out = []
        x = snap(x); top = snap(top); bottom = snap(bottom)
        out.append(rect(x, top, cells * u, bottom - top, color))
        out.append(rect(x + (cells - 1) * u, top, u, bottom - top, shade, 0.55))
        gap = u * gap_cells
        ny = top + gap
        while ny < bottom - u * 2:
            out.append(rect(x, ny, cells * u, u * 2, base if color != base else mid, 0.85))
            if rng.random() < leaf_density:
                side = rng.choice([-1, 1])
                lc = rng.choice(leaf_cols)
                n = rng.randint(4, 8)
                dx = side
                dy = rng.choice([-1, 0])
                if dy == 0:
                    out.extend(leaf(x + (cells * u if side > 0 else 0), ny - u * rng.randint(0, 2), dx, 0, n, lc, 0.95))
                else:
                    out.extend(leaf(x + (cells * u if side > 0 else -u * 2), ny, dx, dy, n, lc, 0.95))
            ny += gap + u * rng.choice([0, 0, 1, 2])
        return out
    # Dense background bamboo curtain, full height so the ribbon never reads as framed.
    n_bg = {'sparse': 6, 'medium': 10, 'dense': 14}.get(density, 10)
    for i in range(n_bg):
        x = rng.uniform(0.0, 1.0) * w
        top = h * rng.uniform(-0.04, 0.10)
        cells = rng.choice([2, 2, 3])
        parts.extend(stalk(x, top, h + u, cells, mid, tone2, [tone1, tone2], 9, 0.78))
    # Overhanging pixel leaf sprays along the top edge.
    for i in range({'sparse': 4, 'medium': 7, 'dense': 10}.get(density, 7)):
        x = snap(rng.uniform(0.02, 0.82) * w)
        y = snap(rng.uniform(0.0, 0.14) * h)
        lc = rng.choice([tone2, tone1, light])
        n = rng.randint(5, 9)
        parts.extend(leaf(x, y, 1, rng.choice([-1, 0]), n, lc, 0.9))
    # Foreground bamboo framing both edges and crossing the band.
    for side in (0, 1):
        for i in range({'sparse': 1, 'medium': 2, 'dense': 3}.get(density, 2)):
            x = rng.uniform(0.0, 0.08) * w if side == 0 else rng.uniform(0.92, 1.0) * w
            top = h * rng.uniform(-0.10, 0.02)
            cells = rng.choice([4, 4, 5])
            col = base if i % 2 == 0 else mid
            parts.extend(stalk(x, top, h + u, cells, col, tone2 if col == base else tone1, [tone2, tone1, mid, light], 8, 0.92))
    # Grass and fireflies fill the lower edge and open pixels.
    grass_n = {'sparse': 90, 'medium': 180, 'dense': 300}.get(density, 180)
    for _ in range(grass_n):
        gx = snap(rng.uniform(0, w))
        gy = snap(rng.uniform(h * 0.58, h - u))
        gc = rng.choice([tone2, tone1, mid, base, tone2, light])
        parts.append(rect(gx, gy, u * rng.choice([1, 2, 2]), u * rng.choice([1, 2, 2]), gc, rng.uniform(0.55, 0.95)))
    for _ in range(14 + 6 * {'sparse': 0, 'medium': 1, 'dense': 2}.get(density, 1)):
        sx = snap(rng.uniform(0.03, 0.97) * w)
        sy = snap(rng.uniform(0.04, h * 0.55))
        parts.append(rect(sx, sy, u, u, light, 0.62))
    parts.append('</svg>')
    return '\n'.join(parts) + '\n', {'width': w, 'height': h, 'palette': cols, 'composition': comp, 'motifs': motifs, 'density': density, 'style': 'pixel', 'seed': seed, 'pixel_size': ps, 'pixel_unit': u, 'sun': [fx, fy, fr]}


def pixel_backdrop_svg(data, seed, w, h, cols, tokens, motifs, density, comp):
    if comp == 'band':
        return pixel_band_svg(data, seed, w, h, cols, tokens, motifs, density, comp)
    stable = {k: v for k, v in data.items() if k != 'seed' and k != 'ambient_pixels'}
    rng = random.Random(seeded(json.dumps(stable, sort_keys=True) + ':' + str(seed)))
    si = int(seed) if str(seed).lstrip('-').isdigit() else seeded(str(seed)) % 97
    ps, u = pixel_unit(data, w, h)
    def snap(v):
        return int(round(v / u)) * u
    def rect(x, y, ww, hh, fill, op=1.0, extra=''):
        x, y, ww, hh = snap(x), snap(y), snap(ww), snap(hh)
        x = max(0, min(w, x)); y = max(0, min(h, y))
        ww = min(ww, w - x); hh = min(hh, h - y)
        if ww <= 0 or hh <= 0:
            return ''
        opa = '' if op >= 0.999 else f' opacity="{op:.2f}"'
        return f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{fill}"{opa}{extra}/>'
    def poly_snap(points):
        return ' '.join(f'{snap(x)},{snap(y)}' for x, y in points)
    base, mid, accent, light, tone1, tone2 = (cols + cols[:6])[:6]
    horizon = min(h - 3 * u, snap(h * (0.60 + 0.03 * (si % 3))))
    fx = snap(w * (0.66 + rng.uniform(-0.08, 0.08)))
    fy = snap(h * (0.31 + rng.uniform(0.0, 0.08)))
    fr = snap(max(u * 4, min(w, h) * (0.13 + rng.uniform(0.0, 0.03))))
    parts = []

    def pattern(pid, color):
        return (f'<pattern id="{pid}" width="{u * 2}" height="{u * 2}" patternUnits="userSpaceOnUse">'
                f'<rect width="{u}" height="{u}" fill="{color}"/></pattern>')
    defs = [
        pattern('px-dither-a', tone2),
        pattern('px-dither-b', tone1),
        pattern('px-dither-c', accent),
        pattern('px-dither-d', light),
    ]
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(data.get("prompt") or "Pixel art backdrop")}" shape-rendering="crispEdges">')
    parts.append('<defs>' + ''.join(defs) + '</defs>')
    parts.append(f'<rect width="{w}" height="{h}" fill="{base}"/>')

    # Sky bands with hard pixel steps and checker-dither transitions.
    parts.append(rect(0, 0, w, horizon + u, base))
    parts.append(rect(0, h * 0.14, w, horizon - h * 0.14, mid))
    parts.append(rect(0, h * 0.30, w, horizon - h * 0.30, tone2))
    parts.append(rect(0, h * 0.44, w, horizon - h * 0.44, 'url(#px-dither-b)', 0.55))
    parts.append(rect(0, h * 0.14, w, u * 2, 'url(#px-dither-a)', 0.8))
    parts.append(rect(0, h * 0.30, w, u * 2, 'url(#px-dither-b)', 0.7))
    parts.append(rect(0, 0, w, h * 0.06, base, 0.35))

    # Halo and blocky sun built from snapped scanlines.
    parts.append(rect(fx - fr * 2.1, fy - fr * 2.1, fr * 4.2, fr * 4.2, 'url(#px-dither-c)', 0.28))
    parts.append(rect(fx - fr * 1.45, fy - fr * 1.45, fr * 2.9, fr * 2.9, 'url(#px-dither-d)', 0.16))
    yy = fy - fr
    while yy < fy + fr:
        dy = yy + u / 2 - fy
        if abs(dy) < fr:
            half = int(math.sqrt(max(0.0, fr * fr - dy * dy)) / u) * u
            if half > 0:
                parts.append(rect(fx - half, yy, half * 2, u, accent))
        yy += u
    parts.append(rect(fx - fr * 0.50, fy - fr * 0.55, max(u, fr * 0.45), u, light, 0.72))
    parts.append(rect(fx - fr * 0.65, fy - fr * 0.35, u, u, light, 0.5))

    # Stepped pixel terrain layers.
    def terrain(base_y, amp, color, opacity, phase):
        y0 = snap(base_y)
        pts = [(0, h), (0, y0)]
        prev = y0
        x = u
        while x < w:
            wave = math.sin((x / w) * math.pi * 3.1 + phase) * 0.58 + math.sin((x / w) * math.pi * 6.4 + phase * 1.7) * 0.42
            y = snap(base_y + amp * wave)
            y = max(snap(h * 0.42), min(h, y))
            pts.extend([(x, prev), (x, y)])
            prev = y
            x += u
        pts.extend([(w, prev), (w, h)])
        return f'<polygon points="{poly_snap(pts)}" fill="{color}" opacity="{opacity:.2f}"/>'
    parts.append(terrain(horizon, min(h * 0.06, u * 2.4), tone2, 1.0, 0.4 + si * 0.1))
    parts.append(terrain(horizon + u * 2.4, min(h * 0.07, u * 2.6), mid, 1.0, 1.8 + si * 0.1))
    parts.append(terrain(h * 0.74, min(h * 0.08, u * 3), tone2, 0.55, 2.9))
    parts.append(terrain(h * 0.82, min(h * 0.07, u * 2.5), base, 1.0, 0.9 + si * 0.1))
    parts.append(rect(0, horizon - u, w, u * 2, 'url(#px-dither-b)', 0.45))

    # Trail / horizon path in tiles.
    if 'botanical' in motifs or 'ridge' in motifs or 'dunes' in motifs:
        path_y = snap(h * 0.78)
        for x in range(u * 4, int(w * 0.62), u * 2):
            parts.append(rect(x, path_y, u, u, light, 0.42))

    def leaf(x, y, dx, dy, n, color, opacity=1.0, thick=2):
        out = []
        for i in range(n):
            cx = x + dx * i * u
            cy = y + dy * i * u
            out.append(rect(cx, cy, u * thick, u * thick, color, opacity))
            if 1 <= i <= n - 2 and dx != 0:
                out.append(rect(cx, cy + (-u * thick if dy <= 0 else u * thick), u * thick, u * thick, color, opacity * 0.72))
        return out

    def stalk(x, top, bottom, cells, color, shade, leaf_cols, leafy=True, leaf_density=1.0):
        out = []
        x = snap(x); top = snap(top); bottom = snap(bottom)
        out.append(rect(x, top, cells * u, bottom - top, color))
        if cells >= 2:
            out.append(rect(x + (cells - 1) * u, top, u, bottom - top, shade, 0.55))
        gap = u * 10
        ny = top + gap
        while ny < bottom - u * 2:
            out.append(rect(x, ny, cells * u, u * 2, base if color != base else mid, 0.85))
            if leafy and rng.random() < leaf_density:
                side = rng.choice([-1, 1])
                lc = rng.choice(leaf_cols)
                n = rng.randint(4, 8)
                dx = side
                dy = rng.choice([-1, 0])
                if dy == 0:
                    out.extend(leaf(x + (cells * u if side > 0 else 0), ny - u * rng.randint(0, 2), dx, 0, n, lc, 0.95))
                else:
                    out.extend(leaf(x + (cells * u if side > 0 else -u * 2), ny, dx, dy, n, lc, 0.95))
            ny += gap + u * rng.choice([0, 0, 1, 2])
        return out

    # Background bamboo: thinner, lighter, behind the sunlit clearing.
    if 'botanical' in motifs:
        n_side = {'sparse': 2, 'medium': 4, 'dense': 5}.get(density, 4)
        for side in (0, 1):
            for i in range(n_side):
                x = rng.uniform(0.02, 0.20) * w if side == 0 else rng.uniform(0.80, 0.98) * w
                top = h * rng.uniform(0.02, 0.22)
                cells = rng.choice([2, 2, 3])
                parts.extend(stalk(x, top, h + u, cells, mid, tone2, [tone1, tone2], True, 0.8))
        for _ in range(max(2, n_side - 1)):
            x = rng.uniform(0.24, 0.74) * w
            parts.extend(stalk(x, h * rng.uniform(0.30, 0.46), h + u, 2, mid, tone2, [tone2, tone1], True, 0.5))
        # Foreground bamboo framing the left and right edges.
        out_fg = []
        for side in (0, 1):
            for i in range(max(2, n_side - 1)):
                x = rng.uniform(0.0, 0.09) * w if side == 0 else rng.uniform(0.91, 1.0) * w
                top = h * rng.uniform(0.0, 0.12)
                cells = rng.choice([4, 4, 5])
                col = base if i % 2 == 0 else mid
                out_fg.append(rect(x, top, cells * u, h + u - top, col))
                out_fg.append(rect(x + (cells - 1) * u, top, u, h + u - top, tone2 if col == base else tone1, 0.38))
                gap = u * 8
                ny = top + u * rng.choice([4, 5, 6])
                while ny < h * 0.95:
                    out_fg.append(rect(x, ny, cells * u, u * 2, base if col == mid else mid, 0.9))
                    if rng.random() < 0.8:
                        s = 1 if side == 0 else -1
                        lc = rng.choice([tone2, tone1, mid, light])
                        out_fg.extend(leaf(x + (cells * u if s > 0 else -u * 2), ny, s, rng.choice([-1, 0]), rng.randint(5, 9), lc, 0.92))
                    ny += gap + u * rng.choice([0, 0, 1, 2])
        parts.extend(out_fg)

    # Motif extras for non-botanical pixel worlds.
    if 'geometric' in motifs and 'botanical' not in motifs:
        for i in range(5 + {'sparse': 0, 'medium': 2, 'dense': 4}.get(density, 2)):
            bw, bh = u * rng.randint(2, 5), u * rng.randint(2, 6)
            bx = snap(rng.uniform(0.05, 0.85) * w)
            by = snap(rng.uniform(0.08, 0.55) * h)
            parts.append(rect(bx, by, bw, bh, 'url(#px-dither-b)' if i % 2 else mid, 0.8))
            parts.append(rect(bx, by, bw, u, light, 0.35))
    if 'ridge' in motifs and 'botanical' not in motifs:
        for j in range(3):
            base_y = horizon + u * (1 + j * 3)
            pts = [(0, h)]
            x = 0
            while x <= w:
                peak = abs(math.sin((x / w) * math.pi * (2.2 + j) + j * 1.7)) * min(h * 0.12, u * 5)
                pts.extend([(x, snap(base_y - peak)), (x + u * 2, snap(base_y - peak * 0.35))])
                x += u * 2
            pts.extend([(w, h)])
            parts.append(f'<polygon points="{poly_snap(pts)}" fill="{mid if j == 0 else base}" opacity="{0.9 - j * 0.18:.2f}"/>')

    # Seeded pixel grass, sparkles and fireflies.
    grass_n = {'sparse': 90, 'medium': 180, 'dense': 320}.get(density, 180)
    for _ in range(grass_n):
        gx = snap(rng.uniform(0, w))
        gy = snap(rng.uniform(h * 0.70, h - u))
        gc = rng.choice([tone2, tone1, mid, base, tone2, light])
        parts.append(rect(gx, gy, u * rng.choice([1, 2, 2]), u * rng.choice([1, 2, 2]), gc, rng.uniform(0.55, 0.95)))
    for _ in range(12 + 6 * {'sparse': 0, 'medium': 1, 'dense': 2}.get(density, 1)):
        sx = snap(rng.uniform(0.05, 0.95) * w)
        sy = snap(rng.uniform(0.08, h * 0.55))
        parts.append(rect(sx, sy, u, u, light, 0.55))
    if 'botanical' in motifs:
        for _ in range(3):
            # tiny pixel birds in the open sky
            bx = snap(rng.uniform(0.38, 0.86) * w)
            by = snap(rng.uniform(0.12, 0.30) * h)
            parts.extend([rect(bx, by, u * 2, u, base, 0.8), rect(bx + u * 5, by, u * 2, u, base, 0.8), rect(bx - u * 2, by + u, u * 2, u, base, 0.8), rect(bx + u * 7, by + u, u * 2, u, base, 0.8)])
    parts.append('</svg>')
    return '\n'.join(parts) + '\n', {'width': w, 'height': h, 'palette': cols, 'composition': comp, 'motifs': motifs, 'density': density, 'style': 'pixel', 'seed': seed, 'pixel_size': ps, 'pixel_unit': u, 'sun': [fx, fy, fr]}


def backdrop_svg(data, seed):
    stable = {k: v for k, v in data.items() if k != 'seed'}
    rng = random.Random(seeded(json.dumps(stable, sort_keys=True) + ':' + str(seed)))
    w, h = parse_size(data.get('size'), (1440, 640))
    cols = brief_palette(data, rng)
    ground = cols[0]
    ink = cols[1]
    accent = cols[2]
    light = cols[3]
    text = words(data)
    density = str(data.get('density') or 'medium').lower()
    n = {'sparse': 1, 'medium': 2, 'dense': 3}.get(density, 2)
    comp = str(data.get('composition') or '').lower().strip()
    if comp not in ('horizon', 'radial', 'layered', 'field', 'diagonal', 'free', 'band'):
        comp = rng.choice(['horizon', 'radial', 'layered', 'field', 'diagonal'])
    style = str(data.get('style') or '') + ' ' + text
    pixel = bool(re.search(r'\b(pixel|pixel-art|pixelart|8-bit|8bit|dither(?:ed|ing)?|retro|sprite)\b', style))
    painterly = (not pixel) and bool(re.search(r'\b(watercolor|watercolour|gouache|painterly|painted|oil-paint|ink-wash|brushwork|brushstroke)\b', style))
    fseed = (seeded(style + ':' + str(seed)) % 90) + 1
    tokens = set(re.findall(r'[a-z]+', text))
    motif_rules = [
        ('botanical', {'botanical', 'leaf', 'leaves', 'garden', 'flower', 'flowers', 'stem', 'stems', 'tree', 'forest', 'meadow', 'plant', 'bamboo', 'grove'}),
        ('dunes', {'dune', 'dunes', 'desert', 'sand', 'sahara'}),
        ('ridge', {'ridge', 'mountain', 'mountains', 'alpine', 'hill', 'hills', 'peak', 'peaks', 'pine', 'pines'}),
        ('coastal', {'sea', 'ocean', 'coast', 'coastal', 'wave', 'waves', 'tide', 'ice', 'glacier', 'island'}),
        ('celestial', {'star', 'stars', 'moon', 'night', 'sky', 'celestial', 'space', 'orbit', 'planet', 'sun', 'sunset', 'sunrise', 'daybreak', 'dawn', 'morning'}),
        ('geometric', {'geometric', 'grid', 'architecture', 'machine', 'circuit', 'industrial', 'blueprint', 'minimal'}),
        ('figure', {'figure', 'runner', 'rider', 'person', 'kid', 'child', 'hiker', 'walker'}),
    ]
    motifs = [name for name, keys in motif_rules if tokens & keys]
    if not motifs:
        motifs = [rng.choice(['botanical', 'dunes', 'ridge', 'celestial', 'geometric'])]
    if pixel:
        return pixel_backdrop_svg(data, seed, w, h, cols, tokens, motifs, density, comp)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(data.get("prompt") or "Generated art backdrop")}">',
             '<defs>']
    hatch_gap = 8 + 10 * n + rng.randint(0, 6)
    hatch_angle = rng.randint(-35, 35)
    parts.append(f'<pattern id="hatch" width="{hatch_gap}" height="{hatch_gap}" patternUnits="userSpaceOnUse" patternTransform="rotate({hatch_angle})"><path d="M 0 {hatch_gap} L {hatch_gap} 0" stroke="{ink}" stroke-width="1" opacity=".5"/></pattern>')
    dot_gap = 10 + 6 * n + rng.randint(0, 5)
    parts.append(f'<pattern id="stipple" width="{dot_gap}" height="{dot_gap}" patternUnits="userSpaceOnUse"><circle cx="{dot_gap/3:.1f}" cy="{dot_gap/3:.1f}" r="1.2" fill="{ink}" opacity=".45"/></pattern>')
    if painterly:
        parts.append(f'<filter id="paint" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.008 0.02" numOctaves="3" seed="{fseed}"/><feDisplacementMap in="SourceGraphic" scale="{10 + 4 * n}" xChannelSelector="R" yChannelSelector="G"/></filter>')
        parts.append(f'<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="{fseed + 3}"/><feColorMatrix type="saturate" values="0"/></filter>')
    parts.append('</defs>')
    parts.append(f'<rect width="{w}" height="{h}" fill="{ground}"/>')
    if painterly:
        parts.append('<g filter="url(#paint)">')
    # atmospheric bands / horizon layers
    layers = 3 + n
    for i in range(layers):
        base = h * (0.18 + 0.58 * i / layers) + (rng.random() - 0.5) * h * 0.08
        col = cols[(i + 1) % len(cols)]
        op = 0.25 + 0.15 * (i % 3)
        if comp in ('horizon', 'field', 'dunes'):
            parts.append(f'<path d="M 0 {base + rng.randint(-25, 25):.1f} C {w*0.22:.1f} {base - rng.randint(-60, 60):.1f}, {w*0.43:.1f} {base + rng.randint(-60, 60):.1f}, {w*0.62:.1f} {base + rng.randint(-50, 50):.1f} S {w*0.9:.1f} {base + rng.randint(-35, 35):.1f} {w} {base:.1f} L {w} {h} L 0 {h} Z" fill="{col}" opacity="{op:.2f}"/>')
        elif comp == 'radial':
            cx, cy = w * (0.42 + 0.16 * rng.random()), h * (0.32 + 0.3 * rng.random())
            rx, ry = w * (0.12 + 0.1 * i), h * (0.16 + 0.12 * i)
            parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" opacity="{op * 0.55:.2f}"/>')
        elif comp == 'diagonal':
            pts = [(0, h * rng.random()), (w, h * (0.25 + 0.45 * rng.random())), (w, h), (0, h)]
            parts.append(f'<polygon points="{poly(pts)}" fill="{col}" opacity="{op:.2f}"/>')
        else:
            cx, cy = rng.uniform(0.1, 0.9) * w, rng.uniform(0.25, 0.85) * h
            r = rng.uniform(0.12, 0.4) * h
            parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r * rng.uniform(1.2, 2.2):.1f}" ry="{r:.1f}" fill="{col}" opacity="{op:.2f}"/>')
    # focal sun/moon or ring
    fx = w * (0.18 + 0.64 * rng.random())
    fy = h * (0.2 + 0.34 * rng.random())
    fr = h * (0.07 + 0.06 * n) * rng.uniform(0.75, 1.35)
    parts.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr:.1f}" fill="{light}" opacity=".9"/>')
    parts.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr * 1.8:.1f}" fill="none" stroke="{accent}" stroke-width="2" opacity=".55" stroke-dasharray="{6 + n * 4} {8 + n * 5}"/>')
    # ground texture
    parts.append(f'<rect x="0" y="{h * 0.55:.1f}" width="{w}" height="{h * 0.45:.1f}" fill="url(#stipple)"/>')
    if 'ink' in style or 'hatch' in style or 'grain' in style:
        parts.append(f'<path d="{ridge(rng, w, h, h * 0.72, h * 0.08)}" fill="url(#hatch)" opacity=".65"/>')
    # motif language: combine every matched keyword, seeded free forms for unknown words
    for motif in motifs:
        if motif == 'botanical':
            for _ in range(4 * n):
                x = rng.uniform(0.05, 0.95) * w
                y = h * (0.65 + min(0.3, (x / w) * 0.22))
                part = [f'<path d="M {x:.1f} {h:.1f} Q {x + rng.randint(-70, 70):.1f} {y + 100:.1f} {x + rng.randint(-90, 90):.1f} {y:.1f}" fill="none" stroke="{ink}" stroke-width="{rng.uniform(1.5, 3.2):.1f}"/>']
                for j in range(3 + n):
                    t = (j + 1) / (4 + n)
                    ly = h + (y - h) * t
                    lx = x + rng.uniform(-28, 28)
                    part.append(f'<path d="{leaf_path(lx, ly, rng.uniform(12, 28), rng.uniform(-75, 75))}" fill="{accent if j % 2 else ink}" opacity="{0.55 + 0.35 * rng.random():.2f}"/>')
                parts.extend(part)
        elif motif == 'ridge':
            for j in range(2 + n):
                parts.append(f'<path d="{ridge(rng, w, h, h * (0.5 + 0.1 * j), h * (0.18 - 0.03 * j))}" fill="{cols[(j + 1) % len(cols)]}" opacity="{0.45 + 0.12 * j:.2f}"/>')
            for _ in range(2 * n):
                x = rng.uniform(0.04, 0.96) * w
                base = h * rng.uniform(0.72, 0.9)
                parts.append(f'<path d="M {x:.1f} {base:.1f} L {x - 22:.1f} {base:.1f} L {x:.1f} {base - rng.uniform(70, 140):.1f} L {x + 22:.1f} {base:.1f} Z" fill="{ink}" opacity=".7"/>')
        elif motif == 'dunes':
            for j in range(3 + n):
                base = h * (0.55 + 0.11 * j)
                parts.append(f'<path d="M 0 {base:.1f} Q {w * 0.25:.1f} {base - rng.randint(20, 75):.1f} {w * 0.52:.1f} {base + rng.randint(-30, 30):.1f} T {w} {base + rng.randint(-18, 18):.1f} L {w} {h} L 0 {h} Z" fill="{cols[(j + 2) % len(cols)]}" opacity="{0.55 + 0.1 * j:.2f}"/>')
            parts.append(f'<path d="M {w * 0.08:.1f} {h * 0.88:.1f} Q {w * 0.3:.1f} {h * 0.72:.1f} {w * 0.55:.1f} {h * 0.9:.1f} T {w * 0.94:.1f} {h * 0.84:.1f}" fill="none" stroke="{ink}" stroke-width="2" opacity=".45"/>')
        elif motif == 'coastal':
            for j in range(2 + n):
                y = h * (0.62 + 0.1 * j)
                d = ''.join(f'Q {w * (i + 0.5) / 6:.1f} {y + (-16 if i % 2 else 16):.1f} {w * (i + 1) / 6:.1f} {y:.1f} ' for i in range(6))
                parts.append(f'<path d="M 0 {y:.1f} {d}L {w} {h} L 0 {h} Z" fill="{cols[(j + 1) % len(cols)]}" opacity=".55"/>')
        elif motif == 'celestial':
            for _ in range(10 + 8 * n):
                sx, sy = rng.random() * w, rng.random() * h * 0.62
                sr = rng.uniform(1.2, 3.8)
                parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{light}" opacity="{rng.uniform(0.45, 0.95):.2f}"/>')
            parts.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{fr * 3.2:.1f}" fill="none" stroke="{accent}" stroke-width="1.5" opacity=".45" transform="rotate({rng.randint(-40, 40)} {w * 0.5:.1f} {h * 0.45:.1f})"/>')
        elif motif == 'geometric':
            for i in range(3 + n):
                side = min(w, h) * rng.uniform(0.15, 0.42)
                x = rng.uniform(0.05, 0.9) * w
                y = rng.uniform(0.1, 0.8) * h
                col = cols[(i + 2) % len(cols)]
                if i % 3 == 0:
                    parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{side:.1f}" height="{side * 0.7:.1f}" fill="none" stroke="{col}" stroke-width="{3 + i * n}" opacity=".7"/>')
                elif i % 3 == 1:
                    parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{side * 0.45:.1f}" fill="{col}" opacity=".5"/>')
                else:
                    parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + rng.randint(80, 280):.1f}" y2="{y + rng.randint(-140, 140):.1f}" stroke="{accent}" stroke-width="2" opacity=".65"/>')
        elif motif == 'figure':
            x = w * rng.uniform(0.55, 0.86)
            y = h * rng.uniform(0.68, 0.84)
            s = h * rng.uniform(0.06, 0.12)
            parts.append(f'<circle cx="{x:.1f}" cy="{y - s * 1.8:.1f}" r="{s * 0.35:.1f}" fill="{ink}"/>')
            parts.append(f'<path d="M {x - s * 0.4:.1f} {y:.1f} Q {x:.1f} {y - s * 1.5:.1f} {x + s * 0.45:.1f} {y:.1f} Q {x + s * 1.1:.1f} {y - s * 0.6:.1f} {x + s * 1.6:.1f} {y - s * 0.4:.1f}" fill="none" stroke="{ink}" stroke-width="{max(4, s * 0.15):.1f}" stroke-linecap="round"/>')
        elif motif == 'geometric-free':
            pass
    # free seeded marks for any unexpected/unlisted words so the prompt always changes the output
    unknown = sorted(w for w in tokens if len(w) > 4 and w not in {k for _, ks in motif_rules for k in ks})
    for i, word in enumerate(unknown[:3]):
        wr = random.Random(seeded(word + ':' + str(seed)))
        for j in range(2 + n):
            x, y = wr.uniform(0.05, 0.95) * w, wr.uniform(0.2, 0.85) * h
            r = wr.uniform(18, 95) * (1 + 0.2 * i)
            if j % 2:
                parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" stroke="{cols[(j + i) % len(cols)]}" stroke-width="2" opacity=".55"/>')
            else:
                parts.append(f'<path d="M {x - r:.1f} {y:.1f} Q {x:.1f} {y - r * 1.3:.1f} {x + r:.1f} {y:.1f} T {x - r * 0.4:.1f} {y + r * 0.5:.1f}" fill="{cols[(j + i + 2) % len(cols)]}" opacity=".38"/>')
    # foreground accent gesture / light sprigs
    for _ in range(n):
        x = rng.uniform(0.05, 0.95) * w
        parts.append(f'<path d="M {x:.1f} {h:.1f} Q {x + 45:.1f} {h * 0.62:.1f} {x + rng.randint(-120, 120):.1f} {h * 0.35:.1f}" fill="none" stroke="{light}" stroke-width="1.5" opacity=".35"/>')
    if painterly:
        parts.append('</g>')
        parts.append(f'<rect width="{w}" height="{h}" filter="url(#paper)" opacity=".10" pointer-events="none"/>')
    parts.append('</svg>')
    return '\n'.join(parts) + '\n', {'width': w, 'height': h, 'palette': cols, 'composition': comp, 'motifs': motifs, 'density': density, 'style': 'painterly' if painterly else 'flat', 'seed': seed}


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
    stable = {k: v for k, v in data.items() if k != 'seed'}
    rng = random.Random(seeded(json.dumps(stable, sort_keys=True) + ':' + str(seed)))
    cols = brief_palette(data, rng)
    ink = _pick_ink(data, cols)
    bg = cols[0]
    name = data.get('name') or data.get('brand') or 'Brand'
    idea = data.get('idea') or data.get('prompt') or data.get('motifs') or 'subject idea'
    label = f'{name} — {idea}'
    text = words(data)
    tokens = set(re.findall(r'[a-z]+', text))
    pixel_style = bool(re.search(r'\b(pixel|pixel-art|pixelart|8-bit|8bit|dither(?:ed)?|sprite)\b', text))
    mark_kind = 'orbit'
    if tokens & {'sunrise', 'daybreak', 'dawn', 'morning', 'horizon', 'sun'}:
        mark_kind = 'sunrise'
    elif tokens & {'kite', 'kites', 'sail', 'sails', 'wind', 'chasing', 'chase'}:
        mark_kind = 'kite'
    elif tokens & {'trellis', 'lattice', 'grid', 'ledger', 'table', 'spreadsheet'}:
        mark_kind = 'trellis'
    elif tokens & {'coin', 'coins', 'money', 'finance', 'bank', 'banking', 'wallet', 'safe'}:
        mark_kind = 'coin'
    elif tokens & {'shield', 'guard', 'secure', 'security', 'lock'}:
        mark_kind = 'shield'
    elif tokens & {'bolt', 'flash', 'fast', 'speed'}:
        mark_kind = 'bolt'
    elif tokens & {'peak', 'mountain', 'ridge', 'summit'}:
        mark_kind = 'peak'
    elif tokens & {'leaf', 'botanical', 'garden', 'flower', 'tree', 'nature', 'bamboo'}:
        mark_kind = 'leaf'
    elif tokens & {'spark', 'star', 'celestial', 'night', 'light'}:
        mark_kind = 'spark'
    elif tokens & {'loop', 'check', 'cycle', 'iterate', 'proof', 'verify', 'gate'}:
        mark_kind = 'loop'
    elif tokens & {'network', 'node', 'graph', 'connect', 'link'}:
        mark_kind = 'node'
    elif tokens & {'wave', 'sea', 'coast', 'signal', 'sound'}:
        mark_kind = 'wave'
    elif tokens & {'stack', 'layer', 'book', 'page', 'paper'}:
        mark_kind = 'stack'
    elif rng.random() < 0.5:
        mark_kind = rng.choice(['orbit', 'spark', 'node', 'leaf'])
    fg = []
    stroke = f'fill="none" stroke="{ink}" stroke-linecap="round" stroke-linejoin="round"'
    if mark_kind == 'sunrise' and pixel_style:
        # Pixel-built sunrise: flat single ink, stepped dome floating just above a horizon bar.
        for row, width_cells in enumerate([2, 4, 6, 8, 8]):
            x = (96 - width_cells * 8) // 2
            fg.append(f'<rect x="{x}" y="{20 + row * 8}" width="{width_cells * 8}" height="8" fill="{ink}"/>')
        fg.append(f'<rect x="8" y="68" width="80" height="8" fill="{ink}"/>')
    elif mark_kind == 'sunrise':
        fg.append(f'<path d="M 18 62 A 30 30 0 0 1 78 62 Z" fill="{ink}"/>')
        fg.append(f'<path d="M 8 62 H 88" {stroke} stroke-width="9"/>')
        fg.append(f'<path d="M 28 76 H 68" {stroke} stroke-width="7"/>')
    elif mark_kind == 'orbit':
        fg.append(f'<path d="M 52 20 A 28 28 0 1 1 20 48" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 12 64 Q 40 24 84 36" {stroke} stroke-width="7"/>')
    elif mark_kind == 'leaf':
        fg.append(f'<path d="M 22 74 C 20 42 40 20 74 18 C 74 50 54 72 22 74 Z" {stroke} stroke-width="7"/>')
        fg.append(f'<path d="M 20 80 L 40 58" {stroke} stroke-width="7"/>')
        fg.append(f'<path d="M 40 58 C 48 46 58 38 70 32" {stroke} stroke-width="5"/>')
    elif mark_kind == 'spark':
        fg.append(f'<path d="M 48 12 V 84" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 16 28 L 80 68" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 80 28 L 16 68" {stroke} stroke-width="8"/>')
    elif mark_kind == 'loop':
        fg.append(f'<path d="M 24 68 A 27 27 0 1 1 66 70" {stroke} stroke-width="9"/>')
        fg.append(f'<path d="M 54 56 L 68 72 L 50 78" {stroke} stroke-width="9"/>')
    elif mark_kind == 'node':
        fg.append(f'<path d="M 48 48 L 24 26 M 48 48 L 76 28 M 48 48 L 70 76 M 48 48 L 22 72" {stroke} stroke-width="6"/>')
        fg.append(f'<circle cx="48" cy="48" r="10" fill="{ink}"/>')
        for cx, cy, r in ((24, 26, 6), (76, 28, 6), (70, 76, 6), (22, 72, 6)):
            fg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ink}"/>')
    elif mark_kind == 'wave':
        fg.append(f'<path d="M 12 38 Q 24 22 38 38 T 64 38 T 86 34" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 12 58 Q 24 42 38 58 T 64 58 T 86 54" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 24 78 Q 34 66 46 78 T 70 76" {stroke} stroke-width="6"/>')
    elif mark_kind == 'stack':
        fg.append(f'<rect x="16" y="20" width="64" height="13" rx="6.5" fill="{ink}"/>')
        fg.append(f'<rect x="24" y="42" width="56" height="13" rx="6.5" fill="{ink}"/>')
        fg.append(f'<rect x="32" y="64" width="48" height="13" rx="6.5" fill="{ink}"/>')
    elif mark_kind == 'kite':
        fg.append(f'<path d="M 48 12 L 80 40 L 48 62 L 16 40 Z" {stroke} stroke-width="7"/>')
        fg.append(f'<path d="M 48 12 V 62" {stroke} stroke-width="5"/>')
        fg.append(f'<path d="M 48 62 Q 40 72 54 78 Q 42 84 48 90" {stroke} stroke-width="6"/>')
    elif mark_kind == 'trellis':
        for x in (26, 48, 70):
            fg.append(f'<path d="M {x} 16 V 80" {stroke} stroke-width="7"/>')
        fg.append(f'<path d="M 16 34 H 80" {stroke} stroke-width="7"/>')
        fg.append(f'<path d="M 16 56 H 80" {stroke} stroke-width="7"/>')
    elif mark_kind == 'coin':
        fg.append(f'<circle cx="48" cy="48" r="29" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 48 30 V 66" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 38 42 H 58 M 38 54 H 58" {stroke} stroke-width="6"/>')
    elif mark_kind == 'shield':
        fg.append(f'<path d="M 48 12 L 78 24 V 50 Q 78 72 48 84 Q 18 72 18 50 V 24 Z" {stroke} stroke-width="7"/>')
        fg.append(f'<path d="M 36 46 L 45 56 L 62 36" {stroke} stroke-width="7"/>')
        fg.append(f'<path d="M 48 24 V 32" {stroke} stroke-width="6"/>')
    elif mark_kind == 'bolt':
        fg.append(f'<polygon points="52,10 22,54 44,54 36,86 76,40 52,40" fill="{ink}"/>')
        fg.append(f'<path d="M 78 18 L 88 14" {stroke} stroke-width="6"/>')
        fg.append(f'<path d="M 80 34 L 90 30" {stroke} stroke-width="6"/>')
    elif mark_kind == 'peak':
        fg.append(f'<path d="M 10 78 L 34 32 L 48 54 L 62 24 L 86 78" {stroke} stroke-width="8"/>')
        fg.append(f'<path d="M 62 24 L 70 42 L 58 46" {stroke} stroke-width="5"/>')
        fg.append(f'<path d="M 16 86 H 80" {stroke} stroke-width="6"/>')
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" role="img" aria-label="{esc(label)}"' + (' shape-rendering="crispEdges"' if mark_kind == 'sunrise' and pixel_style else '') + '>',
        f'<title>{esc(label)}</title>', *fg, '</svg>',
    ]
    return '\n'.join(parts) + '\n', {'palette': cols, 'kind': mark_kind, 'background': 'none', 'ink': ink, 'pixel': mark_kind == 'sunrise' and pixel_style, 'seed': seed, 'name': name}


def _mark_inner(data, seed):
    svg, meta = mark_svg(data, seed)
    m = re.search(r'<svg[^>]*>(.*)</svg>', svg, re.S)
    inner = m.group(1) if m else ''
    inner = re.sub(r'<title>.*?</title>\s*', '', inner, flags=re.S)
    return inner.strip(), meta


def _wordmark_setup(data, seed):
    stable = {k: v for k, v in data.items() if k != 'seed'}
    rng = random.Random(seeded(json.dumps(stable, sort_keys=True) + ':' + str(seed)))
    cols = brief_palette(data, rng)
    ink = _pick_ink(data, cols)
    name = data.get('name') or data.get('brand') or 'Brand'
    wordmark = str(data.get('wordmark') or name)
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
    return svg, {'palette': cols, 'kind': 'wordmark', 'font': font, 'fill': ink, 'name': name, 'wordmark': wordmark, 'seed': seed}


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
    return svg, {'palette': cols, 'kind': 'logo', 'font': font, 'name': name, 'seed': seed}


def favicon_svg(data, seed=1):
    """Rounded brand tile favicon: mark scaled inside a rounded, contrasting background."""
    inner, meta = _mark_inner(data, seed)
    ink = meta.get('ink') or (data.get('ink') or '#0E361E')
    cols = meta.get('palette') or brief_palette(data, random.Random(seeded(str(seed))))
    pool = [c for c in cols if str(c).lower() != str(ink).lower()] or list(cols)
    accent = cols[2] if len(cols) > 2 and str(cols[2]).lower() != str(ink).lower() else None
    if accent and _contrast(accent, ink) >= 3.0:
        bg = accent
    else:
        bg = max(pool, key=lambda c: _contrast(c, ink))
    if str(bg).lower() == str(ink).lower():
        bg = cols[0]
    name = meta.get('name') or data.get('name') or data.get('brand') or 'Brand'
    label = f'{name} icon'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" role="img" aria-label="{esc(label)}">\n'
        f'<title>{esc(label)}</title>\n'
        f'<rect x="4" y="4" width="88" height="88" rx="22" fill="{bg}"/>\n'
        f'<g transform="translate(48 48) scale(0.8) translate(-48 -48)">{inner}</g>\n'
        f'</svg>\n'
    )
    return svg, {'palette': cols, 'kind': 'favicon', 'background': bg, 'ink': ink, 'name': name, 'seed': seed}


def logo_bundle(data, seed=1):
    mark, meta = mark_svg(data, seed)
    wordmark, _ = wordmark_svg(data, seed)
    logo, _ = logo_svg(data, seed)
    favicon, fav_meta = favicon_svg(data, seed)
    meta = {**meta, 'favicon_bg': fav_meta.get('background')}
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
    for key in ('prompt', 'palette', 'motifs', 'mood', 'composition', 'density', 'size', 'style', 'seed', 'idea', 'name', 'brand', 'font', 'font_family', 'tagline', 'font_weight', 'letter_spacing', 'wordmark_size', 'ink'):
        val = getattr(a, key, None)
        if val is not None:
            data[key] = val
    if data.get('palette') and isinstance(data['palette'], str):
        data['palette'] = [x.strip() for x in re.split(r'[,\s]+', data['palette']) if x.strip()]
    return data


def main():
    ap = argparse.ArgumentParser(description='Deterministic product-ui art generator and SVG checker.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--brief')
    common.add_argument('--prompt')
    common.add_argument('--palette', help='comma-separated hex colours')
    common.add_argument('--motifs', help='keyword(s), e.g. botanical,dusk')
    common.add_argument('--mood')
    common.add_argument('--composition', choices=['horizon', 'radial', 'layered', 'field', 'diagonal', 'free'])
    common.add_argument('--density', choices=['sparse', 'medium', 'dense'])
    common.add_argument('--size')
    common.add_argument('--style')
    common.add_argument('--idea')
    common.add_argument('--name')
    common.add_argument('--brand')
    common.add_argument('--font', help='font family for wordmark/logo lockup')
    common.add_argument('--tagline')
    common.add_argument('--ink', help='wordmark text hex colour')
    common.add_argument('--seed')
    b = sub.add_parser('backdrop', parents=[common], help='generate brief/seed-driven SVG backdrop(s)')
    b.add_argument('--out', default='art')
    b.add_argument('--seeds', help='comma-separated seeds; overrides --seed')
    m = sub.add_parser('mark', parents=[common], help='generate a brand mark SVG')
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
            if base.startswith('backdrop'):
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
            json.dump({'brief': {k: v for k, v in data.items() if k != 'seed'}, 'seed': seed, 'mark_kind': meta.get('kind'), 'background': meta.get('background'), 'favicon_bg': meta.get('favicon_bg'), 'ink': meta.get('ink'), 'pixel': meta.get('pixel'), 'palette': meta.get('palette'), 'font': data.get('font') or data.get('font_family') or 'system-ui, sans-serif', 'files': sorted(bundle)}, fh, indent=2, sort_keys=True)
        return 2 if failed else 0
    if a.cmd == 'mark':
        seed = a.seed if a.seed is not None else data.get('seed', 1)
        svg, meta = mark_svg(data, seed)
        out = a.out or 'mark.svg'
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as fh:
            fh.write(svg)
        print(f'art: mark {out} ({meta["kind"]}, seed {seed})', file=sys.stderr)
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
        meta['prompt'] = data.get('prompt', '')
        if data.get('ambient_pixels'):
            if meta.get('sun') and meta.get('pixel_unit'):
                u = meta['pixel_unit']
                meta['life'] = {
                    'canvas': [max(1, round(meta['width'] / u)), max(1, round(meta['height'] / u))],
                    'unit': u,
                    'sun': [round(v / u) for v in meta['sun']],
                    'seed': int(seed) if str(seed).lstrip('-').isdigit() else seeded(str(seed)) % 997,
                    'note': 'Draw integer pixels on a low-res canvas (image-rendering:pixelated); keep the base landscape static.'
                }
                print(f'art: pixel-life config in meta for seed {seed} (canvas {meta["life"]["canvas"][0]}x{meta["life"]["canvas"][1]} pixels)', file=sys.stderr)
            else:
                print('art: ambient_pixels needs pixel style with a sun focal; skipped', file=sys.stderr)
        metas.append(meta)
        print(f'art: backdrop {path} ({meta["composition"]}, {",".join(meta["motifs"])}, seed {seed})', file=sys.stderr)
    with open(os.path.join(out_dir, 'meta.json' if not out_arg.lower().endswith('.svg') else os.path.basename(os.path.splitext(out_arg)[0]) + '.meta.json'), 'w', encoding='utf-8') as fh:
        json.dump({'brief': {k: v for k, v in data.items() if k != 'seed'}, 'seeds': seeds, 'assets': metas}, fh, indent=2, sort_keys=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
