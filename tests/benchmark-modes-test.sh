#!/bin/sh
# --mode both must schedule two arms; single modes must stay one arm.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}

"$PYTHON" - "$ROOT" <<'PY'
import importlib.util
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("benchrun", root / "benchmark/run.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

assert module.modes_for("both") == ["vanilla", "environment"], module.modes_for("both")
assert module.modes_for("vanilla") == ["vanilla"]
assert module.modes_for("environment") == ["environment"]
assert module.modes_for("rules") == ["rules"]
print("benchmark-modes-test: ok")
PY
