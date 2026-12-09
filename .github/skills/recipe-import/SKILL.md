---
name: recipe-import
description: "Imports or removes batches of reviewed Nailed It Kitchen recipes with scripts/import_recipes.py instead of hand-written loops, then validates. Use when adding several recipes from a multi-recipe file, or dropping named recipes from a recipe PR."
---

# Recipe import

Source: written from scratch; two import sessions hand-wrote 31 recipe files on Opus. Format rules
stay in [recipe format](../../../docs/recipe-format.md); this skill only sequences the script.

## Inputs

- The off-repo source file (never commit it) and the owner's decisions on which records to include.

## Steps

1. **Get the owner's per-recipe decisions first.** Never invent quantities, temperatures or times;
   mark gaps as `Not recorded:` notes in the source records.
2. **Preview:** `python scripts/import_recipes.py SOURCE --exclude SLUG ... --dry-run`. The source
   may be a YAML list, a `recipes:` list or several YAML documents; a missing `slug` is derived
   from the title.
3. **Write:** rerun without `--dry-run`. Collisions with existing files fail unless `--overwrite`.
4. **Remove:** `python scripts/import_recipes.py --remove SLUG ...` for recipes the owner drops.
5. **Validate:** `python recipes/validate.py` and `python -m pytest recipes` ([`local-validate`](../local-validate/SKILL.md)).
6. Review only the diff and the script's problem list; do not re-read each recipe file.

## Output

Files written or removed, each reported problem, and the validation results.

## Check

`pass` when the script and the validator exited 0 and no source file is in the diff.

## References

- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
