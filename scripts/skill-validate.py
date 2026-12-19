#!/usr/bin/env python3
"""Structural validator for skill folders, references and README manifest.

usage: skill-validate.py [--skills-dir DIR] [--readme FILE]
Checks frontmatter, name match, description budget, body section, source line,
reference parity and link targets, and README index parity.
"""
import argparse
import re
import sys
from pathlib import Path

FORBIDDEN = re.compile(
    r"\b(TypeScript|React|Next\.js|Tailwind|shadcn|Vue|Angular|Django|Rails|Laravel|Flask|FastAPI|Express|SwiftUI|Jetpack Compose)\b"
)


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, lines, 0
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return None, lines, 0
    data = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data, lines, end + 1


def linked(text, name):
    return name in text


def validate(skills_dir, readme):
    errors = []
    skills_dir = Path(skills_dir)
    readme_text = Path(readme).read_text(encoding="utf-8") if Path(readme).is_file() else ""
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    for folder in skill_dirs:
        name = folder.name
        path = folder / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        front, lines, body_start = parse_frontmatter(text)
        if not front:
            errors.append("frontmatter: %s has missing YAML frontmatter" % name)
            continue
        if front.get("name") != name:
            errors.append("frontmatter: %s name mismatch %r" % (name, front.get("name")))
        desc = front.get("description", "")
        if not desc:
            errors.append("frontmatter: %s missing description" % name)
        elif len(desc.split()) > 35:
            errors.append("frontmatter: %s description over 35 words" % name)
        body = "\n".join(lines[body_start:])
        framework = FORBIDDEN.search(body)
        if framework:
            errors.append("stack-neutral: %s names a framework rule: %s" % (name, framework.group(1)))
        if not re.search(r"^##\s+\S", body, re.M):
            errors.append("section: %s has no ## section" % name)
        if not re.search(r"^>\s*(Original|Adapted)\b", body, re.M):
            errors.append("section: %s missing source line" % name)
        for match in re.finditer(r"\]\((references/[^)]+)\)", body):
            target = folder / match.group(1)
            if not target.is_file():
                errors.append("reference: %s links missing %s" % (name, match.group(1)))
        for ref in folder.rglob("*"):
            if ref.is_file() and ref.name != "SKILL.md" and "__pycache__" not in ref.parts:
                rel = ref.relative_to(folder).as_posix()
                if not linked(text, ref.name):
                    # A reference may be linked from another reference in the skill.
                    for other in folder.rglob("*"):
                        if other.is_file() and other != ref and "__pycache__" not in other.parts:
                            try:
                                if ref.name in other.read_text(encoding="utf-8"):
                                    linked(text, ref.name)
                            except UnicodeDecodeError:
                                continue
                if not linked(body, ref.name) and not any(
                    ref.name in f.read_text(encoding="utf-8")
                    for f in folder.rglob("*")
                    if f.is_file() and f != ref and "__pycache__" not in f.parts
                ):
                    errors.append("reference: %s has unlinked %s" % (name, rel))
        if name not in readme_text:
            errors.append("manifest: README does not list %s" % name)
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate skill structure and references.")
    parser.add_argument("--skills-dir", default="skills")
    parser.add_argument("--readme", default="README.md")
    args = parser.parse_args()
    errors = validate(args.skills_dir, args.readme)
    if errors:
        for error in errors:
            print("FAIL %s" % error)
        return 1
    print("skill validation: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
