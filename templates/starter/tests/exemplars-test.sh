#!/bin/sh
# The exemplar gate must be able to fail: a good row passes silently, a changed
# golden file warns, and a row without a verify sha is rejected.
set -eu

# The fixture below makes its own repo. A hook that runs this would otherwise
# leak GIT_DIR and GIT_INDEX_FILE into it and stage into the caller's index.
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_NAMESPACE GIT_PREFIX

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
CHECK="$ROOT/scripts/check-exemplars.sh"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

gitq() { git -c user.name=verify -c user.email=verify@example.invalid "$@"; }

repo="$TMP/repo"
mkdir -p "$repo/docs"
cd "$repo"
gitq init -q
printf 'def add(a, b):\n    return a + b\n' > golden.py
cat > docs/EXEMPLARS.md <<'EOF'
# Exemplars

synced-at: -

| pattern | golden file | why | verified-at |
| --- | --- | --- | --- |
| arithmetic | golden.py | the only module that does math | abcdef1 |
EOF
gitq add -A
gitq commit -qm fixture

sha=$(git rev-parse --short HEAD)
sed "s/^synced-at: .*/synced-at: $sha/" docs/EXEMPLARS.md > "$TMP/map"
mv "$TMP/map" docs/EXEMPLARS.md
gitq commit -qam "record the sync point"

out=$(sh "$CHECK" docs/EXEMPLARS.md)
[ -z "$out" ] || { echo "FAIL: a fresh row must be silent, got: $out" >&2; exit 1; }

printf '\ndef sub(a, b):\n    return a - b\n' >> golden.py
gitq commit -qam "change the golden file"
out=$(sh "$CHECK" docs/EXEMPLARS.md) || { echo "FAIL: a stale row must exit 0" >&2; exit 1; }
printf '%s\n' "$out" | grep -q '^stale: golden.py' || { echo "FAIL: no stale line, got: $out" >&2; exit 1; }

sed 's/| abcdef1 |$/| - |/' docs/EXEMPLARS.md > "$TMP/map"
mv "$TMP/map" docs/EXEMPLARS.md
if sh "$CHECK" docs/EXEMPLARS.md >/dev/null 2>&1; then
  echo "FAIL: a row without a verify sha passed" >&2
  exit 1
fi

echo "exemplars-test: ok"
