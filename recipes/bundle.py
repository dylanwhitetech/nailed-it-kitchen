"""Build and verify versioned recipe bundles.

A bundle is one JSON document holding every reviewed recipe at one commit of ``main``. The
trusted ``Recipes`` workflow publishes it as the ``recipes-bundle.json`` asset of a GitHub
Release tagged ``recipes-<UTC yyyymmddHHMMSS>-<short commit>``; the API's recipe sync downloads
the newest one and upserts it without an app release.

``content_sha256`` hashes only the recipes, so the workflow can skip publishing when nothing
changed, and every recipe is validated again when a bundle is loaded.

Usage (from the repository root)::

    python -m recipes.bundle build --version recipes-20260101000000-abc1234 \\
        --commit <40-hex SHA> --output dist/recipes-bundle.json
"""

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from recipes.validate import RECIPES_DIR, RecipeError, validate_file, validate_recipe

FORMAT = 1
ASSET_NAME = "recipes-bundle.json"
TAG_PATTERN = re.compile(r"^recipes-[0-9]{14}-[0-9a-f]{7}$")
MAX_BUNDLE_BYTES = 16 * 1024 * 1024
MAX_RECIPES = 1000

_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_KEYS = {"format", "version", "commit", "content_sha256", "recipes"}


def content_sha256(recipes: Sequence[dict[str, Any]]) -> str:
    """Hash recipes canonically (sorted keys, UTF-8, no insignificant whitespace)."""
    canonical = json.dumps(
        list(recipes), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def read_recipes(recipes_dir: Path = RECIPES_DIR) -> list[dict[str, Any]]:
    """Validate every top-level ``*.yaml`` file and return the recipes sorted by slug.

    Raises:
        RecipeError: A file is invalid, or there are no recipes or too many.
        OSError: A file cannot be read.
    """
    paths = sorted(recipes_dir.glob("*.yaml"))
    if not paths:
        raise RecipeError([f"{recipes_dir}: no recipe files found"])
    if len(paths) > MAX_RECIPES:
        raise RecipeError([f"{recipes_dir}: more than {MAX_RECIPES} recipe files"])
    recipes = []
    for path in paths:
        try:
            recipes.append(validate_file(path))
        except RecipeError as exc:
            raise RecipeError([f"{path}: {error}" for error in exc.errors]) from exc
    return sorted(recipes, key=lambda recipe: recipe["slug"])


def build_bundle(
    recipes: Sequence[dict[str, Any]], *, version: str, commit: str
) -> bytes:
    """Serialize already-validated recipes as a bundle.

    Raises:
        ValueError: ``version`` or ``commit`` is malformed, or the bundle is too large.
    """
    if not TAG_PATTERN.fullmatch(version):
        raise ValueError("version must look like recipes-<yyyymmddHHMMSS>-<7 hex>")
    if not _COMMIT.fullmatch(commit):
        raise ValueError("commit must be a full 40-character lowercase SHA")
    bundle = {
        "format": FORMAT,
        "version": version,
        "commit": commit,
        "content_sha256": content_sha256(recipes),
        "recipes": list(recipes),
    }
    data = (json.dumps(bundle, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if len(data) > MAX_BUNDLE_BYTES:
        raise ValueError(f"bundle: larger than {MAX_BUNDLE_BYTES} bytes")
    return data


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise RecipeError(["bundle: duplicate JSON keys"])
    return dict(pairs)


def _reject_constant(name: str) -> None:
    raise RecipeError([f"bundle: {name} is not allowed"])


def load_bundle(data: bytes, *, version: str) -> tuple[str, list[dict[str, Any]]]:
    """Verify a downloaded bundle and return its commit and recipes.

    Every recipe is validated with this checkout's schema, slugs must be unique and the
    content hash must match, so a bundle is either used whole or not at all.

    Raises:
        RecipeError: The bundle is too large, malformed, for another version or invalid.
    """
    if len(data) > MAX_BUNDLE_BYTES:
        raise RecipeError([f"bundle: larger than {MAX_BUNDLE_BYTES} bytes"])
    try:
        bundle = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise RecipeError([f"bundle: not valid UTF-8 JSON ({exc})"]) from None
    if not isinstance(bundle, dict) or set(bundle) != _KEYS:
        raise RecipeError([f"bundle: must contain exactly {sorted(_KEYS)}"])
    if bundle["format"] != FORMAT:
        raise RecipeError([f"bundle: unsupported format {bundle['format']!r}"])
    if bundle["version"] != version:
        raise RecipeError([f"bundle: version is not {version}"])
    commit = bundle["commit"]
    if not isinstance(commit, str) or not _COMMIT.fullmatch(commit):
        raise RecipeError(["bundle: commit must be a full SHA"])
    recipes = bundle["recipes"]
    if not isinstance(recipes, list) or not recipes:
        raise RecipeError(["bundle: recipes must be a non-empty list"])
    if len(recipes) > MAX_RECIPES:
        raise RecipeError([f"bundle: more than {MAX_RECIPES} recipes"])

    problems = []
    for index, recipe in enumerate(recipes):
        problems += [f"recipes[{index}]: {p}" for p in validate_recipe(recipe)]
    if problems:
        raise RecipeError(problems)
    slugs = [recipe["slug"] for recipe in recipes]
    if len(slugs) != len(set(slugs)):
        raise RecipeError(["bundle: duplicate recipe slugs"])
    if bundle["content_sha256"] != content_sha256(recipes):
        raise RecipeError(["bundle: content_sha256 does not match its recipes"])
    return commit, recipes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="validate recipes/ and write a bundle")
    build.add_argument("--version", required=True)
    build.add_argument("--commit", required=True)
    build.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        recipes = read_recipes()
        data = build_bundle(recipes, version=args.version, commit=args.commit)
    except (RecipeError, ValueError, OSError) as exc:
        for problem in getattr(exc, "errors", [str(exc)]):
            print(f"error: {problem}", file=sys.stderr)
        return 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    print(content_sha256(recipes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
