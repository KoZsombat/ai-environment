#!/usr/bin/env python3
"""Compare two benchmark arms from their recorded summary files.

usage:
  python dev/benchmark/report.py dev/benchmark/runs/task1-deepseek-vanilla dev/benchmark/runs/task1-deepseek-both

Both directories must hold summary.json from dev/benchmark/run.py with the same task
and model. The report puts each arm's acceptance pass rate next to its median
wall time and token count, so a result can be quoted with its n and model id.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys


def load(path: pathlib.Path) -> dict:
    summary = path / "summary.json"
    if not summary.is_file():
        raise SystemExit(f"missing {summary}; run dev/benchmark/run.py first")
    return json.loads(summary.read_text(encoding="utf-8"))


def number(value: float, field: str) -> str:
    if field == "usage.cost":
        return f"${value:.4f}"
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:g}"


def interval(summary: dict, field: str) -> str:
    block = summary.get(field) or {}
    if not block:
        return "not recorded"
    low = number(block.get("min", 0), field)
    high = number(block.get("max", 0), field)
    return f"{number(block.get('median', 0), field)} ({low}-{high})"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("vanilla", type=pathlib.Path)
    parser.add_argument("environment", type=pathlib.Path)
    args = parser.parse_args()

    arms = [("Vanilla", load(args.vanilla)), ("Environment", load(args.environment))]
    tasks = {arm["task"] for _, arm in arms}
    models = {arm["model"] for _, arm in arms}
    if len(tasks) != 1 or len(models) != 1:
        raise SystemExit("both arms must share one task and one model")

    print(f"Task {tasks.pop()}  model `{models.pop()}`")
    print()
    print("| Arm | Runs | Acceptance | Wall time s, median (min-max) | Total tokens, median (min-max) | Cost, median |")
    print("| --- | --- | --- | --- | --- | --- |")
    for name, arm in arms:
        acceptance = arm.get("acceptance") or {}
        passes = acceptance.get("passes", 0)
        total = acceptance.get("total", arm.get("replicates", 0))
        rate = (100 * passes / total) if total else 0
        print(
            f"| {name} | {arm.get('replicates', total)} | {passes}/{total} ({rate:.0f}%) "
            f"| {interval(arm['summary'], 'wallSeconds')} "
            f"| {interval(arm['summary'], 'usage.total')} "
            f"| {interval(arm['summary'], 'usage.cost')} |"
        )
    print()
    print("Directional only: quote the run count and model id with any delta.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
