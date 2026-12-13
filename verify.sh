#!/bin/sh
# One command that proves the repo: skill budgets and the eval harness.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
sh "$ROOT/tests/skills-test.sh"
sh "$ROOT/eval/selftest.sh"
