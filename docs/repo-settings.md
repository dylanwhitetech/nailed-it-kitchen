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
  [`.github/rulesets/main.json`](../.github/rulesets/main.json) matches the live ruleset as of
  2026-12-09 except for the required checks below, which the owner has not yet applied.
- CodeQL default setup is configured: weekly schedule, default query suite, for Actions,
  JavaScript/TypeScript, and Python. GitHub last updated it on 2026-11-25. Its results feed the
  ruleset's CodeQL alert rule, which blocks high or higher security alerts and error alerts.
- Default workflow token permissions are read-only. Dependabot alerts, secret scanning, and push
  protection are enabled. Dependabot security updates are disabled.

## Required CI checks

The owner decided that `main` requires passing checks. `main.json` requires these GitHub Actions
checks, which run on pull requests to `main` (see [CI checks](ci.md)): `Backend`,
`Frontend`, `Recipes`, `Release tooling`, `Helm chart applicability`, `Agentic structure`,
`Image build (api)`, `Image build (web)`, and `dependency-review`. CodeQL is enforced by the
separate code scanning rule. Branches must also be up to date with `main`.

The live ruleset is the source of truth. Until the owner applies `main.json`, it requires no named
checks. To apply it from the repository root (owner only; agents never change settings):

```sh
python -c "import json; d = json.load(open('.github/rulesets/main.json')); print(json.dumps({k: d[k] for k in ('name', 'target', 'enforcement', 'conditions', 'rules', 'bypass_actors')}))" | gh api -X PUT repos/dylanwhitetech/nailed-it-kitchen/rulesets/24599979 --input -
```

Then read it back with
`gh api repos/dylanwhitetech/nailed-it-kitchen/rulesets/24599979 --jq '.rules[] | select(.type == "required_status_checks")'`
and update the verified date above.

Pull requests opened by the GitHub App (recipe submissions) and Dependabot run these checks
normally. Release-please PRs are the exception: they are opened and updated with the workflow
token, so GitHub does not guarantee the checks start, and a required check that never reports
blocks the merge. If a release PR shows the checks as *Expected*, close and reopen it so CI runs;
see [releases](releases.md#owner-settings-and-credentials).

## Automated dependency checks

- [Dependabot](../.github/dependabot.yml) checks pip, npm, GitHub Actions, Docker and Docker Compose
  weekly. Minor and patch updates are grouped per ecosystem. Major updates get separate PRs
  except for the Compose `postgres` image, whose major upgrades are planned manually.
  Version updates are separate from Dependabot security updates, which are disabled.
- [Dependency review](../.github/workflows/dependency-review.yml) fails PRs to `main` that introduce
  high or critical vulnerabilities in runtime, development or unknown dependency scopes.
- Container image vulnerability scanning is not adopted for beta, consistent with
  [guidance 0014](../guidance/0014-beta-dependency-and-security-checks.md).

To renew the interaction limit, reapply it in GitHub and close its reminder on the same UTC date.
The workflow uses that closure date to schedule the next reminder; it does not read the live
setting. Do not rename or delete the reminder issue.
