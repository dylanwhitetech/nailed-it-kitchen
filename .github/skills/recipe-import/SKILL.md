---
name: recipe-import
description: "Imports or removes batches of reviewed Nailed It Kitchen recipes with scripts/import_recipes.py instead of hand-written loops, then validates. Use when adding several recipes from a YAML source or dropping named recipes from a recipe PR."
---

# Recipe import

Source: written from scratch; two sessions hand-wrote 31 recipe files. Format rules stay in
[recipe format](../../../docs/recipe-format.md).

## Inputs

- A YAML source (list, `recipes:` list or multi-document; not committed) and the owner's
  per-recipe decisions. Non-YAML sources must be converted first.

## Steps

1. Never invent quantities, temperatures or times; mark gaps as `Not recorded:` notes.
2. Preview: `python scripts/import_recipes.py SOURCE --exclude SLUG --dry-run`.
3. Write: rerun without `--dry-run`; collisions fail unless `--overwrite`.
4. Remove: `python scripts/import_recipes.py --remove SLUG ...`.
5. Validate with `python recipes/validate.py` and `python -m pytest recipes`
   ([`local-validate`](../local-validate/SKILL.md)); review only the diff and the problem list.

## Output

Files written or removed, reported problems, validation results.

## Check

`pass` when the script and validator exit 0 and no source file is in the diff.

## References

- https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
