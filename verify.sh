#!/bin/sh
# One command that proves the repo: skill budgets and the eval harness.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
sh "$ROOT/tests/skills-test.sh"
sh "$ROOT/tests/product-ui-test.sh"
sh "$ROOT/tests/folds-test.sh"
sh "$ROOT/tests/models-test.sh"
sh "$ROOT/tests/change-safety-test.sh"
sh "$ROOT/tests/review-panel-test.sh"
sh "$ROOT/tests/split-build-test.sh"
sh "$ROOT/tests/loop-trust-test.sh"
sh "$ROOT/tests/retro-test.sh"
sh "$ROOT/tests/install-test.sh"
sh "$ROOT/tests/auto-route-test.sh"
sh "$ROOT/tests/context-notes-test.sh"
sh "$ROOT/tests/tracker-test.sh"
sh "$ROOT/tests/landing-test.sh"
sh "$ROOT/tests/contribute-test.sh"
sh "$ROOT/tests/ship-test.sh"
sh "$ROOT/tests/handoff-test.sh"
sh "$ROOT/tests/security-review-test.sh"
sh "$ROOT/tests/skill-validation-test.sh"
sh "$ROOT/tests/host-distribution-test.sh"
sh "$ROOT/tests/universal-core-test.sh"
sh "$ROOT/tests/universal-surfaces-test.sh"
sh "$ROOT/tests/universal-stack-test.sh"
sh "$ROOT/tests/beta-release-test.sh"
sh "$ROOT/tests/feature-map-test.sh"
sh "$ROOT/tests/surface-contract-test.sh"
sh "$ROOT/tests/browser-verify-test.sh"
sh "$ROOT/tests/guardrails-test.sh"
sh "$ROOT/tests/conventions-test.sh"
sh "$ROOT/tests/usage-test.sh"
sh "$ROOT/tests/workplace-test.sh"
sh "$ROOT/tests/t12-test.sh"
sh "$ROOT/tests/release-test.sh"
sh "$ROOT/eval/selftest.sh"
sh "$ROOT/eval/coverage-test.sh"
"$PYTHON" "$ROOT/benchmark/run.py" --plan >/dev/null
sh "$ROOT/tests/benchmark-modes-test.sh"
"$PYTHON" "$ROOT/skills/agent-lab/references/selftest.py"
if command -v node >/dev/null 2>&1; then
  node --test "$ROOT/extras/omp/hooks/pre/guard.test.mjs" \
    "$ROOT/extras/claude-code/hooks/pre/guard.test.mjs"
fi
