#!/bin/sh
# One command that proves the repo: skill budgets and the eval harness.
# Every check below runs once; VERIFY_JOBS bounds how many run at once.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
export ROOT PYTHON

if [ -n "${VERIFY_JOBS:-}" ]; then
  case "$VERIFY_JOBS" in
    '' | *[!0-9]* | 0) VERIFY_JOBS="" ;;
  esac
fi
if [ -z "${VERIFY_JOBS:-}" ]; then
  cpus=$(getconf _NPROCESSORS_ONLN 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)
  case "$cpus" in
    '' | *[!0-9]* | 0) cpus=4 ;;
  esac
  if [ "$cpus" -gt 8 ]; then cpus=8; fi
  VERIFY_JOBS=$cpus
fi

tmp=$(mktemp -d "${TMPDIR:-/tmp}/verify.XXXXXX")
trap 'rm -rf "$tmp"' 0
trap 'exit 1' 1 2 15
jobs_file="$tmp/jobs"

# The full gate list. Each line is one independent shell command.
cat >"$jobs_file" <<'JOBS'
sh "$ROOT/dev/tests/skills-test.sh"
sh "$ROOT/dev/tests/product-ui-test.sh"
sh "$ROOT/dev/tests/product-ui-diversity-test.sh"
sh "$ROOT/dev/tests/landing-site-test.sh"
sh "$ROOT/dev/tests/folds-test.sh"
sh "$ROOT/dev/tests/models-test.sh"
sh "$ROOT/dev/tests/change-safety-test.sh"
sh "$ROOT/dev/tests/review-panel-test.sh"
sh "$ROOT/dev/tests/pr-size-test.sh"
sh "$ROOT/dev/tests/audit-test.sh"
sh "$ROOT/dev/tests/slop-audit-test.sh"
sh "$ROOT/dev/tests/split-build-test.sh"
sh "$ROOT/dev/tests/loop-trust-test.sh"
sh "$ROOT/dev/tests/loop-recap-test.sh"
sh "$ROOT/dev/tests/council-test.sh"
sh "$ROOT/dev/tests/retro-test.sh"
sh "$ROOT/dev/tests/mistakes-eval-test.sh"
sh "$ROOT/dev/tests/install-test.sh"
sh "$ROOT/dev/tests/auto-route-test.sh"
sh "$ROOT/dev/tests/context-notes-test.sh"
sh "$ROOT/dev/tests/tracker-test.sh"
sh "$ROOT/dev/tests/landing-test.sh"
sh "$ROOT/dev/tests/contribute-test.sh"
sh "$ROOT/dev/tests/ship-test.sh"
sh "$ROOT/dev/tests/handoff-test.sh"
sh "$ROOT/dev/tests/security-review-test.sh"
sh "$ROOT/dev/tests/skill-validation-test.sh"
sh "$ROOT/dev/tests/host-distribution-test.sh"
sh "$ROOT/dev/tests/universal-core-test.sh"
sh "$ROOT/dev/tests/universal-surfaces-test.sh"
sh "$ROOT/dev/tests/universal-stack-test.sh"
sh "$ROOT/dev/tests/beta-release-test.sh"
sh "$ROOT/dev/tests/feature-map-test.sh"
sh "$ROOT/dev/tests/surface-contract-test.sh"
sh "$ROOT/dev/tests/browser-verify-test.sh"
sh "$ROOT/dev/tests/guardrails-test.sh"
sh "$ROOT/dev/tests/conventions-test.sh"
sh "$ROOT/dev/tests/usage-test.sh"
sh "$ROOT/dev/tests/workplace-test.sh"
sh "$ROOT/dev/tests/preview-deploy-test.sh"
sh "$ROOT/dev/tests/t12-test.sh"
sh "$ROOT/dev/tests/release-test.sh"
sh "$ROOT/dev/tests/humanizer-test.sh"
sh "$ROOT/dev/tests/routines-test.sh"
sh "$ROOT/dev/tests/ponytail-test.sh"
sh "$ROOT/dev/tests/tenx-test.sh"
sh "$ROOT/dev/tests/brag-test.sh"
sh "$ROOT/dev/tests/marketing-council-test.sh"
sh "$ROOT/dev/tests/context-budget-test.sh"
sh "$ROOT/dev/eval/selftest.sh"
sh "$ROOT/dev/eval/coverage-test.sh"
"$PYTHON" "$ROOT/dev/benchmark/run.py" --plan >/dev/null
sh "$ROOT/dev/tests/benchmark-modes-test.sh"
"$PYTHON" "$ROOT/skills/agent-lab/references/selftest.py"
if command -v node >/dev/null 2>&1; then node --test "$ROOT/extras/omp/hooks/pre/guard.test.mjs"; fi
JOBS

# Capture each command, its serialization group and its status slot.
total=0
exec 3<"$jobs_file"
while IFS= read -r line <&3; do
  total=$((total + 1))
  printf '%s\n' "$line" >"$tmp/cmd.$total"
  printf 'pending\n' >"$tmp/status.$total"
  case "$line" in
    *change-safety-test.sh* | *selftest.sh*) printf 'eval-artifacts\n' >"$tmp/group.$total" ;;
    *) : >"$tmp/group.$total" ;;
  esac
done
exec 3<&-

if [ "$VERIFY_JOBS" -gt "$total" ]; then VERIFY_JOBS=$total; fi

status_of() {
  if ! IFS= read -r _status <"$tmp/status.$1"; then _status=missing; fi
}
group_of() {
  if ! IFS= read -r _group <"$tmp/group.$1"; then _group=; fi
}

launch_job() {
  _cmd=
  IFS= read -r _cmd <"$tmp/cmd.$1" || _cmd=
  (
    trap - 0 1 2 15
    rc=0
    sh -c "$_cmd" >"$tmp/out.$1" 2>&1 || rc=$?
    printf '%s\n' "$rc" >"$tmp/rc.$1"
  ) &
  printf '%s\n' "$!" >"$tmp/pid.$1"
  printf 'running\n' >"$tmp/status.$1"
}

running=0
completed=0
while [ "$completed" -lt "$total" ]; do
  launched=0
  i=1
  while [ "$i" -le "$total" ]; do
    status_of "$i"
    if [ "$_status" = pending ] && [ "$running" -lt "$VERIFY_JOBS" ]; then
      group_of "$i"
      grp=$_group
      busy=0
      if [ -n "$grp" ]; then
        j=1
        while [ "$j" -le "$total" ]; do
          status_of "$j"
          if [ "$_status" = running ]; then
            group_of "$j"
            if [ "$_group" = "$grp" ]; then busy=1; break; fi
          fi
          j=$((j + 1))
        done
      fi
      if [ "$busy" -eq 0 ]; then
        launch_job "$i"
        running=$((running + 1))
        launched=$((launched + 1))
      fi
    fi
    i=$((i + 1))
  done
  if [ "$launched" -eq 0 ]; then
    if [ "$running" -eq 0 ]; then
      echo "verify: scheduler stalled with $((total - completed)) jobs left" >&2
      exit 1
    fi
    j=1
    while [ "$j" -le "$total" ]; do
      status_of "$j"
      if [ "$_status" = running ]; then
        IFS= read -r pid <"$tmp/pid.$j" || pid=
        wait "$pid" || true
        printf 'done\n' >"$tmp/status.$j"
        running=$((running - 1))
        completed=$((completed + 1))
        break
      fi
      j=$((j + 1))
    done
  fi
done

failed=0
failures=
i=1
while [ "$i" -le "$total" ]; do
  cmd=
  IFS= read -r cmd <"$tmp/cmd.$i" || cmd=
  rc=1
  IFS= read -r rc <"$tmp/rc.$i" || rc=1
  case "$rc" in '' | *[!0-9]*) rc=1 ;; esac
  printf '===== %s =====\n' "$cmd"
  if [ -f "$tmp/out.$i" ]; then cat "$tmp/out.$i"; fi
  if [ "$rc" -ne 0 ]; then
    failed=$((failed + 1))
    failures="$failures
FAILED (exit $rc): $cmd"
  fi
  i=$((i + 1))
done

printf '\n===== verify summary =====\n'
if [ "$failed" -eq 0 ]; then
  printf 'verify: ok (%s jobs)\n' "$total"
  exit 0
fi
printf 'verify: %s of %s jobs failed\n%s\n' "$failed" "$total" "$failures"
exit 1
