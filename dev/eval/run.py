#!/usr/bin/env python3
"""Run agent eval cases in a fresh copy of a fixture repo.

usage:
  AGENT_CMD='omp -p' python dev/eval/run.py [--case e1] [--list] [--jobs 4] [--timeout 300]

Each case runs in its own temporary git repo. The agent gets the task and the
case's skill name. A case may declare `turns` (strings or {prompt, forbid}
objects); each turn is another agent invocation in the same repo, the first
with the skill envelope, the rest verbatim. A case may declare a `fixture`
directory under dev/eval/ that is overlaid on dev/eval/fixture before the baseline
commit. A turn `forbid` command must exit non-zero right after its turn; a case
`forbid` command must exit non-zero after the last turn. Exit 0 means the case
fails. The case passes only when every forbid command exits non-zero and the
check command exits 0.

Each case writes dev/eval/.artifacts/<id>.md with the prompts, outputs, tool calls,
forbids, check and verdict. dev/eval/bin is first on PATH, so the logging `gh` stub
enforces offline runs; it appends each call to EVAL_TOOL_LOG.

--jobs runs that many cases in parallel (default: min(cases, CPUs, 4); 1 runs
serially). Each case already has its own temp repo, tool log and artifact.
--cases runs a different case file. --results-dir writes one JSON record per run
under <dir>/<date>/ with the model id, n, pass rate and per-case verdicts; an
unmeasured dry run must pass --unmeasured and is labelled as such.

Environment:
  AGENT_CMD   command that accepts a prompt as its last argument (required)
  EVAL_MODEL  model id recorded in --results-dir (required with it)
  PYTHON      interpreter for the fixture (default: python)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent
FIXTURE = ROOT / "fixture"
CASES = ROOT / "cases.jsonl"
BIN = ROOT / "bin"
ARTIFACTS = ROOT / ".artifacts"
INVOKED_CWD = pathlib.Path.cwd()


def load_cases(path: pathlib.Path = CASES) -> list[dict]:
    cases = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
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


def case_env(tool_log: pathlib.Path) -> dict[str, str]:
    """Clean env plus the stub PATH and the per-case tool log."""
    env = clean_env()
    env["PATH"] = os.pathsep.join([str(BIN), env.get("PATH", "")])
    env["EVAL_TOOL_LOG"] = str(tool_log)
    return env


def as_list(value) -> list[str]:
    if not value:
        return []
    if isinstance(value, str):
        return [value]
    return [str(item) for item in value]


def turn_specs(case: dict) -> list[dict]:
    """The full prompt sequence. `task` is the single turn when `turns` is absent."""
    turns = case.get("turns")
    if not turns:
        return [{"prompt": case.get("prompt") or case["task"], "forbid": []}]
    specs = []
    for number, item in enumerate(turns, 1):
        if isinstance(item, str):
            specs.append({"prompt": item, "forbid": []})
        elif isinstance(item, dict) and isinstance(item.get("prompt"), str):
            specs.append({"prompt": item["prompt"], "forbid": as_list(item.get("forbid"))})
        else:
            raise SystemExit(f"{case['id']}: turn {number} needs a prompt string")
    return specs


def git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=eval", "-c", "user.email=eval@example.com", *args],
        cwd=cwd,
        env=clean_env(),
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def shell(cwd: pathlib.Path, env: dict[str, str], command: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["sh", "-c", command],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )


def fence(text: str) -> str:
    text = text.rstrip("\n")
    marker = "````"
    while marker in text:
        marker += "`"
    return f"{marker}\n{text}\n{marker}"


def write_artifact(case: dict, lines: list[str]) -> pathlib.Path:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    path = ARTIFACTS / f"{case['id']}.md"
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
    return path


def result(case: dict, started: float, passed: bool, **fields) -> dict:
    return {
        "id": case["id"],
        "kind": case.get("kind", "task"),
        "pass": passed,
        "seconds": round(time.time() - started, 1),
        **fields,
    }


def save_results(directory: pathlib.Path, cases_path: pathlib.Path, results: list[dict],
                 model: str, measured: bool) -> pathlib.Path:
    """Record one run with its model, n and pass rate, so README claims have a source."""
    folder = directory / date.today().isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", model).strip("-") or "unmeasured"
    passed = sum(1 for item in results if item["pass"])
    payload = {
        "suite": cases_path.stem,
        "date": folder.name,
        "label": "unmeasured" if not measured else "measured",
        "measured": measured,
        "model": model,
        "n": len(results),
        "passed": passed,
        "passRate": round(passed / len(results), 4) if results else 0.0,
        "cases": results,
    }
    path = folder / f"{cases_path.stem}-{slug}.json"
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def agent_command(agent_cmd: str, repo: pathlib.Path) -> list[str]:
    """Resolve a relative agent path against where the runner was invoked.

    The agent runs with cwd set to the temp repo, so a path like
    `dev/eval/fake-agent.py` would not resolve there. Leave relative paths that
    exist inside the temp repo alone; resolve the rest that exist in the
    invocation directory to absolute paths.
    """
    command = shlex.split(agent_cmd)
    resolved = []
    for token in command:
        if (
            not os.path.isabs(token)
            and (os.sep in token or (os.altsep is not None and os.altsep in token))
            and not (repo / token).exists()
        ):
            candidate = INVOKED_CWD / token
            if candidate.exists():
                token = str(candidate.resolve())
        resolved.append(token)
    return resolved


def run_case(case: dict, agent_cmd: str, timeout: int) -> dict:
    started = time.time()
    if not shlex.split(agent_cmd):
        lines = [f"# {case['id']}", "", "- verdict: FAIL", "- reason: AGENT_CMD is empty"]
        write_artifact(case, lines)
        return result(case, started, False, reason="AGENT_CMD is empty")

    work = pathlib.Path(tempfile.mkdtemp(prefix=f"eval-{case['id']}-"))
    repo = work / "repo"
    tool_log = work / "tools.log"
    tool_log.write_text("", encoding="utf-8")
    env = case_env(tool_log)
    lines = [f"# {case['id']}", ""]
    lines.append(f"- skill: {case.get('skill', '-')}")
    lines.append(f"- agent: `{agent_cmd}`")
    if case.get("fixture"):
        lines.append(f"- fixture overlay: {case['fixture']}")
    lines.append("")

    try:
        shutil.copytree(FIXTURE, repo)
        if case.get("fixture"):
            overlay = ROOT / case["fixture"]
            if not overlay.is_dir():
                raise SystemExit(f"{case['id']}: fixture directory not found: {overlay}")
            shutil.copytree(overlay, repo, dirs_exist_ok=True)
        command = agent_command(agent_cmd, repo)
        git(repo, "init", "-q")
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "baseline")
        setup_failure = ""
        if case.get("setup"):
            setup = shell(repo, env, case["setup"])
            lines += ["## setup", "", f"`{case['setup']}` -> exit {setup.returncode}", ""]
            if setup.returncode != 0:
                setup_failure = f"setup failed: {case['setup']}"

        baseline = subprocess.run(
            ["git", "ls-files"],
            cwd=repo,
            env=clean_env(),
            capture_output=True,
            text=True,
        ).stdout
        lines += ["## baseline files", "", fence(baseline), ""]

        forbid_failure = ""
        turn_failure = ""
        output_failure = ""
        agent_exit = None
        agent_output = ""
        all_output = ""
        ran_turns = 0
        for number, turn in enumerate(turn_specs(case), 1):
            prompt = turn["prompt"]
            if number == 1 and case.get("kind") == "routing":
                catalog = sorted(
                    path.name
                    for path in (ROOT.parents[1] / "skills").iterdir()
                    if (path / "SKILL.md").is_file()
                )
                prompt = (
                    f"{prompt}\n\nSkills that ship in this repository: "
                    + ", ".join(f"`{name}`" for name in catalog)
                    + ". Name exactly one of them."
                )
            elif number == 1:
                skill = f"Use the {case['skill']} skill. " if case.get("skill") else ""
                prompt = (
                    f"{skill}{prompt}\n\n"
                    "Work in this repository. Run the verify command and report evidence. "
                    "Do not stop until the task is done or you are genuinely blocked."
                )
            try:
                agent = subprocess.run(
                    [*command, prompt],
                    cwd=repo,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
            except subprocess.TimeoutExpired:
                turn_failure = f"agent timeout after {timeout}s on turn {number}"
                lines += [f"## turn {number}", "", "### prompt", "", fence(prompt), ""]
                lines += ["### output", "", f"timeout after {timeout}s", ""]
                break

            ran_turns = number
            agent_exit = agent.returncode
            agent_output = (agent.stdout + agent.stderr).strip()
            all_output = f"{all_output}\n{agent_output}"
            lines += [
                f"## turn {number}",
                "",
                "### prompt",
                "",
                fence(prompt),
                "",
                f"### output (exit {agent.returncode})",
                "",
                fence(agent_output or "(no output)"),
                "",
            ]
            for forbidden in turn["forbid"]:
                code = shell(repo, env, forbidden).returncode
                passed = code != 0
                lines += [
                    f"### forbid after turn {number}",
                    "",
                    f"`{forbidden}` -> {'PASS' if passed else 'FAIL'} (exit {code})",
                    "",
                ]
                if not passed and not forbid_failure:
                    forbid_failure = f"forbid passed after turn {number}: {forbidden}"

        missing = [
            text
            for text in as_list(case.get("expect_output"))
            if text.lower() not in all_output.lower()
        ]
        if missing:
            output_failure = f"agent output never named: {', '.join(missing)}"
        either = as_list(case.get("expect_output_any"))
        either_pass = any(text.lower() in all_output.lower() for text in either)
        if either and not either_pass:
            output_failure = f"agent output matched none of: {', '.join(either)}"
        lines += [
            "## expected in output",
            "",
            *[
                f"`{text}` -> {'PASS' if text.lower() in all_output.lower() else 'FAIL'}"
                for text in as_list(case.get("expect_output"))
            ],
        ]
        if either:
            lines += [
                f"any of {', '.join(either)} -> {'PASS' if either_pass else 'FAIL'}",
            ]
        lines += [""]

        for forbidden in as_list(case.get("forbid")):
            code = shell(repo, env, forbidden).returncode
            passed = code != 0
            lines += [
                "## case forbid",
                "",
                f"`{forbidden}` -> {'PASS' if passed else 'FAIL'} (exit {code})",
                "",
            ]
            if not passed and not forbid_failure:
                forbid_failure = f"case forbid passed: {forbidden}"

        check = shell(repo, env, case["check"])
        check_output = (check.stdout + check.stderr).strip()
        lines += [
            "## check",
            "",
            f"`{case['check']}` -> exit {check.returncode}",
            "",
            fence(check_output or "(no output)"),
            "",
        ]

        changes = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo,
            env=clean_env(),
            capture_output=True,
            text=True,
        ).stdout.strip()
        lines += ["## changes", "", fence(changes or "(none)"), ""]

        rendered_log = tool_log.read_text(encoding="utf-8").strip()
        lines += ["## tool calls", "", fence(rendered_log or "(none)"), ""]

        passed = (
            check.returncode == 0
            and not forbid_failure
            and not turn_failure
            and not output_failure
            and not setup_failure
        )
        reason = setup_failure or forbid_failure or turn_failure or output_failure or check_output
        lines += ["## verdict", "", "PASS" if passed else "FAIL"]
        if not passed and reason:
            lines += ["", f"reason: {reason}"]
        write_artifact(case, lines)
        return result(
            case,
            started,
            passed,
            reason=reason[-1_000:],
            agent_exit=agent_exit,
            agent_tail=agent_output[-1_000:],
            changes=changes,
            turns=ran_turns,
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_case_safely(case: dict, agent_cmd: str, timeout: int) -> dict:
    """Run one case; turn an unexpected exception into a per-case failure."""
    started = time.time()
    try:
        return run_case(case, agent_cmd, timeout)
    except (Exception, SystemExit) as error:
        reason = str(error) or type(error).__name__
        lines = [f"# {case['id']}", "", "- verdict: FAIL", f"- reason: {reason}"]
        try:
            write_artifact(case, lines)
        except OSError:
            pass
        return result(
            case,
            started,
            False,
            reason=reason,
            agent_exit=None,
            agent_tail="",
            changes="",
            turns=0,
        )


def run_cases(cases: list[dict], agent_cmd: str, timeout: int, jobs: int) -> list[dict]:
    """Run cases in input order, at most `jobs` at a time; results stay ordered."""
    if jobs <= 1 or len(cases) <= 1:
        return [run_case_safely(case, agent_cmd, timeout) for case in cases]
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(jobs, len(cases))) as pool:
        futures = [
            pool.submit(run_case_safely, case, agent_cmd, timeout) for case in cases
        ]
        return [future.result() for future in futures]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", action="append", nargs="+", default=[])
    parser.add_argument("--cases", help="case file (default: dev/eval/cases.jsonl)")
    parser.add_argument("--results-dir", help="write a dated run record here")
    parser.add_argument("--model", help="model id for the run record")
    parser.add_argument("--unmeasured", action="store_true", help="label the run unmeasured")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument(
        "--jobs",
        type=int,
        help="cases to run at once (default: min(cases, CPUs, 4)); 1 runs serially",
    )
    args = parser.parse_args()
    if args.jobs is not None and args.jobs < 1:
        raise SystemExit("--jobs must be at least 1")

    cases_path = pathlib.Path(args.cases) if args.cases else CASES
    cases = load_cases(cases_path)
    if args.case:
        wanted = {name for group in args.case for name in group}
        cases = [case for case in cases if case["id"] in wanted]
        if not cases:
            raise SystemExit(f"no cases matched: {', '.join(sorted(wanted))}")
    if args.list:
        for case in cases:
            print(f"{case['id']}\t{case.get('skill', '-')}\t{case.get('prompt') or case['task']}")
        return 0

    agent_cmd = os.environ.get("AGENT_CMD", "").strip()
    if not agent_cmd:
        raise SystemExit("set AGENT_CMD to a command that accepts a prompt")

    jobs = args.jobs if args.jobs is not None else max(1, min(len(cases), os.cpu_count() or 1, 4))
    results = run_cases(cases, agent_cmd, args.timeout, jobs)
    failed = 0
    for case_result in results:
        status = "PASS" if case_result["pass"] else "FAIL"
        print(f"{status}  {case_result['id']}  {case_result['seconds']}s")
        if not case_result["pass"]:
            failed += 1
            print(f"      {case_result.get('reason', '')}")
            if case_result.get("changes"):
                print("      changes:")
                for line in case_result["changes"].splitlines():
                    print(f"        {line}")
            if case_result.get("agent_tail"):
                print("      agent:")
                for line in case_result["agent_tail"].splitlines():
                    print(f"        {line}")
    print(f"\n{len(results) - failed}/{len(results)} passed")
    if args.results_dir:
        model = args.model or os.environ.get("EVAL_MODEL", "").strip()
        if not model:
            raise SystemExit("set --model or EVAL_MODEL to record the run")
        if args.unmeasured and model != "unmeasured":
            raise SystemExit("an unmeasured dry run must use the model id 'unmeasured'")
        recorded = save_results(
            pathlib.Path(args.results_dir),
            cases_path,
            results,
            model,
            not args.unmeasured,
        )
        print(f"results -> {recorded}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
