#!/usr/bin/env python3
"""Run banking benchmark arms with omp and collect metrics.

usage:
  python benchmark/run.py --plan
  python benchmark/run.py --task 1 --model commandcode/deepseek/deepseek-v4.1-flash --mode vanilla
  python benchmark/run.py --task 2 --mode both --replicates 3 --label task2-both

Task 1 builds a fresh app from TASK.md. Task 2 starts from the checked-in app in
benchmark/fixtures/task2/ and adds per-account overdraft limits, idempotent
withdrawals keyed by a client request id, and an in-place migration of a
pre-change database, so the result covers change work as well as greenfield
builds. Every arm starts from an empty temp copy; the vanilla arm disables
skills, rules and context files. Both use --no-session so context does not carry
between runs.

--plan prints the 12-cell matrix (2 models x 2 tasks x 3 replicates); it calls no
model and needs no network.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import pathlib
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent
NPM = shutil.which("npm.cmd") or shutil.which("npm") or "npm"
NODE = shutil.which("node") or "node"
NPM_CLI = pathlib.Path(NPM).parent / "node_modules" / "npm" / "bin" / "npm-cli.js"
RUNS = ROOT / "runs"
SKILLS_DIR = pathlib.Path(
    os.environ.get("OMP_SKILLS_DIR", pathlib.Path.home() / ".omp" / "agent" / "skills")
)
IGNORE = shutil.ignore_patterns(
    "node_modules", ".next", ".git", "data", "*.db", "*.db-*", ".turbo", "dist-test"
)

MODELS = [
    "commandcode/deepseek/deepseek-v4.1-flash",
    "commandcode/reflection/beam-contributor:free",
]
MODEL_FAMILIES = {
    "commandcode/deepseek/deepseek-v4.1-flash": "DeepSeek",
    "commandcode/reflection/beam-contributor:free": "Reflection",
}
TASKS = ["1", "2"]
PLAN_REPLICATES = 3
FIXTURE2 = ROOT / "fixtures" / "task2"
TASK_FILES = {"1": ROOT / "TASK.md", "2": FIXTURE2 / "TASK2.md"}
ACCEPTS = {"1": ROOT / "acceptance.mjs", "2": ROOT / "acceptance2.mjs"}
PROMPTS = {
    task: (ROOT / f"PROMPT{'' if task == '1' else task}.md").read_text(encoding="utf-8").strip()
    for task in TASKS
}
SUMMARY_FIELDS = [
    "wallSeconds",
    "turns",
    "toolCalls",
    "assistantMessages",
    "usage.input",
    "usage.output",
    "usage.cacheRead",
    "usage.cacheWrite",
    "usage.total",
    "usage.cost",
    "build.seconds",
    "acceptance.seconds",
    "source.files",
    "source.lines",
    "source.bytes",
]


def plan(models: list[str], tasks: list[str], replicates: int) -> list[dict]:
    families = {MODEL_FAMILIES.get(model, "unknown") for model in models}
    if len(families) < 2:
        raise SystemExit(
            "plan needs two model families; got: " + ", ".join(sorted(families))
        )
    cells = []
    for model in models:
        for task in tasks:
            for replicate in range(1, replicates + 1):
                cells.append(
                    {
                        "cell": len(cells) + 1,
                        "model": model,
                        "family": MODEL_FAMILIES.get(model, "unknown"),
                        "task": task,
                        "replicate": replicate,
                        "arms": ["vanilla", "environment"],
                    }
                )
    return cells


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def guard_start(task: str, work: pathlib.Path) -> None:
    if task == "1":
        entries = sorted(item.name for item in work.iterdir())
        if entries != ["TASK.md"]:
            raise SystemExit(
                f"greenfield guard: task 1 starts with {entries}, expected only TASK.md"
            )
    else:
        for name in ("TASK2.md", "package.json"):
            if not (work / name).is_file():
                raise SystemExit(f"task 2 guard: fixture is missing {name}")


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_tree(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    for item in sorted(path.rglob("*")):
        if not item.is_file():
            continue
        if any(part in {"node_modules", ".git", ".next", "data"} for part in item.parts):
            continue
        digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(item.read_bytes())
    return digest.hexdigest()


def parse_omp(path: pathlib.Path) -> dict:
    usage = {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "total": 0, "cost": 0.0}
    turns = 0
    tool_calls = 0
    assistant_messages = 0
    skill_reads: list[str] = []
    model = ""
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = event.get("type")
        if kind == "turn_start":
            turns += 1
        if kind == "tool_execution_start":
            tool_calls += 1
            call_args = event.get("args") or {}
            skill_path = ""
            if isinstance(call_args, dict):
                skill_path = call_args.get("path") or call_args.get("file_path") or ""
            if isinstance(skill_path, str) and skill_path.startswith("skill://"):
                skill_reads.append(skill_path)
        if kind != "message_end":
            continue
        message = event.get("message") or {}
        if message.get("role") != "assistant":
            continue
        assistant_messages += 1
        model = message.get("model") or model
        block = message.get("usage") or {}
        usage["input"] += block.get("input", 0) or 0
        usage["output"] += block.get("output", 0) or 0
        usage["cacheRead"] += block.get("cacheRead", 0) or 0
        usage["cacheWrite"] += block.get("cacheWrite", 0) or 0
        usage["total"] += block.get("totalTokens", 0) or 0
        cost = block.get("cost") or {}
        usage["cost"] += cost.get("total", 0) or 0
    usage["cost"] = round(usage["cost"], 6)
    return {
        "model": model,
        "turns": turns,
        "toolCalls": tool_calls,
        "assistantMessages": assistant_messages,
        "skillReads": sorted(set(skill_reads)),
        "usage": usage,
    }


def source_stats(path: pathlib.Path) -> dict:
    skipped = {"node_modules", ".next", ".git", "data"}
    if any(part in skipped for part in path.parts):
        return {"files": 0, "lines": 0, "bytes": 0, "suffixes": {}}
    files = 0
    lines = 0
    bytes_ = 0
    suffixes: dict[str, int] = {}
    text_suffixes = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".css", ".md", ".json", ".html"}
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [name for name in dirnames if name not in skipped]
        for name in filenames:
            if name in skipped:
                continue
            item = pathlib.Path(dirpath, name)
            if not item.is_file():
                continue
            suffix = item.suffix
            if suffix in {".db", ".db-wal", ".db-shm"}:
                continue
            files += 1
            bytes_ += item.stat().st_size
            if suffix in text_suffixes:
                try:
                    lines += len(item.read_text(encoding="utf-8", errors="replace").splitlines())
                except OSError:
                    pass
            suffixes[suffix or "<none>"] = suffixes.get(suffix or "<none>", 0) + 1
    return {"files": files, "lines": lines, "bytes": bytes_, "suffixes": suffixes}


def run_once(task: str, model: str, mode: str, timeout: int, out_dir: pathlib.Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    work = pathlib.Path(tempfile.mkdtemp(prefix=f"bank-task{task}-"))
    try:
        if task == "2":
            shutil.copytree(FIXTURE2, work, ignore=IGNORE, dirs_exist_ok=True)
        else:
            (work / "TASK.md").write_text(TASK_FILES[task].read_text(encoding="utf-8"), encoding="utf-8")

        guard_start(task, work)
        command = [
            shutil.which("omp") or "omp",
            "-p",
            "--mode",
            "json",
            "--no-session",
            "--auto-approve",
            "--model",
            model,
        ]
        if mode == "vanilla":
            command += ["--no-skills", "--no-rules", "--no-context-files"]
        elif mode == "rules":
            command += ["--no-skills"]
        else:
            if mode == "skills":
                command += ["--no-rules"]
            command += ["--no-skills"]
            installed = sorted(
                skill for skill in SKILLS_DIR.iterdir() if (skill / "SKILL.md").is_file()
            ) if SKILLS_DIR.is_dir() else []
            if not installed:
                raise SystemExit(f"environment arm: no installed skills in {SKILLS_DIR}")
            for skill in installed:
                command += ["--skill", str(skill)]
        command.append(PROMPTS[task])

        started = time.time()
        started_at = datetime.now(timezone.utc).isoformat()
        timed_out = False
        with (out_dir / "omp.jsonl").open("wb") as stdout, (out_dir / "omp.stderr.log").open("wb") as stderr:
            try:
                agent = subprocess.run(
                    command,
                    cwd=work,
                    stdout=stdout,
                    stderr=stderr,
                    timeout=timeout,
                )
                agent_exit = agent.returncode
            except subprocess.TimeoutExpired:
                timed_out = True
                agent_exit = 124
        wall = round(time.time() - started, 1)

        parsed = parse_omp(out_dir / "omp.jsonl")

        build_started = time.time()
        try:
            if NPM_CLI.exists():
                build_command = [NODE, str(NPM_CLI), "run", "build"]
            else:
                build_command = [NPM, "run", "build"]
            build = subprocess.run(
                build_command,
                cwd=work,
                capture_output=True,
                text=True,
                timeout=900,
            )
            build_exit, build_out, build_err = build.returncode, build.stdout, build.stderr
        except subprocess.TimeoutExpired as error:
            build_exit = 124
            build_out = (error.stdout or b"").decode(errors="replace") if isinstance(error.stdout, bytes) else (error.stdout or "")
            build_err = "build timed out after 900s"
        build_seconds = round(time.time() - build_started, 1)

        port = free_port()
        acceptance_path = out_dir / "acceptance.json"
        accept_started = time.time()
        try:
            acceptance = subprocess.run(
                [
                    "node",
                    str(ACCEPTS[task]),
                    "--cwd",
                    str(work),
                    "--port",
                    str(port),
                    "--out",
                    str(acceptance_path),
                ],
                cwd=work,
                env={**os.environ, "NPM_PATH": NPM},
                capture_output=True,
                text=True,
                timeout=420,
            )
            acceptance_exit = acceptance.returncode
        except subprocess.TimeoutExpired:
            acceptance_exit = 124
        acceptance_seconds = round(time.time() - accept_started, 1)

        stats = source_stats(work)
        package = {}
        if (work / "package.json").exists():
            try:
                data = json.loads((work / "package.json").read_text(encoding="utf-8"))
                package = {
                    "dependencies": data.get("dependencies", {}),
                    "devDependencies": data.get("devDependencies", {}),
                    "scripts": data.get("scripts", {}),
                }
            except json.JSONDecodeError:
                package = {"error": "invalid package.json"}

        shutil.copytree(work, out_dir / "app", ignore=IGNORE)
        metrics = {
            "task": task,
            "model": model,
            "mode": mode,
            "startedAt": started_at,
            "wallSeconds": wall,
            "timedOut": timed_out,
            "agentExit": agent_exit,
            "reportedModel": parsed["model"],
            "turns": parsed["turns"],
            "toolCalls": parsed["toolCalls"],
            "assistantMessages": parsed["assistantMessages"],
            "skillReads": parsed["skillReads"],
            "usage": parsed["usage"],
            "build": {
                "exit": build_exit,
                "seconds": build_seconds,
                "stdout": build_out[-6000:],
                "stderr": build_err[-6000:],
            },
            "acceptance": {
                "exit": acceptance_exit,
                "seconds": acceptance_seconds,
                "result": json.loads(acceptance_path.read_text(encoding="utf-8"))
                if acceptance_path.exists()
                else None,
            },
            "source": stats,
            "package": package,
        }
        (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
        raw = out_dir / "omp.jsonl"
        if raw.exists():
            with raw.open("rb") as source, gzip.open(out_dir / "omp.jsonl.gz", "wb") as target:
                target.write(source.read())
            raw.unlink()
        return metrics
    finally:
        shutil.rmtree(work, ignore_errors=True)


def get(metrics: dict, dotted: str) -> float:
    value: object = metrics
    for part in dotted.split("."):
        if not isinstance(value, dict):
            return 0.0
        value = value.get(part, 0)
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def summarize(runs: list[dict]) -> dict[str, dict[str, float]]:
    summary = {}
    for field in SUMMARY_FIELDS:
        values = [get(run, field) for run in runs]
        summary[field] = {
            "median": round(statistics.median(values), 3),
            "min": round(min(values), 3),
            "max": round(max(values), 3),
        }
    return summary


def overbuild_guard(cells: list[dict]) -> dict:
    by_mode = {cell["mode"]: cell for cell in cells}
    vanilla = by_mode.get("vanilla")
    environment = by_mode.get("environment")
    if not vanilla or not environment:
        return {"overbuild": False, "reason": "both arms not present"}
    van_tokens = vanilla["summary"]["usage.total"]["median"]
    env_tokens = environment["summary"]["usage.total"]["median"]
    van_accept = vanilla.get("acceptance", {})
    env_accept = environment.get("acceptance", {})
    same = van_accept.get("passes") == env_accept.get("passes")
    full = env_accept.get("passes") == env_accept.get("total")
    overbuild = bool(van_tokens and env_tokens > 1.3 * van_tokens and same and full)
    return {
        "overbuild": overbuild,
        "vanillaTokens": van_tokens,
        "environmentTokens": env_tokens,
        "ratio": round(env_tokens / van_tokens, 3) if van_tokens else None,
        "sameAcceptance": same,
        "threshold": 1.3,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label")
    parser.add_argument("--mode", choices=["vanilla", "rules", "skills", "both"], default="both")
    parser.add_argument("--task", default="1")
    parser.add_argument("--model", default=MODELS[0])
    parser.add_argument("--models", help="comma-separated model ids for --plan")
    parser.add_argument("--replicates", type=int)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()

    if args.plan:
        models = [item.strip() for item in args.models.split(",") if item.strip()] if args.models else MODELS
        print(json.dumps(plan(models, TASKS, args.replicates or PLAN_REPLICATES), indent=2))
        return 0

    if args.task not in TASKS:
        raise SystemExit(f"--task must be one of {', '.join(TASKS)}")
    if not args.model.strip():
        raise SystemExit("--model must not be empty")
    replicates = args.replicates or 1
    if replicates < 1:
        raise SystemExit("--replicates must be at least 1")

    label = args.label or f"task{args.task}-{args.model.split('/')[-1]}-{args.mode}"
    out_root = RUNS / label
    if out_root.exists():
        shutil.rmtree(out_root)

    modes = modes_for(args.mode)
    cells = []
    for mode in modes:
        out_dir = out_root if len(modes) == 1 else out_root / mode
        cell = run_cell(args.task, args.model, mode, replicates, args.timeout, out_dir)
        cells.append(cell)

    if len(cells) == 1:
        result: dict[str, object] = cells[0]
        result["guards"] = overbuild_guard(cells)
    else:
        result = {
            "task": args.task,
            "model": args.model,
            "mode": args.mode,
            "replicates": replicates,
            "cells": [
                {
                    "mode": cell["mode"],
                    "summary": cell["summary"],
                    "acceptance": cell["acceptance"],
                    "timedOut": cell["timedOut"],
                    "dir": str(out_root / cell["mode"]),
                }
                for cell in cells
            ],
            "timedOut": sum(int(cell["timedOut"]) for cell in cells),
            "guards": overbuild_guard(cells),
        }
        (out_root / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    if result.get("guards", {}).get("overbuild"):
        print("guard: environment spent >30% more tokens with the same acceptance; overbuild flagged", file=sys.stderr)
    print(json.dumps(result, indent=2))
    return 0 if result["timedOut"] == 0 else 1


def modes_for(mode: str) -> list[str]:
    return ["vanilla", "environment"] if mode == "both" else [mode]


def run_cell(
    task: str, model: str, mode: str, replicates: int, timeout: int, out_dir: pathlib.Path
) -> dict:
    runs = []
    for replicate in range(1, replicates + 1):
        target = out_dir if replicates == 1 else out_dir / f"replicate-{replicate}"
        metrics = run_once(task, model, mode, timeout, target)
        runs.append(metrics)
        print(
            f"run {replicate}/{replicates}  task {task}  {model}  {mode}  "
            f"{metrics['wallSeconds']}s  acceptance {metrics['acceptance']['exit']}  "
            f"tokens {metrics['usage']['total']}",
            flush=True,
        )

    result: dict[str, object] = {
        "task": task,
        "model": model,
        "mode": mode,
        "replicates": len(runs),
        "family": MODEL_FAMILIES.get(model, "unknown"),
        "taskHash": sha256_file(TASK_FILES[task]),
        "fixtureHash": sha256_tree(FIXTURE2) if task == "2" else "",
        "summary": summarize(runs),
        "acceptance": {
            "passes": sum(1 for run in runs if run["acceptance"]["exit"] == 0),
            "total": len(runs),
            "exits": [run["acceptance"]["exit"] for run in runs],
        },
        "timedOut": sum(1 for run in runs if run["timedOut"]),
        "runs": [
            {
                "replicate": index,
                "dir": str((out_dir / f"replicate-{index}") if replicates > 1 else out_dir),
                "wallSeconds": run["wallSeconds"],
                "turns": run["turns"],
                "toolCalls": run["toolCalls"],
                "skillReads": run["skillReads"],
                "usage": run["usage"],
                "acceptanceExit": run["acceptance"]["exit"],
                "reportedModel": run["reportedModel"],
                "timedOut": run["timedOut"],
            }
            for index, run in enumerate(runs, 1)
        ],
    }
    (out_dir / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.exit(main())
