#!/usr/bin/env python3
"""Run one banking benchmark arm with omp and collect metrics.

usage:
  python benchmark/run.py --label vanilla --mode vanilla
  python benchmark/run.py --label environment --mode environment

Each arm starts from an empty temp directory with only TASK.md. The vanilla arm
disables skills, rules and context files. Both use --no-session so context does
not carry between runs.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import pathlib
import shutil
import socket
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
TASK = ROOT / "TASK.md"
ACCEPT = ROOT / "acceptance.mjs"
RUNS = ROOT / "runs"
IGNORE = shutil.ignore_patterns(
    "node_modules", ".next", ".git", "data", "*.db", "*.db-*", ".turbo"
)
PROMPT = (ROOT / "PROMPT.md").read_text(encoding="utf-8").strip()


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def parse_omp(path: pathlib.Path) -> dict:
    usage = {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "total": 0, "cost": 0.0}
    turns = 0
    tool_calls = 0
    assistant_messages = 0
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
        "usage": usage,
    }


def source_stats(path: pathlib.Path) -> dict:
    files = 0
    lines = 0
    bytes_ = 0
    suffixes: dict[str, int] = {}
    for item in path.rglob("*"):
        if not item.is_file():
            continue
        if any(part in {"node_modules", ".next", ".git", "data"} for part in item.parts):
            continue
        if item.suffix in {".db", ".db-wal", ".db-shm"}:
            continue
        files += 1
        bytes_ += item.stat().st_size
        if item.suffix in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".css", ".md", ".json", ".html"}:
            try:
                lines += len(item.read_text(encoding="utf-8", errors="replace").splitlines())
            except OSError:
                pass
        suffixes[item.suffix or "<none>"] = suffixes.get(item.suffix or "<none>", 0) + 1
    return {"files": files, "lines": lines, "bytes": bytes_, "suffixes": suffixes}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True)
    parser.add_argument("--mode", choices=["vanilla", "rules", "skills", "both"], required=True)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()

    RUNS.mkdir(parents=True, exist_ok=True)
    out_dir = RUNS / args.label
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    work = pathlib.Path(tempfile.mkdtemp(prefix=f"bank-{args.label}-"))
    (work / "TASK.md").write_text(TASK.read_text(encoding="utf-8"), encoding="utf-8")

    command = [
        shutil.which("omp") or "omp",
        "-p",
        "--mode",
        "json",
        "--no-session",
        "--auto-approve",
    ]
    if args.mode == "vanilla":
        command += ["--no-skills", "--no-rules", "--no-context-files"]
    elif args.mode == "rules":
        command += ["--no-skills"]
    elif args.mode == "skills":
        command += ["--no-rules"]
    command.append(PROMPT)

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
                timeout=args.timeout,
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
            ["node", str(ACCEPT), "--cwd", str(work), "--port", str(port), "--out", str(acceptance_path)],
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
        "label": args.label,
        "mode": args.mode,
        "startedAt": started_at,
        "wallSeconds": wall,
        "timedOut": timed_out,
        "agentExit": agent_exit,
        "model": parsed["model"],
        "turns": parsed["turns"],
        "toolCalls": parsed["toolCalls"],
        "assistantMessages": parsed["assistantMessages"],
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
    print(json.dumps({key: metrics[key] for key in ("label", "mode", "wallSeconds", "timedOut", "agentExit", "usage", "build", "acceptance", "source")}, indent=2))
    shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
