#!/bin/sh
# Print the next version from the latest vX.Y.Z[-pre] tag.
# usage: next-version.sh [patch|minor|major|release|stable] [vX.Y.Z[-pre]] [prerelease]
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
bump=${1:-patch}
latest=${2:-}
suffix=${3:-}
if [ -z "$latest" ]; then
  latest=$(sh "$HERE/latest-version.sh" || true)
fi
latest=${latest:-v0.0.0}

case "$latest" in
  v[0-9]*.[0-9]*.[0-9]*) ;;
  *) echo "next-version: invalid latest tag: $latest" >&2; exit 2 ;;
esac

base=${latest#v}
pre=""
case "$base" in
  *-*) pre=${base#*-}; base=${base%%-*} ;;
esac

IFS=. read -r major minor patch <<EOF
${base}
EOF

is_number() {
  case "$1" in
    ''|*[!0-9]*) return 1 ;;
  esac
  return 0
}
if ! is_number "$major" || ! is_number "$minor" || ! is_number "$patch"; then
  echo "next-version: invalid latest tag: $latest" >&2
  exit 2
fi

case "$bump" in
  patch|minor) patch=$((patch + 1)) ;;
  major) minor=$((minor + 1)); patch=0 ;;
  release) major=$((major + 1)); minor=0; patch=0 ;;
  stable)
    if [ -z "$pre" ]; then
      echo "next-version: stable requires a prerelease tag" >&2
      exit 2
    fi
    ;;
  *) echo "next-version: bump must be patch, minor, major, release or stable" >&2; exit 2 ;;
esac

next="v${major}.${minor}.${patch}"
if [ "$bump" != "stable" ] && [ -n "$suffix" ]; then
  next="${next}-${suffix}"
fi
printf '%s\n' "$next"
