#!/bin/sh
# Run the agent eval cases. Set AGENT_CMD, e.g. AGENT_CMD='omp -p' sh dev/eval/run.sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
exec "$PYTHON" "$ROOT/run.py" "$@"
