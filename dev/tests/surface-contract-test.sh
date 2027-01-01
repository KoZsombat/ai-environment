#!/bin/sh
# Proves the surface driver contract accepts two unrelated surfaces and rejects
# claims with no runtime evidence.
# usage: sh dev/tests/surface-contract-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
CHECK="$ROOT/skills/verify/references/check-surface.py"
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM

pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

run_contract() {
  surface=$1
  work="$TMP/$surface-work"
  evidence="$TMP/$surface-evidence"
  mkdir -p "$work"
  "$PYTHON" "$CHECK" "$ROOT/dev/tests/fixtures/surfaces/${surface}_adapter.py" \
    --workdir "$work" --evidence-dir "$evidence"
}

for surface in cli api; do
  if [ ! -f "$CHECK" ]; then
    bad "$surface: check-surface.py is missing"
    continue
  fi
  out=$(run_contract "$surface" 2>&1)
  status=$?
  case "$surface" in
    cli) cli_out=$out ;;
    api) api_out=$out ;;
  esac
  if [ "$status" -eq 0 ] && printf '%s\n' "$out" | grep -q "surface contract: PASS (surface=$surface)"; then
    ok "$surface: passes the shared conformance fixture"
  else
    bad "$surface: exit $status, output '$out'"
  fi
  if [ -f "$TMP/$surface-evidence/${surface}-"* ] 2>/dev/null; then
    ok "$surface: evidence artifact retained"
  else
    case "$surface" in
      cli) evidence_file="$TMP/$surface-evidence/cli-list.json" ;;
      api) evidence_file="$TMP/$surface-evidence/api-response.json" ;;
    esac
    if [ -s "$evidence_file" ]; then
      ok "$surface: evidence artifact retained"
    else
      bad "$surface: evidence artifact missing"
    fi
  fi
done

# Two unrelated surfaces report different surfaces through the same fixture.
if [ -f "$CHECK" ]; then
  if printf '%s\n' "$cli_out" | grep -q 'surface=cli' && \
     printf '%s\n' "$api_out" | grep -q 'surface=api'; then
    ok "cli and api are unrelated surfaces under one contract"
  else
    bad "surfaces did not report cli and api"
  fi

  # A missing adapter is a no-driver refusal.
  missing_out=$( "$PYTHON" "$CHECK" "$TMP/no-such-adapter" 2>&1 )
  missing_status=$?
  if [ "$missing_status" -ne 0 ] && printf '%s\n' "$missing_out" | grep -qi 'no driver'; then
    ok "a missing adapter is refused as no driver"
  else
    bad "missing adapter: exit $missing_status, output '$missing_out'"
  fi
fi

# An adapter that cannot produce evidence fails the contract.
broken="$TMP/no-evidence.py"
cat > "$broken" <<'PY'
#!/usr/bin/env python3
import json, sys
verb = sys.argv[1] if len(sys.argv) > 1 else ""
def load():
    try:
        with open("broken-state.json", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {}
if verb == "describe":
    print(json.dumps({"ok": True, "protocol": "surface/1", "surface": "cli",
                      "actions": ["probe"], "probe": {"action": "probe", "args": {}}}))
elif verb == "doctor":
    print(json.dumps({"ok": True}))
elif verb == "observe":
    print(json.dumps({"ok": True, "state": load()}))
elif verb == "act":
    request = json.load(sys.stdin)
    if request.get("action") == "probe":
        with open("broken-state.json", "w", encoding="utf-8") as fh:
            json.dump({"probe": True}, fh)
        print(json.dumps({"ok": True, "result": {}}))
    else:
        print(json.dumps({"ok": False, "error": "unknown"}))
elif verb == "evidence":
    print(json.dumps({"ok": False, "error": "capture unavailable"}))
elif verb == "cleanup":
    print(json.dumps({"ok": True}))
PY
chmod +x "$broken"

if [ -f "$CHECK" ]; then
  broken_out=$( "$PYTHON" "$CHECK" "$broken" --workdir "$TMP/broken-work" --evidence-dir "$TMP/broken-evidence" 2>&1 )
  broken_status=$?
  if [ "$broken_status" -ne 0 ] && printf '%s\n' "$broken_out" | grep -qi 'no runtime evidence'; then
    ok "an adapter without runtime evidence is refused"
  else
    bad "broken adapter: exit $broken_status, output '$broken_out'"
  fi
fi

# verify's evidence gate refuses an evidence-less claim and accepts retained files.
EVIDENCE="$ROOT/skills/verify/references/check-evidence.sh"
if [ -f "$EVIDENCE" ]; then
  claim_out=$(sh "$EVIDENCE" 2>&1)
  claim_status=$?
  if [ "$claim_status" -ne 0 ] && printf '%s\n' "$claim_out" | grep -qi 'no runtime evidence'; then
    ok "verify refuses a claim with no runtime evidence"
  else
    bad "evidence gate: exit $claim_status, output '$claim_out'"
  fi
  empty="$TMP/empty-evidence"
  : > "$empty"
  empty_out=$(sh "$EVIDENCE" "$empty" 2>&1)
  empty_status=$?
  if [ "$empty_status" -ne 0 ] && printf '%s\n' "$empty_out" | grep -qi 'no runtime evidence'; then
    ok "verify refuses an empty evidence artifact"
  else
    bad "empty evidence: exit $empty_status, output '$empty_out'"
  fi
  if sh "$EVIDENCE" "$TMP/cli-evidence/cli-list.json" "$TMP/api-evidence/api-response.json" >/dev/null 2>&1; then
    ok "verify accepts retained runtime evidence"
  else
    bad "evidence gate rejects valid evidence"
  fi
else
  bad "check-evidence.sh is missing"
fi

# Verify and the surface driver allow runtime proof against a configured PR preview URL.
VERIFY_SKILL="$ROOT/skills/verify/SKILL.md"
SURFACE_DRIVER="$ROOT/skills/verify/references/surface-driver.md"
if grep -qF 'preview URL' "$VERIFY_SKILL" && grep -qF 'preview evidence row' "$VERIFY_SKILL" && \
   grep -qF 'docs/evidence/<slug>/' "$VERIFY_SKILL"; then
  ok "verify allows runtime proof against a configured preview URL"
else
  bad "verify lacks the configured preview runtime check"
fi
if grep -qF 'Configured PR preview' "$SURFACE_DRIVER" && grep -qF 'preview URL' "$SURFACE_DRIVER" && \
   grep -qF 'preview evidence row' "$SURFACE_DRIVER"; then
  ok "surface driver contracts the configured preview URL"
else
  bad "surface driver lacks the configured preview URL"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
