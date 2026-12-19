#!/bin/sh
# Refuse a verification claim that carries no runtime evidence artifact.
# usage: sh check-evidence.sh <artifact> [artifact...]
set -u

pass=0
total=0
for artifact in "$@"; do
  total=$((total + 1))
  if [ -f "$artifact" ] && [ -s "$artifact" ]; then
    pass=$((pass + 1))
    printf 'ok    evidence %s\n' "$artifact"
  else
    printf 'FAIL  evidence missing or empty: %s\n' "$artifact"
  fi
done

if [ "$pass" -eq 0 ]; then
  printf 'no runtime evidence: verification claim refused\n' >&2
  exit 2
fi
printf 'runtime evidence: %s/%s artifact(s) retained\n' "$pass" "$total"
[ "$pass" -eq "$total" ]
