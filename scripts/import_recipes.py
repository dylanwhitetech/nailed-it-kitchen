"""Batch-add or remove reviewed recipe files, then validate the result.

Splits a multi-recipe YAML source (a list, a ``recipes:`` list, or several YAML documents) into
``recipes/<slug>.yaml`` using the canonical serializer, reports slug collisions, and removes
named slugs. The source file stays off-repo; this never invents content, so a recipe missing
required fields is reported, not repaired.

Usage: ``python scripts/import_recipes.py SOURCE [--exclude SLUG ...] [--overwrite] [--dry-run]``
       ``python scripts/import_recipes.py --remove SLUG [SLUG ...]``
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "recipes"))

import validate


def load_records(text: str) -> list[dict]:
    """Return recipe mappings from a list, a ``recipes:`` mapping, or a multi-document stream."""
    records: list = []
    for document in yaml.load_all(text, Loader=validate._StrictSafeLoader):
        if isinstance(document, dict) and isinstance(document.get("recipes"), list):
            records.extend(document["recipes"])
        elif isinstance(document, list):
            records.extend(document)
        elif document is not None:
            records.append(document)
    return records


def plan_import(
    records: Sequence[object], recipes_dir: Path, exclude: set[str], overwrite: bool
) -> tuple[list[tuple[Path, str]], list[str]]:
    """Return (path, yaml text) writes and problems; nothing is written here."""
    writes: list[tuple[Path, str]] = []
    problems: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            problems.append(f"record {index}: not a mapping")
            continue
        recipe = dict(record)
        if not recipe.get("slug") and isinstance(recipe.get("title"), str):
            recipe["slug"] = validate.slugify(recipe["title"])
        slug = str(recipe.get("slug", ""))
        label = f"record {index} ({slug or 'no slug'})"
        if slug in exclude:
            continue
        if slug in seen:
            problems.append(f"{label}: duplicate slug within the source")
            continue
        seen.add(slug)
        target = recipes_dir / f"{slug}.yaml"
        if target.exists() and not overwrite:
            problems.append(f"{label}: {target.name} already exists (use --overwrite)")
            continue
        issues = validate.validate_recipe(recipe, slug_from_filename=slug)
        if issues:
            problems.extend(f"{label}: {issue}" for issue in issues)
            continue
        writes.append((target, validate.dump_recipe_yaml(recipe)))
    return writes, problems


def remove_slugs(
    slugs: Sequence[str], recipes_dir: Path, *, dry_run: bool = False
) -> tuple[list[Path], list[str]]:
    """Delete ``<slug>.yaml`` files; report slugs with no file."""
    removed, problems = [], []
    for slug in slugs:
        if len(slug) > validate.MAX_SLUG_CHARS or not re.fullmatch(
            r"[a-z0-9]+(?:-[a-z0-9]+)*", slug
        ):
            problems.append(f"{slug}: invalid recipe slug")
            continue
        path = recipes_dir / f"{slug}.yaml"
        if path.is_file():
            if not dry_run:
                path.unlink()
            removed.append(path)
        else:
            problems.append(f"{slug}: no such recipe file")
    return removed, problems


def main(
    argv: Sequence[str] | None = None, recipes_dir: Path = ROOT / "recipes"
) -> int:
    """Run an import or removal; return 1 when any record or slug had a problem."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", nargs="?", type=Path)
    parser.add_argument("--exclude", nargs="*", default=[], metavar="SLUG")
    parser.add_argument("--remove", nargs="*", default=[], metavar="SLUG")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if not args.source and not args.remove:
        parser.error("give a SOURCE to import or --remove SLUG ...")

    problems: list[str] = []
    if args.remove:
        removed, found = remove_slugs(args.remove, recipes_dir, dry_run=args.dry_run)
        problems += found
        for path in removed:
            print(f"{'would remove' if args.dry_run else 'removed'} {path.name}")
    if args.source:
        try:
            records = load_records(args.source.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as exc:
            print(f"{args.source}: {exc}", file=sys.stderr)
            return 1
        writes, found = plan_import(
            records, recipes_dir, set(args.exclude), args.overwrite
        )
        problems += found
        for path, text in writes:
            if not args.dry_run:
                path.write_text(text, encoding="utf-8", newline="\n")
            print(f"{'would write' if args.dry_run else 'wrote'} {path.name}")
    for problem in problems:
        print(f"problem: {problem}", file=sys.stderr)
    print(
        f"result: {'fail' if problems else 'pass'}; run python recipes/validate.py next"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
