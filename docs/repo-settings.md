# Repository settings

This records owner-managed GitHub settings and how they interact with committed security checks.
Live settings last verified 2026-12-09; recheck GitHub before relying on them.

## Verified

- Issues and pull requests are limited to collaborators.
- The six-month interaction limit was set on 2026-10-06 and expires 2027-04-06. The
  [`interaction-limit-reminder` workflow](../.github/workflows/interaction-limit-reminder.yml)
  reminds the owner to renew it.
- The active `main` ruleset blocks branch deletion and force pushes, requires up-to-date branches
  and review-thread resolution, and enforces the CodeQL alert rule. It currently requires no approvals,
  code-owner review, or named CI status checks. Copilot review on pushes and drafts is disabled.
  [`.github/rulesets/main.json`](../.github/rulesets/main.json) mirrors the live ruleset as of
  2026-12-09.
- CodeQL default setup is configured: weekly schedule, default query suite, for Actions,
  JavaScript/TypeScript, and Python. GitHub last updated it on 2026-11-25. Its results feed the
  ruleset's CodeQL alert rule, which blocks high or higher security alerts and error alerts.
- Default workflow token permissions are read-only. Dependabot alerts, secret scanning, and push
  protection are enabled. Dependabot security updates are disabled.

## Required CI checks

The `main` ruleset requires branches to be up to date, but its required status check list is
empty, so no named CI check blocks a merge. The [CI checks](ci.md) and dependency review still run
and report on pull requests; the active ruleset is the source of truth for which checks are
required.

Whether to make dependency review (or any CI check) required is an open owner choice. Until the
owner decides, a failing check is visible on the PR but does not block merging.

## Automated dependency checks

- [Dependabot](../.github/dependabot.yml) checks pip, npm, GitHub Actions, Docker and Docker Compose
  weekly. Minor and patch updates are grouped per ecosystem; major updates get separate PRs.
  Version updates are separate from Dependabot security updates, which are disabled.
- [Dependency review](../.github/workflows/dependency-review.yml) fails PRs to `main` that introduce
  high or critical vulnerabilities in runtime, development or unknown dependency scopes.
- Container image vulnerability scanning is not adopted for beta, consistent with
  [guidance 0014](../guidance/0014-beta-dependency-and-security-checks.md).

To renew the interaction limit, reapply it in GitHub and close its reminder on the same UTC date.
The workflow uses that closure date to schedule the next reminder; it does not read the live
setting. Do not rename or delete the reminder issue.
