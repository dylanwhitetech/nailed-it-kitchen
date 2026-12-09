---
name: pr-status
description: "Reads PR and release status with read-only scripts instead of looping gh. Use to check PRs, review threads, CI, release runs or GHCR artifact pulls."
---

# PR status

Source: written from scratch; workers spent 100+ calls looping `gh` over PRs and runs.

## Inputs

- PR numbers or a release version; an authenticated `gh`.

## Steps

1. `python scripts/pr_status.py 95 96 --threads` (or `--json`): checks, review decision,
   mergeability, unresolved threads. Read-only snapshot, not refresh automation.
2. `python scripts/release_verify.py --version X.Y.Z`: latest release run and anonymous GHCR pulls.
3. Open a log only for a failure the script names.

## Output

The script output, outcome first.

## Check

`pass` when every requested PR or version has a result; errors are reported, not looped.

## References

- [`release-promote`](../release-promote/SKILL.md)
