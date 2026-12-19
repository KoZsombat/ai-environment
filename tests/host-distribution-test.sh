#!/bin/sh
# Proves manifests, wrappers, session-start, npx wrapper and host installs offline.
# usage: sh tests/host-distribution-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

if "$PYTHON" "$ROOT/scripts/host-dist.py" check >/tmp/host-check.out 2>&1; then
  ok "omp and claude-code manifests pass parity checks"
else
  bad "host manifests failed: $(cat /tmp/host-check.out)"
fi
if "$PYTHON" "$ROOT/scripts/host-dist.py" metadata >/tmp/host-meta.out 2>&1 && \
   grep -q '^router=explicit-only$' /tmp/host-meta.out && grep -q '^auto-route=model-after-confirm$' /tmp/host-meta.out; then
  ok "invocation metadata names explicit-only and confirmed routing"
else
  bad "invocation metadata: $(cat /tmp/host-meta.out)"
fi

count=$(find "$ROOT/skills" -name SKILL.md | wc -l | tr -d ' ')
for host in omp claude-code; do
  pkg="$TMP/pkg-$host"
  if out=$("$PYTHON" "$ROOT/scripts/host-dist.py" build --host "$host" --out "$pkg" 2>&1) && \
     [ "$(find "$pkg/commands" -name '*.md' | wc -l | tr -d ' ')" -eq "$count" ] && \
     grep -q "\"host\": \"$host\"" "$pkg/manifest.json"; then
    ok "$host wrapper package has one command per skill"
  else
    bad "$host package failed: $out"
  fi
done

if out=$(sh "$ROOT/scripts/session-start.sh" 2>&1) && printf '%s\n' "$out" | grep -q '^context: .*skills' && printf '%s\n' "$out" | grep -q 'docs'; then
  ok "session-start script prints context and skill count"
else
  bad "session-start failed: $out"
fi

# Stub npx verifies the wrapper passes repo and destination.
mkdir -p "$TMP/bin"
cat > "$TMP/bin/npx" <<'EOF'
#!/bin/sh
printf '%s\n' "$*" > "$NPX_LOG"
EOF
chmod +x "$TMP/bin/npx"
NPX_LOG="$TMP/npx.log"; export NPX_LOG
PATH="$TMP/bin:$PATH" sh "$ROOT/scripts/npx-add.sh" "$TMP/dest"
if grep -q "skills add $ROOT --dest $TMP/dest" "$TMP/npx.log"; then
  ok "npx skills add wrapper forwards repo and destination"
else
  bad "npx wrapper output: $(cat "$TMP/npx.log" 2>/dev/null)"
fi

# One-command install works for every supported host into a throwaway root.
for host in omp claude-code plain; do
  dest="$TMP/install-$host"
  if out=$(HOME="$dest/home" OMP_HOME="$dest/.omp" OMP_BIN="$dest/.local/bin" CLAUDE_HOME="$dest/.claude" sh "$ROOT/scripts/host-install.sh" "$host" "$dest" 2>&1) && \
     [ "$(find "$dest/skills" -name SKILL.md | wc -l | tr -d ' ')" -eq "$count" ] && [ -f "$dest/package/manifest.json" ]; then
    ok "one command installs $host host package"
  else
    bad "$host install failed: $out"
  fi
done

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
