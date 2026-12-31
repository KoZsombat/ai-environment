#!/usr/bin/env python3
"""Check local image references against the asset manifest.

Usage:
  python3 assets_check.py <html-file-or-prototype-dir> [--manifest <path>]

Default manifest: <dir>/assets/manifest.json (or the HTML file's parent
directory plus /assets/manifest.json). Scans HTML (img src/srcset, link
rel=icon, inline style url()) and CSS (url()); rejects remote URLs
(http/https/protocol-relative); verifies every referenced local image exists
and has exactly one manifest entry with path, kind, source in
owned|licensed|generated|procedural, license, origin, positive integer
width/height and an alt key. Exit 0 = all references valid, exit 2 = findings.
"""
import argparse, json, os, posixpath, re, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SKIP_DIRS = {'node_modules', '.git', 'dist', 'build', '.next', 'out', '.cache', '__pycache__'}
SOURCES = {'owned', 'licensed', 'generated', 'procedural'}
IMAGE_EXTS = {'.svg', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif', '.ico', '.bmp'}
FONT_EXTS = {'.woff', '.woff2', '.ttf', '.otf', '.eot'}
URL_RX = re.compile(r'url\(\s*(?:"([^"]*)"|\'([^\']*)\'|([^)\s]*))\s*\)', re.I)


def asset_entry(path, kind, source, license, origin, width, height, alt):
    return {
        'path': str(path),
        'kind': str(kind),
        'source': str(source),
        'license': str(license),
        'origin': str(origin),
        'width': int(width),
        'height': int(height),
        'alt': '' if alt is None else str(alt),
    }


def write_manifest(root, entries):
    path = Path(root) / 'assets' / 'manifest.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {'assets': list(entries)}
    path.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
    return path


def _norm_manifest_path(value):
    if not isinstance(value, str):
        return None
    v = value.strip().replace('\\', '/')
    if not v or v.startswith('/') or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', v):
        return None
    norm = posixpath.normpath(v)
    if norm in ('.', '') or norm.startswith('../') or norm == '..':
        return None
    return norm


def _rel_posix(path, root):
    return Path(os.path.relpath(str(path), str(root))).as_posix()


def _srcset_urls(value):
    out = []
    for part in value.split(','):
        part = part.strip()
        if not part:
            continue
        url = part.split()[0]
        if url and not url.lower().startswith('data:'):
            out.append(url)
    return out


def _urls_in_css(text):
    refs = []
    for m in URL_RX.finditer(text):
        ref = next((g for g in m.groups() if g is not None), '')
        ref = ref.strip()
        if not ref or ref.startswith('data:') or ref.startswith('#'):
            continue
        ext = os.path.splitext(urlsplit(ref).path)[1].lower()
        if ext in FONT_EXTS:
            continue
        line = text.count('\n', 0, m.start()) + 1
        refs.append((ref, line))
    return refs


class _HTMLRefs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []       # (ref, line, origin)
        self.css_links = []  # (href, line)
        self._style_buf = []
        self._in_style = False
        self._style_line = 1

    def _line(self):
        return self.getpos()[0]

    def _add_attr_refs(self, attrs):
        for name, value in attrs:
            if name == 'style' and value:
                for ref, _ in _urls_in_css(value):
                    self.refs.append((ref, self._line(), 'style'))

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        a = {k.lower(): (v if v is not None else '') for k, v in attrs}
        line = self._line()
        if tag == 'img':
            if a.get('src', '').strip():
                self.refs.append((a['src'].strip(), line, 'img-src'))
            if a.get('srcset', '').strip():
                for ref in _srcset_urls(a['srcset']):
                    self.refs.append((ref, line, 'img-srcset'))
        elif tag == 'link':
            rels = {r.strip().lower() for r in a.get('rel', '').split() if r.strip()}
            href = a.get('href', '').strip()
            if href and ('icon' in rels or 'apple-touch-icon' in rels or 'mask-icon' in rels):
                self.refs.append((href, line, 'link-icon'))
            if href and 'stylesheet' in rels:
                self.css_links.append((href, line))
        elif tag == 'style':
            self._in_style = True
            self._style_buf = []
            self._style_line = line
        self._add_attr_refs(attrs)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag.lower() == 'style':
            self._in_style = False

    def handle_endtag(self, tag):
        if tag.lower() == 'style' and self._in_style:
            self._in_style = False
            text = ''.join(self._style_buf)
            for ref, line in _urls_in_css(text):
                self.refs.append((ref, self._style_line + line - 1, 'style-block'))
            self._style_buf = []

    def handle_data(self, data):
        if self._in_style:
            self._style_buf.append(data)


def _resolve_ref(ref, base_dir, root):
    """Return ('skip', None) | ('remote', url) | ('outside', rel) | ('local', rel, resolved_path)."""
    ref = ref.strip()
    if not ref or ref.startswith('#'):
        return 'skip', None
    low = ref.lower()
    if low.startswith('data:'):
        return 'skip', None
    if low.startswith('//') or low.startswith('http:') or low.startswith('https:'):
        return 'remote', ref
    scheme = urlsplit(ref).scheme
    if scheme and scheme.lower() != 'file':
        return 'remote', ref
    path = unquote(urlsplit(ref).path)
    if not path:
        return 'skip', None
    root = root.resolve()
    base_dir = base_dir.resolve()
    if path.startswith('/'):
        resolved = (root / path.lstrip('/')).resolve()
    else:
        resolved = (base_dir / path).resolve()
    if resolved != root and root not in resolved.parents:
        return 'outside', path
    return 'local', (_rel_posix(resolved, root), resolved)


def _iter_scan_files(target, root):
    html_files, css_files = [], []
    if target.is_dir():
        for dirpath, dirnames, filenames in os.walk(target):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
            for fn in sorted(filenames):
                ext = os.path.splitext(fn)[1].lower()
                p = Path(dirpath) / fn
                if ext in ('.html', '.htm'):
                    html_files.append(p)
                elif ext == '.css':
                    css_files.append(p)
    else:
        html_files.append(target)
    return html_files, css_files


def _load_manifest(path, findings):
    seen = set()

    def add(rule, msg):
        if (rule, msg) not in seen:
            seen.add((rule, msg))
            findings.append((rule, msg))

    if not path.is_file():
        add('manifest-missing', f'{path}: manifest not found')
        return None
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        add('manifest-invalid', f'{path}: {e}')
        return None
    if not isinstance(data, dict) or not isinstance(data.get('assets'), list):
        add('manifest-invalid', f'{path}: expected {{"assets": [...]}}')
        return None
    by_path = {}
    for i, entry in enumerate(data['assets']):
        label = f'assets[{i}]'
        if not isinstance(entry, dict):
            add('manifest-invalid', f'{label}: entry must be an object')
            continue
        norm = _norm_manifest_path(entry.get('path'))
        if not norm:
            add('manifest-invalid-path', f'{label}: path must be a relative path (got {entry.get("path")!r})')
            continue
        label = norm
        by_path.setdefault(norm, []).append(entry)
        if not isinstance(entry.get('kind'), str) or not entry['kind'].strip():
            add('missing-kind', f'{label}: missing kind')
        source = entry.get('source')
        if source not in SOURCES:
            add('invalid-source', f'{label}: source must be one of owned|licensed|generated|procedural (got {source!r})')
        lic = entry.get('license')
        if not isinstance(lic, str) or not lic.strip():
            add('missing-license', f'{label}: missing license')
        origin = entry.get('origin')
        if not isinstance(origin, str) or not origin.strip():
            add('missing-origin', f'{label}: missing origin')
        for dim in ('width', 'height'):
            val = entry.get(dim)
            if isinstance(val, bool) or not isinstance(val, int) or val <= 0:
                add(f'invalid-{dim}', f'{label}: {dim} must be a positive integer (got {val!r})')
        if 'alt' not in entry:
            add('missing-alt', f'{label}: missing alt key')
        elif not isinstance(entry.get('alt'), str):
            add('invalid-alt', f'{label}: alt must be a string')
    for norm, entries in sorted(by_path.items()):
        if len(entries) > 1:
            add('duplicate-manifest-entry', f'{norm}: {len(entries)} manifest entries for one path')
    return by_path


def check(target, manifest_path=None):
    target = Path(target)
    findings = []
    if not target.exists():
        return [('target-missing', f'{target}: no such file or directory')], 0, 0
    root = target if target.is_dir() else target.parent
    root = root.resolve()
    default_manifest = root / 'assets' / 'manifest.json'
    manifest = Path(manifest_path).resolve() if manifest_path else default_manifest
    by_path = _load_manifest(manifest, findings)

    html_files, css_files = _iter_scan_files(target, root)
    refs = []  # (ref, location, base_dir)
    for html in html_files:
        try:
            text = html.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        parser = _HTMLRefs()
        try:
            parser.feed(text)
            parser.close()
        except Exception:
            pass
        rel_html = _rel_posix(html.resolve(), root)
        base = html.resolve().parent
        for ref, line, origin in parser.refs:
            refs.append((ref, f'{rel_html}:{line} ({origin})', base))
        for href, _line in parser.css_links:
            kind, info = _resolve_ref(href, base, root)
            if kind == 'local':
                resolved = info[1]
                if resolved.is_file() and resolved not in css_files and resolved.suffix.lower() == '.css':
                    css_files.append(resolved)
            elif kind == 'remote':
                refs.append((href, f'{rel_html} (stylesheet)', base))
    seen_css = set()
    for css in css_files:
        css = css.resolve()
        if css in seen_css:
            continue
        seen_css.add(css)
        try:
            text = css.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        rel_css = _rel_posix(css, root)
        for ref, line in _urls_in_css(text):
            refs.append((ref, f'{rel_css}:{line} (css-url)', css.parent))

    referenced = set()
    seen_findings = {(r, m) for r, m in findings}

    def add(rule, msg):
        if (rule, msg) not in seen_findings:
            seen_findings.add((rule, msg))
            findings.append((rule, msg))

    for ref, where, base in refs:
        kind, info = _resolve_ref(ref, base, root)
        if kind == 'skip':
            continue
        if kind == 'remote':
            add('remote-url', f'{where}: remote URL is not allowed: {ref}')
            continue
        if kind == 'outside':
            add('outside-root', f'{where}: asset reference escapes prototype root: {ref}')
            continue
        rel, resolved = info
        if not resolved.is_file():
            add('missing-file', f'{where}: referenced local asset does not exist: {rel}')
            continue
        referenced.add(rel)
        if by_path is None:
            continue
        entries = by_path.get(rel)
        if not entries:
            add('missing-manifest-entry', f'{where}: no manifest entry for {rel}')
        elif len(entries) > 1:
            add('duplicate-manifest-entry', f'{rel}: {len(entries)} manifest entries for one path')
    return findings, len(refs), len(by_path or {})


def main():
    ap = argparse.ArgumentParser(description='Check local image references against assets/manifest.json.')
    ap.add_argument('target', help='HTML file or prototype directory')
    ap.add_argument('--manifest', help='manifest path (default: <root>/assets/manifest.json)')
    a = ap.parse_args()
    findings, n_refs, n_assets = check(a.target, a.manifest)
    if findings:
        for rule, msg in findings:
            print(f'FAIL {rule}: {msg}', file=sys.stderr)
        print(f'assets_check: {len(findings)} finding(s) across {n_refs} reference(s), {n_assets} manifest asset(s)')
        return 2
    print(f'assets_check: OK ({n_refs} reference(s), {n_assets} manifest asset(s))')
    return 0


if __name__ == '__main__':
    sys.exit(main())
