#!/bin/sh
# Compare the pinned upstream commits in NOTICE.md with the remote heads.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

check() {
  repo=$1
  pinned=$2
  remote=$(git ls-remote "$repo" HEAD 2>/dev/null | cut -f1)
  if [ -z "$remote" ]; then
    echo "unreachable $repo"
  elif [ "$remote" = "$pinned" ]; then
    echo "current     $repo $pinned"
  else
    echo "moved       $repo $pinned -> $remote"
  fi
}

check https://github.com/mattpocock/skills 7dd7987c1ed67ba8703b93955830fc755546ec21
check https://github.com/addyosmani/agent-skills 57d90c8b288b6d87787e6451f24af6e095ef4488
check https://github.com/cursor/plugins 67f6abcbeaa4b549c30f7fd7074424b3f747dcab
check https://github.com/janestreet/agent_skills 45a7e47ad18b692e0df94df5619bc38b482f3d51
