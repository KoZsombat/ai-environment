#!/bin/sh
# Print a Keep a Changelog entry from the commits since the previous tag.
# usage: changelog-entry.sh [prev-tag] <base> <version>
set -eu

prev=${1:-}
base=${2:?changelog-entry: base commit is required}
version=${3:?changelog-entry: version is required}

if [ -n "$prev" ]; then range="$prev..$base"; else range="$base"; fi

printf '## [%s] - %s\n\n### Changes\n\n' "$version" "$(date -u +%F)"
git log "$range" --no-merges --pretty=format:'- %s' \
  | grep -vE '^- (chore\(release\)|Release )' || true
printf '\n'
