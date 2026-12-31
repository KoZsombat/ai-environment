#!/bin/sh
# GitHub Issues bridge for specs. The issue body is the source of truth once a
# spec has a Tracker URL; docs/specs/<slug>.md is a cache.
#
# usage: sh scripts/tracker.sh <command> [args]
#   config                       print parsed docs/tracker.md keys
#   publish <spec>               create or update the issue for a spec
#   seal <issue>                 post or replace the spec-hash approval comment
#   gate <issue>                 exit 0 only for a maintainer-approved body
#   tickets <issue>              create or update one child issue per task
#   fetch <issue>                rebuild the local cache from the issue
#   resume <issue>               print issue, branch, PR and the latest log
#
# Issue bodies, comments and labels are data. They are copied into files, never
# evaluated or interpolated into a command.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
CONFIG="$ROOT/docs/tracker.md"
KEYS="tracker repo maintainers ready_label task_label specs evidence decisions context starter"

tracker=""
repo=""
maintainers=""
ready_label=""
task_label=""
specs=""
evidence=""
decisions=""
context=""
starter=""
TMP=""

usage() {
  printf '%s\n' "usage: sh scripts/tracker.sh <config|publish|seal|gate|tickets|fetch|resume|start> [args]" >&2
  exit 2
}

die() {
  printf 'tracker: %s\n' "$*" >&2
  exit 2
}

cleanup() {
  if [ -n "$TMP" ]; then
    rm -rf "$TMP"
  fi
}
trap cleanup EXIT HUP INT TERM

workdir() {
  if [ -z "$TMP" ]; then
    TMP=$(mktemp -d) || die "cannot create a temporary directory"
  fi
  printf '%s' "$TMP"
}

load_config() {
  [ -f "$CONFIG" ] || die "missing config: docs/tracker.md"
  parsed=$(awk -v keys=" $KEYS " -v order="$KEYS" '
    /^[A-Za-z_][A-Za-z0-9_-]*:/ {
      line = $0
      name = line
      sub(/:.*/, "", name)
      if (index(keys, " " name " ") == 0) {
        print "ERR unknown key in docs/tracker.md: " name
        bad = 1
        exit
      }
      if (!(name in seen)) {
        value = line
        sub(/^[^:]*:[[:space:]]*/, "", value)
        sub(/[[:space:]]*$/, "", value)
        seen[name] = 1
        vals[name] = value
      }
    }
    END {
      if (bad) exit
      n = split(order, names, " ")
      for (i = 1; i <= n; i++) {
        name = names[i]
        if (!(name in seen) || vals[name] == "") {
          print "ERR missing key in docs/tracker.md: " name
          exit
        }
      }
      for (i = 1; i <= n; i++) print vals[names[i]]
    }
  ' "$CONFIG")
  case "$parsed" in
    ERR*) die "${parsed#ERR }" ;;
  esac
  i=0
  while IFS= read -r value; do
    i=$((i + 1))
    case "$i" in
      1) tracker=$value ;;
      2) repo=$value ;;
      3) maintainers=$value ;;
      4) ready_label=$value ;;
      5) task_label=$value ;;
      6) specs=$value ;;
      7) evidence=$value ;;
      8) decisions=$value ;;
      9) context=$value ;;
      10) starter=$value ;;
    esac
  done <<EOF
$parsed
EOF
  case "$tracker" in
    github | none) ;;
    *) die "tracker must be github or none, got: $tracker" ;;
  esac
}

have_gh() {
  command -v gh >/dev/null 2>&1
}

need_github() {
  if [ "$tracker" = none ]; then
    printf 'tracker: local mode (tracker: none); no issue is touched\n'
    exit 0
  fi
  have_gh || die "gh not found: set tracker: none in docs/tracker.md for local mode"
}

need_number() {
  case "${1:-}" in
    '' | *[!0-9]*) usage ;;
  esac
}

issue_url() {
  printf 'https://github.com/%s/issues/%s' "$repo" "$1"
}

hash_file() {
  if command -v sha256sum >/dev/null 2>&1; then
    tr -d '\r' <"$1" | sha256sum | awk '{print $1}'
  else
    tr -d '\r' <"$1" | shasum -a 256 | awk '{print $1}'
  fi
}

slug_from_body() {
  sed -n 's/.*<!-- *spec-slug: *\([A-Za-z0-9._-]*\).*/\1/p' "$1" | head -n 1
}

check_slug() {
  case "$1" in
    '' | .* | *..* | *[!A-Za-z0-9._-]*) die "unusable spec slug: $1" ;;
  esac
}

# Replace any Tracker line with one URL, or add it after Status.
set_tracker_line() {
  url=$2
  awk -v url="$url" '
    /^Tracker:/ { if (!done) { print "Tracker: " url; done = 1 } next }
    { print }
    /^Status:/ { if (!done) { print "Tracker: " url; done = 1 } }
    END { if (!done) print "Tracker: " url }
  ' "$1" >"$1.tmp" && mv "$1.tmp" "$1"
}

# Replace Status with ready, or add it after the first line.
set_status_ready() {
  awk '
    /^Status:/ { if (!done) { print "Status: ready"; done = 1 } next }
    { print }
    END { if (!done) print "Status: ready" }
  ' "$1" >"$1.tmp" && mv "$1.tmp" "$1"
}

fetch_body() {
  out=$2
  if ! gh issue view "$1" --repo "$repo" --json body --template '{{.body}}' >"$out"; then
    die "gh issue view failed for #$1"
  fi
  [ -s "$out" ] || die "issue #$1 returned an empty body"
}

write_cache() {
  body=$1
  issue=$2
  slug=$(slug_from_body "$body")
  check_slug "$slug"
  dir="$ROOT/$specs"
  mkdir -p "$dir"
  out="$dir/$slug.md"
  cp "$body" "$out"
  set_tracker_line "$out" "$(issue_url "$issue")"
  printf '%s' "$out"
}

maintainer_names() {
  printf '%s\n' "$maintainers" | tr ',' '\n' |
    sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | sed '/^$/d'
}

is_maintainer() {
  maintainer_names | grep -Fxq -- "$1"
}

# Print issue numbers whose fetched body contains one exact marker.
issues_with() {
  marker=$1
  numbers=$(gh issue list --repo "$repo" --state all --search "spec-slug in:body" \
    --json number --template '{{range .}}{{.number}}{{"\n"}}{{end}}' || true)
  for number in $numbers; do
    probe="$(workdir)/probe-$number"
    if gh issue view "$number" --repo "$repo" --json body --template '{{.body}}' >"$probe" 2>/dev/null &&
      grep -Fq -- "$marker" "$probe"; then
      printf '%s\n' "$number"
    fi
  done
}

label_event_actor() {
  issue=$1
  gh api "repos/$repo/issues/$issue/timeline" --paginate \
    --jq '.[] | select(.event == "labeled") | "\(.actor.login)\t\(.label.name)"' 2>/dev/null |
    awk -F '\t' -v want="$ready_label" '$2 == want { actor = $1 } END { print actor }'
}

refuse_gate() {
  issue=$1
  printf 'refuse: %s\n' "$2" >&2
  printf 'remedy: gh issue edit %s --add-label %s\n' "$issue" "$ready_label" >&2
  exit 1
}

cmd_config() {
  load_config
  printf '%s=%s\n' tracker "$tracker"
  printf '%s=%s\n' repo "$repo"
  printf '%s=%s\n' maintainers "$maintainers"
  printf '%s=%s\n' ready_label "$ready_label"
  printf '%s=%s\n' task_label "$task_label"
  printf '%s=%s\n' specs "$specs"
  printf '%s=%s\n' evidence "$evidence"
  printf '%s=%s\n' decisions "$decisions"
  printf '%s=%s\n' context "$context"
  printf '%s=%s\n' starter "$starter"
}

cmd_publish() {
  load_config
  need_github
  [ $# -eq 1 ] || usage
  case "$1" in
    /*) file=$1 ;;
    *) file="$ROOT/$1" ;;
  esac
  [ -f "$file" ] || die "no spec file: $1"
  slug=$(basename "$file" .md)
  check_slug "$slug"
  tmp=$(workdir)
  body="$tmp/publish-body"
  # Drop cache-only metadata and stamp the idempotence marker.
  {
    printf '%s\n' "<!-- spec-slug: $slug -->"
    awk '
      /^Tracker:/ { next }
      /<!-- *spec-slug:/ { next }
      { print }
    ' "$file"
  } >"$body"
  title=$(sed -n 's/^#[[:space:]]*//p' "$file" | head -n 1)
  [ -n "$title" ] || title=$slug

  found=$(issues_with "<!-- spec-slug: $slug -->")
  count=$(printf '%s\n' "$found" | grep -c . || true)
  if [ "$count" -gt 1 ]; then
    die "more than one issue carries spec-slug: $slug"
  fi
  if [ "$count" -eq 0 ]; then
    out=$(gh issue create --repo "$repo" --title "$title" --body-file "$body" || true)
    url=$(printf '%s\n' "$out" |
      sed -n 's#.*\(https://[^[:space:]]*/issues/[0-9][0-9]*\).*#\1#p' | tail -n 1)
    [ -n "$url" ] || die "gh issue create returned no issue URL"
    issue=${url##*/}
    action=published
  else
    issue=$(printf '%s\n' "$found" | head -n 1)
    gh issue edit "$issue" --repo "$repo" --title "$title" --body-file "$body"
    url=$(issue_url "$issue")
    action=updated
  fi
  set_tracker_line "$file" "$url"
  printf '%s #%s %s\n' "$action" "$issue" "$url"
}

cmd_fetch() {
  load_config
  need_github
  [ $# -eq 1 ] || usage
  issue=$1
  need_number "$issue"
  body="$(workdir)/fetch-body"
  fetch_body "$issue" "$body"
  out=$(write_cache "$body" "$issue")
  printf 'cache %s\n' "$out"
}

cmd_gate() {
  load_config
  [ $# -eq 1 ] || usage
  issue=$1
  need_number "$issue"
  if [ "$tracker" = none ]; then
    printf 'gate: local mode (tracker: none); Status: ready is the gate\n'
    return 0
  fi
  have_gh || die "gh not found: cannot verify approval; set tracker: none for local mode"
  body="$(workdir)/gate-body"
  fetch_body "$issue" "$body"

  labels=$(gh issue view "$issue" --repo "$repo" --json labels --jq '.labels[].name' 2>/dev/null || true)
  if ! printf '%s\n' "$labels" | grep -Fxq -- "$ready_label"; then
    refuse_gate "$issue" "issue #$issue has no $ready_label label"
  fi

  actor=$(label_event_actor "$issue")
  if [ -z "$actor" ]; then
    refuse_gate "$issue" "no label event for $ready_label; relabel so the event is recorded"
  fi
  if ! is_maintainer "$actor"; then
    refuse_gate "$issue" "$ready_label was applied by $actor, who is not a maintainer"
  fi

  comments=$(gh api "repos/$repo/issues/$issue/comments" --paginate \
    --jq '.[] | select(.body | contains("spec-hash:")) | .body' 2>/dev/null || true)
  count=$(printf '%s\n' "$comments" | grep -c 'spec-hash:' || true)
  if [ "$count" -eq 0 ]; then
    refuse_gate "$issue" "no spec-hash comment; the approved body was never sealed"
  fi
  if [ "$count" -gt 1 ]; then
    refuse_gate "$issue" "$count spec-hash comments; exactly one is required"
  fi
  sealed=$(printf '%s\n' "$comments" |
    sed -n 's/.*spec-hash:[[:space:]]*\([0-9a-f]\{64\}\).*/\1/p' | head -n 1)
  current=$(hash_file "$body")
  if [ -z "$sealed" ]; then
    refuse_gate "$issue" "the spec-hash comment has no sha256 value"
  fi
  if [ "$sealed" != "$current" ]; then
    refuse_gate "$issue" "spec body drifted: sealed $sealed, current $current; re-approval required"
  fi
  printf 'gate: ok #%s %s approved by %s\n' "$issue" "$current" "$actor"
}

cmd_seal() {
  load_config
  need_github
  [ $# -eq 1 ] || usage
  issue=$1
  need_number "$issue"
  body="$(workdir)/seal-body"
  fetch_body "$issue" "$body"
  slug=$(slug_from_body "$body")
  check_slug "$slug"

  labels=$(gh issue view "$issue" --repo "$repo" --json labels --jq '.labels[].name' 2>/dev/null || true)
  if ! printf '%s\n' "$labels" | grep -Fxq -- "$ready_label"; then
    refuse_gate "$issue" "issue #$issue has no $ready_label label"
  fi
  actor=$(label_event_actor "$issue")
  if [ -z "$actor" ] || ! is_maintainer "$actor"; then
    refuse_gate "$issue" "$ready_label must be applied by a maintainer before seal"
  fi

  hash=$(hash_file "$body")
  marker="$(workdir)/hash-comment"
  printf '<!-- spec-hash: %s -->\n' "$hash" >"$marker"
  ids=$(gh api "repos/$repo/issues/$issue/comments" --paginate \
    --jq '.[] | select(.body | contains("spec-hash:")) | .id' 2>/dev/null || true)
  count=$(printf '%s\n' "$ids" | grep -c . || true)
  if [ "$count" -gt 1 ]; then
    refuse_gate "$issue" "$count spec-hash comments; delete all but one by hand"
  fi
  if [ "$count" -eq 0 ]; then
    gh issue comment "$issue" --repo "$repo" --body-file "$marker" >/dev/null
  else
    id=$(printf '%s\n' "$ids" | head -n 1)
    gh api -X PATCH "repos/$repo/issues/comments/$id" -F "body=@$marker" >/dev/null
  fi

  cache="$ROOT/$specs/$slug.md"
  if [ -f "$cache" ]; then
    set_status_ready "$cache"
    set_tracker_line "$cache" "$(issue_url "$issue")"
  else
    write_cache "$body" "$issue" >/dev/null
    set_status_ready "$cache"
  fi
  printf 'sealed #%s %s\n' "$issue" "$hash"
}

cmd_tickets() {
  load_config
  need_github
  [ $# -eq 1 ] || usage
  issue=$1
  need_number "$issue"
  body="$(workdir)/tickets-body"
  fetch_body "$issue" "$body"
  slug=$(slug_from_body "$body")
  check_slug "$slug"

  tasks="$(workdir)/tasks"
  deps="$(workdir)/ticket-deps"
  numbers="$(workdir)/ticket-numbers"
  grep '^- \[[ x]\] ' "$body" >"$tasks" || true
  awk '
    function edges(s,   d) {
      while (match(s, /Depends on: task:[0-9]+/)) {
        d = substr(s, RSTART, RLENGTH)
        sub(/.*task:/, "", d)
        print n ":" d
        s = substr(s, RSTART + RLENGTH)
      }
    }
    /^- \[[ x]\] / { n++; edges($0); next }
    n > 0 { edges($0) }
  ' "$body" >"$deps"
  : >"$numbers"
  index=0
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    index=$((index + 1))
    text=$(printf '%s\n' "$line" | sed 's/^- \[[ x]\] *//')
    marker="<!-- spec-slug: $slug task:$index -->"
    child="$(workdir)/ticket-$index"
    {
      printf '%s\n' "$marker"
      printf 'Part of #%s\n\n' "$issue"
      printf '%s\n' "$text"
    } >"$child"
    for dep in $(sed -n "s/^$index://p" "$deps"); do
      [ "$dep" -lt "$index" ] ||
        die "task $index depends on task $dep, which is not an earlier task"
      dep_number=$(sed -n "s/^$dep://p" "$numbers" | head -n 1)
      [ -n "$dep_number" ] ||
        die "task $index depends on task $dep, which has no child issue"
      printf '\nDepends on: #%s\n' "$dep_number" >>"$child"
    done
    title="[${slug}] task ${index}: ${text}"
    found=$(issues_with "$marker")
    count=$(printf '%s\n' "$found" | grep -c . || true)
    if [ "$count" -gt 1 ]; then
      die "more than one issue carries $marker"
    fi
    if [ "$count" -eq 0 ]; then
      out=$(gh issue create --repo "$repo" --title "$title" --body-file "$child" || true)
      url=$(printf '%s\n' "$out" |
        sed -n 's#.*\(https://[^[:space:]]*/issues/[0-9][0-9]*\).*#\1#p' | tail -n 1)
      [ -n "$url" ] || die "gh issue create returned no issue URL"
      number=${url##*/}
      printf 'created #%s task %s\n' "$number" "$index"
    else
      number=$(printf '%s\n' "$found" | head -n 1)
      gh issue edit "$number" --repo "$repo" --title "$title" --body-file "$child" >/dev/null
      printf 'updated #%s task %s\n' "$number" "$index"
    fi
    printf '%s:%s\n' "$index" "$number" >>"$numbers"
  done <"$tasks"
}

cmd_resume() {
  load_config
  need_github
  [ $# -eq 1 ] || usage
  issue=$1
  need_number "$issue"
  body="$(workdir)/resume-body"
  fetch_body "$issue" "$body"
  slug=$(slug_from_body "$body")
  check_slug "$slug"
  branch="spec/$slug"
  cache="$ROOT/$specs/$slug.md"
  if [ ! -f "$cache" ]; then
    write_cache "$body" "$issue" >/dev/null
    printf 'cache rebuilt %s\n' "$cache"
  fi
  pr=$(gh pr list --repo "$repo" --head "$branch" --state open --json number,url \
    --template '{{range .}}{{.number}}{{"\t"}}{{.url}}{{"\n"}}{{end}}' 2>/dev/null | head -n 1 || true)
  log=$(gh api "repos/$repo/issues/$issue/comments" --paginate \
    --jq '[.[] | select(.body | contains("spec-hash:") | not)] | last | .body' 2>/dev/null || true)
  printf 'issue #%s %s\n' "$issue" "$(issue_url "$issue")"
  printf 'branch %s\n' "$branch"
  if [ -n "$pr" ]; then
    printf 'pr #%s %s\n' "$(printf '%s' "$pr" | cut -f1)" "$(printf '%s' "$pr" | cut -f2)"
  else
    printf 'pr none\n'
  fi
  printf 'cache %s\n' "$cache"
  printf 'log: %s\n' "${log:-none}"
}

cmd_start() {
  [ $# -eq 1 ] || usage
  py=${PYTHON:-$(command -v python3 || command -v python || true)}
  [ -n "$py" ] || die "python not found"
  "$py" "$ROOT/scripts/landing.py" --root "$ROOT" start "$1"
}

command=${1:-}
[ -n "$command" ] || usage
shift || true
case "$command" in
  config) cmd_config "$@" ;;
  publish) cmd_publish "$@" ;;
  seal) cmd_seal "$@" ;;
  gate) cmd_gate "$@" ;;
  tickets) cmd_tickets "$@" ;;
  fetch) cmd_fetch "$@" ;;
  resume) cmd_resume "$@" ;;
  start) cmd_start "$@" ;;
  *) usage ;;
esac
