#!/bin/sh
# Adherence suite: routing and process behavior. On demand only, never in verify.sh.
#
# Real run:
#   AGENT_CMD='omp -p' EVAL_MODEL='commandcode/deepseek/deepseek-v4.1-flash' sh dev/eval/adherence.sh
# Dry run with the deterministic fake agent, labelled unmeasured:
#   sh dev/eval/adherence.sh --dry-run
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
SUITE="$ROOT/adherence.jsonl"

if [ "${1:-}" = "--dry-run" ]; then
  shift
  AGENT_CMD="$PYTHON $ROOT/fake-agent.py"
  EVAL_MODEL=unmeasured
  export AGENT_CMD EVAL_MODEL
  exec "$PYTHON" "$ROOT/run.py" --cases "$SUITE" --results-dir "$ROOT/results" --unmeasured "$@"
fi

[ -n "${AGENT_CMD:-}" ] || { echo "set AGENT_CMD, e.g. AGENT_CMD='omp -p'" >&2; exit 2; }
[ -n "${EVAL_MODEL:-}" ] || { echo "set EVAL_MODEL to the model id" >&2; exit 2; }
exec "$PYTHON" "$ROOT/run.py" --cases "$SUITE" --results-dir "$ROOT/results" --model "$EVAL_MODEL" "$@"
