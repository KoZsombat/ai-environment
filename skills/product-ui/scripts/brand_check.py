#!/usr/bin/env python3
"""Check a standalone SVG brand mark for legibility and generic-logo tells.

Usage:
  python3 brand_check.py path/to/logo.svg [--json]

Offline, no dependencies. Exit 0 = pass, 2 = failures.
"""
import argparse, colorsys, json, re, sys
import xml.etree.ElementTree as ET

FORBIDDEN_TAGS = {'image', 'script', 'foreignobject', 'use', 'iframe', 'video', 'audio'}
ALLOWED_NS = {'svg', 'http://www.w3.org/2000/svg', 'xlink', 'http://www.w3.org/1999/xlink'}
SHAPES = {'path', 'circle', 'ellipse', 'polygon', 'polyline', 'line', 'rect'}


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


def hex_rgb(v):
    v = v.strip().lower()
    if not re.match(r'^#[0-9a-f]{3,8}$', v):
        return None
    h = v[1:]
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) == 4:
        h = ''.join(c * 2 for c in h[:3])
    if len(h) >= 6:
        h = h[:6]
    try:
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except ValueError:
        return None


def is_chromatic(rgb):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    return s >= 0.18 and 0.08 <= v <= 0.98


def check(root):
    errors = []
    if local(root.tag) != 'svg':
        return ['root element must be <svg>']
    vb = root.attrib.get('viewBox') or ''
    bits = vb.replace(',', ' ').split()
    if len(bits) != 4:
        errors.append('missing or invalid viewBox')
    else:
        w, h = num(bits[2]), num(bits[3])
        if w < 32 or h < 32:
            errors.append('viewBox must be at least 32x32 to hold a readable mark')
    has_name = False
    for el in root.iter():
        tag = local(el.tag)
        if tag in FORBIDDEN_TAGS:
            errors.append(f'forbidden element <{tag}>')
        if tag == 'title' and (el.text or '').strip():
            has_name = True
        if tag == 'svg' and el.attrib.get('aria-label', '').strip():
            has_name = True
        if tag == 'svg' and el.attrib.get('role', '').strip().lower() == 'img' and not el.attrib.get('aria-label', '').strip() and not has_name:
            pass
        for attr in ('href', 'src'):
            v = el.attrib.get(attr) or el.attrib.get('{http://www.w3.org/1999/xlink}' + attr) or ''
            if v and not v.startswith('#'):
                errors.append(f'external {attr} is not allowed: {v[:60]}')
    if not has_name:
        errors.append('needs role="img" with aria-label or a non-empty <title>')
    shapes = []
    colours = set()
    background = False
    for el in root.iter():
        tag = local(el.tag)
        if tag in SHAPES:
            shapes.append(tag)
            if tag in ('rect', 'circle', 'ellipse'):
                if tag == 'rect':
                    rw, rh = num(el.attrib.get('width')), num(el.attrib.get('height'))
                    same_ratio = len(bits) == 4 and rw >= num(bits[2]) * 0.6 and rh >= num(bits[3]) * 0.6
                elif tag == 'circle':
                    same_ratio = len(bits) == 4 and num(el.attrib.get('r')) * 2 >= num(bits[2]) * 0.6
                else:
                    same_ratio = len(bits) == 4 and num(el.attrib.get('rx')) * 2 >= num(bits[2]) * 0.6 and num(el.attrib.get('ry')) * 2 >= num(bits[3]) * 0.6
                if same_ratio and (el.attrib.get('fill') or '') not in ('none', ''):
                    background = True
            for c in colour_list(el):
                rgb = hex_rgb(c)
                if rgb and is_chromatic(rgb):
                    colours.add(c.lower())
        for c in colour_list(el):
            rgb = hex_rgb(c)
            if rgb and is_chromatic(rgb):
                colours.add(c.lower())
    if not background:
        errors.append('needs a deliberate background shape covering most of the canvas')
    if len(shapes) < 4:
        errors.append(f'needs a background plus at least 3 foreground shapes (found {len(shapes)} shapes)')
    if len(colours) < 2:
        errors.append(f'needs at least 2 chromatic brand colours, found {len(colours)}')
    return errors, {'shapes': len(shapes), 'colors': len(colours), 'background': background}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('logo')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    try:
        tree = ET.parse(a.logo)
    except (OSError, ET.ParseError) as e:
        print(f'brand_check: FAIL cannot read SVG: {e}', file=sys.stderr)
        return 2
    result = check(tree.getroot())
    errors, info = result if isinstance(result, tuple) else (result, {})
    if errors:
        if a.json:
            print(json.dumps({'ok': False, 'errors': errors}, indent=2))
        else:
            for e in errors:
                print(f'brand_check: FAIL {e}', file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({'ok': True, **info}, indent=2))
    else:
        print(f"brand_check: OK ({info['shapes']} shapes, {info['colors']} chromatic colours, background present)")
    return 0


if __name__ == '__main__':
    sys.exit(main())
