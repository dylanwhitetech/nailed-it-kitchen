---
name: pr-status
description: "Reads PR and release status with read-only scripts (scripts/pr_status.py, scripts/release_verify.py) instead of looping gh pr view, GraphQL thread fetches, gh run watch or manual GHCR pulls. Use to check PRs, review threads, CI, release runs or artifact pulls."
---

# PR status

Source: written from scratch; workers spent 100+ model calls looping `gh` over PRs and runs.

## Inputs

- PR numbers or a release version; an authenticated `gh`.

## Steps

1. `python scripts/pr_status.py 95 96 --threads` (add `--json`): draft state, checks with failing
   names, review decision, mergeability, unresolved review threads.
2. `python scripts/release_verify.py --version X.Y.Z`: latest `release.yml` run (failed-step tail)
   and anonymous GHCR pulls. Promotion stays in [`release-promote`](../release-promote/SKILL.md).
3. Open a raw log or PR view only for a failure the script names. The scripts are read-only
   snapshots; they do not refresh, merge, re-run or resolve anything.

## Output

The script output, outcome first.

## Check

`pass` when every requested PR or version appears with its result; a script error is reported,
not retried in a loop.

## References

- https://cli.github.com/manual/
- https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
