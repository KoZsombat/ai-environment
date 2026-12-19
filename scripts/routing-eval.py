#!/usr/bin/env python3
"""Deterministic trigger/routing eval with positive and negative owner pairs.

usage: routing-eval.py --skills-dir DIR --cases FILE [--floor 0.3]
Cases JSON: [{"skill":"tdd","owner":"build","positive":["..."],"negative":["..."]}]
Each positive prompt must rank its owner first with score >= floor; each
negative prompt for the same owner must not rank it first and stay below floor.
"""
import argparse
import json
import re
import sys
from pathlib import Path

STOP = {
    "a", "an", "the", "to", "for", "of", "in", "on", "with", "and", "or", "is",
    "it", "this", "that", "when", "use", "used", "your", "you", "by", "as", "from",
    "be", "are", "not", "no", "if", "at", "into", "per", "up", "out",
}


def tokens(text):
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP}


def load_skills(skills_dir):
    skills = {}
    for folder in sorted(Path(skills_dir).iterdir()):
        path = folder / "SKILL.md"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^description:\s*(.+)$", text, re.M)
        desc = match.group(1) if match else ""
        skills[folder.name] = tokens(folder.name.replace("-", " ") + " " + desc)
    return skills


def score(skill_tokens, prompt):
    prompt_tokens = tokens(prompt)
    if not prompt_tokens:
        return 0.0, 0
    matched = skill_tokens & prompt_tokens
    return len(matched) / len(prompt_tokens), len(matched)


def route(skills, prompt):
    ranked = sorted(
        ((score(tokens, prompt)[0], name) for name, tokens in skills.items()),
        key=lambda item: (-item[0], item[1]),
    )
    return ranked


def main():
    parser = argparse.ArgumentParser(description="Evaluate skill routing deterministically.")
    parser.add_argument("--skills-dir", default="skills")
    parser.add_argument("--cases", required=True)
    parser.add_argument("--floor", type=float, default=0.3)
    args = parser.parse_args()
    skills = load_skills(args.skills_dir)
    cases = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    failures = []
    for case in cases:
        owner = case["skill"]
        if owner not in skills:
            failures.append("missing owner skill: %s" % owner)
            continue
        for prompt in case.get("positive", []):
            ranked = route(skills, prompt)
            top_score, top = ranked[0] if ranked else (0.0, "")
            owner_score, _ = score(skills[owner], prompt)
            print("positive owner=%s top=%s score=%.2f floor=%.2f prompt=%s" % (owner, top, owner_score, args.floor, prompt))
            if top != owner:
                failures.append("positive routed to %s instead of %s: %s" % (top, owner, prompt))
            if owner_score < args.floor:
                failures.append("positive owner %s score %.2f below floor %.2f: %s" % (owner, owner_score, args.floor, prompt))
        for prompt in case.get("negative", []):
            ranked = route(skills, prompt)
            top_score, top = ranked[0] if ranked else (0.0, "")
            owner_score, _ = score(skills[owner], prompt)
            print("negative owner=%s top=%s score=%.2f floor=%.2f prompt=%s" % (owner, top, owner_score, args.floor, prompt))
            if top == owner:
                failures.append("negative routed to owner %s: %s" % (owner, prompt))
            if owner_score >= args.floor:
                failures.append("negative owner %s score %.2f reached floor %.2f: %s" % (owner, owner_score, args.floor, prompt))
    if failures:
        for failure in failures:
            print("FAIL %s" % failure)
        return 1
    print("routing eval: ok (%s owner pairs, floor %.2f)" % (len(cases), args.floor))
    return 0


if __name__ == "__main__":
    sys.exit(main())
