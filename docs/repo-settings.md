# Repository settings

This records owner-managed GitHub settings not defined in repository files. Live state last
verified 2026-12-08; recheck GitHub before relying on it.

## Verified

- Issues and pull requests are limited to collaborators.
- The six-month interaction limit was set on 2026-10-06 and expires 2027-04-06. The
  [`interaction-limit-reminder` workflow](../.github/workflows/interaction-limit-reminder.yml)
  reminds the owner to renew it.
- The active `main` ruleset blocks branch deletion and force pushes, requires up-to-date branches
  and review-thread resolution, and enforces the CodeQL alert rule. It currently requires no approvals,
  code-owner review, or named CI status checks. Copilot review on pushes and drafts is disabled.
- Default workflow token permissions are read-only. Dependabot alerts, secret scanning, and push
  protection are enabled.

## Required CI checks

The `main` ruleset has no named CI checks yet. After the [CI checks](ci.md) have run, the owner
decides which to require, updates the live ruleset, and keeps `.github/rulesets/main.json` in sync.

## Owner follow-up

- Confirm Python and JavaScript/TypeScript are included in CodeQL's default setup.
- Verify Copilot cloud-agent access in repository settings.
- Decide how to handle unavailable Copilot content exclusions; see [#57](https://github.com/dylanwhitetech/nailed-it-kitchen/issues/57).
- Decide whether to require the dependency-review check.

To renew the interaction limit, reapply it in GitHub and close its reminder on the same UTC date.
The workflow uses that closure date to schedule the next reminder; it does not read the live
setting. Do not rename or delete the reminder issue.
