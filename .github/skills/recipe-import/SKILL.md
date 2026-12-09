---
name: recipe-import
description: "Imports or removes batches of reviewed recipes with scripts/import_recipes.py instead of hand-written loops. Use when adding several recipes from a YAML source or dropping named ones."
---

# Recipe import

Source: written from scratch; two sessions hand-wrote 31 recipe files.

## Inputs

- A YAML source (not committed; non-YAML must be converted first) and the owner's per-recipe decisions.

## Steps

1. Never invent quantities or times; mark gaps `Not recorded:`.
2. `python scripts/import_recipes.py SOURCE --exclude SLUG --dry-run`, then rerun without
   `--dry-run`. Collisions fail unless `--overwrite`.
3. Drop recipes: `python scripts/import_recipes.py --remove SLUG`.
4. Validate: `python recipes/validate.py` and `python -m pytest recipes`.

## Output

Files written or removed, problems, validation results.

## Check

`pass` when script and validator exit 0 and the source is not in the diff.

## References

- [recipe format](../../../docs/recipe-format.md)
