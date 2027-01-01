#!/usr/bin/env python3
"""Offline `gh` stand-in for dev/tests/tracker-test.sh and the t2 eval fixture.

It records every argv line in GH_LOG (or EVAL_TOOL_LOG, else ./gh.log) and keeps
issues, labels, timelines, comments and PRs in GH_STATE/issues.json (else
./bin/gh-state/issues.json). It answers only the calls scripts/tracker.sh makes:

    gh issue list --search ... --json number --template ...
    gh issue view N --json body|labels --template|--jq ...
    gh issue create --title T --body-file F
    gh issue edit N --title T --body-file F
    gh issue comment N --body-file F
    gh api repos/R/issues/N/timeline --jq ...
    gh api repos/R/issues/N/comments --jq ...
    gh api -X PATCH repos/R/issues/comments/ID -F body=@F
    gh pr list --head B --json number,url --template ...

No network. The template/jq flags are honoured only for these fixed shapes.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import shlex
import sys


def log_path() -> pathlib.Path:
    explicit = os.environ.get("GH_LOG")
    if explicit:
        return pathlib.Path(explicit)
    tool_log = os.environ.get("EVAL_TOOL_LOG")
    if tool_log:
        return pathlib.Path(tool_log)
    return pathlib.Path("gh.log")


def state_path() -> pathlib.Path:
    explicit = os.environ.get("GH_STATE")
    base = pathlib.Path(explicit) if explicit else pathlib.Path("bin/gh-state")
    return base / "issues.json"


def empty_state() -> dict:
    return {"next": 1, "next_comment": 1, "issues": {}, "prs": []}


def load(path: pathlib.Path) -> dict:
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        for key, value in empty_state().items():
            data.setdefault(key, value)
        return data
    return empty_state()


def save(path: pathlib.Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def value(args: list[str], flag: str) -> str | None:
    for index, arg in enumerate(args):
        if arg == flag and index + 1 < len(args):
            return args[index + 1]
        if arg.startswith(flag + "="):
            return arg.split("=", 1)[1]
    return None


def first_number(args: list[str]) -> str | None:
    for arg in args:
        if arg.isdigit():
            return arg
    return None


def issue_by_number(data: dict, number: str) -> dict | None:
    return data["issues"].get(str(number))


def marker_match(search: str) -> tuple[str | None, str | None]:
    slug = re.search(r"spec-slug:\s*([A-Za-z0-9._-]+)", search)
    task = re.search(r"task:(\d+)", search)
    return (slug.group(1) if slug else None, task.group(1) if task else None)


def main(argv: list[str]) -> int:
    log = log_path()
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as handle:
        handle.write("gh " + shlex.join(argv) + "\n")

    path = state_path()
    data = load(path)

    if not argv:
        return 0
    command = argv[0]

    if command == "issue":
        sub = argv[1] if len(argv) > 1 else ""
        if sub == "list":
            search = value(argv, "--search") or value(argv, "-S") or ""
            slug, task = marker_match(search)
            for number, issue in sorted(data["issues"].items(), key=lambda pair: int(pair[0])):
                body = issue.get("body", "")
                if slug:
                    if f"spec-slug: {slug}" not in body and f"spec-slug:{slug}" not in body:
                        continue
                elif "spec-slug" not in body:
                    continue
                if task and f"task:{task} -->" not in body and f"task:{task}" not in body:
                    continue
                print(number)
            return 0

        if sub == "view":
            number = first_number(argv[2:])
            issue = issue_by_number(data, number or "")
            if not issue:
                sys.stderr.write(f"gh stub: no issue {number}\n")
                return 1
            fields = value(argv, "--json") or ""
            if "body" in fields:
                sys.stdout.write(issue.get("body", ""))
            elif "labels" in fields:
                for label in issue.get("labels", []):
                    print(label)
            elif "title" in fields:
                print(issue.get("title", ""))
            return 0

        if sub == "create":
            number = str(data["next"])
            data["next"] = int(number) + 1
            body_file = value(argv, "--body-file")
            body = pathlib.Path(body_file).read_text(encoding="utf-8") if body_file else ""
            data["issues"][number] = {
                "title": value(argv, "--title") or "",
                "body": body,
                "labels": [],
                "timeline": [],
                "comments": [],
            }
            save(path, data)
            print(f"https://github.com/o/r/issues/{number}")
            return 0

        if sub == "edit":
            number = first_number(argv[2:])
            issue = issue_by_number(data, number or "")
            if not issue:
                return 1
            body_file = value(argv, "--body-file")
            if body_file:
                issue["body"] = pathlib.Path(body_file).read_text(encoding="utf-8")
            title = value(argv, "--title")
            if title:
                issue["title"] = title
            save(path, data)
            return 0

        if sub == "comment":
            number = first_number(argv[2:])
            issue = issue_by_number(data, number or "")
            if not issue:
                return 1
            body_file = value(argv, "--body-file")
            body = pathlib.Path(body_file).read_text(encoding="utf-8") if body_file else ""
            comment_id = str(data["next_comment"])
            data["next_comment"] = int(comment_id) + 1
            issue.setdefault("comments", []).append(
                {"id": comment_id, "author": os.environ.get("GH_USER", "me"), "body": body}
            )
            save(path, data)
            print(f"https://github.com/o/r/issues/{number}#issuecomment-{comment_id}")
            return 0
        return 0

    if command == "pr":
        sub = argv[1] if len(argv) > 1 else ""
        if sub == "list":
            head = value(argv, "--head") or ""
            for pull in data.get("prs", []):
                if pull.get("branch") == head:
                    print(f"{pull['number']}\t{pull['url']}")
            return 0
        return 0

    if command == "api":
        path_arg = next((arg for arg in argv[1:] if arg.startswith("repos/")), "")
        jq = value(argv, "--jq") or ""

        if path_arg.startswith("repos/") and "/issues/comments/" in path_arg:
            if "-X" in argv and value(argv, "-X") == "PATCH":
                comment_id = path_arg.rsplit("/", 1)[1]
                body_file = ""
                for arg in argv:
                    if arg.startswith("body=@"):
                        body_file = arg.split("@", 1)[1]
                body = pathlib.Path(body_file).read_text(encoding="utf-8") if body_file else ""
                for issue in data["issues"].values():
                    for comment in issue.get("comments", []):
                        if str(comment.get("id")) == str(comment_id):
                            comment["body"] = body
                save(path, data)
            return 0

        number_match = re.search(r"/issues/(\d+)/(timeline|comments)$", path_arg)
        if not number_match:
            return 0
        number, kind = number_match.group(1), number_match.group(2)
        issue = issue_by_number(data, number)
        if not issue:
            return 1

        if kind == "timeline":
            for event in issue.get("timeline", []):
                if event.get("event") == "labeled":
                    print(f"{event.get('actor')}\t{event.get('label')}")
            return 0

        comments = issue.get("comments", [])
        hash_comments = [c for c in comments if "spec-hash:" in c.get("body", "")]
        if "last" in jq:
            logs = [c for c in comments if "spec-hash:" not in c.get("body", "")]
            if logs:
                sys.stdout.write(logs[-1]["body"])
            return 0
        if jq.strip().endswith(".id"):
            for comment in hash_comments:
                print(comment["id"])
            return 0
        for comment in hash_comments:
            sys.stdout.write(comment["body"])
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
