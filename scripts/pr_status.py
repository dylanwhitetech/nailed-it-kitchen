"""Print one status snapshot per pull request: draft state, checks, reviews, merge state, threads.

Replaces looping ``gh pr view`` and hand-written GraphQL review-thread queries. Read-only.

Usage: ``python scripts/pr_status.py [--repo OWNER/REPO] [--json] [--threads] NUMBER [NUMBER ...]``
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Callable, Sequence

DEFAULT_REPO = "dylanwhitetech/nailed-it-kitchen"
VIEW_FIELDS = (
    "number,title,url,state,isDraft,headRefName,headRefOid,mergeable,mergeStateStatus,"
    "reviewDecision,statusCheckRollup"
)
THREADS_QUERY = """
query($owner: String!, $name: String!, $number: Int!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      reviewThreads(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          isResolved
          isOutdated
          path
          line
          comments(first: 1) { nodes { author { login } body url } }
        }
      }
    }
  }
}
"""
_FAILED = {
    "FAILURE",
    "TIMED_OUT",
    "CANCELLED",
    "ACTION_REQUIRED",
    "STARTUP_FAILURE",
    "ERROR",
}
_PENDING = {"IN_PROGRESS", "QUEUED", "PENDING", "WAITING", "REQUESTED", "EXPECTED"}

Runner = Callable[[Sequence[str]], str]


def run_gh(args: Sequence[str]) -> str:
    """Run ``gh`` and return stdout, raising with stderr on a non-zero exit."""
    result = subprocess.run(
        ["gh", *args], capture_output=True, text=True, encoding="utf-8", check=False
    )
    if result.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def summarize_checks(rollup: Sequence[dict]) -> dict:
    """Count check runs and status contexts by outcome and list the failing names."""
    failed: list[str] = []
    pending: list[str] = []
    passed = 0
    for item in rollup or []:
        name = item.get("name") or item.get("context") or "unknown"
        outcome = (
            item.get("conclusion") or item.get("state") or item.get("status") or ""
        ).upper()
        if outcome in _FAILED:
            failed.append(name)
        elif outcome in _PENDING or not outcome:
            pending.append(name)
        else:
            passed += 1
    return {"passed": passed, "failed": sorted(failed), "pending": sorted(pending)}


def unresolved_threads(runner: Runner, repo: str, number: int) -> list[dict]:
    """Return all unresolved review threads with the first comment's author and URL."""
    owner, name = repo.split("/", 1)
    threads = []
    cursor = None
    while True:
        args = [
            "api",
            "graphql",
            "-f",
            f"query={THREADS_QUERY}",
            "-F",
            f"owner={owner}",
            "-F",
            f"name={name}",
            "-F",
            f"number={number}",
        ]
        if cursor is not None:
            args.extend(["-f", f"cursor={cursor}"])
        page = json.loads(runner(args))["data"]["repository"]["pullRequest"][
            "reviewThreads"
        ]
        for node in page["nodes"]:
            if node["isResolved"]:
                continue
            first = (node["comments"]["nodes"] or [{}])[0]
            threads.append(
                {
                    "path": node["path"],
                    "line": node["line"],
                    "author": (first.get("author") or {}).get("login", "unknown"),
                    "url": first.get("url", ""),
                    "excerpt": " ".join((first.get("body") or "").split())[:140],
                }
            )
        info = page["pageInfo"]
        if not info["hasNextPage"]:
            break
        next_cursor = info["endCursor"]
        if not next_cursor or next_cursor == cursor:
            raise RuntimeError("review thread pagination returned an invalid cursor")
        cursor = next_cursor
    return threads


def snapshot(runner: Runner, repo: str, number: int) -> dict:
    """Collect the snapshot for one pull request."""
    view = json.loads(
        runner(["pr", "view", str(number), "--repo", repo, "--json", VIEW_FIELDS])
    )
    threads = unresolved_threads(runner, repo, number)
    return {
        "number": view["number"],
        "title": view["title"],
        "url": view["url"],
        "state": view["state"],
        "draft": view["isDraft"],
        "head": view["headRefOid"][:12],
        "branch": view["headRefName"],
        "mergeable": view["mergeable"],
        "merge_state": view["mergeStateStatus"],
        "review": view["reviewDecision"] or "NONE",
        "checks": summarize_checks(view["statusCheckRollup"]),
        "unresolved_threads": threads,
    }


def format_snapshot(snap: dict, *, show_threads: bool) -> str:
    """Render one snapshot as a few outcome-first lines."""
    checks = snap["checks"]
    flags = []
    if snap["draft"]:
        flags.append("draft")
    if checks["failed"]:
        flags.append("checks failing")
    elif checks["pending"]:
        flags.append("checks pending")
    if snap["unresolved_threads"]:
        flags.append(f"{len(snap['unresolved_threads'])} unresolved thread(s)")
    if snap["mergeable"] == "CONFLICTING":
        flags.append("conflicts")
    verdict = ", ".join(flags) or "clear"
    lines = [
        f"#{snap['number']} {snap['state']} - {verdict} - {snap['title']}",
        (
            f"  head {snap['head']} ({snap['branch']}); mergeable {snap['mergeable']}, "
            f"merge state {snap['merge_state']}, review {snap['review']}"
        ),
        (
            f"  checks: {checks['passed']} passed, {len(checks['failed'])} failed, "
            f"{len(checks['pending'])} pending"
        ),
    ]
    for name in checks["failed"]:
        lines.append(f"    FAILED {name}")
    if show_threads:
        for thread in snap["unresolved_threads"]:
            lines.append(
                f"    thread {thread['path']}:{thread['line']} @{thread['author']}: "
                f"{thread['excerpt']} {thread['url']}"
            )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None, runner: Runner = run_gh) -> int:
    """Print snapshots; return 1 when a pull request could not be read."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("numbers", nargs="+", type=int, help="pull request numbers")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument(
        "--threads", action="store_true", help="list unresolved review threads"
    )
    args = parser.parse_args(argv)

    snapshots, failed = [], False
    for number in args.numbers:
        try:
            snapshots.append(snapshot(runner, args.repo, number))
        except (RuntimeError, KeyError, json.JSONDecodeError) as exc:
            failed = True
            print(f"#{number}: {exc}", file=sys.stderr)
    if args.as_json:
        print(json.dumps(snapshots, indent=2))
    else:
        for snap in snapshots:
            print(format_snapshot(snap, show_threads=args.threads))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
