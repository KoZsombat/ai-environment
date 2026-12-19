#!/bin/sh
# Print the highest vX.Y.Z[-pre] tag by semantic precedence (stable above
# a prerelease of the same version). Prints nothing when no version tag exists.
set -eu

git tag --list 'v[0-9]*.[0-9]*.[0-9]*' | awk '
{
  tag = $0
  raw = $0
  sub(/^v/, "", raw)
  pre = ""
  base = raw
  dash = index(raw, "-")
  if (dash > 0) {
    base = substr(raw, 1, dash - 1)
    pre = substr(raw, dash + 1)
  }
  split(base, part, ".")
  stable = (pre == "" ? 1 : 0)
  printf "%010d|%010d|%010d|%d|%s|%s\n", part[1] + 0, part[2] + 0, part[3] + 0, stable, pre, tag
}
' | sort -t '|' -k1,1nr -k2,2nr -k3,3nr -k4,4nr -k5,5r | head -n 1 | awk -F '|' '{print $6}'
