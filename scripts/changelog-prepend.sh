#!/bin/sh
# Insert a generated entry before the first released version in CHANGELOG.md.
# usage: changelog-prepend.sh <entry-file> [changelog-file]
set -eu

entry=${1:?changelog-prepend: entry file is required}
file=${2:-CHANGELOG.md}
tmp=$(mktemp)

awk 'FNR == NR { entry = entry $0 "\n"; next }
     /^## \[/ && !done { printf "%s\n", entry; done = 1 }
     { print }
     END { if (!done) printf "%s\n", entry }' "$entry" "$file" > "$tmp"
mv "$tmp" "$file"
