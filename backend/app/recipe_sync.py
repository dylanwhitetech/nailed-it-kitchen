"""Download reviewed recipe files from one commit of a public GitHub repository.

The sync pins the configured branch to a commit SHA, lists ``recipes/`` at that commit and
downloads only top-level ``*.yaml`` files, so every file comes from the same reviewed snapshot.
Downloads are bounded in count and size; validation and the database write happen afterwards
in :func:`backend.app.seed.seed_recipes`.
"""

import json
import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

from recipes.validate import MAX_YAML_BYTES

API_URL = "https://api.github.com"
RAW_URL = "https://raw.githubusercontent.com"
MAX_FILES = 500
TIMEOUT_SECONDS = 15
USER_AGENT = "naileditkitchen-recipe-sync"

_REPOSITORY = re.compile(r"^[A-Za-z0-9-]{1,39}/[A-Za-z0-9._-]{1,100}$")
_REF = re.compile(r"^[A-Za-z0-9._/-]{1,200}$")
_SHA = re.compile(r"^[0-9a-f]{40}$")
_RECIPE_NAME = re.compile(r"^[a-z0-9][a-z0-9-]*\.yaml$")

Fetch = Callable[[str, str, int], bytes]


class RecipeSyncError(RuntimeError):
    """The reviewed recipes could not be downloaded safely; nothing was written."""


@dataclass(frozen=True)
class SyncSource:
    """A public repository and branch (or tag) whose ``recipes/`` directory is synchronized."""

    repository: str
    ref: str

    @classmethod
    def from_environment(cls) -> "SyncSource":
        """Read ``RECIPE_SYNC_REPOSITORY`` and ``RECIPE_SYNC_REF`` (default ``main``).

        Raises:
            ValueError: A value is missing or not a plain repository or ref name.
        """
        repository = os.environ.get("RECIPE_SYNC_REPOSITORY", "")
        ref = os.environ.get("RECIPE_SYNC_REF", "main")
        if not _REPOSITORY.fullmatch(repository):
            raise ValueError("RECIPE_SYNC_REPOSITORY must be owner/name")
        if not _REF.fullmatch(ref) or ".." in ref or ref.startswith("/"):
            raise ValueError("RECIPE_SYNC_REF must be a branch or tag name")
        return cls(repository, ref)


def http_fetch(url: str, accept: str, limit: int) -> bytes:
    """GET ``url`` and return at most ``limit`` bytes, failing if the body is larger."""
    request = Request(url, headers={"Accept": accept, "User-Agent": USER_AGENT})
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        body = response.read(limit + 1)
    if len(body) > limit:
        raise RecipeSyncError(f"{url}: response larger than {limit} bytes")
    return body


def download_recipes(
    source: SyncSource, destination: Path, fetch: Fetch = http_fetch
) -> str:
    """Write the ref's reviewed recipe files into ``destination`` and return the commit SHA.

    Raises:
        RecipeSyncError: The commit, listing or a file is missing, malformed or too large.
        OSError: A network or file error occurred.
    """
    repository = source.repository
    sha = (
        fetch(
            f"{API_URL}/repos/{repository}/commits/{quote(source.ref, safe='')}",
            "application/vnd.github.sha",
            64,
        )
        .decode("ascii", errors="replace")
        .strip()
    )
    if not _SHA.fullmatch(sha):
        raise RecipeSyncError(f"{source.ref}: did not resolve to a commit SHA")

    listing = json.loads(
        fetch(
            f"{API_URL}/repos/{repository}/contents/recipes?ref={sha}",
            "application/vnd.github+json",
            1024 * 1024,
        )
    )
    if not isinstance(listing, list):
        raise RecipeSyncError("recipes/: listing is not a directory")
    names = sorted(
        entry["name"]
        for entry in listing
        if isinstance(entry, dict)
        and entry.get("type") == "file"
        and isinstance(entry.get("name"), str)
        and _RECIPE_NAME.fullmatch(entry["name"])
    )
    if not names:
        raise RecipeSyncError(f"recipes/ at {sha}: no recipe files found")
    if len(names) > MAX_FILES:
        raise RecipeSyncError(f"recipes/ at {sha}: more than {MAX_FILES} recipe files")

    for name in names:
        content = fetch(
            f"{RAW_URL}/{repository}/{sha}/recipes/{name}", "text/plain", MAX_YAML_BYTES
        )
        (destination / name).write_bytes(content)
    return sha
