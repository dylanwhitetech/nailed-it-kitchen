"""Check that a pull request title is a Conventional Commit header.

Squash merges use the PR title as the commit title, and release-please versions
`main` from those commits, so a non-Conventional title silently drops the change
from releases. See guidance/0024-conventional-pr-titles.md.

Usage: ``PR_TITLE="feat: add x" python3 scripts/check_pr_title.py`` or pass the
title as the only argument. Exits 1 with the reason when the title is rejected.
"""

import os
import re
import sys

TYPES = (
    "feat",
    "fix",
    "docs",
    "style",
    "refactor",
    "perf",
    "test",
    "build",
    "ci",
    "chore",
    "revert",
)
# release-please's default changelog sections: these types (or any breaking change) cut a release.
RELEASING_TYPES = ("feat", "fix", "perf", "revert")

HEADER = re.compile(
    r"^(?P<type>[a-z]+)"
    r"(?:\((?P<scope>[a-z0-9][a-z0-9._/-]*)\))?"
    r"(?P<breaking>!)?"
    r": (?P<description>\S.*)$"
)
FORMAT_HINT = (
    "title must be a Conventional Commit header: type(optional-scope)!: description, "
    "e.g. 'feat: add recipe search' or 'fix(api): handle empty recipes'"
)


def check(title: str) -> tuple[list[str], bool]:
    """Validate ``title`` and report whether merging it would cut a release.

    Args:
        title: The pull request title.

    Returns:
        The list of problems (empty when valid) and whether the type releases.
    """
    match = HEADER.match(title)
    if match is None:
        return ([FORMAT_HINT], False)
    kind = match["type"]
    if kind not in TYPES:
        return ([f"type '{kind}' is not one of: {', '.join(TYPES)}"], False)
    if title != title.rstrip():
        return (["title must not end with whitespace"], False)
    return ([], kind in RELEASING_TYPES or match["breaking"] is not None)


def main(argv: list[str]) -> int:
    title = argv[1] if len(argv) > 1 else os.environ.get("PR_TITLE", "")
    problems, releases = check(title)
    if problems:
        for problem in problems:
            print(f"PR title: {problem}", file=sys.stderr)
        return 1
    effect = "cuts a release when merged" if releases else "does not cut a release"
    print(f"PR title: pass ({effect})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
