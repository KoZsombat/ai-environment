#!/usr/bin/env python3
"""Summarize one pull request for the ship skill.

usage: pr_state.py [--json-file FILE] [--since ISO] [--wait SECONDS] [--interval SECONDS] [<pr>]

Without --json-file, reads `gh pr view <pr> --json ...` and can poll until the
PR is no longer pending or --wait expires. With --json-file, parses a saved
response offline for tests.

Exit codes: 0 gate ready, 2 gate hold, 3 checks/mergeability pending, 1 error.
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone

FIELDS = (
    "number,state,isDraft,mergeable,mergeStateStatus,reviewDecision,"
    "headRefOid,baseRefName,statusCheckRollup,comments,reviews"
)


def parse_time(value):
    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def fetch(pr, repo):
    command = ["gh", "pr", "view", str(pr), "--json", FIELDS]
    if repo:
        command += ["--repo", repo]
    proc = subprocess.run(command, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "gh pr view failed")
    return json.loads(proc.stdout)


def check_state(item):
    state = str(item.get("state", "")).upper()
    status = str(item.get("status", "")).upper()
    conclusion = str(item.get("conclusion", "")).upper()
    if state:
        if state in ("SUCCESS", "NEUTRAL", "SKIPPED"):
            return "pass"
        if state in ("FAILURE", "ERROR", "ACTION_REQUIRED", "CANCELLED", "TIMED_OUT"):
            return "fail"
        return "pending"
    if status and status != "COMPLETED":
        return "pending"
    if conclusion in ("SUCCESS", "NEUTRAL", "SKIPPED"):
        return "pass"
    if conclusion in ("", "PENDING"):
        return "pending"
    return "fail"


def summarize(data, since=None):
    checks = [check_state(item) for item in data.get("statusCheckRollup") or []]
    counts = {name: checks.count(name) for name in ("pass", "fail", "pending")}

    latest = {}
    for review in data.get("reviews") or []:
        state = str(review.get("state", "")).upper()
        if state in ("COMMENTED", "PENDING", ""):
            continue
        author = (review.get("author") or {}).get("login") or "unknown"
        stamp = parse_time(review.get("submittedAt") or review.get("createdAt"))
        previous = latest.get(author)
        if previous is None or (stamp and (previous[0] is None or stamp >= previous[0])):
            latest[author] = (stamp, state)
    changes = sorted(author for author, (_, state) in latest.items() if state == "CHANGES_REQUESTED")
    approved = sorted(author for author, (_, state) in latest.items() if state == "APPROVED")

    cutoff = parse_time(since) if since else None
    new_comments = []
    for comment in data.get("comments") or []:
        stamp = parse_time(comment.get("createdAt") or comment.get("updatedAt"))
        if cutoff and stamp and stamp <= cutoff:
            continue
        author = (comment.get("author") or {}).get("login") or "unknown"
        body = (comment.get("body") or "").strip()
        first = body.splitlines()[0][:80] if body else ""
        new_comments.append((author, first, comment.get("createdAt") or ""))

    hard = []
    pending = []
    state = str(data.get("state", "")).upper()
    if state != "OPEN":
        hard.append("state %s" % state)
    if data.get("isDraft"):
        hard.append("draft")
    mergeable = str(data.get("mergeable", "")).upper()
    if mergeable == "CONFLICTING":
        hard.append("merge conflict")
    elif mergeable != "MERGEABLE":
        pending.append("mergeable %s" % (mergeable or "UNKNOWN"))
    merge_state = str(data.get("mergeStateStatus", "")).upper()
    if merge_state in ("BEHIND", "DIRTY", "BLOCKED"):
        hard.append("merge state %s" % merge_state)
    elif merge_state and merge_state not in ("CLEAN", "HAS_HOOKS"):
        pending.append("merge state %s" % merge_state)
    if counts["fail"]:
        hard.append("%d failing check(s)" % counts["fail"])
    if changes:
        hard.append("changes requested by %s" % ", ".join(changes))
    if str(data.get("reviewDecision", "")).upper() == "REVIEW_REQUIRED" and not approved:
        hard.append("human review required")
    if counts["pending"]:
        pending.append("%d pending check(s)" % counts["pending"])

    if hard:
        gate, code = "hold", 2
    elif pending:
        gate, code = "pending", 3
    else:
        gate, code = "ready", 0

    blockers = hard + pending
    lines = [
        "PR #%s: %s, draft=%s, mergeable=%s, merge_state=%s, review=%s"
        % (
            data.get("number", "?"),
            state or "UNKNOWN",
            "yes" if data.get("isDraft") else "no",
            mergeable or "UNKNOWN",
            merge_state or "UNKNOWN",
            str(data.get("reviewDecision", "")).upper() or "NONE",
        ),
        "head: %s base: %s" % (data.get("headRefOid") or "unknown", data.get("baseRefName") or "unknown"),
        "checks: %d pass, %d fail, %d pending" % (counts["pass"], counts["fail"], counts["pending"]),
        "reviews: changes_requested=%d approved=%d" % (len(changes), len(approved)),
        "new comments: %d" % len(new_comments),
    ]
    for author, first, stamp in new_comments[:10]:
        lines.append("  - %s @%s: %s" % (stamp or "unknown-time", author, first))
    lines.append("gate: %s%s" % (gate, (" (" + "; ".join(blockers) + ")") if blockers else ""))
    if gate == "ready":
        lines.append("next: report ready; merge only when the user explicitly asked")
    elif gate == "pending":
        lines.append("next: wait for checks/mergeability; rerun with --since <last-push>")
    elif "human review required" in hard:
        lines.append("next: wait for human review/approval; do not merge")
    else:
        lines.append("next: fix or rebase, or stop and ask the user")
    return "\n".join(lines) + "\n", code


def main():
    parser = argparse.ArgumentParser(description="Summarize one pull request for ship.")
    parser.add_argument("pr", nargs="?", help="pull request number")
    parser.add_argument("--repo", default="", help="owner/name")
    parser.add_argument("--json-file", default="", help="saved gh pr view JSON")
    parser.add_argument("--since", default="", help="only show comments newer than this ISO time")
    parser.add_argument("--wait", type=int, default=0, help="seconds to poll for a non-pending gate")
    parser.add_argument("--interval", type=int, default=15, help="poll interval seconds")
    args = parser.parse_intermixed_args()

    if not args.json_file and not args.pr:
        print("pr_state: pass a PR number or --json-file", file=sys.stderr)
        return 1
    try:
        if args.json_file:
            with open(args.json_file, encoding="utf-8") as handle:
                data = json.load(handle)
            output, code = summarize(data, args.since)
            sys.stdout.write(output)
            return code
        deadline = time.time() + max(0, args.wait)
        while True:
            data = fetch(args.pr, args.repo)
            output, code = summarize(data, args.since)
            if code != 3 or args.wait <= 0 or time.time() >= deadline:
                sys.stdout.write(output)
                return code
            time.sleep(max(1, args.interval))
    except (OSError, RuntimeError, ValueError) as error:
        print("pr_state: %s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
