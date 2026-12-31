#!/bin/sh
# Recommend the next version bump from commits since the latest tag.
# usage: sh scripts/release-suggest.sh [commit-range]
# Advisory only: releases are manual workflow_dispatch runs. Existing bump
# semantics are intentional: minor bumps the patch number, major bumps the
# middle number, release bumps the first number.
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
latest=$(sh "$HERE/latest-version.sh" || true)
range=${1:-}
if [ -z "$range" ]; then
  if [ -n "$latest" ]; then
    range="$latest..HEAD"
  else
    range="HEAD"
  fi
fi
if ! git rev-list -n 1 "$range" >/dev/null 2>&1; then
  echo "release-suggest: invalid commit range: $range" >&2
  exit 2
fi

commits=$(git log "$range" --no-merges --format='%s')
if [ -z "$commits" ]; then
  printf 'latest=%s\nbump=skip\nnext=none\nreason=no commits since %s\n' \
    "${latest:-none}" "${latest:-the start}"
  exit 0
fi

bodies=$(git log "$range" --no-merges --format='%b')
breaking_subject=$(printf '%s\n' "$commits" | grep -E '^[A-Za-z][A-Za-z0-9_-]*(\([^)]*\))?!:' | head -n 1 || true)
breaking_body=$(printf '%s\n' "$bodies" | grep -E '^BREAKING[ -]CHANGE:' | head -n 1 || true)
feature_subject=$(printf '%s\n' "$commits" | grep -E '^feat(\([^)]*\))?:' | head -n 1 || true)

if [ -n "$breaking_subject" ] || [ -n "$breaking_body" ]; then
  bump=release
  reason="breaking change: ${breaking_subject:-$breaking_body}"
elif [ -n "$feature_subject" ]; then
  bump=major
  reason="feature commit: $feature_subject"
else
  bump=minor
  reason="maintenance change only: $(printf '%s\n' "$commits" | head -n 1)"
fi

next=$(sh "$HERE/next-version.sh" "$bump")
printf 'latest=%s\nbump=%s\nnext=%s\nreason=%s\n' \
  "${latest:-none}" "$bump" "$next" "$reason"
