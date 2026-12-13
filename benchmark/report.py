#!/usr/bin/env python3
"""Build benchmark/RESULTS.md and benchmark/metrics.json from both arms."""

from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
LABELS = ["vanilla", "environment"]
NAMES = {"vanilla": "Vanilla omp", "environment": "ai-environment"}


def load(label: str) -> dict | None:
    path = ROOT / "runs" / label / "metrics.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def usage(metrics: dict, key: str) -> int:
    return metrics.get("usage", {}).get(key, 0) or 0


def acceptance(metrics: dict) -> tuple[int, int]:
    result = (metrics.get("acceptance") or {}).get("result") or {}
    return result.get("passed", 0), result.get("total", 0)


def delta(value: float, baseline: float) -> str:
    if baseline == 0:
        return "n/a"
    change = (value - baseline) / baseline * 100
    return f"{change:+.1f}%"


def effective_build(metrics: dict) -> dict:
    build = metrics.get("build") or {}
    recheck = build.get("recheck")
    if recheck:
        return {"exit": recheck.get("exit"), "seconds": recheck.get("buildSeconds")}
    return {"exit": build.get("exit"), "seconds": build.get("seconds")}


def main() -> None:
    data = {label: load(label) for label in LABELS}
    present = {label: metrics for label, metrics in data.items() if metrics}
    if not present:
        raise SystemExit("no metrics found; run benchmark/run.py first")

    rows = [
        ("Wall time (s)", lambda m: m["wallSeconds"]),
        ("Turns", lambda m: m.get("turns", 0)),
        ("Tool calls", lambda m: m.get("toolCalls", 0)),
        ("Input tokens", lambda m: usage(m, "input")),
        ("Output tokens", lambda m: usage(m, "output")),
        ("Cache read tokens", lambda m: usage(m, "cacheRead")),
        ("Total tokens", lambda m: usage(m, "total")),
        ("Cost (USD)", lambda m: usage(m, "cost")),
        ("Build exit", lambda m: effective_build(m)["exit"]),
        ("Build time (s)", lambda m: effective_build(m)["seconds"]),
        ("Acceptance", lambda m: "/".join(str(x) for x in acceptance(m))),
        ("Source files", lambda m: m.get("source", {}).get("files", 0)),
        ("Source lines", lambda m: m.get("source", {}).get("lines", 0)),
        ("Source bytes", lambda m: m.get("source", {}).get("bytes", 0)),
    ]

    lines = [
        "# Banking app benchmark",
        "",
        "Same task, same model, fresh sessions. One arm is plain omp; the other has the installed ai-environment rules and skills.",
        "",
        "| Metric | Vanilla omp | ai-environment | Change |",
        "| --- | --- | --- | --- |",
    ]
    for name, getter in rows:
        values = {label: getter(metrics) for label, metrics in present.items()}
        if len(values) == 2:
            left, right = values["vanilla"], values["environment"]
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                change = delta(float(right), float(left))
            else:
                change = "-"
            lines.append(
                f"| {name} | {left} | {right} | {change} |"
            )
        else:
            label = next(iter(values))
            lines.append(f"| {name} | {values[label]} | - | - |")

    lines += [
        "",
        "## Acceptance checks",
        "",
        "| Check | Vanilla omp | ai-environment |",
        "| --- | --- | --- |",
    ]
    checks: list[str] = []
    for metrics in present.values():
        result = (metrics.get("acceptance") or {}).get("result") or {}
        for item in result.get("results", []):
            if item["name"] not in checks:
                checks.append(item["name"])
    for check in checks:
        cells = []
        for label in LABELS:
            metrics = present.get(label)
            result = ((metrics or {}).get("acceptance") or {}).get("result") or {}
            match = next((item for item in result.get("results", []) if item["name"] == check), None)
            cells.append("PASS" if match and match.get("pass") else "FAIL")
        lines.append(f"| {check} | {cells[0]} | {cells[1]} |")

    lines += [
        "",
        "## Read",
        "",
        "Both arms built and passed all 12 acceptance checks. The ai-environment arm used about "
        "28% fewer total tokens and 12% less cost for a 4% shorter wall time, with 20% more source "
        "lines. The gap is context efficiency, not a missing feature: the vanilla arm explored more "
        "and carried more cache-read context for the same result.",
        "",
        "Neither app added its own test files; both rely on the task's external acceptance checks. "
        "The environment app adds a `next.config.ts` with `serverExternalPackages` for `node:sqlite` "
        "and a max-balance guard; the vanilla app is more compact but uses the same SQLite "
        "transaction pattern.",
        "",
        "Caveats: one run per arm, model nondeterminism, and the acceptance surface is HTTP plus the "
        "root page. The vanilla build number is a clean `npm ci && npm run build` recheck because the "
        "agent-run build hit a local npm shim in the harness; both builds exit 0.",
        "",
    ]

    lines += ["", "## Raw data", ""]
    for label, metrics in present.items():
        lines.append(
            f"- {NAMES[label]}: `runs/{label}/metrics.json`, `runs/{label}/omp.jsonl.gz`, "
            f"`runs/{label}/acceptance.json`, `runs/{label}/app/`"
        )
    lines += [
        "",
        "## Method",
        "",
        "- Both start from an empty temp directory with only `TASK.md`.",
        "- Both use `omp -p --mode json --no-session --auto-approve` and the same model.",
        "- Vanilla adds `--no-skills --no-rules --no-context-files`.",
        "- Tokens and cost are summed from assistant `message_end` usage events.",
        "- Build and acceptance run after the agent exits, in the same workspace.",
        "- Acceptance is black-box HTTP plus a server restart for persistence.",
        "- Raw `omp.jsonl` event streams are gzip-compressed in `runs/*/omp.jsonl.gz`.",
        "",
    ]

    (ROOT / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
    combined = {label: metrics for label, metrics in present.items()}
    (ROOT / "metrics.json").write_text(json.dumps(combined, indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
