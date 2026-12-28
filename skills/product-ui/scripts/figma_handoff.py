#!/usr/bin/env python3
"""Validate a Figma handoff manifest before translating frames to code.

Usage:
  python3 figma_handoff.py --schema
  python3 figma_handoff.py design/figma-handoff.json [--out design/figma-report.md]

Offline, no dependencies. Exit 0 = valid, 2 = validation errors.
"""
import argparse, json, re, sys

HEX = re.compile(r'^#[0-9a-fA-F]{3,8}$')
SCHEMA = {
    'source': 'Figma file or frame URL',
    'file': 'human file name',
    'frames': [{'name': 'Desktop', 'width': 1440, 'height': 900, 'node': '12:34'}],
    'tokens': {
        'colors': {'main': '#1F6FEB', 'accent': '#BDE85F', 'ink': '#0D0E0F'},
        'fonts': ['Manrope', 'ui-monospace'],
        'spacing': [0, 4, 8, 12, 16, 24, 32, 48, 64, 96],
        'radii': [18],
    },
    'motion': {
        'signature': 'orbit drift + hero rise',
        'durations': [120, 160, 240, 560, 42000],
        'easing': 'cubic-bezier(.2,.7,.2,1)',
        'reducedMotion': 'static, all content visible',
    },
    'components': [{'name': 'button.primary', 'states': ['default', 'hover', 'press', 'focus', 'disabled']}],
    'notes': ['optional frame annotations, content sources and deviations'],
}


def err(errors, msg):
    errors.append(msg)


def check_dict(errors, obj, key, required=True):
    if key not in obj:
        if required:
            err(errors, f'missing {key}')
        return {}
    if not isinstance(obj[key], dict):
        err(errors, f'{key} must be an object')
        return {}
    return obj[key]


def check_list(errors, obj, key, min_len=1):
    if key not in obj:
        err(errors, f'missing {key}')
        return []
    if not isinstance(obj[key], list):
        err(errors, f'{key} must be an array')
        return []
    if len(obj[key]) < min_len:
        err(errors, f'{key} need at least {min_len} item(s)')
    return obj[key]


def validate(d):
    errors = []
    if not isinstance(d, dict):
        err(errors, 'manifest must be a JSON object')
        return errors, {}
    source = d.get('source')
    if not isinstance(source, str) or not re.match(r'^https?://\S+$', source):
        err(errors, 'source must be an http(s) Figma or frame URL')
    frames = check_list(errors, d, 'frames', 2)
    desktop = mobile = False
    for i, f in enumerate(frames):
        if not isinstance(f, dict):
            err(errors, f'frames[{i}] must be an object')
            continue
        for key in ('name', 'node'):
            if not isinstance(f.get(key), str) or not f[key].strip():
                err(errors, f'frames[{i}].{key} must be a non-empty string')
        w = f.get('width'); h = f.get('height')
        if not isinstance(w, int) or not isinstance(h, int) or w <= 0 or h <= 0:
            err(errors, f'frames[{i}] needs positive integer width/height')
            continue
        if w >= 1200 and h >= 700:
            desktop = True
        if w <= 500 and h >= 600:
            mobile = True
    if not desktop:
        err(errors, 'frames need a desktop frame at least 1200x700')
    if not mobile:
        err(errors, 'frames need a mobile frame up to 500px wide and at least 600px tall')
    tokens = check_dict(errors, d, 'tokens')
    colors = check_dict(errors, tokens, 'colors')
    if not colors:
        err(errors, 'tokens.colors needs at least one colour')
    for name, value in colors.items():
        if not isinstance(value, str) or not HEX.match(value):
            err(errors, f'tokens.colors.{name} must be a hex colour')
    for key in ('fonts', 'spacing', 'radii'):
        vals = check_list(errors, tokens, key)
        if key == 'fonts' and any(not isinstance(v, str) or not v.strip() for v in vals):
            err(errors, 'tokens.fonts entries must be non-empty strings')
        if key in ('spacing', 'radii') and any(not isinstance(v, (int, float)) or v < 0 for v in vals):
            err(errors, f'tokens.{key} entries must be non-negative numbers')
    motion = check_dict(errors, d, 'motion')
    for key in ('signature', 'easing', 'reducedMotion'):
        if not isinstance(motion.get(key), str) or not motion[key].strip():
            err(errors, f'motion.{key} must be a non-empty string')
    durations = check_list(errors, motion, 'durations')
    if any(not isinstance(v, (int, float)) or v <= 0 or v > 60000 for v in durations):
        err(errors, 'motion.durations entries must be positive milliseconds (<= 60000)')
    components = check_list(errors, d, 'components')
    required_states = {'default', 'hover', 'focus'}
    for i, c in enumerate(components):
        if not isinstance(c, dict):
            err(errors, f'components[{i}] must be an object')
            continue
        if not isinstance(c.get('name'), str) or not c['name'].strip():
            err(errors, f'components[{i}].name must be a non-empty string')
        states = c.get('states')
        if not isinstance(states, list) or not all(isinstance(s, str) for s in states):
            err(errors, f'components[{i}].states must be a list of strings')
            continue
        missing = sorted(required_states - set(states))
        if missing:
            err(errors, f'components[{i}] missing states: {", ".join(missing)}')
    if 'notes' in d and (not isinstance(d['notes'], list) or any(not isinstance(n, str) for n in d['notes'])):
        err(errors, 'notes must be a list of strings')
    summary = {
        'frames': len(frames),
        'colors': len(colors),
        'components': len(components),
        'signature': motion.get('signature', '') if isinstance(motion.get('signature'), str) else '',
    }
    return errors, summary


def report(d, summary):
    lines = [
        '# Figma handoff report',
        '',
        f"- Source: {d['source']}",
        f"- File: {d.get('file', 'n/a')}",
        f"- Frames: {summary['frames']}",
        f"- Colours: {summary['colors']}",
        f"- Components: {summary['components']}",
        f"- Motion signature: {summary['signature']}",
        '',
        '## Frames',
    ]
    for f in d['frames']:
        lines.append(f"- {f.get('name')} — {f.get('width')}x{f.get('height')} (node {f.get('node')})")
    lines += ['', '## Components']
    for c in d['components']:
        lines.append(f"- {c.get('name')}: {', '.join(c.get('states', []))}")
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('manifest', nargs='?')
    ap.add_argument('--schema', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.schema:
        print(json.dumps({'schema': SCHEMA, 'required': ['source', 'frames', 'tokens', 'motion', 'components']}, indent=2))
        return 0
    if not a.manifest:
        ap.error('manifest is required unless --schema is used')
    try:
        d = json.load(open(a.manifest, encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as e:
        print(f'figma_handoff: FAIL cannot read manifest: {e}', file=sys.stderr)
        return 2
    errors, summary = validate(d)
    if errors:
        for e in errors:
            print(f'figma_handoff: FAIL {e}', file=sys.stderr)
        return 2
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(report(d, summary))
    print(f"figma_handoff: OK ({summary['frames']} frames, {summary['colors']} colours, {summary['components']} components, motion: {summary['signature']})")
    return 0


if __name__ == '__main__':
    sys.exit(main())
