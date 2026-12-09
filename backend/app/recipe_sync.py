"""Download the newest published recipe bundle from a public GitHub repository.

The trusted ``Recipes`` workflow publishes each reviewed state of ``recipes/`` on ``main`` as a
GitHub Release tagged ``recipes-<UTC yyyymmddHHMMSS>-<short commit>`` with one
``recipes-bundle.json`` asset. The sync lists releases once, picks the highest such tag,
downloads its asset, checks the SHA-256 digest GitHub reports for it and verifies the bundle
with :func:`recipes.bundle.load_bundle`. The database write happens afterwards in
:func:`backend.app.seed.upsert_recipes`.
"""

import hashlib
import json
import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from urllib.request import Request, urlopen

from recipes.bundle import ASSET_NAME, MAX_BUNDLE_BYTES, TAG_PATTERN, load_bundle

API_URL = "https://api.github.com"
DOWNLOAD_URL = "https://github.com"
MAX_LISTING_BYTES = 4 * 1024 * 1024
TIMEOUT_SECONDS = 15
USER_AGENT = "naileditkitchen-recipe-sync"

_REPOSITORY = re.compile(r"^[A-Za-z0-9-]{1,39}/[A-Za-z0-9._-]{1,100}$")
_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")

Fetch = Callable[[str, str, int], bytes]


class RecipeSyncError(RuntimeError):
    """No verified recipe bundle could be downloaded; nothing was written."""


@dataclass(frozen=True)
class SyncSource:
    """A public repository whose ``recipes-*`` releases are synchronized."""

    repository: str

    @classmethod
    def from_environment(cls) -> "SyncSource":
        """Read ``RECIPE_SYNC_REPOSITORY``.

        Raises:
            ValueError: The value is missing or not ``owner/name``.
        """
        repository = os.environ.get("RECIPE_SYNC_REPOSITORY", "")
        if not _REPOSITORY.fullmatch(repository):
            raise ValueError("RECIPE_SYNC_REPOSITORY must be owner/name")
        return cls(repository)


@dataclass(frozen=True)
class PublishedBundle:
    """A verified bundle: its release tag, source commit and recipes."""

    version: str
    commit: str
    recipes: list[dict[str, Any]]


def http_fetch(url: str, accept: str, limit: int) -> bytes:
    """GET ``url`` and return at most ``limit`` bytes, failing if the body is larger."""
    request = Request(url, headers={"Accept": accept, "User-Agent": USER_AGENT})
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        body = response.read(limit + 1)
    if len(body) > limit:
        raise RecipeSyncError(f"{url}: response larger than {limit} bytes")
    return body


def _newest_release(releases: Any) -> dict[str, Any]:
    if not isinstance(releases, list):
        raise RecipeSyncError("releases: listing is not a list")
    candidates = [
        release
        for release in releases
        if isinstance(release, dict)
        and release.get("draft") is False
        and isinstance(release.get("tag_name"), str)
        and TAG_PATTERN.fullmatch(release["tag_name"])
    ]
    if not candidates:
        raise RecipeSyncError("releases: no published recipe bundle")
    return max(candidates, key=lambda release: release["tag_name"])


def download_bundle(source: SyncSource, fetch: Fetch = http_fetch) -> PublishedBundle:
    """Return the newest published bundle after verifying its digest and contents.

    Raises:
        RecipeSyncError: No bundle is published, or its asset is missing or altered.
        RecipeError: The bundle is malformed or holds an invalid recipe.
        OSError: A network error occurred.
    """
    repository = source.repository
    try:
        releases = json.loads(
            fetch(
                f"{API_URL}/repos/{repository}/releases?per_page=100",
                "application/vnd.github+json",
                MAX_LISTING_BYTES,
            )
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RecipeSyncError(f"releases: not valid JSON ({exc})") from None
    release = _newest_release(releases)
    version = release["tag_name"]
    assets = [
        asset
        for asset in release.get("assets") or []
        if isinstance(asset, dict) and asset.get("name") == ASSET_NAME
    ]
    if len(assets) != 1:
        raise RecipeSyncError(f"{version}: expected one {ASSET_NAME} asset")
    digest = assets[0].get("digest")
    if not isinstance(digest, str) or not _DIGEST.fullmatch(digest):
        raise RecipeSyncError(f"{version}: asset has no SHA-256 digest")

    data = fetch(
        f"{DOWNLOAD_URL}/{repository}/releases/download/{version}/{ASSET_NAME}",
        "application/octet-stream",
        MAX_BUNDLE_BYTES,
    )
    if f"sha256:{hashlib.sha256(data).hexdigest()}" != digest:
        raise RecipeSyncError(f"{version}: asset does not match its published digest")
    commit, recipes = load_bundle(data, version=version)
    return PublishedBundle(version, commit, recipes)
