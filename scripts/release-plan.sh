#!/bin/sh
# Compute the release plan for the workflow and behavior tests.
# usage: sh scripts/release-plan.sh workflow_run < labels
#        sh scripts/release-plan.sh workflow_dispatch <patch|minor|major|release|stable>
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mode=${1:?release-plan: mode is required (workflow_run or workflow_dispatch)}
latest=$(sh "$HERE/latest-version.sh" || true)

case "$mode" in
  workflow_run)
    labels=$(cat || true)
    skip_label=false
    bump=""
    if printf '%s\n' "$labels" | grep -qx 'release:release'; then
      bump=release
    elif printf '%s\n' "$labels" | grep -qx 'release:major'; then
      bump=major
    elif printf '%s\n' "$labels" | grep -qx 'release:minor'; then
      bump=minor
    fi
    if printf '%s\n' "$labels" | grep -qx 'release:skip'; then
      skip_label=true
      bump=patch
    fi
    if [ -z "$bump" ]; then
      suggestion=$(sh "$HERE/release-suggest.sh" 2>/dev/null || true)
      suggested_bump=$(printf '%s\n' "$suggestion" | sed -n 's/^bump=//p' | head -n 1)
      case "$suggested_bump" in
        minor|major|release) bump=$suggested_bump ;;
        skip) bump=patch; skip_label=true ;;
        *) bump=patch ;;
      esac
    fi
    next=$(sh "$HERE/next-version.sh" "$bump")
    if [ "$bump" = release ] && [ "$next" = "v1.0.0" ]; then
      next=$(sh "$HERE/next-version.sh" release "" beta.1)
    fi
    skip_prerelease=false
    case "$latest" in
      *-*) skip_prerelease=true ;;
    esac
    printf 'bump=%s\nnext=%s\nskip_label=%s\nskip_prerelease=%s\n' \
      "$bump" "$next" "$skip_label" "$skip_prerelease"
    ;;
  workflow_dispatch)
    bump=${2:?release-plan: dispatch bump is required}
    case "$bump" in
      patch|minor|major|release|stable) ;;
      *) echo "release-plan: bump must be patch, minor, major, release or stable" >&2; exit 2 ;;
    esac
    case "$latest" in
      *-*)
        if [ "$bump" != stable ]; then
          echo "release-plan: latest tag $latest is a prerelease; use bump=stable" >&2
          exit 2
        fi
        ;;
    esac
    next=$(sh "$HERE/next-version.sh" "$bump")
    printf 'bump=%s\nnext=%s\nskip_label=false\nskip_prerelease=false\n' "$bump" "$next"
    ;;
  *) echo "release-plan: unknown mode $mode" >&2; exit 2 ;;
esac
