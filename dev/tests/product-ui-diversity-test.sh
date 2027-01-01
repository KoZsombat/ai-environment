#!/bin/sh
# Diversity proof: five varied briefs -> floor-clean neutral prototypes with structurally distinct outputs.
# usage: sh dev/tests/product-ui-diversity-test.sh
# Optional: EVIDENCE_DIR=/path sh dev/tests/product-ui-diversity-test.sh copies contact sheet + screenshots there.

set -u
export PYTHONDONTWRITEBYTECODE=1

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/product-ui"
BRIEFS="$SKILL/fixtures/briefs"
pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

has_chrome() {
  [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ] && return 0
  [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] && return 0
  command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1
}

count=0
for b in "$BRIEFS"/*.json; do
  [ -f "$b" ] || continue
  count=$((count + 1))
  n=$(basename "$b" .json)
  if python3 "$SKILL/scripts/scaffold.py" --brief "$b" --out "$tmp/$n" >"$tmp/$n.scaffold.txt" 2>&1; then
    ok "$n: scaffold runs"
  else
    bad "$n: scaffold failed: $(tail -n 2 "$tmp/$n.scaffold.txt" | tr '\n' ' ')"
    continue
  fi
  if python3 "$SKILL/scripts/design_lint.py" "$tmp/$n" >"$tmp/$n.lint.txt" 2>&1; then
    ok "$n: floor lint passes"
    truth "$n: zero floor failures" grep -q '0 failures' "$tmp/$n.lint.txt"
  else
    bad "$n: lint failed: $(tail -n 2 "$tmp/$n.lint.txt" | tr '\n' ' ')"
  fi
  if python3 "$SKILL/scripts/assets_check.py" "$tmp/$n" >"$tmp/$n.assets.txt" 2>&1; then
    ok "$n: assets_check passes"
  else
    bad "$n: assets_check failed: $(tail -n 2 "$tmp/$n.assets.txt" | tr '\n' ' ')"
  fi
  if command -v bun >/dev/null 2>&1 && has_chrome; then
    scheme=$(python3 -c "import json,sys; print('dark' if json.load(open(sys.argv[1])).get('mode')=='dark' else 'light')" "$b")
    if bun "$SKILL/scripts/check.mjs" "$tmp/$n/index.html" --scheme "$scheme" --out "$tmp/shots/$n" --json "$tmp/shots/$n/report.json" >"$tmp/$n.check.txt" 2>&1; then
      ok "$n: browser check ($scheme) passes"
      truth "$n: desktop and mobile ok" sh -c "grep -q 'desktop 1440x900 $scheme: ok' '$tmp/$n.check.txt' && grep -q 'mobile 390x844 $scheme: ok' '$tmp/$n.check.txt'"
    else
      bad "$n: browser check failed: $(tail -n 3 "$tmp/$n.check.txt" | tr '\n' ' ')"
    fi
  fi
done
truth "five diversity briefs present" test "$count" -eq 5

# Prompts behave like normal client briefs: concrete references with likes/dislikes and hates.
if python3 - "$BRIEFS" <<'PY' >/dev/null 2>&1
import json, os, sys
briefs = sys.argv[1]
for name in sorted(os.listdir(briefs)):
    if not name.endswith('.json'):
        continue
    b = json.load(open(os.path.join(briefs, name)))
    refs = b.get('references')
    if not isinstance(refs, list) or not refs:
        raise SystemExit(f'{name}: missing references')
    for ref in refs:
        if not isinstance(ref, dict) or not (ref.get('like') or '').strip() or not (ref.get('dislike') or '').strip():
            raise SystemExit(f'{name}: reference needs like and dislike')
        if not (ref.get('site') or ref.get('url') or '').startswith('https://'):
            raise SystemExit(f'{name}: reference needs an https site')
    if not isinstance(b.get('hates'), list) or not b.get('hates'):
        raise SystemExit(f'{name}: missing hates')
    if not (b.get('font_reason') or '').strip():
        raise SystemExit(f'{name}: missing font_reason')
PY
then
  ok "diversity briefs carry reference likes/dislikes, hates and font reasons"
else
  bad "diversity briefs lack normal prompt detail (references, likes/dislikes, hates, font reasons)"
fi

# Structural divergence: token and HTML signatures, section/row counts, radii/density.
if python3 - "$tmp" "$BRIEFS" <<'PY' >"$tmp/signatures.txt" 2>"$tmp/signatures.err"
import hashlib, json, os, re, sys

tmp, briefs = sys.argv[1], sys.argv[2]
sigs = []
for name in sorted(os.listdir(briefs)):
    if not name.endswith('.json'):
        continue
    slug = name[:-5]
    root = os.path.join(tmp, slug)
    if not os.path.isdir(root):
        raise SystemExit(f"missing scaffold output for {slug}")
    tokens = open(os.path.join(root, 'tokens.css'), encoding='utf-8').read()
    html = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
    radius = re.search(r'--radius:\s*([^;]+)', tokens)
    density = re.search(r'--control-md:\s*([^;]+)', tokens) or re.search(r'--card-pad:\s*([^;]+)', tokens)
    sections = len(re.findall(r'<section\b', html))
    rows = len(re.findall(r'<(?:tr|li)\b', html))
    headings = len(re.findall(r'<h[2-4]\b', html))
    sig = {
        'slug': slug,
        'tokens_sha': hashlib.sha256(tokens.encode()).hexdigest()[:12],
        'html_sha': hashlib.sha256(html.encode()).hexdigest()[:12],
        'radius': radius.group(1).strip() if radius else '',
        'density_metric': density.group(1).strip() if density else '',
        'sections': sections,
        'rows': rows,
        'headings': headings,
    }
    sigs.append(sig)
    print(json.dumps(sig, sort_keys=True))
if len(sigs) != 5:
    raise SystemExit(f"expected 5 briefs, found {len(sigs)}")
if len({s['tokens_sha'] for s in sigs}) != 5:
    raise SystemExit("token outputs converged: duplicate tokens hash")
if len({s['html_sha'] for s in sigs}) != 5:
    raise SystemExit("html outputs converged: duplicate html hash")
if len({s['radius'] for s in sigs}) < 3:
    raise SystemExit("radius diversity too low: " + repr([s['radius'] for s in sigs]))
if len({s['density_metric'] for s in sigs}) < 2:
    raise SystemExit("density diversity too low: " + repr([s['density_metric'] for s in sigs]))
if len({s['sections'] for s in sigs}) < 2 and len({s['rows'] for s in sigs}) < 2:
    raise SystemExit("structural section/row diversity too low")
print("signatures ok")
PY
then
  ok "five prototypes are structurally divergent"
  truth "signature check completed" grep -q 'signatures ok' "$tmp/signatures.txt"
  printf '      %s\n' "$(tr '\n' ' ' <"$tmp/signatures.txt")"
else
  bad "structural divergence check failed: $(cat "$tmp/signatures.err")"
fi

# Optional evidence: a simple in-repo contact sheet and screenshots for the PR proof exception.
if [ -n "${EVIDENCE_DIR:-}" ] && command -v bun >/dev/null 2>&1 && has_chrome; then
  mkdir -p "$EVIDENCE_DIR/shots"
  python3 - "$tmp" "$BRIEFS" "$EVIDENCE_DIR" "$ROOT" <<'PY'
import html, json, os, shutil, sys
tmp, briefs, out, root = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
def shown(path):
    path = os.path.abspath(path)
    return os.path.relpath(path, root) if path.startswith(root + os.sep) else path
rows = []
for name in sorted(os.listdir(briefs)):
    if not name.endswith('.json'):
        continue
    slug = name[:-5]
    brief = json.load(open(os.path.join(briefs, name)))
    src = os.path.join(tmp, 'shots', slug)
    dst = os.path.join(out, 'shots', slug)
    os.makedirs(dst, exist_ok=True)
    imgs = []
    for f in sorted(os.listdir(src)) if os.path.isdir(src) else []:
        if f.endswith('.png'):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
            imgs.append(f)
    rows.append((slug, brief.get('headline', ''), imgs))
parts = ['<!doctype html>', '<html lang="en"><head><meta charset="utf-8"><title>Product-ui diversity contact sheet</title>',
         '<meta name="viewport" content="width=device-width, initial-scale=1">',
         '<style>body{margin:0;padding:24px;font:16px/1.5 system-ui,sans-serif;background:#f7f5ef;color:#18201f}h1{font-size:28px}h2{font-size:20px;margin-top:28px}figure{margin:12px 0}img{max-width:100%;height:auto;border:1px solid #d8d3c7}figcaption{font-size:14px}</style></head><body>',
         '<h1>Product-ui diversity contact sheet</h1>',
         '<p>Five briefs with normal reference notes rendered through the scaffold; screenshots are 1440x900 desktop and 390x844 mobile from check.mjs. Test inputs only, not skill guidance.</p>']
for slug, headline, imgs in rows:
    parts.append(f'<h2>{html.escape(slug)} — {html.escape(str(headline))}</h2>')
    for f in imgs:
        parts.append(f'<figure><img src="shots/{html.escape(slug)}/{html.escape(f)}" alt="{html.escape(slug)} {html.escape(f)}"><figcaption>{html.escape(f)}</figcaption></figure>')
parts.append('</body></html>')
open(os.path.join(out, 'contact-sheet.html'), 'w', encoding='utf-8').write('\n'.join(parts) + '\n')
print('contact sheet:', shown(os.path.join(out, 'contact-sheet.html')))
PY
  case "$EVIDENCE_DIR" in
    "$ROOT"/*) shown_dir=${EVIDENCE_DIR#"$ROOT"/} ;;
    *) shown_dir=$EVIDENCE_DIR ;;
  esac
  ok "diversity contact sheet written to $shown_dir"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
