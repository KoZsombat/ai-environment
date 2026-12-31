#!/bin/sh
# Installs one host package with the existing zero-network installer.
# usage: sh scripts/host-install.sh <omp|plain> <dest>
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
host=${1:?usage: host-install.sh <omp|plain> <dest>}
dest=${2:?usage: host-install.sh <omp|plain> <dest>}
case "$host" in
  omp)
    OMP_HOME=${OMP_HOME:-$dest/.omp}
    OMP_BIN=${OMP_BIN:-$dest/.local/bin}
    export OMP_HOME OMP_BIN
    sh "$ROOT/install.sh" "$dest/skills"
    python3 "$ROOT/scripts/host-dist.py" build --host omp --out "$dest/package" >/dev/null
    ;;
  plain)
    sh "$ROOT/install.sh" "$dest/skills" --no-omp >/dev/null
    python3 "$ROOT/scripts/host-dist.py" build --host omp --out "$dest/package" >/dev/null
    ;;
  *) echo "host-install: unknown host $host" >&2; exit 2 ;;
esac
count=$(find "$dest/skills" -name SKILL.md | wc -l | tr -d ' ')
printf 'host=%s skills=%s package=%s\n' "$host" "$count" "$dest/package"
