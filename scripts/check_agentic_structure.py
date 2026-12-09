#!/usr/bin/env python3
"""Check required structure and report recommendations for the repository's agentic context.

Fails when:

- a custom agent lacks ``description`` frontmatter;
- a skill lacks ``name``/``description`` frontmatter (``name`` must match its folder);
- a relative Markdown link, or a backticked repository path, in ``AGENTS.md``, agents, skills,
  instructions or guidance does not resolve;
- a numbered guidance record has no ``## Status`` value.

Reports, but does not fail on, line-budget or skill-section recommendations.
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
SKILL_MAX_WORDS = 250
SKILL_SECTIONS = ("Inputs", "Steps", "Output", "Check")

FENCE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.MULTILINE | re.DOTALL)
LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
CODE = re.compile(r"`([^`\n]+)`")
NOT_A_PATH = re.compile(r"[\s<>*{}$|:?=@,;()\[\]\"'\\]")
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
STATUS = re.compile(r"^##\s+Status\s*\n+\s*([^\s#].*)$", re.MULTILINE)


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


def yaml_scalar(raw: str) -> str:
    """Return a plain or quoted YAML scalar's string value; null and empty values become ``""``."""
    raw = raw.strip()
    if raw[:1] in ("'", '"'):
        quote = raw[0]
        end = raw.find(quote, 1)
        while quote == "'" and end != -1 and raw[end + 1 : end + 2] == "'":
            end = raw.find(quote, end + 2)
        value = raw[1:end] if end != -1 else raw[1:]
        return value.replace("''", "'") if quote == "'" else value
    if raw.startswith("#"):
        return ""
    value = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
    if value.lower() in ("null", "~"):
        return ""
    # Block scalars (``>`` or ``|``) carry their text on following lines; count them as present.
    return value


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Return top-level frontmatter keys with scalar values, and the body after frontmatter."""
    match = FRONTMATTER.match(text)
    if not match:
        return {}, text
    keys = {}
    for line in match.group(1).splitlines():
        key = re.match(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$", line)
        if key:
            keys[key.group(1)] = yaml_scalar(key.group(2) or "")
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
    """Return required structure problems as ``relative/path: message``."""
    problems: list[tuple[Path, str]] = []
    entries = repo_entries(root)
    github = root / ".github"
    scanned: list[Path] = []

    agents_md = root / "AGENTS.md"
    if not agents_md.exists():
        problems.append((agents_md, "missing"))
    else:
        scanned.append(agents_md)

    for agent in sorted((github / "agents").glob("*.agent.md")):
        scanned.append(agent)
        meta, _ = split_frontmatter(agent.read_text(encoding="utf-8"))
        if not meta.get("description"):
            problems.append((agent, "frontmatter missing `description`"))

    for skill in sorted((github / "skills").glob("*/SKILL.md")):
        meta, body = split_frontmatter(skill.read_text(encoding="utf-8"))
        for key in ("name", "description"):
            if not meta.get(key):
                problems.append((skill, f"frontmatter missing `{key}`"))
        if meta.get("name") and meta["name"] != skill.parent.name:
            problems.append((skill, f"name `{meta['name']}` does not match its folder"))
    scanned += sorted((github / "skills").glob("**/*.md"))
    scanned += sorted((github / "instructions").glob("**/*.instructions.md"))

    guidance = root / "guidance"
    for record in sorted(guidance.glob("[0-9]*.md")):
        if not STATUS.search(record.read_text(encoding="utf-8")):
            problems.append((record, "missing `## Status` value"))
    scanned += sorted(guidance.glob("*.md"))

    for path in scanned:
        for error in check_references(path, path.read_text(encoding="utf-8"), root, entries):
            problems.append((path, error))

    return [f"{path.relative_to(root).as_posix()}: {message}" for path, message in problems]


def recommendations(root: Path) -> list[str]:
    """Return optional ICM size and skill-structure recommendations."""
    notices = []
    agents_md = root / "AGENTS.md"
    if agents_md.is_file():
        lines = len(agents_md.read_text(encoding="utf-8").splitlines())
        if lines > AGENTS_MAX_LINES:
            notices.append(f"AGENTS.md: {lines} lines (recommended max {AGENTS_MAX_LINES})")

    github = root / ".github"
    for agent in sorted((github / "agents").glob("*.agent.md")):
        _, body = split_frontmatter(agent.read_text(encoding="utf-8"))
        lines = len(body.strip("\n").splitlines())
        if lines > AGENT_BODY_MAX_LINES:
            notices.append(
                f"{agent.relative_to(root).as_posix()}: body is {lines} lines "
                f"(recommended max {AGENT_BODY_MAX_LINES})"
            )

    for skill in sorted((github / "skills").glob("*/SKILL.md")):
        _, body = split_frontmatter(skill.read_text(encoding="utf-8"))
        words = len(body.split())
        if words > SKILL_MAX_WORDS:
            notices.append(
                f"{skill.relative_to(root).as_posix()}: body is {words} words "
                f"(recommended max {SKILL_MAX_WORDS}); move detail to a script or reference file"
            )
        for section in SKILL_SECTIONS:
            if not re.search(rf"^##\s+{section}\s*$", body, re.MULTILINE):
                notices.append(
                    f"{skill.relative_to(root).as_posix()}: "
                    f"consider adding `## {section}` for the workflow contract"
                )
    return notices


def main() -> int:
    """Run required checks and print optional recommendations."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    problems = check(root)
    notices = recommendations(root)
    for problem in problems:
        print(problem)
    for notice in notices:
        print(f"warning: {notice}")
    verdict = f"fail ({len(problems)} problems)" if problems else "pass"
    verdict += f", {len(notices)} recommendations"
    print(f"agentic structure: {verdict}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
