---
name: pr-status
description: "Reads pull request status and release health with committed read-only scripts (scripts/pr_status.py, scripts/release_verify.py) instead of looping gh pr view, GraphQL thread fetches, gh run watch, or manual GHCR pulls. Use to check PRs, unresolved review threads, CI, release runs, or anonymous artifact pulls."
---

# PR status

Source: written from scratch; worker sessions spent 100+ model calls looping `gh pr view` over
PR sets, fetching review threads by GraphQL, watching runs and grepping logs.

## Inputs

- PR numbers, or a release version to verify. Requires an authenticated `gh`.

## Steps

1. **PRs:** `python scripts/pr_status.py 95 96 97 --threads` prints per PR the draft state,
   check counts with failing names, review decision, mergeability and unresolved non-outdated
   review threads. Add `--json` for structured output.
2. **Release:** `python scripts/release_verify.py --version X.Y.Z` reports the latest `release.yml`
   run (with a failed-step log tail on failure) and whether the API image, web image and chart
   pull from GHCR anonymously. Promotion and rollout checks stay in
   [`release-promote`](../release-promote/SKILL.md).
3. Open a raw log or one PR's full view only for a failure the script names. Both scripts are
   read-only: they never merge, re-run, resolve threads or publish.

## Output

The scripts' output, outcome first.

## Check

`pass` when each requested PR or version appears in the output with its result; a script error is
reported, not retried in a loop.

## References

- GitHub CLI manual: https://cli.github.com/manual/
- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
