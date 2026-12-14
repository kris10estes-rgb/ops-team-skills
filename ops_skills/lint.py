"""Skill lint: every SKILL.md carries the same guardrails.

A skill that drifts from the team's shared shape is the first thing to break
when a new teammate installs it, so CI checks the shape on every push.
"""
from __future__ import annotations

import re
from pathlib import Path

REQUIRED_SECTIONS = (
    "## Team rules",
    "## Practice mode",
    "## Never, even with a yes",
    "## Time log",
)
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def front_matter(text: str) -> dict:
    match = FRONT_MATTER.match(text)
    if not match:
        return {}
    out = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            out[key.strip()] = value.strip()
    return out


def check_skill(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    problems = []
    meta = front_matter(text)
    folder = path.parent.name
    if meta.get("name") != folder:
        problems.append(f"{folder}: front matter name must be '{folder}'")
    if len(meta.get("description", "")) < 40:
        problems.append(f"{folder}: description missing or too short to route on")
    for section in REQUIRED_SECTIONS:
        if section not in text:
            problems.append(f"{folder}: missing section '{section}'")
    if "\u2014" in text:
        problems.append(f"{folder}: contains an em dash")
    return problems


def check_all(root: Path) -> list[str]:
    skills = sorted((root / "skills").glob("*/SKILL.md"))
    if not skills:
        return ["no skills found"]
    problems = []
    for path in skills:
        problems.extend(check_skill(path))
    return problems
