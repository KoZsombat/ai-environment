#!/bin/sh
# Invocation-time tool check for /brag. Never runs at install or verify time.
# Hyperframes, FFmpeg and Node 22 are required only when the skill is invoked.
# Exits 0 when all tools are available; otherwise prints each blocker and exits 1.
# usage: sh scripts/check-tools.sh

missing=0
blocker() {
  printf 'brag blocker: %s\n' "$1" >&2
  missing=1
}

if command -v node >/dev/null 2>&1; then
  major=$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || printf '0')
  case "$major" in
    ''|*[!0-9]*) blocker "Node 22+ is required; 'node' did not report a version." ;;
    *)
      if [ "$major" -lt 22 ]; then
        blocker "Node 22+ is required; found Node $major ($(node -v 2>/dev/null))."
      fi ;;
  esac
else
  blocker "Node 22+ is required; install Node 22 or newer before invoking /brag."
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  blocker "FFmpeg is required; install ffmpeg before invoking /brag."
fi

if command -v hyperframes >/dev/null 2>&1; then
  :
elif command -v npx >/dev/null 2>&1 && npx --no-install hyperframes --version >/dev/null 2>&1; then
  :
else
  blocker "Hyperframes is required; install the Hyperframes CLI (npx hyperframes) before invoking /brag."
fi

if [ "$missing" -eq 0 ]; then
  printf 'brag tools: ok (node %s, ffmpeg, hyperframes)\n' "$(node -v 2>/dev/null)"
  exit 0
fi
printf 'brag blocker: fix the missing tools above, then rerun /brag. Nothing was rendered.\n' >&2
exit 1
