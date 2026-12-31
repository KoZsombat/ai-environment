#!/usr/bin/env python3
"""product-ui lint: deterministic slop + accessibility/UX defects only.

Usage:
  python design_lint.py <file-or-dir> [more paths] [--strict] [--json] [--report FILE]
                        [--allow rule1,rule2] [--style DESIGN.md] [--baseline FILE]

Offline, stdlib only. No style prescriptions: the rules cover copy/visual slop,
dark patterns and accessibility/UX defects. Floor rules always fail and cannot be
waived; taste warnings stay warnings unless --strict or a DESIGN.md line
"style-profile: strict" is passed via --style. Exit 0 = no failures, exit 2 =
failures (or warnings under strict). Waive a deliberate non-floor exception on the
line or the line above with:  design-allow: <rule-id> <reason>
"""
import argparse, bisect, json, os, re, sys
from html.parser import HTMLParser

EXTS = {'.html', '.htm', '.css', '.scss', '.jsx', '.tsx', '.js', '.ts', '.vue', '.svelte'}
SKIP = {'node_modules', '.git', 'dist', 'build', '.next', 'out', '.cache', '__pycache__'}
EMOJI = re.compile('(?!(?:[\u2605\u2606\u2B50\u2729\u272D\u272E\u272F]))[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\u2705\u274C]')

PROOF_MSG = 'Possibly invented stat. Source it (data-source), mark it data-pending, or remove it.'
PROOF_BLOCK_MSG = 'Unsourced proof block (review/testimonial/rating). Add data-source, mark data-pending, or remove it.'
COMMUNITY_MSG = 'Unsourced community/member count. Source it (data-source), mark data-pending, or remove it.'
MANUAL_BREAK_MSG = 'Manual line break inside body copy; use a separate paragraph.'
STREAK_GUILT_RE = (
    r"(?i)(?:\b(?:don(?:['’]|&(?:apos|rsquo);)t|do not)\s+(?:lose|break)\s+your\s+(?:\d+-?day\s+)?(?:streak|progress)\b"
    r"|\byour\s+(?:\d+-?day\s+)?streak\s+(?:is\s+about\s+to|will)\s+(?:end|reset|break)\b"
    r"|\byou(?:(?:['’]|&(?:apos|rsquo);)(?:ll|re\s+about\s+to)|\s+will|\s+are\s+about\s+to)\s+lose\s+your\s+(?:\d+-?day\s+)?(?:streak|progress)\b"
    r"|\blose\s+your\s+(?:\d+-?day\s+)?streak\b)"
)
RANDOM_REWARD_RE = r'(?i)\b(?:spin[\s-]+to[\s-]+win|loot\s*box(?:es)?|mystery\s+(?:box(?:es)?|drops?)|lucky\s+draws?|random\s+rewards?)\b'
COMMUNITY_STAT_RE = (
    r'(?i)(?<![\w$\u20ac\u00a3#.-])(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?\s*[km]|\d{3,})\+?\s+'
    r'(?:(?:active\s+)?(?:members|learners|students|users|streaks)|online)\b'
)
COMMUNITY_STAT_RX = re.compile(COMMUNITY_STAT_RE)
_QUAL = r'(?:\s+(?!(?:for|per|of|to|at|in|on|and|or|a|an|the|is|are|with|from|by|one|two|three|four|five|six|seven|eight|nine|ten)\b)[a-z][a-z-]*){0,2}'
FAKE_STAT_RE = (
    r'(?i)trusted\s+by\b'
    r'|(?<![\w$\u20ac\u00a3#.-])\d[\d,.]*\+?' + _QUAL + r'\s+(?:customers?|clients?|guests|members|countries|country|cities|offices|partners|reviews?|teams?|companies|users?)\b'
    r'|(?<![\w$\u20ac\u00a3#.-])\d[\d,.]*\+\s+(?:\w+\s+){0,2}projects?\b'
    r'|\b(?:thousands?|millions?)\s+of\s+(?:[a-z-]+\s+){0,2}(?:customers?|clients?|guests|members|users?)\b'
    r'|\b24\s*/\s*7\b'
    r'|(?<![\w$\u20ac\u00a3#.-])[0-5](?:[.,]\d)?\s*(?:/\s*5|out\s+of\s+5|stars?|rating)\b'
    r'|\brated\s+[0-5](?:[.,]\d)?\b'
    r'|\b[1-5][- ]star\b|\bfive[- ]star\b'
    r'|\b99\.9+%'
    r'|\b\d+x\s+(?:faster|more|better)'
)
FAKE_STAT_RX = re.compile(FAKE_STAT_RE)
STAR_RX = re.compile(r'(?:[\u2605\u2606\u2B50\u2729\u272D\u272E\u272F]\s*){2,}|[\u2605\u2606\u2B50\u2729\u272D\u272E\u272F]\s*[0-5](?:[.,]\d)?')
PROOF_TOKENS = {'review', 'reviews', 'testimonial', 'testimonials', 'rating', 'ratings'}
PROOF_HEAD_RX = re.compile(
    r'(?i)^\s*(?:(?:customer|client|guest|member)\s+)?(?:reviews?|testimonials?|ratings?)\s*$'
    r'|\b(?:customer|client|guest|member)\s+(?:reviews?|ratings?|testimonials?)\b'
    r'|\btestimonials?\b'
    r'|\bwhat\s+(?:our\s+)?(?:customers|clients|guests|members|people|users)\s+(?:say|think|love)\b'
    r'|\b(?:reviews?|ratings?)\s+(?:from|by)\b'
)
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
SKIP_TEXT = {'script', 'style', 'head', 'template', 'noscript'}
HEADINGS = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}
GENERIC_BUTTONS = {'submit', 'get started', 'click here', 'learn more', 'read more', 'sign up', 'try it', 'try now'}
SPACING_SCALE = {0, 1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96}
GENERIC_FONTS = {'sans-serif', 'serif', 'monospace', 'cursive', 'fantasy', 'system-ui', '-apple-system', 'ui-sans-serif', 'ui-serif', 'ui-monospace', 'blinkmacsystemfont', 'segoe ui', 'inherit', 'initial', 'unset', 'revert'}
LAYOUT_PROPS = {'width', 'height', 'top', 'left', 'right', 'bottom', 'margin', 'margin-top', 'margin-right', 'margin-bottom', 'margin-left', 'padding', 'padding-top', 'padding-right', 'padding-bottom', 'padding-left', 'max-height', 'min-height', 'flex-basis', 'grid-template-rows', 'grid-template-columns'}


def _has_prov(attrs):
    for key in ('data-source', 'data-pending'):
        if key in attrs:
            v = attrs.get(key)
            if v is None or str(v).strip().lower() not in ('false', '0', 'no'):
                return True
    return False


class _Text:
    __slots__ = ('text', 'line')
    def __init__(self, text, line):
        self.text, self.line = text, line


class _Node:
    __slots__ = ('tag', 'attrs', 'line', 'children', 'parent')
    def __init__(self, tag, attrs, line, parent=None):
        self.tag, self.attrs, self.line = tag, attrs, line
        self.children, self.parent = [], parent


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node('root', {}, 1)
        self.stack = [self.root]

    def _node(self, tag, attrs):
        tag = tag.lower()
        attr_map = {k.lower(): ('' if v is None else v) for k, v in attrs}
        node = _Node(tag, attr_map, self.getpos()[0], self.stack[-1])
        self.stack[-1].children.append(node)
        return tag, node

    def handle_starttag(self, tag, attrs):
        tag, node = self._node(tag, attrs)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self._node(tag, attrs)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if data:
            self.stack[-1].children.append(_Text(data, self.getpos()[0]))


def _flatten(root):
    segs = []
    def add(text, line, prov):
        if text:
            segs.append((text, line, prov))
    def walk(node, inherited):
        if node.tag in SKIP_TEXT:
            return
        prov = inherited or _has_prov(node.attrs)
        add(' ', node.line, prov)
        for ch in node.children:
            if isinstance(ch, _Text):
                add(ch.text, ch.line, prov)
            else:
                walk(ch, prov)
        add(' ', node.line, prov)
    walk(root, False)
    offsets, off = [], 0
    for txt, _, _ in segs:
        offsets.append(off)
        off += len(txt)
    return segs, ''.join(s[0] for s in segs), offsets


def _match_span(segs, offsets, start, end):
    i = max(0, bisect.bisect_right(offsets, start) - 1)
    line, any_text, all_prov = None, False, True
    j = i
    while j < len(segs) and offsets[j] < end:
        txt, ln, pv = segs[j]
        lo, hi = max(0, start - offsets[j]), min(len(txt), end - offsets[j])
        if lo < hi and txt[lo:hi].strip():
            if line is None:
                line = ln
            any_text = True
            if not pv:
                all_prov = False
        j += 1
    if line is None:
        line = segs[i][1] if segs else 1
        all_prov = segs[i][2] if segs else False
    return line, (all_prov if any_text else False)


def _node_text(node):
    parts = []
    def walk(n):
        if n.tag in SKIP_TEXT:
            return
        for ch in n.children:
            if isinstance(ch, _Text):
                parts.append(ch.text)
            else:
                walk(ch)
    walk(node)
    return re.sub(r'\s+', ' ', ' '.join(parts)).strip()


def _ancestor_prov(node):
    while node is not None:
        if _has_prov(node.attrs):
            return True
        node = node.parent
    return False


def _proof_text_lines(node):
    bad = []
    def walk(n, inherited, in_heading):
        if n.tag in SKIP_TEXT:
            return
        prov = inherited or _has_prov(n.attrs)
        heading = in_heading or n.tag in HEADINGS
        for ch in n.children:
            if isinstance(ch, _Text):
                if ch.text.strip() and not heading and not prov:
                    bad.append(ch.line)
            else:
                walk(ch, prov, heading)
    walk(node, _ancestor_prov(node.parent), False)
    return bad


def _claim_blocks(root):
    blocks, seen = [], set()
    def tokens(n):
        vals = (n.attrs.get('class', '') + ' ' + n.attrs.get('id', '')).lower()
        return set(x for x in re.split(r'[\s_-]+', vals) if x)
    def add_block(n):
        if n is not None and id(n) not in seen:
            seen.add(id(n))
            blocks.append(n)
    def walk(n):
        if n.tag in SKIP_TEXT:
            return
        if tokens(n) & PROOF_TOKENS:
            add_block(n)
            return
        if n.tag in HEADINGS:
            txt = _node_text(n)
            if txt and PROOF_HEAD_RX.search(txt):
                anc = n.parent
                cand = None
                while anc is not None:
                    if anc.tag in {'section', 'article', 'aside', 'main'}:
                        cand = anc
                        break
                    anc = anc.parent
                if cand is None:
                    anc = n.parent
                    while anc is not None:
                        if anc.tag in {'div', 'ul', 'ol'} and len(anc.children) > 1:
                            cand = anc
                            break
                        anc = anc.parent
                add_block(cand or n.parent)
        for ch in n.children:
            if isinstance(ch, _Node):
                walk(ch)
    walk(root)
    return blocks


def _accessible_name(node):
    if node.attrs.get('aria-label', '').strip() or node.attrs.get('aria-labelledby', '').strip() or node.attrs.get('title', '').strip():
        return True
    text = _node_text(node)
    if text:
        return True
    return False


def _markup_checks(path, text, add):
    builder = _TreeBuilder()
    try:
        builder.feed(text)
        builder.close()
    except Exception:
        return
    root = builder.root
    # provenance-aware fake stats / unsourced proof
    segs, flat, offsets = _flatten(root)
    for rx, rule, msg in (
        (FAKE_STAT_RX, 'slop/fake-stat', PROOF_MSG),
        (COMMUNITY_STAT_RX, 'slop/unsourced-community', COMMUNITY_MSG),
        (STAR_RX, 'slop/unsourced-proof', 'Unsourced star rating. Add data-source, mark data-pending, or remove it.'),
    ):
        seen_lines = set()
        for m in rx.finditer(flat):
            line, prov = _match_span(segs, offsets, m.start(), m.end())
            if prov or line in seen_lines:
                continue
            seen_lines.add(line)
            add(rule, 'fail', line, msg)
    for node in _claim_blocks(root):
        bad = _proof_text_lines(node)
        if bad:
            add('slop/unsourced-proof', 'fail', node.line, PROOF_BLOCK_MSG)

    labels_for = set()
    def collect_labels(n):
        if n.tag == 'label' and n.attrs.get('for'):
            labels_for.add(n.attrs['for'].strip())
        for ch in n.children:
            if isinstance(ch, _Node):
                collect_labels(ch)
    collect_labels(root)

    primary_nodes = []
    headings = []

    def walk(n):
        if n.tag in SKIP_TEXT:
            return
        tag = n.tag
        if tag in HEADINGS:
            headings.append((int(tag[1]), n.line))
        if n.attrs.get('data-bleed', '').lower() == 'full':
            st = n.attrs.get('style', '')
            if re.search(r'(?<![\w-])(?:padding|margin)[a-z-]*\s*:\s*(?!0(?:px|rem|em|%)?\b)', st):
                add('quality/full-bleed-padded', 'fail', n.line, 'Full-bleed art wrapper has inline padding/margin. Mark data-bleed="full" elements edge-to-edge with zero padding/margin.')
            anc = n.parent
            while anc is not None:
                atoks = set(re.split(r'[\s_-]+', anc.attrs.get('class', '').lower()))
                if atoks & {'container', 'narrow'}:
                    add('quality/full-bleed-padded', 'fail', n.line, 'Full-bleed art wrapper is inside .container/.narrow. Move data-bleed="full" art outside padded containers.')
                    break
                anc = anc.parent
        cls = n.attrs.get('class', '').lower()
        if 'primary' in set(re.split(r'[\s_-]+', cls)) or n.attrs.get('data-variant', '').lower() == 'primary':
            primary_nodes.append(n.line)
        if tag == 'br' and n.parent is not None and n.parent.tag == 'p':
            add('copy/manual-break', 'warn', n.line, MANUAL_BREAK_MSG)
        if tag == 'img':
            if 'alt' not in n.attrs:
                add('quality/img-alt', 'fail', n.line, '<img> without alt (use alt="" if decorative).')
            if 'width' not in n.attrs and 'height' not in n.attrs and 'style' not in n.attrs:
                add('quality/img-size', 'warn', n.line, '<img> without width/height (layout shift).')
        if tag in ('button', 'a') and (tag == 'button' or 'href' in n.attrs):
            if not _accessible_name(n):
                add('quality/unnamed-control', 'fail', n.line, f'Unnamed <{tag}> control. Add visible text or aria-label.')
            button_text = _node_text(n).strip().lower()
            if button_text in GENERIC_BUTTONS:
                add('copy/generic-button', 'warn', n.line, f'Generic button label "{button_text}". Name the action instead.')
        if tag == 'input':
            typ = n.attrs.get('type', 'text').lower()
            if typ not in ('hidden', 'submit', 'button', 'reset', 'image') and not _accessible_name(n) and not labels_for & {n.attrs.get('id', ''), n.attrs.get('name', '')}:
                if n.attrs.get('placeholder') and not n.attrs.get('id'):
                    add('quality/placeholder-label', 'warn', n.line, 'Input with placeholder but no id/label (placeholder is not a label).')
            if typ in ('text', 'email', 'tel', 'url', 'password') and 'autocomplete' not in n.attrs:
                add('form/autocomplete', 'warn', n.line, 'Input without autocomplete; allow autofill, paste and password managers.')
        for ch in n.children:
            if isinstance(ch, _Node):
                walk(ch)
    walk(root)

    previous = None
    for level, line in headings:
        if previous is not None and level > previous + 1:
            add('quality/heading-order', 'warn', line, f'Skipped heading level: h{previous} to h{level}.')
        previous = level
    if len(primary_nodes) > 1:
        add('color/multiple-primary', 'warn', primary_nodes[1], f'Multiple primary controls in one view ({len(primary_nodes)}); keep one primary button per view.')


def _style_blocks(text, is_css):
    if is_css:
        return [(0, text)]
    return [(m.start(1), m.group(1)) for m in re.finditer(r'(?is)<style[^>]*>(.*?)</style>', text)]
def _rules(block):
    # Equivalent to re.finditer(r'([^{}]+)\{([^{}]*)\}', block) but linear-time:
    # the regex backtracks quadratically over long brace-free stretches of markup.
    out = []
    pos = 0
    while True:
        b = block.find('{', pos)
        if b == -1:
            break
        close_before = block.rfind('}', pos, b)
        start = pos if close_before == -1 else close_before + 1
        if start == b:
            pos = b + 1
            continue
        j = block.find('}', b + 1)
        next_open = block.find('{', b + 1)
        if j == -1 or (next_open != -1 and next_open < j):
            pos = b + 1
            continue
        out.append((b + 1, block[start:b], block[b + 1:j]))
        pos = j + 1
    return out


def _style_checks(text, is_css, add):
    families, weights, sizes, radii, shadows = {}, {}, {}, {}, {}
    spacing_seen = set()
    layout_props_seen = set()

    def line_at(pos):
        return text.count('\n', 0, pos) + 1

    for base, block in _style_blocks(text, is_css):
        for m in re.finditer(r'(?<![\w-])(--[a-zA-Z0-9-]+|[a-zA-Z-]+)\s*:\s*([^;{}]+)', block):
            key, val = m.group(1), m.group(2).strip()
            if key.startswith('--'):
                if key == '--radius' or key.startswith('--radius-'):
                    sm = re.fullmatch(r'(\d*\.?\d+)(px|rem)', val)
                    if sm:
                        px = round(float(sm.group(1)) * (16 if sm.group(2) == 'rem' else 1), 2)
                        if px > 0:
                            radii.setdefault(px, line_at(base + m.start()))
                continue
            line = line_at(base + m.start())
            if key == 'font-family' and 'var(' not in val and not re.search(r'\b(?:inherit|initial|unset|revert)\b', val):
                first = val.split(',')[0].strip().strip('"\'')
                low = first.lower()
                if low and low not in GENERIC_FONTS:
                    families.setdefault(first, line)
            if key == 'font-weight' and re.fullmatch(r'\d{3}', val):
                weights.setdefault(int(val), line)
            if key == 'font-size':
                sm = re.fullmatch(r'\s*(\d*\.?\d+)(px|rem)\s*', val)
                if sm:
                    px = round(float(sm.group(1)) * (16 if sm.group(2) == 'rem' else 1), 2)
                    sizes.setdefault(px, line)
            if key == 'border-radius' and 'var(' not in val and 'calc(' not in val:
                for rm in re.finditer(r'(\d*\.?\d+)(px|rem)', val):
                    px = round(float(rm.group(1)) * (16 if rm.group(2) == 'rem' else 1), 2)
                    if px > 0 and px < 9999:
                        radii.setdefault(px, line)
            if key == 'box-shadow' and val.lower() not in ('none',) and 'var(' not in val:
                shadows.setdefault(re.sub(r'\s+', ' ', val), line)
            if key in ('padding', 'padding-top', 'padding-right', 'padding-bottom', 'padding-left', 'margin', 'margin-top', 'margin-right', 'margin-bottom', 'margin-left', 'gap', 'row-gap', 'column-gap'):
                if not re.search(r'(?i)(calc|clamp|var|auto|%|em\b)', val):
                    off = []
                    for sm in re.finditer(r'(-?\d*\.?\d+)(px|rem)', val):
                        px = abs(float(sm.group(1))) * (16 if sm.group(2) == 'rem' else 1)
                        if abs(px - round(px)) < 0.01 and int(round(px)) not in SPACING_SCALE:
                            off.append(f'{px:g}px')
                    if off and (line, key) not in spacing_seen:
                        spacing_seen.add((line, key))
                        add('token/spacing-scale', 'warn', line, f'Off-scale spacing {" ".join(off)}; use 4/8/12/16/24/32/48/64/96.')
            if key in ('transition', 'animation', 'transition-duration', 'animation-duration'):
                for dm in re.finditer(r'(\d*\.?\d+)(ms|s)\b', val):
                    ms = float(dm.group(1)) * (1000 if dm.group(2) == 's' else 1)
                    if ms > 500:
                        add('motion/duration-long', 'warn', line, f'Motion duration {ms:g}ms exceeds 500ms; keep product UI ≤300ms (modals ≤500ms).')
                if re.search(r'(?<![\w-])ease-in(?!-out)\b', val):
                    add('motion/ease-in', 'warn', line, 'Avoid ease-in transitions; use ease-out for enter/leave and ease-in-out on-screen.')
                if key in ('transition', 'animation'):
                    props = []
                    for seg in val.split(','):
                        for tok in seg.split():
                            if re.fullmatch(r'[a-z-]+', tok) and tok not in ('ease', 'linear', 'infinite', 'alternate', 'normal', 'reverse', 'forwards', 'backwards', 'both', 'none', 'running', 'paused'):
                                if tok in LAYOUT_PROPS:
                                    props.append(tok)
                    for p in dict.fromkeys(props):
                        if (line, p) not in layout_props_seen:
                            layout_props_seen.add((line, p))
                            add('motion/layout-prop', 'warn', line, f'Transitioning "{p}" causes layout work; animate transform/opacity instead.')
        # body-level typography checks from actual body selector blocks
        for bm in re.finditer(r'(?is)(?<![\w-])body\s*\{([^}]*)\}', block):
            bd = bm.group(1)
            for dm in re.finditer(r'(?<![\w-])(font-size|line-height)\s*:\s*([^;]+)', bd):
                k, v = dm.group(1), dm.group(2).strip()
                line = line_at(base + bm.start(1))
                if k == 'font-size':
                    sm = re.fullmatch(r'(\d*\.?\d+)(px|rem)', v)
                    if sm and float(sm.group(1)) * (16 if sm.group(2) == 'rem' else 1) < 14:
                        add('type/body-size', 'fail', line, 'Body font-size below 14px; use 16px for reading or 14px for dense app UI.')
                elif k == 'line-height':
                    try:
                        lh = float(v)
                        if lh < 1.4 or lh > 1.8:
                            add('type/line-height', 'warn', line, f'Body line-height {lh} outside ~1.4–1.8; use ~1.5 for body.')
                    except ValueError:
                        pass
        rules = _rules(block)
        # dot markers: bullet glyphs in generated content or small rounded pseudo-element dots
        for s2, sel, body in rules:
            if re.search(r'::(?:before|after)', sel):
                if re.search(r'content\s*:\s*["\'][^"\']*[•·▪●]', body):
                    add('slop/dot-marker', 'warn', line_at(base + s2), 'Decorative dot marker. Use plain text, lines or spacing instead.')
                w = re.search(r'(?<![\w-])width\s*:\s*(?:[0-9]|1[0-6])px', body)
                h = re.search(r'(?<![\w-])height\s*:\s*(?:[0-9]|1[0-6])px', body)
                if w and h and re.search(r'border-radius\s*:', body):
                    add('slop/dot-marker', 'warn', line_at(base + s2), 'Small rounded pseudo-element dot marker. Remove it; use plain text, lines or spacing.')
        # input control font size (mobile zoom)
        for s2, sel, body in rules:
            if not re.search(r'(?:^|[,\s>])(?:input|select|textarea)(?:\b|\[)', sel):
                continue
            fm = re.search(r'(?<![\w-])font-size\s*:\s*([^;]+)', body)
            if fm:
                sm = re.fullmatch(r'\s*(\d*\.?\d+)(px|rem)\s*', fm.group(1).strip())
                if sm and float(sm.group(1)) * (16 if sm.group(2) == 'rem' else 1) < 16:
                    add('type/input-size', 'warn', line_at(base + s2), 'Input font-size below 16px; iOS zooms and readability drops.')
        # raw hex per line, excluding token custom-property lines and comments
        offset = base
        for raw_line in block.splitlines(keepends=True):
            stripped = raw_line.strip()
            scrub = re.sub(r'--[A-Za-z0-9-]+\s*:\s*[^;{}]+', '', raw_line)
            scrub = re.sub(r'url\([^)]*\)', '', scrub)
            if stripped.startswith('/*') or stripped.startswith('*') or stripped.startswith('//') or stripped.startswith('@'):
                pass
            elif re.search(r'#[0-9a-fA-F]{3,8}\b', scrub):
                hx = re.search(r'#[0-9a-fA-F]{3,8}\b', scrub)
                add('token/raw-color', 'warn', line_at(offset + hx.start()), f'Raw hex colour {hx.group(0)}; use a semantic token variable.')
            offset += len(raw_line)
    if len(families) > 2:
        name, line = list(families.items())[2]
        add('type/family-count', 'warn', line, f'{len(families)} font families declared ({", ".join(families)}); use at most 2 (+mono for code/data).')
    if len(weights) > 3:
        add('token/weight-scale', 'warn', max(weights.values()), f'{len(weights)} numeric weights declared ({", ".join(str(w) for w in sorted(weights))}); use 2–3.')
    if len(sizes) > 6:
        add('token/type-scale', 'warn', max(sizes.values()), f'{len(sizes)} fixed text sizes declared; use 5 app / 5–6 marketing sizes.')
    if len(radii) > 1:
        add('token/radius-scale', 'warn', max(radii.values()), f'{len(radii)} corner radii declared ({", ".join(f"{r:g}px" for r in sorted(radii))}); use one --radius value for the whole page.')
    if len(shadows) > 2:
        add('token/shadow-levels', 'warn', max(shadows.values()), f'{len(shadows)} distinct shadows; use at most 2 elevation levels.')


# (id, severity, regex, message)
LINE_RULES = [
    ('slop/gradient-text', 'warn', r'background-clip\s*:\s*text|bg-clip-text|text-transparent', 'Gradient text. Use solid ink; get emphasis from weight or size.'),
    ('slop/gradient', 'warn', r'(linear|radial|conic)-gradient\(|bg-gradient-to-', 'Decorative gradient. Allowed only as a masked fade, data encoding, or one deliberate hero field.'),
    ('slop/aurora', 'warn', r'blur\(\s*(4\d|[5-9]\d|\d{3,})px\)|blur-(3xl|2xl)', 'Large blur (aurora/glow blob).'),
    ('slop/glass', 'warn', r'backdrop-filter|backdrop-blur', 'Backdrop blur. Fine for a sticky header or tab bar; not decoration.'),
    ('slop/purple', 'warn', r'#(?:7c3aed|8b5cf6|a855f7|6d28d9|6366f1|4f46e5|a78bfa|9333ea|c084fc)\b|(?:purple|violet|indigo|fuchsia)-\d{3}\b', 'Default purple/indigo palette. Choose an accent the subject earns or waive with a reason.'),
    ('slop/pulse', 'warn', r'animate-(pulse|ping|bounce)|@keyframes\s+(pulse|ping|blink)|animation\s*:[^;]*\b(pulse|ping|blink)\b', 'Pulsing/blinking element. Animate only an in-flight process.'),
    ('slop/transition-all', 'warn', r'transition\s*:\s*all\b|transition-all\b', 'transition: all. List the properties that change.'),
    ('slop/hover-scale', 'warn', r':hover[^{]*\{[^}]*transform\s*:[^;}]*scale\(|hover:scale-', 'Hover scale. Use a tone step; keep scale for :active press feedback.'),
    ('slop/middle-dot', 'warn', r'\S\s[·•]\s\S|&middot;|&bull;', 'Middle-dot string joining words. Use commas, lines, or separate elements.'),
    ('slop/dot-marker', 'warn', r'[•▪●]|(?:content\s*:\s*["\'][^"\']*·|>\s*·\s*\S)', 'Dot marker or bullet separator. Remove it; use plain text, lines or spacing.'),
    ('slop/arrow-label', 'warn', r'>\s*[^<>{}\n]{2,40}\s*(→|&rarr;|->)\s*<', 'Arrow glued to a label. At most one, on the control that navigates away.'),
    ('slop/eyebrow', 'warn', r'tracking-(wider|widest)|letter-spacing\s*:\s*0?\.(1[2-9]|[2-9]\d*)em', 'Wide-tracked label. Uppercase eyebrows above headings are a template tell.'),
    ('slop/uppercase', 'warn', r'text-transform\s*:\s*uppercase|\buppercase\b', 'Uppercase text. Sentence case by default; only tiny status tokens.'),
    ('slop/tiny-text', 'fail', r'font-size\s*:\s*(?:[0-9]|1[01])(?:\.\d+)?px|text-\[(?:[0-9]|1[01])px\]', 'Text under 12px.'),
    ('slop/streak-guilt', 'fail', STREAK_GUILT_RE, 'Loss-framed streak copy. State what happens plainly without guilt or threat.'),
    ('slop/random-reward', 'warn', RANDOM_REWARD_RE, 'Random reward mechanic. Show what the user earns, not a lottery.'),
    ('slop/fake-stat', 'fail', FAKE_STAT_RE, PROOF_MSG),
    ('slop/unsourced-community', 'fail', COMMUNITY_STAT_RE, COMMUNITY_MSG),
    ('copy/manual-break', 'warn', r'<p\b[^>]*>[^<]*<br\b', MANUAL_BREAK_MSG),
    ('slop/fake-urgency', 'fail', r'(?i)only \d+ left|offer ends|limited time|countdown|hurry|last chance|selling fast', 'Fake urgency.'),
    ('slop/confirmshaming', 'fail', r"(?i)no thanks,? i (don'?t|like|hate|prefer)|i don'?t want to (save|win|succeed)", 'Confirmshaming decline copy. Use "Not now".'),
    ('slop/prechecked-upsell', 'fail', r'(?i)<input[^>]*type=["\']checkbox["\'][^>]*\bchecked\b[^>]*(upgrade|insurance|protect|premium|add-?on)|(?:upgrade|insurance|protect|premium|add-?on)[^>]*type=["\']checkbox["\'][^>]*\bchecked\b', 'Pre-checked upsell.'),
    ('slop/badge-inflation', 'warn', r'>\s*99\+\s*<', '99+ badge on a static element. Show the real count or nothing.'),
    ('slop/placeholder-copy', 'fail', r'(?i)lorem ipsum|john doe|jane doe|jane smith|example@example\.com|welcome back,? user|\bTODO:?\s*copy|\bacme (inc|corp)\b|feature (one|two|three)\b', 'Placeholder copy.'),
    ('slop/buzzwords', 'warn', r'(?i)\b(seamless(ly)?|supercharge|unleash|elevate your|revolutioni[sz]e|cutting-edge|next-gen(eration)?|game-?chang(er|ing)|world-class|effortless(ly)?|blazing[- ]fast|empower(s|ing)?|unlock the power|all-in-one|reimagine[d]?)\b', 'Buzzword copy. Say the mechanism.'),
    ('slop/copy-formula', 'warn', r"(?i)not just (a|an|the)? ?\w+,? it'?s|is dead\b|the future of\b|say goodbye to", 'Formulaic headline.'),
    ('slop/outline-none', 'fail', r'outline\s*:\s*(none|0)\b|outline-none', 'Outline removed. Ensure :focus-visible provides a visible ring.'),
    ('quality/clickable-div', 'fail', r'<(div|span)\b[^>]*\bonClick\b(?![^>]*(role=|tabIndex|onKeyDown))|<(div|span)\b[^>]*\bonclick=(?![^>]*(role=|tabindex))', 'Clickable div/span without role and keyboard handler. Use <button> or <a>.'),
    ('quality/zindex', 'warn', r'z-index\s*:\s*\d{4,}|z-\[?\d{4,}', 'Huge z-index. Use a z-index scale.'),
    ('quality/important', 'warn', r'!important', '!important. Fix specificity instead.'),
]
COMPILED = [(i, s, re.compile(p), m) for i, s, p, m in LINE_RULES]
WAIVER = re.compile(r'design-allow:\s*(.*)')
FLOOR = {
    'quality/img-alt', 'quality/lang', 'quality/title', 'quality/viewport', 'quality/h1',
    'quality/focus', 'quality/reduced-motion', 'quality/clickable-div', 'quality/unnamed-control', 'quality/full-bleed-padded',
    'quality/meta-description', 'type/body-size', 'quality/reduced-motion-js',
    'slop/fake-stat', 'slop/unsourced-proof', 'slop/unsourced-community', 'slop/fake-urgency',
    'slop/confirmshaming', 'slop/prechecked-upsell', 'slop/placeholder-copy', 'slop/tiny-text',
    'slop/streak-guilt',
}


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
        else:
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP]
                for f in files:
                    if os.path.splitext(f)[1].lower() in EXTS:
                        yield os.path.join(root, f)


def waived(lines, idx, rule):
    for j in (idx, idx - 1):
        if 0 <= j < len(lines):
            m = WAIVER.search(lines[j])
            if m:
                toks = re.findall(r'[A-Za-z0-9_-]+/[A-Za-z0-9_/-]+|\ball\b', m.group(1))
                if rule in toks or 'all' in toks:
                    return True
    return False


def check_file(path):
    out = []
    try:
        text = open(path, encoding='utf-8', errors='replace').read()
    except OSError:
        return out
    ext = os.path.splitext(path)[1].lower()
    lines = text.splitlines()
    is_markup = ext in {'.html', '.htm', '.jsx', '.tsx', '.vue', '.svelte'}
    is_html = ext in {'.html', '.htm'}
    is_css = ext in {'.css', '.scss'} or '<style' in text

    def add(rule, sev, line, msg):
        if rule not in FLOOR and waived(lines, line - 1, rule):
            return
        out.append({'file': path, 'line': line, 'rule': rule, 'severity': sev, 'message': msg})

    for n, line in enumerate(lines, 1):
        for rid, sev, rx, msg in COMPILED:
            if rid == 'quality/clickable-div' and not is_markup:
                continue
            if rid in ('slop/fake-stat', 'slop/unsourced-community'):
                if is_html:
                    continue
                if re.search(r'\bdata-(?:source|pending)\b', line):
                    continue
            if rid == 'copy/manual-break':
                continue
            if rid == 'quality/important' and re.search(r'(transition|animation|scroll-behavior)', line):
                continue
            hits = len(rx.findall(line)) if rid == 'slop/arrow-label' else (1 if rx.search(line) else 0)
            for _ in range(hits):
                add(rid, sev, n, msg)
        if is_markup and EMOJI.search(re.sub(r'<script[\s\S]*?</script>', '', line)):
            if not re.search(r'(?i)(aria-label|alt)=["\'][^"\']*$', line):
                add('slop/emoji', 'fail', n, 'Emoji used as icon/decoration. Use one icon set or plain text.')

    if is_html:
        _markup_checks(path, text, add)
    elif is_markup:
        for pm in re.finditer(r'(?is)<p\b[^>]*>(.*?)</p>', text):
            if re.search(r'(?i)<br\b', pm.group(1)):
                add('copy/manual-break', 'warn', text[:pm.start()].count('\n') + 1, MANUAL_BREAK_MSG)

    # outline:none is only a failure when no focus-visible ring replaces it
    has_focus_ring = bool(re.search(r':focus-visible\s*\{[^}]*(outline|box-shadow)\s*:', text) or re.search(r'focus-visible:[a-z-]*(ring|outline)', text))
    if has_focus_ring:
        for o in out:
            if o['rule'] == 'slop/outline-none':
                o['severity'] = 'warn'

    if is_html:
        low = text.lower()
        if '<!doctype' not in low[:200]:
            add('quality/doctype', 'fail', 1, 'Missing <!doctype html>.')
        if not re.search(r'<html[^>]*\blang=', low):
            add('quality/lang', 'fail', 1, 'Missing lang on <html>.')
        if not re.search(r'<title\b[^>]*>\s*[^<\s][^<]*</title>', low):
            add('quality/title', 'fail', 1, 'Missing or empty <title>.')
        if 'name="viewport"' not in low and "name='viewport'" not in low:
            add('quality/viewport', 'fail', 1, 'Missing viewport meta.')
        h1 = len(re.findall(r'<h1\b', low))
        if h1 == 0:
            add('quality/h1', 'fail', 1, 'Expected one <h1>, found 0.')
        elif h1 > 1:
            add('quality/h1', 'warn', 1, f'Expected one <h1>, found {h1}.')
        if '<main' not in low:
            add('quality/landmark', 'warn', 1, 'No <main> landmark.')
        meta_tags = re.findall(r'<meta\b[^>]*>', low)
        def meta_content(name):
            for tag in meta_tags:
                if re.search(r'(?:name|property)\s*=\s*["\']' + re.escape(name) + r'["\']', tag):
                    cm = re.search(r'content\s*=\s*["\']([^"\']*)["\']', tag)
                    if cm and cm.group(1).strip():
                        return True
            return False
        if not meta_content('description'):
            add('quality/meta-description', 'fail', 1, 'Missing meta description; add a specific share/search description.')
        if not all(meta_content(k) for k in ('og:title', 'og:description', 'og:image', 'twitter:card')):
            add('quality/social-meta', 'warn', 1, 'Missing Open Graph/Twitter meta (og:title, og:description, og:image, twitter:card).')

    js_sources = []
    if ext in {'.js', '.mjs', '.cjs', '.ts', '.jsx', '.tsx', '.vue', '.svelte'}:
        js_sources.append((0, text))
    elif is_markup:
        for sm in re.finditer(r'(?is)<script\b[^>]*>(.*?)</script>', text):
            js_sources.append((sm.start(1), sm.group(1)))
    if js_sources and not re.search(r'prefers-reduced-motion|matchMedia\s*\([^)]*reduced', '\n'.join(s for _, s in js_sources), re.I):
        for base_off, src in js_sources:
            loop = re.search(r'\b(?:requestAnimationFrame|setInterval)\s*\(', src)
            if loop:
                line = text.count('\n', 0, base_off + loop.start()) + 1
                add('quality/reduced-motion-js', 'fail', line, 'requestAnimationFrame/setInterval loop without a prefers-reduced-motion guard in the same file.')

    font_only = is_css and not re.sub(r'@font-face\s*\{[^}]*\}', '', re.sub(r'/\*.*?\*/', '', text, flags=re.S)).strip()
    if (is_css or is_markup) and not font_only:
        if not re.search(r':focus-visible|:focus\b', text):
            add('quality/focus', 'fail', 1, 'No :focus-visible styles found.')
        has_motion = re.search(r'@keyframes|transition\s*:|animation\s*:|transition-|animate-', text)
        if has_motion and not re.search(r'prefers-reduced-motion|motion-reduce|motion-safe', text):
            add('quality/reduced-motion', 'fail', 1, 'Motion without a prefers-reduced-motion path.')
        _style_checks(text, is_css, add)

    # arrow in more than one label -> escalate (warn only)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--report')
    ap.add_argument('--baseline')
    ap.add_argument('--allow', default='', help='comma-separated non-floor rule ids to suppress')
    ap.add_argument('--style', help='design brief; reads "allow: rule-id, ..." and "style-profile: standard|strict" (strict fails warnings)')
    a = ap.parse_args()
    allowed = {x.strip() for x in a.allow.split(',') if x.strip()}
    strict_style = False
    if a.style and os.path.isfile(a.style):
        for ln in open(a.style, encoding='utf-8', errors='replace'):
            m = re.match(r'\s*allow:\s*(.+)$', ln)
            if m:
                allowed |= {x.strip() for x in re.split(r'[,\s]+', m.group(1)) if '/' in x}
            m = re.match(r'\s*style-profile:\s*(standard|strict)\b', ln, re.I)
            if m and m.group(1).lower() == 'strict':
                strict_style = True
    strict = a.strict or strict_style

    findings, n_files = [], 0
    for f in iter_files(a.paths):
        n_files += 1
        findings += check_file(f)

    ignored = sorted(allowed & FLOOR)
    allowed -= FLOOR
    findings = [o for o in findings if o['rule'] not in allowed]
    if ignored:
        print('note: floor rules cannot be waived: ' + ', '.join(ignored), file=sys.stderr)

    if a.report:
        with open(a.report, 'w') as fh:
            json.dump(findings, fh, indent=2)

    key = lambda o: (o['file'], o['rule'], o['message'])
    if a.baseline:
        with open(a.baseline) as fh:
            base = {key(o) for o in json.load(fh)}
        findings = [o for o in findings if key(o) not in base]

    fails = [o for o in findings if o['severity'] == 'fail']
    warns = [o for o in findings if o['severity'] == 'warn']

    if a.json:
        print(json.dumps({'files': n_files, 'fail': len(fails), 'warn': len(warns), 'findings': findings}, indent=2))
    else:
        for o in sorted(findings, key=lambda o: (o['file'], o['line'])):
            tag = 'FAIL' if o['severity'] == 'fail' else 'warn'
            print(f"{tag} {o['file']}:{o['line']} {o['rule']}: {o['message']}")
        scope = 'new ' if a.baseline else ''
        print(f"\n{n_files} files, {len(fails)} {scope}failures, {len(warns)} {scope}warnings")

    sys.exit(2 if fails or (strict and warns) else 0)


if __name__ == '__main__':
    main()
