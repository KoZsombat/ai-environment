#!/usr/bin/env python3
"""Run agent eval cases in a fresh copy of a fixture repo.

usage:
  AGENT_CMD='omp -p' python eval/run.py [--case e1] [--list] [--timeout 300]

Each case runs in its own temporary git repo. The agent gets the task and the
case's skill name. The case passes only when its check command exits 0.

Environment:
  AGENT_CMD   command that accepts a prompt as its last argument (required)
  PYTHON      interpreter for the fixture (default: python)
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent
FIXTURE = ROOT / "fixture"
CASES = ROOT / "cases.jsonl"


def load_cases() -> list[dict]:
    cases = []
    for number, line in enumerate(CASES.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            cases.append(json.loads(line))
        except json.JSONDecodeError as error:
            raise SystemExit(f"case line {number}: {error}") from error
    return cases


def clean_env() -> dict[str, str]:
    """Every child runs on the temp repo, so inherited GIT_* pointers must go.

    A parent git process (a pre-commit hook, an agent) exports GIT_DIR and
    GIT_INDEX_FILE; leaking them makes the fixture repo operate on the wrong
    index and the baseline commit fails.
    """
    return {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


def git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=eval", "-c", "user.email=eval@example.com", *args],
        cwd=cwd,
        env=clean_env(),
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def run_case(case: dict, agent_cmd: str, timeout: int) -> dict:
    started = time.time()
    work = pathlib.Path(tempfile.mkdtemp(prefix=f"eval-{case['id']}-"))
    repo = work / "repo"
    try:
        fixture = ROOT / case.get("fixture", "fixture")
        shutil.copytree(fixture, repo)
        git(repo, "init", "-q")
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "baseline")

        skill = f"Use the {case['skill']} skill. " if case.get("skill") else ""
        prompt = (
            f"{skill}{case['task']}\n\n"
            "Work in this repository. Run the verify command and report evidence. "
            "Do not stop until the task is done or you are genuinely blocked."
        )
        command = shlex.split(agent_cmd)
        if not command:
            return {
                "id": case["id"],
                "pass": False,
                "reason": "AGENT_CMD is empty",
                "seconds": round(time.time() - started, 1),
            }
        command.append(prompt)
        try:
            agent = subprocess.run(
                command,
                cwd=repo,
                env=clean_env(),
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return {
                "id": case["id"],
                "pass": False,
                "reason": f"agent timeout after {timeout}s",
                "seconds": round(time.time() - started, 1),
            }

        check = subprocess.run(
            ["sh", "-c", case["check"]],
            cwd=repo,
            env=clean_env(),
            capture_output=True,
            text=True,
            timeout=120,
        )
        diff = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo,
            env=clean_env(),
            capture_output=True,
            text=True,
        ).stdout.strip()
        return {
            "id": case["id"],
            "pass": check.returncode == 0,
            "reason": (check.stdout + check.stderr).strip()[-1_000:],
            "agent_exit": agent.returncode,
            "agent_tail": (agent.stdout + agent.stderr).strip()[-1_000:],
            "changes": diff,
            "seconds": round(time.time() - started, 1),
        }
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()

    cases = load_cases()
    if args.case:
        wanted = set(args.case)
        cases = [case for case in cases if case["id"] in wanted]
        if not cases:
            raise SystemExit(f"no cases matched: {', '.join(sorted(wanted))}")
    if args.list:
        for case in cases:
            print(f"{case['id']}\t{case.get('skill', '-')}\t{case['task']}")
        return 0

    agent_cmd = os.environ.get("AGENT_CMD", "").strip()
    if not agent_cmd:
        raise SystemExit("set AGENT_CMD to a command that accepts a prompt")

    results = [run_case(case, agent_cmd, args.timeout) for case in cases]
    failed = 0
    for result in results:
        status = "PASS" if result["pass"] else "FAIL"
        print(f"{status}  {result['id']}  {result['seconds']}s")
        if not result["pass"]:
            failed += 1
            print(f"      {result.get('reason', '')}")
            if result.get("changes"):
                print("      changes:")
                for line in result["changes"].splitlines():
                    print(f"        {line}")
            if result.get("agent_tail"):
                print("      agent:")
                for line in result["agent_tail"].splitlines():
                    print(f"        {line}")
    print(f"\n{len(results) - failed}/{len(results)} passed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
