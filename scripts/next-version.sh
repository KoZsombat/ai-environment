#!/bin/sh
# Print the next semantic version from the latest vX.Y.Z tag.
# usage: next-version.sh [patch|minor|major] [vX.Y.Z]
set -eu

bump=${1:-patch}
latest=${2:-}
if [ -z "$latest" ]; then
  latest=$(git tag --list 'v*' --sort=-v:refname | head -n 1 || true)
fi
latest=${latest:-v0.0.0}

case "$latest" in
  v[0-9]*.[0-9]*.[0-9]*) ;;
  *) echo "next-version: invalid latest tag: $latest" >&2; exit 2 ;;
esac

IFS=. read -r major minor patch <<EOF
${latest#v}
EOF

case "$bump" in
  patch) patch=$((patch + 1)) ;;
  minor) minor=$((minor + 1)); patch=0 ;;
  major) major=$((major + 1)); minor=0; patch=0 ;;
  *) echo "next-version: bump must be patch, minor or major" >&2; exit 2 ;;
esac

printf 'v%s.%s.%s\n' "$major" "$minor" "$patch"
