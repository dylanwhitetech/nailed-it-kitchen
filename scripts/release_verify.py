"""Verify a published release: latest Release workflow run, and anonymous GHCR pulls.

Replaces ``gh run watch`` plus log grepping and hand-run anonymous pull checks. Read-only; it
never publishes, retries or promotes anything.

Usage: ``python scripts/release_verify.py [--repo OWNER/REPO] [--version X.Y.Z] [--log-tail N]``
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence

DEFAULT_REPO = "dylanwhitetech/nailed-it-kitchen"
WORKFLOW = "release.yml"
OWNER = "dylanwhitetech"
MANIFEST_ACCEPT = "application/vnd.oci.image.index.v1+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.docker.distribution.manifest.v2+json"

Runner = Callable[[Sequence[str]], str]
Fetcher = Callable[[str, dict[str, str]], tuple[int, bytes]]


def run_gh(args: Sequence[str]) -> str:
    """Run ``gh`` and return stdout, raising with stderr on a non-zero exit."""
    result = subprocess.run(
        ["gh", *args], capture_output=True, text=True, encoding="utf-8", check=False
    )
    if result.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def fetch_status(url: str, headers: dict[str, str]) -> tuple[int, bytes]:
    """Return HTTP status and body, or status 0 when the host is unreachable."""
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except (urllib.error.URLError, TimeoutError):
        return 0, b""


def latest_run(runner: Runner, repo: str) -> dict:
    """Return the newest Release workflow run, or an empty dict when there is none."""
    runs = json.loads(
        runner(
            [
                "run",
                "list",
                "--repo",
                repo,
                "--workflow",
                WORKFLOW,
                "--limit",
                "1",
                "--json",
                "databaseId,status,conclusion,headSha,url,createdAt",
            ]
        )
    )
    return runs[0] if runs else {}


def failed_log_tail(runner: Runner, repo: str, run_id: int, lines: int) -> list[str]:
    """Return the last lines of the failed steps' log."""
    log = runner(["run", "view", str(run_id), "--repo", repo, "--log-failed"])
    return log.splitlines()[-lines:]


def anonymous_pull(fetcher: Fetcher, repository: str, tag: str) -> bool:
    """Return True when a manifest can be fetched from GHCR with no credentials."""
    token_url = f"https://ghcr.io/token?scope=repository:{repository}:pull"
    token_status, body = fetcher(token_url, {})
    if token_status != 200:
        return False
    try:
        token = json.loads(body)["token"]
    except (json.JSONDecodeError, UnicodeDecodeError, KeyError, TypeError):
        return False
    if not isinstance(token, str) or not token:
        return False
    status, _ = fetcher(
        f"https://ghcr.io/v2/{repository}/manifests/{tag}",
        {"Accept": MANIFEST_ACCEPT, "Authorization": f"Bearer {token}"},
    )
    return status == 200


def artifact_targets(version: str) -> list[tuple[str, str]]:
    """Return the (GHCR repository, tag) pairs a release version must publish."""
    return [
        (f"{OWNER}/naileditkitchen-api", version),
        (f"{OWNER}/naileditkitchen-web", version),
        (f"{OWNER}/charts/naileditkitchen", version),
    ]


def main(
    argv: Sequence[str] | None = None,
    runner: Runner = run_gh,
    fetcher: Fetcher = fetch_status,
) -> int:
    """Print the verification report; return 1 when the run or any artifact check failed."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument(
        "--version", help="release version whose GHCR artifacts to check"
    )
    parser.add_argument("--log-tail", type=int, default=30)
    args = parser.parse_args(argv)

    ok = True
    run = latest_run(runner, args.repo)
    if not run:
        print(f"no {WORKFLOW} runs found")
        ok = False
    else:
        conclusion = run["conclusion"] or run["status"]
        print(
            f"release run {run['databaseId']}: {conclusion} at {run['headSha'][:12]} {run['url']}"
        )
        if run["conclusion"] in {"failure", "cancelled", "timed_out"}:
            ok = False
            for line in failed_log_tail(
                runner, args.repo, run["databaseId"], args.log_tail
            ):
                print(f"  | {line}")
        elif run["conclusion"] != "success":
            ok = False
    if args.version:
        for repository, tag in artifact_targets(args.version):
            pulled = anonymous_pull(fetcher, repository, tag)
            ok = ok and pulled
            print(
                f"anonymous pull ghcr.io/{repository}:{tag}: {'ok' if pulled else 'FAILED'}"
            )
    print("result: pass" if ok else "result: fail")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
