#!/bin/sh
# Refuse a verification claim that carries no runtime evidence artifact.
# usage: sh check-evidence.sh [--tier low|ui|api|data] <artifact> [artifact...]
set -u

tier=low
if [ "${1:-}" = "--tier" ]; then
  tier=${2:-}
  shift 2
  case "$tier" in
    low|ui|api|data) ;;
    *) printf 'no runtime evidence: unknown risk tier: %s\n' "$tier" >&2; exit 2 ;;
  esac
fi

pass=0
total=0
visual=0
text=0
for artifact in "$@"; do
  total=$((total + 1))
  if [ -f "$artifact" ] && [ -s "$artifact" ]; then
    pass=$((pass + 1))
    case "$artifact" in
      *.png|*.PNG|*.jpg|*.JPG|*.jpeg|*.JPEG|*.webm|*.WEBM|*.mp4|*.MP4) visual=1 ;;
      *) text=1 ;;
    esac
    printf 'ok    evidence %s\n' "$artifact"
  else
    printf 'FAIL  evidence missing or empty: %s\n' "$artifact"
  fi
done

if [ "$pass" -eq 0 ]; then
  printf 'no runtime evidence: verification claim refused\n' >&2
  exit 2
fi

case "$tier" in
  ui)
    if [ "$visual" -eq 0 ]; then
      printf 'no runtime evidence: ui tier requires a screenshot or video artifact\n' >&2
      exit 1
    fi
    if [ "$text" -eq 0 ]; then
      printf 'no runtime evidence: ui tier requires a log or console artifact\n' >&2
      exit 1
    fi
    ;;
  api)
    if [ "$text" -eq 0 ]; then
      printf 'no runtime evidence: api tier requires a response or log artifact\n' >&2
      exit 1
    fi
    ;;
  data)
    if [ "$text" -eq 0 ]; then
      printf 'no runtime evidence: data tier requires test or rollback evidence\n' >&2
      exit 1
    fi
    ;;
esac

printf 'runtime evidence: %s/%s artifact(s) retained (tier %s)\n' "$pass" "$total" "$tier"
[ "$pass" -eq "$total" ]
