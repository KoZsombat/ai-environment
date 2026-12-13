#!/bin/sh
# Run both arms sequentially, then build RESULTS.md.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-python}
"$PYTHON" "$ROOT/run.py" --label vanilla --mode vanilla
"$PYTHON" "$ROOT/run.py" --label environment --mode environment
"$PYTHON" "$ROOT/report.py"
