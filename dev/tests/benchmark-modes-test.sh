#!/bin/sh
# --mode both must schedule two arms; single modes must stay one arm.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}

"$PYTHON" - "$ROOT" <<'PY'
import importlib.util
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("benchrun", root / "dev/benchmark/run.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

assert module.modes_for("both") == ["vanilla", "environment"], module.modes_for("both")
assert module.modes_for("vanilla") == ["vanilla"]
assert module.modes_for("environment") == ["environment"]
assert module.modes_for("rules") == ["rules"]

assert len(module.MODELS) == 2
assert len({module.MODEL_FAMILIES[model] for model in module.MODELS}) == 2
cells = module.plan(module.MODELS, ["1", "2"], 3)
assert len(cells) == 12, len(cells)
assert {cell["family"] for cell in cells} == {"DeepSeek", "Reflection"}
try:
    module.plan([module.MODELS[0], module.MODELS[0]], ["1"], 1)
    raise AssertionError("a same-family plan passed")
except SystemExit:
    pass

def cell(mode, tokens, passes, total=1):
    return {
        "mode": mode,
        "summary": {"usage.total": {"median": tokens}},
        "acceptance": {"passes": passes, "total": total},
    }

assert module.overbuild_guard([cell("vanilla", 100, 1), cell("environment", 140, 1)])["overbuild"] is True
assert module.overbuild_guard([cell("vanilla", 100, 1), cell("environment", 140, 0)])["overbuild"] is False
assert module.overbuild_guard([cell("vanilla", 100, 0), cell("environment", 140, 1)])["overbuild"] is False
assert module.overbuild_guard([cell("vanilla", 0, 1), cell("environment", 140, 1)])["overbuild"] is False
print("benchmark-modes-test: ok")
PY
