#!/bin/sh
# Run the agent eval cases. Set AGENT_CMD, e.g. AGENT_CMD='omp -p' sh eval/run.sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-python}
exec "$PYTHON" "$ROOT/run.py" "$@"
