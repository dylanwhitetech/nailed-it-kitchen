# Repository settings

This records owner-managed GitHub settings and how they interact with committed security checks.
Live settings last verified 2026-12-08; recheck GitHub before relying on them.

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

## Automated dependency checks

- [Dependabot](../.github/dependabot.yml) checks pip, npm, GitHub Actions, Docker and Docker Compose
  weekly. Minor and patch updates are grouped per ecosystem; major updates get separate PRs.
  Version updates are separate from Dependabot security updates, which the November 25 readback
  reported as disabled.
- [Dependency review](../.github/workflows/dependency-review.yml) fails PRs to `main` that introduce
  high or critical vulnerabilities in runtime, development or unknown dependency scopes.
- [Trivy](../.github/workflows/trivy.yml) scans the API and web images on pushes and PRs to `main`
  and weekly. It reports high and critical findings to code scanning, but the `main` ruleset's
  code-scanning rule covers CodeQL only. Trivy workflow actions are pinned to commit SHAs, and the
  job token has only `contents: read` and `security-events: write`.

The November 25, 2026 API readback reported CodeQL default setup configured, no CodeQL findings
for Python, JavaScript/TypeScript or Actions, no open Dependabot alerts, and 74 open Trivy alerts
(54 high for the API; 15 high and five critical for the web). This historical snapshot is not
owner verification or triage.

## Owner follow-up

- Confirm Python and JavaScript/TypeScript are included in CodeQL's default setup.
- Verify Copilot cloud-agent access in repository settings.
- Decide how to handle unavailable Copilot content exclusions; the decision is tracked on the
  project board.
- Decide whether to require the dependency-review check.
- Decide whether to retain Trivy, which [guidance 0014](../guidance/0014-beta-dependency-and-security-checks.md)
  did not adopt, and triage its findings. Pinning its actions does not approve retaining the scanner.

To renew the interaction limit, reapply it in GitHub and close its reminder on the same UTC date.
The workflow uses that closure date to schedule the next reminder; it does not read the live
setting. Do not rename or delete the reminder issue.
