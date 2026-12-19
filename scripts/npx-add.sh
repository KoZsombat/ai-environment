#!/bin/sh
# Deterministic wrapper around `npx skills add`; offline tests stub npx.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
target=${1:?usage: npx-add.sh <dest>}
command -v npx >/dev/null 2>&1 || {
  printf 'npx not available: use sh install.sh %s (zero-network fallback)\n' "$target" >&2
  exit 127
}
exec npx --yes skills add "$ROOT" --dest "$target"
