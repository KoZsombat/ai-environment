#!/usr/bin/env python3
"""product-ui lint: static check for AI-slop tells and UI quality basics.

Usage:
  python design_lint.py <file-or-dir> [more paths] [--strict] [--json]
  python design_lint.py src/ --report baseline.json     # save a baseline
  python design_lint.py src/ --baseline baseline.json   # fail only on NEW findings (update mode)

Scans .html .htm .css .scss .jsx .tsx .js .ts .vue .svelte. Offline, no dependencies.
Exit 0 = clean (or warnings only), 2 = failures (or new failures vs baseline). --strict makes warnings fail.
Waive a line with:  design-allow: rule-id reason   (in a comment on that line or the line above)
"""
import argparse, bisect, json, os, re, sys
from html.parser import HTMLParser

EXTS = {'.html', '.htm', '.css', '.scss', '.jsx', '.tsx', '.js', '.ts', '.vue', '.svelte'}
SKIP = {'node_modules', '.git', 'dist', 'build', '.next', 'out', '.cache', '__pycache__'}
EMOJI = re.compile('(?!(?:[\u2605\u2606\u2B50\u2729\u272D\u272E\u272F]))[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\u2705\u274C]')
HEX = re.compile(r'#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')

PROOF_MSG = 'Possibly invented stat. Source it (data-source), mark it data-pending, or remove it.'
PROOF_BLOCK_MSG = 'Unsourced proof block (review/testimonial/rating). Add data-source, mark data-pending, or remove it.'
COMMUNITY_MSG = 'Unsourced community/member count. Source it (data-source), mark it data-pending, or remove it.'
MANUAL_BREAK_MSG = 'Manual line break inside body copy; use a separate paragraph.'
STREAK_GUILT_RE = (
    r"(?i)(?:\b(?:don(?:['’]|&(?:apos|rsquo);)t|do not)\s+(?:lose|break)\s+your\s+(?:\d+-?day\s+)?(?:streak|progress)\b"
    r"|\byour\s+(?:\d+-?day\s+)?streak\s+(?:is\s+about\s+to|will)\s+(?:end|reset|break)\b"
    r"|\byou(?:(?:['’]|&(?:apos|rsquo);)(?:ll|re\s+about\s+to)|\s+will|\s+are\s+about\s+to)\s+lose\s+your\s+(?:\d+-?day\s+)?(?:streak|progress)\b"
    r"|\blose\s+your\s+(?:\d+-?day\s+)?streak\b)"
)
RANDOM_REWARD_RE = r'(?i)\b(?:spin[\s-]+to[\s-]+win|loot\s*box(?:es)?|mystery\s+(?:box(?:es)?|drops?)|lucky\s+draws?|random\s+rewards?)\b'
# Aggregate community-proof counts only (comma-grouped, k/m, or 3+ digits); a user's own
# "1 member" or "2 active streaks" stays out.
COMMUNITY_STAT_RE = (
    r'(?i)(?<![\w$\u20ac\u00a3#.-])(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?\s*[km]|\d{3,})\+?\s+'
    r'(?:(?:active\s+)?(?:members|learners|students|users|streaks)|online)\b'
)
COMMUNITY_STAT_RX = re.compile(COMMUNITY_STAT_RE)
# Numeric/availability claims plus invented social proof. Widths stay narrow enough to
# miss UI counts such as "Showing all 6 projects" while catching the planted phrases.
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


def _check_markup_proof(path, text, lines, add):
    builder = _TreeBuilder()
    try:
        builder.feed(text)
        builder.close()
    except Exception:
        return
    root = builder.root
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
    def brs_in(node):
        found = []
        for ch in node.children:
            if isinstance(ch, _Node):
                if ch.tag == 'br':
                    found.append(ch)
                else:
                    found.extend(brs_in(ch))
        return found
    def walk_p(node):
        if node.tag in SKIP_TEXT:
            return
        if node.tag == 'p':
            brs = brs_in(node)
            if brs:
                for br in brs:
                    add('copy/manual-break', 'fail', br.line, MANUAL_BREAK_MSG)
        for ch in node.children:
            if isinstance(ch, _Node):
                walk_p(ch)
    walk_p(root)

# (id, severity, regex, message, flags)
LINE_RULES = [
    ('slop/gradient-text', 'fail', r'background-clip\s*:\s*text|bg-clip-text|text-transparent', 'Gradient text. Use solid ink; get emphasis from weight or size.'),
    ('slop/gradient', 'warn', r'(linear|radial|conic)-gradient\(|bg-gradient-to-|from-\w+-\d+', 'Decorative gradient. Allowed only as a masked fade, data encoding, or one deliberate hero glow.'),
    ('slop/aurora', 'warn', r'blur\(\s*(4\d|[5-9]\d|\d{3,})px\)|blur-(3xl|2xl)', 'Large blur (aurora/glow blob).'),
    ('slop/glass', 'warn', r'backdrop-filter|backdrop-blur', 'Backdrop blur. Fine for a sticky header or tab bar; not decoration.'),
    ('slop/pulse', 'fail', r'animate-(pulse|ping|bounce)|@keyframes\s+(pulse|ping|blink)|animation\s*:[^;]*\b(pulse|ping|blink)\b', 'Pulsing/blinking element. Animate only an in-flight process.'),
    ('slop/transition-all', 'fail', r'transition\s*:\s*all\b|transition-all\b', 'transition: all. List the properties that change.'),
    ('slop/hover-scale', 'fail', r':hover[^{]*\{[^}]*transform\s*:[^;}]*scale\(|hover:scale-', 'Hover scale. Use a tone step; keep scale for :active press feedback.'),
    ('slop/purple', 'warn', r'#(?:[6-9a-f][0-9a-f]){0}(?:7c3aed|8b5cf6|a855f7|6d28d9|6366f1|4f46e5|a78bfa|9333ea|c084fc)\b|(?:purple|violet|indigo|fuchsia)-\d{3}', 'Default purple/indigo/violet. Choose an accent the subject earns.'),
    ('slop/middle-dot', 'fail', r'\S\s[·•]\s\S|&middot;|&bull;', 'Middle-dot string joining words. Use commas, lines, or separate elements.'),
    ('slop/arrow-label', 'warn', r'>\s*[^<>{}\n]{2,40}\s*(→|&rarr;|->)\s*<', 'Arrow glued to a label. At most one, on the control that navigates away.'),
    ('slop/eyebrow', 'warn', r'tracking-(wider|widest)|letter-spacing\s*:\s*0?\.(1[2-9]|[2-9]\d*)em', 'Wide-tracked label. Uppercase eyebrows above headings are a template tell.'),
    ('slop/uppercase', 'warn', r'text-transform\s*:\s*uppercase|\buppercase\b', 'Uppercase text. Sentence case by default; only tiny status tokens.'),
    ('slop/tiny-text', 'fail', r'font-size\s*:\s*(?:[0-9]|1[01])(?:\.\d+)?px|text-\[(?:[0-9]|1[01])px\]', 'Text under 12px.'),
    ('stack/tailwind-raw-color', 'fail', r'\b(?:bg|text|border(?:-[trblxy])?|ring|fill|stroke|from|via|to)-\[(?:#|rgb\(|hsl\(|oklch\()', 'Tailwind arbitrary raw colour. Use a theme token utility from @theme.'),
    ('stack/tailwind-arbitrary-value', 'warn', r'\b[a-z][a-z0-9-]*-\[[^\]\s]+(?:\([^)]*\)[^\]\s]*)?\]', 'Tailwind arbitrary value; use a theme token or scale utility (documented exception only).'),
    ('stack/tailwind-default-palette', 'warn', r'\b(?:bg|text|border(?:-[trblxy])?|ring|fill|stroke|from|via|to|divide)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d{2,3}\b', 'Default Tailwind palette class; use the project token utility from @theme.'),
    ('slop/fake-stat', 'fail', FAKE_STAT_RE, PROOF_MSG),
    ('slop/streak-guilt', 'fail', STREAK_GUILT_RE, 'Loss-framed streak copy. State what happens plainly without guilt or threat.'),
    ('slop/random-reward', 'warn', RANDOM_REWARD_RE, 'Random reward mechanic. Show what the user earns, not a lottery.'),
    ('slop/unsourced-community', 'fail', COMMUNITY_STAT_RE, COMMUNITY_MSG),
    ('copy/manual-break', 'fail', r'<p\b[^>]*>[^<]*<br\b', MANUAL_BREAK_MSG),
    ('slop/fake-urgency', 'fail', r'(?i)only \d+ left|offer ends|limited time|countdown|hurry|last chance|selling fast', 'Fake urgency.'),
    ('slop/confirmshaming', 'fail', r"(?i)no thanks,? i (don'?t|like|hate|prefer)|i don'?t want to (save|win|succeed)", 'Confirmshaming decline copy. Use "Not now".'),
    ('slop/prechecked-upsell', 'fail', r'(?i)<input[^>]*type=["\']checkbox["\'][^>]*\bchecked\b[^>]*(upgrade|insurance|protect|premium|add-?on)|(?:upgrade|insurance|protect|premium|add-?on)[^>]*type=["\']checkbox["\'][^>]*\bchecked\b', 'Pre-checked upsell.'),
    ('slop/badge-inflation', 'warn', r'>\s*99\+\s*<', '99+ badge on a static element. Show the real count or nothing.'),
    ('slop/placeholder-copy', 'fail', r'(?i)lorem ipsum|john doe|jane doe|jane smith|example@example\.com|welcome back,? user|\bTODO:?\s*copy|\bacme (inc|corp)\b|feature (one|two|three)\b', 'Placeholder copy.'),
    ('slop/buzzwords', 'warn', r'(?i)\b(seamless(ly)?|supercharge|unleash|elevate your|revolutioni[sz]e|cutting-edge|next-gen(eration)?|game-?chang(er|ing)|world-class|effortless(ly)?|blazing[- ]fast|empower(s|ing)?|unlock the power|all-in-one|reimagine[d]?)\b', 'Buzzword copy. Say the mechanism.'),
    ('slop/copy-formula', 'warn', r"(?i)not just (a|an|the)? ?\w+,? it'?s|is dead\b|the future of\b|say goodbye to", 'Formulaic headline.'),
    ('slop/outline-none', 'warn', r'outline\s*:\s*(none|0)\b|outline-none', 'Outline removed. Make sure :focus-visible provides a ring.'),
    ('quality/clickable-div', 'fail', r'<(div|span)\b[^>]*\bonClick\b(?![^>]*(role=|tabIndex|onKeyDown))|<(div|span)\b[^>]*\bonclick=(?![^>]*(role=|tabindex))', 'Clickable div/span without role and keyboard handler. Use <button> or <a>.'),
    ('quality/img-alt', 'fail', r'<img\b(?![^>]*\balt\s*=)[^>]*>', '<img> without alt (use alt="" if decorative).'),
    ('quality/img-size', 'warn', r'<img\b(?![^>]*\bwidth\s*=)(?![^>]*\bstyle=)[^>]*>', '<img> without width/height (layout shift).'),
    ('quality/zindex', 'warn', r'z-index\s*:\s*\d{4,}|z-\[?\d{4,}', 'Huge z-index. Use a z-index scale.'),
    ('quality/important', 'warn', r'!important', '!important. Fix specificity instead.'),
    ('quality/placeholder-label', 'warn', r'<input\b(?![^>]*(aria-label|aria-labelledby|\bid=))[^>]*\bplaceholder=', 'Input with placeholder but no id/aria-label (placeholder is not a label).'),
]
COMPILED = [(i, s, re.compile(p), m) for i, s, p, m in LINE_RULES]
WAIVER = re.compile(r'design-allow:\s*([\w/\-,\s]+)')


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
            if m and (rule in m.group(1) or 'all' in m.group(1)):
                return True
    return False


CSS_URL_RE = re.compile(r"(?is)(?<![\w-])url\(\s*(?:\"([^\"]{1,500})\"|'([^']{1,500})'|([^)\"'\s]{1,500}))\s*\)")


def _check_art_assets(path, text, add):
    base = os.path.dirname(os.path.abspath(path))

    def check_ref(value, line, what='art asset'):
        value = (value or '').strip()
        if not value or value.startswith(('data:', '#', 'var(', '{{')):
            return
        if re.match(r'^(?:https?:)?//', value, re.I):
            add('quality/art-remote', 'fail', line, f'Remote image URL is refused for {what}: {value[:80]}')
            return
        candidate = value.split('?', 1)[0].split('#', 1)[0].replace('\\', '/')
        if not os.path.isfile(os.path.join(base, candidate)):
            add('quality/art-missing', 'fail', line, f'Local {what} not found: {value[:80]}')

    for m in re.finditer(r'(?is)<img\b[^>]*>', text):
        tag = m.group(0)
        line = text[:m.start()].count('\n') + 1
        for attr in ('src', 'srcset'):
            am = re.search(r'(?is)\b' + attr + r'\s*=\s*["\']([^"\']+)["\']', tag)
            if not am:
                continue
            if attr == 'srcset':
                for part in am.group(1).split(','):
                    bits = part.strip().split()
                    if bits:
                        check_ref(bits[0], line, 'image')
            else:
                check_ref(am.group(1), line, 'image')

    for m in re.finditer(r'(?is)<[a-z][^>]*\bdata-art\s*=\s*["\'](scene|image|generate)["\'][^>]*>', text):
        tag = m.group(0)
        line = text[:m.start()].count('\n') + 1
        mode = m.group(1).lower()
        if not re.search(r'(?is)\bdata-focal\s*=\s*["\']\d{1,3}%\s+\d{1,3}%["\']', tag):
            add('quality/art-contract', 'fail', line, 'Art backdrop needs data-focal="50% 40%" so the crop has a focal point.')
        if not re.search(r'(?is)\bdata-contrast\s*=\s*["\'](?:scrim|panel|contained)["\']', tag):
            add('quality/art-contract', 'fail', line, 'Art backdrop needs data-contrast="scrim|panel|contained" to state how text stays readable.')
        has_role = bool(
            re.search(r'(?is)\baria-hidden\s*=\s*["\']true["\']', tag)
            or (re.search(r'(?is)\brole\s*=\s*["\']img["\']', tag) and re.search(r'(?is)\baria-label\s*=\s*["\'][^"\']+["\']', tag))
        )
        if not has_role:
            following = text[m.end():m.end() + 900]
            has_decorative_image = mode == 'image' and bool(
                re.search(r'(?is)^<img\b', tag) and re.search(r'(?is)\balt\s*=', tag)
                or re.search(r'(?is)<img\b[^>]*\balt\s*=', following)
            )
            if not has_decorative_image:
                add('quality/art-role', 'fail', line, 'Art backdrop needs aria-hidden="true", role="img" + aria-label, or a local <img> with alt.')

    ext = os.path.splitext(path)[1].lower()
    css_chunks = []
    if ext in ('.css', '.scss'):
        css_chunks.append((text, 0))
    else:
        for sm in re.finditer(r'(?is)<style[^>]*>(.*?)</style>', text):
            css_chunks.append((sm.group(1), text[:sm.start(1)].count('\n')))
    for chunk, base_line in css_chunks:
        for m in CSS_URL_RE.finditer(chunk):
            value = next((g for g in m.groups() if g is not None), '').strip()
            if not value or value.startswith(('data:', '#')):
                continue
            check_ref(value, base_line + chunk[:m.start()].count('\n') + 1, 'background asset')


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

    def add(rule, sev, line, msg, advisory=False):
        if not waived(lines, line - 1, rule):
            out.append({'file': path, 'line': line, 'rule': rule, 'severity': sev, 'message': msg, 'advisory': advisory})

    # token files may legitimately hold gradients/hex: skip gradient + raw colour checks inside :root blocks
    for n, line in enumerate(lines, 1):
        for rid, sev, rx, msg in COMPILED:
            if rid in ('quality/clickable-div', 'quality/img-alt', 'quality/img-size', 'quality/placeholder-label') and not is_markup:
                continue
            if rid.startswith('stack/tailwind-') and not is_markup:
                continue
            if rid == 'slop/fake-stat':
                if is_html:
                    continue  # markup pages use the element/provenance-aware scan below
                if re.search(r'\bdata-(?:source|pending)\b', line):
                    continue
            if rid == 'slop/unsourced-community':
                if is_html:
                    continue  # markup pages use the element/provenance-aware scan below
                if re.search(r'\bdata-(?:source|pending)\b', line):
                    continue
            if rid == 'copy/manual-break':
                continue  # handled by the element/tree scan for markup below
            hits = len(rx.findall(line)) if rid == 'slop/arrow-label' else (1 if rx.search(line) else 0)
            if rid == 'quality/important' and re.search(r'(transition|animation|scroll-behavior)', line):
                continue  # standard reduced-motion reset
            for _ in range(hits):
                add(rid, sev, n, msg)
        if is_markup and EMOJI.search(re.sub(r'<script[\s\S]*?</script>', '', line)):
            if not re.search(r'(?i)(aria-label|alt)=["\'][^"\']*$', line):
                add('slop/emoji', 'fail', n, 'Emoji used as icon/decoration. Use one icon set.')

    if is_html:
        _check_markup_proof(path, text, lines, add)
    elif is_markup:
        for pm in re.finditer(r'(?is)<p\b[^>]*>(.*?)</p>', text):
            if re.search(r'(?i)<br\b', pm.group(1)):
                add('copy/manual-break', 'fail', text[:pm.start()].count('\n') + 1, MANUAL_BREAK_MSG)
    if is_markup or is_css:
        _check_art_assets(path, text, add)

    # arrow in more than one label -> escalate
    arrows = [o for o in out if o['rule'] == 'slop/arrow-label']
    if len(arrows) >= 2:
        for o in arrows:
            o['severity'] = 'fail'
            o['message'] = 'Arrows on multiple labels. Keep at most one on the page.'

    if ext in {'.html', '.htm'}:
        low = text.lower()
        selects = list(re.finditer(r'(?is)<select\b[^>]*>', text))
        if selects:
            if not re.search(r'(?i)(?:appearance\s*:\s*none|appearance-none|appearance\s*:\s*base-select)', text):
                add('quality/select-arrow', 'fail', text[:selects[0].start()].count('\n') + 1,
                    'Select keeps the native arrow. Use appearance:none with a positioned chevron inset 14px and padding-right:40px.')
            else:
                for sm in selects:
                    tag = sm.group(0)
                    im = re.search(r'(?i)style=["\']([^"\']*)', tag)
                    if not im:
                        continue
                    st = im.group(1)
                    line = text[:sm.start()].count('\n') + 1
                    if not re.search(r'(?i)appearance\s*:\s*none', st) and not re.search(r'(?i)appearance\s*:\s*none', text):
                        add('quality/select-arrow', 'fail', line, 'Inline-styled select needs appearance:none + positioned chevron.')
                    pr = re.search(r'(?i)padding-right\s*:\s*([0-9.]+)px', st)
                    if pr and float(pr.group(1)) < 40:
                        add('quality/select-arrow', 'fail', line,
                            f'Select padding-right is {pr.group(1)}px; needs at least 40px so the chevron never sits against the edge.')
                    if im and not re.search(r'(?i)padding(?:-right)?\s*:', st):
                        add('quality/select-arrow', 'fail', line, 'Inline-styled select needs padding-right:40px for the chevron.')
        if re.search(r'(?is)<hr\b[^>]*>\s*<hr\b', text):
            hm = re.search(r'(?is)<hr\b[^>]*>\s*<hr\b', text)
            add('quality/double-divider', 'fail', text[:hm.start()].count('\n') + 1,
                'Two consecutive divider lines. Keep one rule between sections/rows.')
        if '<!doctype' not in low[:200]:
            add('quality/doctype', 'fail', 1, 'Missing <!doctype html>.')
        if not re.search(r'<html[^>]*\blang=', low):
            add('quality/lang', 'fail', 1, 'Missing lang on <html>.')
        if 'name="viewport"' not in low and "name='viewport'" not in low:
            add('quality/viewport', 'fail', 1, 'Missing viewport meta.')
        h1 = len(re.findall(r'<h1\b', low))
        if h1 != 1:
            add('quality/h1', 'fail' if h1 == 0 else 'warn', 1, f'Expected one <h1>, found {h1}.')
        if '<main' not in low:
            add('quality/landmark', 'warn', 1, 'No <main> landmark.')
        if not re.search(r'<link[^>]+rel=["\']?icon\b', low):
            add('quality/favicon', 'warn', 1, 'No favicon declared. Add a data-URI SVG icon matching the brand mark.')
        m = re.search(r'(?is)<h1[^>]*>(.*?)</h1>', text)
        if m:
            words = len(re.sub(r'<[^>]+>', ' ', m.group(1)).split())
            if words > 12:
                add('copy/headline-long', 'fail', 1, f'H1 has {words} words. Aim for 3-7.')
            elif words > 8:
                add('copy/headline-long', 'warn', 1, f'H1 has {words} words. Aim for 3-7.')
        for hm in re.finditer(r'(?is)<h[1-6]\b[^>]*>.*?</h[1-6]>', text):
            if re.search(r'(?i)<(?:em|i)\b', hm.group(0)):
                add('slop/italic-headline', 'fail', text[:hm.start()].count('\n') + 1, 'Italic emphasis word inside a heading. Keep the heading in one voice.')
        for sm in re.finditer(r'(?is)<svg\b[^>]*preserveAspectRatio\s*=\s*["\']none["\'][^>]*>.*?</svg>', text):
            if re.search(r'(?i)<circle\b', sm.group(0)):
                add('quality/distorted-marker', 'fail', text[:sm.start()].count('\n') + 1, 'SVG uses preserveAspectRatio="none" with a <circle>; circles render as ovals. Use uniform scaling or a CSS dot.')

    if is_css or is_markup:
        if not re.search(r':focus-visible|focus-visible:|focus:ring|:focus\b', text) and (is_css or ext in {'.html', '.htm'}):
            add('quality/focus', 'fail', 1, 'No :focus-visible styles found.')
        has_motion = re.search(r'@keyframes|transition\s*:|animation\s*:|transition-|animate-', text)
        if has_motion and not re.search(r'prefers-reduced-motion|motion-reduce|motion-safe', text):
            add('quality/reduced-motion', 'fail', 1, 'Motion without a prefers-reduced-motion path.')
        landing = bool(re.search(r'(?is)<body\b[^>]*\bdata-surface\s*=\s*["\']landing["\']', text))
        if landing and not re.search(r'@keyframes\s+[\w-]+|animation\s*:', text):
            add('quality/landing-motion', 'fail', 1, 'Landing page has no purposeful animation. Add one entrance/orbit/interaction motion and a reduced-motion path (references/motion.md).')
        if landing and is_markup:
            for lm in re.finditer(r'(?is)<a\b[^>]*\bhref\s*=\s*["\']([^"\']+)["\']', text):
                href = lm.group(1).strip()
                target = href.split('#', 1)[0].split('?', 1)[0].lower()
                if target.endswith(('.md', '.markdown')):
                    add('quality/markdown-download', 'fail', text[:lm.start()].count('\n') + 1,
                        'Landing page links a raw Markdown file. Embed quickstart/skills/proof data in the page or link rendered HTML/external repo; no .md downloads (references/build-guide.md).')
        if landing:
            numbered = re.search(r'(?is)>\s*0?\d{1,2}\s*(?:/|·|\.)\s*[A-Za-z][^<]{0,40}<', text)
            for am in re.finditer(r'(?is)<a\b[^>]*\bhref\s*=\s*["\']https?://[^"\']+["\'][^>]*>', text):
                tag = am.group(0)
                if not re.search(r'(?is)\btarget\s*=\s*["\']_blank["\']', tag):
                    add('quality/external-link-target', 'fail', text[:am.start()].count('\n') + 1,
                        'External link does not open in a new tab. Add target="_blank" and rel="noopener noreferrer" (references/premium.md).')
                    break
            numbered_step = re.search(r'(?is)\bclass\s*=\s*["\'][^"\']*\b(?:step-number|section-number|section-index)\b[^"\']*["\'][^>]*>\s*0?\d', text)
            if numbered or numbered_step:
                m = numbered or numbered_step
                add('quality/numbered-section-label', 'fail', text[:m.start()].count('\n') + 1,
                    'Numbered section/step label on a landing page. Use plain short names like "Quickstart" and let headings carry order; reserve numbers for real data (references/premium.md).')
            mode_m = re.search(r'(?is)<html\b[^>]*\bdata-theme\s*=\s*["\'](dark|light)["\']', text)
            if mode_m:
                mode = mode_m.group(1).lower()
                alt = 'light' if mode == 'dark' else 'dark'
                alt_theme = re.search(r'(?is)data-theme\s*=\s*["\']' + alt + r'["\']', text)
                auto_or_toggle = re.search(r'(?is)theme-toggle|prefers-color-scheme|content\s*=\s*["\']dark lig[ht]', text)
                if alt_theme or auto_or_toggle:
                    add('quality/unrequested-theme', 'fail', text[:mode_m.start()].count('\n') + 1,
                        f'{mode}-only landing page includes an unrequested {alt} theme or theme switch. Build only the requested mode; remove the alternate theme CSS, toggle, query switch and prefers-color-scheme swap (references/premium.md).')
            for sm in re.finditer(r'(?is)border-(?:left|right|top|bottom)\s*:\s*[2-9](?:\.\d+)?px\s+solid\s+([^;}\n]+)', text):
                val = sm.group(1).strip()
                if not re.search(r'(?is)var\(--border|transparent|currentcolor', val):
                    add('quality/accent-stripe', 'fail', text[:sm.start()].count('\n') + 1,
                        'Coloured accent stripe/border on a landing page. Use hairlines and put accent colour on type, CTA, links or data marks only (references/premium.md).')
                    break
        hm = re.search(r'(?is)<header\b([^>]*)>', text)
        if hm and is_markup:
            header_line = text[:hm.start()].count('\n') + 1
            cls_m = re.search(r'(?is)\bclass\s*=\s*["\']([^"\']+)', hm.group(1))
            header_classes = cls_m.group(1).split() if cls_m else []
            css_chunks = []
            for sm in re.finditer(r'(?is)<style[^>]*>(.*?)</style>', text):
                css_chunks.append(sm.group(1))
            if ext in ('.css', '.scss'):
                css_chunks.append(text)
            sticky = False
            for chunk in css_chunks:
                for rule in re.finditer(r'(?s)([^{}]+)\{([^{}]*)\}', chunk):
                    sel, body = rule.group(1), rule.group(2)
                    if not re.search(r'position\s*:\s*(?:sticky|fixed)', body):
                        continue
                    if re.search(r'(?i)\bheader\b', sel) or any(re.search(r'(?<![\w-])\.' + re.escape(c) + r'(?![\w-])', sel) for c in header_classes):
                        sticky = True
                        break
                if sticky:
                    break
            if not sticky:
                add('quality/sticky-header', 'fail' if landing else 'warn', header_line,
                    'Top header is not sticky/fixed. Add position:sticky with a stuck state and scroll-margin-top (references/motion.md).', advisory=not landing)

    if is_css:
        radii = set(re.findall(r'border-radius\s*:\s*([0-9.]+(?:px|rem))', text))
        radii.discard('0px')
        if len(radii) > 4:
            add('token/radius-scale', 'warn', 1, f'{len(radii)} distinct radii ({", ".join(sorted(radii))}). Keep to at most 4.', advisory=True)
        sizes = set(re.findall(r'font-size\s*:\s*([0-9.]+px)', text))
        if len(sizes) > 9:
            add('token/type-scale', 'warn', 1, f'{len(sizes)} distinct px font sizes. Use one scale.', advisory=True)
        # raw hex outside token blocks
        stripped = re.sub(r'(?s):root[^{]*\{.*?\}', '', text)
        stripped = re.sub(r'(?s)\[data-theme[^\]]*\][^{]*\{.*?\}', '', stripped)
        stripped = re.sub(r'(?s)@media[^{]*prefers-color-scheme[^{]*\{\s*:root[^{]*\{.*?\}\s*\}', '', stripped)
        raw = HEX.findall(stripped)
        if len(raw) > 6:
            add('token/raw-color', 'warn', 1, f'{len(raw)} raw hex colours outside token blocks. Use variables.', advisory=True)
        if re.search(r'(?i)(?<![\w-])background(?:-color)?\s*:\s*(#fff(?:fff)?|white)\s*;', stripped) and re.search(r'(?i)\bbody\b[^{]*\{[^}]*background(?:-color)?\s*:\s*(#fff(?:fff)?|white)', stripped):
            add('quality/pure-white', 'warn', 1, 'Body is pure white. Tint toward the brand hue.')
        if re.search(r'(?i)\bbody\b[^{]*\{[^}]*(?:color\s*:\s*(#000(?:000)?|black))', stripped):
            add('quality/pure-black-text', 'warn', 1, 'Pure black text. Use a tinted near-black.')
        # border + shadow on the same rule
        for m in re.finditer(r'(?s)([^{}]+)\{([^{}]*)\}', stripped):
            body = m.group(2)
            if re.search(r'(?<![\w-])border(?:-color)?\s*:\s*[^;]*\d+px', body) and re.search(r'box-shadow\s*:\s*[^;]*\d+px\s+\d+px\s+\d+px', body):
                add('slop/shadow-border', 'warn', stripped[:m.start()].count('\n') + 1, 'Border and blurred shadow on the same box. Use a ring inside the shadow stack or pick one.', advisory=True)
                break

    # repeated identical-card grid
    if is_markup and len(re.findall(r'(?i)grid-cols-3|repeat\(3,\s*1fr\)|repeat\(auto-fit', text)) and len(re.findall(r'(?i)rounded-(xl|2xl|3xl)', text)) >= 3:
        add('slop/card-grid', 'warn', 1, 'Likely three identical rounded cards in a grid. Vary size/structure or use a list/table.', advisory=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--report')
    ap.add_argument('--baseline')
    ap.add_argument('--allow', default='', help='comma-separated rule ids to suppress (style overrides)')
    ap.add_argument('--style', help='STYLE.md; reads a line like "allow: slop/gradient, slop/uppercase"')
    a = ap.parse_args()
    allowed = {x.strip() for x in a.allow.split(',') if x.strip()}
    if a.style and os.path.isfile(a.style):
        for ln in open(a.style, encoding='utf-8', errors='replace'):
            m = re.match(r'\s*allow:\s*(.+)$', ln)
            if m:
                allowed |= {x.strip() for x in re.split(r'[,\s]+', m.group(1)) if '/' in x}

    findings = []
    n_files = 0
    for f in iter_files(a.paths):
        n_files += 1
        findings += check_file(f)

    # floor rules can never be waived by a style profile
    FLOOR = {'quality/img-alt', 'quality/focus', 'quality/reduced-motion', 'quality/clickable-div', 'quality/viewport', 'quality/lang',
             'quality/art-remote', 'quality/art-missing', 'quality/art-contract', 'quality/art-role',
             'slop/fake-stat', 'slop/unsourced-proof', 'slop/fake-urgency', 'slop/confirmshaming', 'slop/prechecked-upsell', 'slop/placeholder-copy', 'slop/tiny-text',
             'slop/streak-guilt', 'slop/unsourced-community'}
    ignored = sorted(allowed & FLOOR)
    allowed -= FLOOR
    findings = [o for o in findings if o['rule'] not in allowed]
    if ignored:
        print('note: floor rules cannot be waived by a style: ' + ', '.join(ignored), file=sys.stderr)

    if a.report:
        json.dump(findings, open(a.report, 'w'), indent=2)

    key = lambda o: (o['file'], o['rule'], o['message'])
    if a.baseline:
        base = {key(o) for o in json.load(open(a.baseline))}
        findings = [o for o in findings if key(o) not in base]

    fails = [o for o in findings if o['severity'] == 'fail']
    warns = [o for o in findings if o['severity'] == 'warn']

    if a.json:
        print(json.dumps({'files': n_files, 'fail': len(fails), 'warn': len(warns), 'findings': findings}, indent=2))
    else:
        for o in sorted(findings, key=lambda o: (o['file'], o['line'])):
            tag = 'FAIL' if o['severity'] == 'fail' else 'warn'
            adv = ' [advisory]' if o['advisory'] else ''
            print(f"{tag} {o['file']}:{o['line']} {o['rule']}{adv}: {o['message']}")
        scope = 'new ' if a.baseline else ''
        print(f"\n{n_files} files, {len(fails)} {scope}failures, {len(warns)} {scope}warnings")

    bad = fails or (a.strict and warns)
    sys.exit(2 if bad else 0)


if __name__ == '__main__':
    main()
