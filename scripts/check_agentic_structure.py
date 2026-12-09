#!/usr/bin/env python3
"""Check that the repository's agentic context keeps its ICM shape.

Fails when:

- ``AGENTS.md`` exceeds its line budget, or a custom agent body exceeds its budget;
- a custom agent lacks ``name`` or ``description`` frontmatter, or its body holds numbered steps
  or a fenced code block (procedures belong in skills, checks in scripts);
- a skill lacks ``name``/``description`` frontmatter (``name`` must match its folder) or its
  ``Inputs``, ``Steps``, ``Output`` and ``Check`` sections;
- a relative Markdown link, or a backticked repository path, in ``AGENTS.md``, agents, skills,
  instructions or guidance does not resolve;
- a numbered guidance record has no ``## Status`` value.

Backticked text counts as a repository path only when its first segment is a tracked or
untracked-but-not-ignored top-level entry, so commands, globs, placeholders and paths in other
repositories are ignored. Standard library only; the same script runs in
``dylanwhitetech/nailed-it-kitchen`` and ``dylanwhitetech/k3s-infrastructure``.

Usage: ``python scripts/check_agentic_structure.py [--root PATH]``. Exit status 0 means pass.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

AGENTS_MAX_LINES = 80
AGENT_BODY_MAX_LINES = 40
SKILL_SECTIONS = ("Inputs", "Steps", "Output", "Check")

FENCE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.MULTILINE | re.DOTALL)
LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
CODE = re.compile(r"`([^`\n]+)`")
NOT_A_PATH = re.compile(r"[\s<>*{}$|:?=@,;()\[\]\"'\\]")
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
STATUS = re.compile(r"^##\s+Status\s*\n+\s*([^\s#].*)$", re.MULTILINE)
PROCEDURE = re.compile(r"^[ \t]*(\d+[.)][ \t]|```|~~~)", re.MULTILINE)


def repo_entries(root: Path) -> set[str]:
    """Return top-level names of tracked or untracked-but-not-ignored files."""
    try:
        listed = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"cannot list repository files with git: {error}") from error
    return {line.split("/", 1)[0] for line in listed.splitlines() if line}


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Return top-level frontmatter keys with raw values, and the body after frontmatter."""
    match = FRONTMATTER.match(text)
    if not match:
        return {}, text
    keys = {}
    for line in match.group(1).splitlines():
        key = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if key:
            keys[key.group(1)] = key.group(2).strip().strip("\"'")
    return keys, text[match.end() :]


def check_references(path: Path, text: str, root: Path, entries: set[str]) -> list[str]:
    """Report relative links and backticked repository paths that do not resolve."""
    errors = []
    prose = FENCE.sub("", text)
    for target in LINK.findall(prose):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("#"):
            continue
        local = target.split("#", 1)[0].split("?", 1)[0]
        if local and not (path.parent / local).exists():
            errors.append(f"link does not resolve: {target}")
    for token in CODE.findall(prose):
        token = token.strip()
        if not token or NOT_A_PATH.search(token):
            continue
        if token.startswith(("./", "../")):
            candidate = path.parent / token
        elif token.split("/", 1)[0] in entries:
            candidate = root / token
        else:
            continue
        if not candidate.exists():
            errors.append(f"path does not resolve: `{token}`")
    return errors


def check(root: Path) -> list[str]:
    """Return every structure problem as ``relative/path: message``."""
    problems: list[tuple[Path, str]] = []
    entries = repo_entries(root)
    github = root / ".github"
    scanned: list[Path] = []

    agents_md = root / "AGENTS.md"
    if not agents_md.exists():
        problems.append((agents_md, "missing"))
    else:
        scanned.append(agents_md)
        if len(agents_md.read_text(encoding="utf-8").splitlines()) > AGENTS_MAX_LINES:
            problems.append((agents_md, f"over {AGENTS_MAX_LINES} lines; route to skills instead"))

    for agent in sorted((github / "agents").glob("*.agent.md")):
        scanned.append(agent)
        meta, body = split_frontmatter(agent.read_text(encoding="utf-8"))
        for key in ("name", "description"):
            if not meta.get(key):
                problems.append((agent, f"frontmatter missing `{key}`"))
        lines = len(body.strip("\n").splitlines())
        if lines > AGENT_BODY_MAX_LINES:
            problems.append((agent, f"body is {lines} lines (max {AGENT_BODY_MAX_LINES})"))
        if PROCEDURE.search(body):
            problems.append((agent, "body holds numbered steps or a code block; move to a skill"))

    for skill in sorted((github / "skills").glob("*/SKILL.md")):
        meta, body = split_frontmatter(skill.read_text(encoding="utf-8"))
        for key in ("name", "description"):
            if not meta.get(key):
                problems.append((skill, f"frontmatter missing `{key}`"))
        if meta.get("name") and meta["name"] != skill.parent.name:
            problems.append((skill, f"name `{meta['name']}` does not match its folder"))
        for section in SKILL_SECTIONS:
            if not re.search(rf"^##\s+{section}\s*$", body, re.MULTILINE):
                problems.append((skill, f"missing `## {section}` section"))
    scanned += sorted((github / "skills").glob("**/*.md"))
    scanned += sorted((github / "instructions").glob("*.instructions.md"))

    guidance = root / "guidance"
    for record in sorted(guidance.glob("[0-9]*.md")):
        if not STATUS.search(record.read_text(encoding="utf-8")):
            problems.append((record, "missing `## Status` value"))
    scanned += sorted(guidance.glob("*.md"))

    for path in scanned:
        for error in check_references(path, path.read_text(encoding="utf-8"), root, entries):
            problems.append((path, error))

    return [f"{path.relative_to(root).as_posix()}: {message}" for path, message in problems]


def main() -> int:
    """Run the checks and print one line per problem, then ``pass`` or ``fail``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    problems = check(root)
    for problem in problems:
        print(problem)
    verdict = f"fail ({len(problems)} problems)" if problems else "pass"
    print(f"agentic structure: {verdict}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
