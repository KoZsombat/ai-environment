#!/bin/sh
# Prove the harness green and red paths without a model.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}

echo "== list"
sh "$ROOT/run.sh" --list

echo "== green path"
AGENT_PY="$ROOT/fake-agent.py"
if command -v cygpath >/dev/null 2>&1; then AGENT_PY=$(cygpath -m "$AGENT_PY"); fi
AGENT_CMD="$PYTHON $AGENT_PY" sh "$ROOT/run.sh" \
  --case e1 --case e2 --case e3 --case e4 --case e5

echo "== red path"
if AGENT_CMD=true sh "$ROOT/run.sh" --case e1 >/dev/null 2>&1; then
  echo "FAIL: a no-op agent passed e1"
  exit 1
fi
echo "ok: a no-op agent fails e1"
