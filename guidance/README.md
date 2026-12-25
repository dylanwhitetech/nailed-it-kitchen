# Guidance index

Durable decisions for Nailed It Kitchen that should outlive a single pull request: architecture,
stack, deployment, and constraints. Keep one decision per file and link implementation or runbook
docs instead of copying procedures.

**Guidance rules**: check `guidance/README.md` before new scope; create/update a record when a change
introduces/replaces/retires a lasting decision (architecture, stack, deployment, constraints); ship it
in the same PR; supersede rather than delete.

## When to create or update a record

- A change introduces, replaces, or retires a lasting behavior or constraint.
- Future contributors need the rationale to avoid re-litigating the same trade-off.
- The decision affects more than one file, workflow, or runbook.

Do not create a record for routine edits, refactors, or one-off bug fixes. To change a decision, add
a new record and set the old one's status to `Superseded by <id>`.

## Record format

File name: `NNNN-short-kebab-title.md` (next free number; check guidance paths in all open PRs, not only `main`).

```markdown
# <id>: <title>

## Status
Accepted | Proposed | Superseded by <id> | Deprecated

## Context
What problem or constraint required a decision?

## Decision
What did we choose?

## Consequences
- Positive and negative follow-on effects.

## References
- Repo docs, manifests, PRs, issues, and upstream docs that justify this record.
```

## Decision map

### Active

| Decision | Topic | Affected paths |
| --- | --- | --- |
| [0001-application-stack.md](0001-application-stack.md) | Application stack | `frontend/**`, `backend/**`, container and compose files |
| [0004-postgres-on-cloudnativepg.md](0004-postgres-on-cloudnativepg.md) | PostgreSQL on CloudNativePG with local storage and nightly dumps | `backend/**` (migrations), `deploy/chart/**` |
| [0005-gitops-hosting-through-k3s-infrastructure.md](0005-gitops-hosting-through-k3s-infrastructure.md) | GitOps hosting through k3s-infrastructure and Cloudflare Tunnel | `deploy/chart/**`, `.github/workflows/**`, `.github/agents/naileditkitchen-deploy.agent.md` |
| [0006-no-accounts-in-v1.md](0006-no-accounts-in-v1.md) | No user accounts in beta; Turnstile and rate limits | `backend/**`, `frontend/**` |
| [0009-usable-beta-scope.md](0009-usable-beta-scope.md) | One usable beta and a non-blocking Post-beta backlog | Product scope, GitHub roadmap |
| [0010-plain-text-beta-recipes.md](0010-plain-text-beta-recipes.md) | Linear text recipes, reviewed YAML and minimal Postgres data | `recipes/**`, `backend/**`, `frontend/**` |
| [0011-direct-beta-recipe-prs.md](0011-direct-beta-recipe-prs.md) | Deterministic paste/preview and protected recipe-only PRs | `backend/**`, `frontend/**`, `.github/PULL_REQUEST_TEMPLATE/**` |
| [0012-beta-recipe-pr-permissions.md](0012-beta-recipe-pr-permissions.md) | Minimum PR permissions and owner approval gate; gate met per 0025 | `backend/**`, `docs/github-app.md`, secret references |
| [0013-simple-beta-frontend.md](0013-simple-beta-frontend.md) | Simple CSS and easily restyled components; NIK branding | `frontend/**`, `docs/frontend.md` |
| [0014-beta-dependency-and-security-checks.md](0014-beta-dependency-and-security-checks.md) | Dependabot, dependency review, pinned least-privilege workflows, CodeQL default setup | `.github/dependabot.yml`, `.github/workflows/**`, `docs/repo-settings.md` |
| [0015-submission-protection.md](0015-submission-protection.md) | Submission protections; switch default superseded by 0021 | `backend/app/submissions.py`, `frontend/**`, `docs/submissions.md` |
| [0016-idempotent-recipe-pr-publisher.md](0016-idempotent-recipe-pr-publisher.md) | Per-slug atomic content reservation, no overwrites, scoped tokens and the PR body interface | `backend/app/github_publisher.py`, `docs/github-app.md` |
| [0017-early-ci-and-sha-tagged-images.md](0017-early-ci-and-sha-tagged-images.md) | PR CI before the chart; SHA-tagged multi-arch GHCR images; least-privilege workflows | `.github/workflows/**`, `docs/ci.md`, `.github/rulesets/**` |
| [0018-release-please-and-trusted-promotion.md](0018-release-please-and-trusted-promotion.md) | release-please versions; trusted chart publication reusing SHA images; never-merged promotion PRs; token ownership | `release-please-config.json`, `.github/workflows/release.yml`, `scripts/release/**`, `docs/releases.md` |
| [0019-recipe-pr-template-and-paste-contract.md](0019-recipe-pr-template-and-paste-contract.md) | Marker-based recipe PR template, fenced recipe text, shared paste golden cases, 409 conflicts | `.github/PULL_REQUEST_TEMPLATE/recipe.md`, `backend/app/recipe_pr.py`, `frontend/src/submission/**`, `recipes/tests/paste_cases.json` |
| [0020-hookless-chart-lifecycle-and-backups.md](0020-hookless-chart-lifecycle-and-backups.md) | Hookless migration/seed ordering, CNPG credentials, verified pg_dump backups, kind chart CI; recipe publishing superseded by 0023 | `deploy/chart/**`, `backend/app/manage.py`, `docs/deployment.md` |
| [0021-default-on-submission-switch.md](0021-default-on-submission-switch.md) | API and local submission switch defaults on; protections remain fail-closed; chart default superseded by 0025 | `backend/app/submissions.py`, `compose.yaml`, `docs/submissions.md` |
| [0022-icm-agentic-context-structure.md](0022-icm-agentic-context-structure.md) | ICM router `AGENTS.md`, thin role agents, contract skills, CI structure check | `AGENTS.md`, `.github/**`, `guidance/**`, `scripts/check_agentic_structure.py` |
| [0023-recipe-sync-without-release.md](0023-recipe-sync-without-release.md) | Reviewed recipes publish as versioned `recipes-*` bundle releases that a CronJob verifies and syncs without an app release; release seed keeps existing content | `deploy/chart/**`, `backend/app/manage.py`, `backend/app/recipe_sync.py`, `recipes/bundle.py`, `.github/workflows/recipes.yml`, `docs/deployment.md` |
| [0024-free-form-pr-titles.md](0024-free-form-pr-titles.md) | Free-form PR titles; a `feat:`/`fix:` squash title cuts a release, then release-please opens the release-only PR | `.github/skills/gh-pr-drafter/**`, `docs/releases.md`, `README.md`, `CONTRIBUTING.md` |
| [0025-verified-app-permissions-and-chart-switch-on.md](0025-verified-app-permissions-and-chart-switch-on.md) | Recipe PR App permissions verified (extra Issues write accepted for now); chart submission switch defaults on | `deploy/chart/**`, `docs/github-app.md`, `docs/submissions.md`, `docs/operations.md` |
| [0026-local-postgres-upgrades.md](0026-local-postgres-upgrades.md) | Plan local PostgreSQL major upgrades manually | `compose.yaml`, `.github/dependabot.yml` |

### Superseded

| Decision | Topic | Affected paths |
| --- | --- | --- |
| [0002-recipes-as-yaml-with-json-schema.md](0002-recipes-as-yaml-with-json-schema.md) | Historical grid format; superseded by 0010 | `recipes/**` |
| [0003-github-native-recipe-submissions.md](0003-github-native-recipe-submissions.md) | Historical issue/agent submission flow; superseded by 0011 | `backend/**`, `.github/workflows/**`, `recipes/**` |
| [0007-github-app-for-api-github-access.md](0007-github-app-for-api-github-access.md) | Historical issues-only App permissions; superseded by 0012 | `backend/**`, `deploy/chart/**` |
| [0008-lightweight-agentic-baseline.md](0008-lightweight-agentic-baseline.md) | Lightweight agentic baseline; superseded by 0022 | `AGENTS.md`, `.github/**`, `guidance/**` |

## References

- Source: format adapted from
  [dylanwhitetech/k3s-infrastructure `guidance/README.md`](https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/guidance/README.md);
  seed records summarize the README "Decisions & why" table (decided during planning; the
  application code is not built yet).
