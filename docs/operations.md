# Operations

The operator's entry point for running, releasing and recovering the beta. It links to the
detailed guides rather than repeating them. **The site is not live yet:** the chart lifecycle has
passed a disposable-cluster smoke test, but first onboarding, permission checks and an isolated
restore still need human verification.

## Ground rules

- Every production change goes through Git: this repository for the app and chart,
  [k3s-infrastructure](https://github.com/dylanwhitetech/k3s-infrastructure) for the cluster.
  Flux reverts manual cluster edits; codify any you make.
- A human CODEOWNER merges every app, release, promotion and recipe PR. Agents never merge and
  never run mutating cluster commands.
- Secrets live in SOPS in k3s-infrastructure or in GitHub repository secrets. Refer to them by
  name only; never paste values into issues, PRs, prompts or logs.
- The `naileditkitchen-deploy` agent runs the stack locally, prepares promotion PRs and does
  read-only rollout checks ([`release-promote`](../.github/skills/release-promote/SKILL.md)).

## At a glance

| Task | Where |
| --- | --- |
| Run and test locally | [README](../README.md#run--test-locally-docker), [new dev setup](new-dev-setup.md) |
| Chart values, install/upgrade ordering, recovery | [Deployment](deployment.md) |
| Release, first onboarding, promotion | [Releases](releases.md), infrastructure [release runbook](https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/docs/08-naileditkitchen-release-runbook.md) |
| Publish reviewed recipes | [Recipe sync](deployment.md#recipe-sync) (no app release needed) |
| Pause or resume submissions | [Below](#pause-or-resume-submissions), [recipe submissions](submissions.md) |
| Roll back | [Below](#rollback) |
| Backups and isolated restore | [Below](#backups-and-restore) |
| Credentials and approvals | [Below](#credentials-and-approvals) |
| Common failures | [Below](#troubleshooting) |

## Migrations, seed and recipe content

Each install or upgrade runs a new `naileditkitchen-migrate-<revision>` Job (no Helm hooks). It
upgrades the schema to the image's Alembic head and inserts missing recipes; new API pods wait for
it while old pods keep serving ([ordering](deployment.md#install-and-upgrade-ordering)). Merged
recipes then reach Postgres within about five minutes through the `naileditkitchen-sync` CronJob,
which applies the newest verified `recipes-*` bundle release. Removing a recipe file never deletes
a row, and content rollback is a revert on `main`.

Do not edit or delete ConfigMap `naileditkitchen-lifecycle`, write completion markers by hand or
broaden lifecycle permissions. Never run `alembic downgrade base` against real data.

## Pause or resume submissions

**The server-side switch is the only control.** `submissions.enabled` in the HelmRelease values
sets `SUBMISSIONS_ENABLED`. The API and chart both default it on; submissions still stay
unavailable until Turnstile and the GitHub App publisher are configured. Hiding
or changing the form in the web app is a courtesy only: the API accepts or refuses requests on
its own. Browsing, search, health and readiness work with the switch in either position.

**Emergency disable**

1. Open a k3s-infrastructure PR setting `submissions.enabled: false`; a CODEOWNER merges it. Wait
   for Flux and for every API pod to be replaced. Old pods may accept requests until replaced,
   and requests already past the switch may finish.
2. Verify from outside the cluster:
   - `GET /api/submissions/availability` returns `"enabled": false`.
   - `POST /api/submissions` returns HTTP 503 with code `submissions_disabled`.
   - Browsing and `/api/readyz` still succeed.
3. Close any bad recipe PR without merging. Delete its `recipe/<slug>` branch only after
   confirming no publisher request is in flight ([publisher behavior](github-app.md#behavior)).

**Re-enable** only when the cause is fixed and every gate holds:

- The GitHub App's recipe-PR permissions are still granted (verified 2026-12-09,
  [permission gate](github-app.md#beta-permission-gate)).
- `githubApp.enabled: true`, and Secret `naileditkitchen-github-app` exists.
- `submissions.turnstile.siteKey` is set, and Secret `naileditkitchen-turnstile` exists.
- `submissions.trustedProxyCidrs` is limited to the ingress networks.
- Edge read-rate controls are in place ([read abuse](backend.md#approximate-views-and-read-abuse)).

Then set `submissions.enabled: true` (or remove the override) through a reviewed PR. Confirm that availability returns
`"enabled": true` with a site key. Missing Turnstile or publisher configuration keeps submissions
unavailable. The request limit (32 KiB) and recipe limit (20,000 characters) are fixed in code.
Rate limits (`submissions.rateLimit.*`) apply per API process, so keep one API replica and one
worker in beta.

## Rollback

Roll back by opening a reviewed revert of the promotion PR in k3s-infrastructure, which pins the
previous chart version ([procedure](releases.md#rollback)). Automated promotion refuses downgrades.
A rollback does not undo migrations. Keep each migration compatible with the previous release, or
recover from a backup.

## Backups and restore

CronJob `naileditkitchen-backup` writes a verified custom-format `pg_dump` nightly (03:30 cluster
time by default) to the `ssd-nfs` PVC `naileditkitchen-db-backups`. It keeps 14 days of dumps
([details](deployment.md#backups)). The backup PVC needs an immediately-binding StorageClass, or
set `backup.storage.existingClaim`.

Backup alerting, retention proof and the isolated restore drill live in k3s-infrastructure's
[database recovery runbook](https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/docs/08-naileditkitchen-database-recovery.md).
Restore only into an empty, isolated database, never over production. The beta does not launch
until a restore has been verified.

## Credentials and approvals

A human owner handles each of these; agents only report their state.

| Item | Purpose | Owner action |
| --- | --- | --- |
| GitHub App `naileditkitchen-bot` | Opens one recipe PR per submission | Contents and Pull requests write verified 2026-12-09; Issues write is extra and accepted for now ([GitHub App](github-app.md)) |
| Secrets `naileditkitchen-github-app`, `naileditkitchen-turnstile` | Runtime App key and Turnstile secret | Keep in SOPS in k3s-infrastructure; never commit |
| Actions secret `INFRA_PR_TOKEN` | Opens promotion PRs | Verify scope and expiry at launch and each renewal. Keep a dated reminder at least two weeks before expiry ([renewal](releases.md#infra_pr_token-renewal)) |
| Repository variable `NIK_HELMRELEASE_PATH` | Promotion target | Set after the onboarding HelmRelease merges ([first onboarding](releases.md#first-onboarding)) |
| Interaction limit and repository settings | Keep the repository collaborator-only | [Repository settings](repo-settings.md) |

An expired `INFRA_PR_TOKEN` blocks promotion but not publication. Releases then report
"published but NOT promoted".

## Troubleshooting

**Locally:** check `docker compose logs api db`. Typical causes are a port in use, an invalid
`.env` or a migration/seed failure. `/api/healthz` checks only the process. `/api/readyz` returns
503 when the database is unavailable.

**In the cluster:** ask the `naileditkitchen-deploy` agent for read-only checks, or run them with
read-only access:

| Symptom | First checks |
| --- | --- |
| Site unreachable or Cloudflare error | Tunnel health in k3s-infrastructure, Ingress `naileditkitchen`, whether `/` and `/api/healthz` respond |
| `/api/readyz` returns 503 | Cluster `naileditkitchen-db` status, Secret `naileditkitchen-db-app`, `naileditkitchen-api` logs |
| API pods stuck in `Init` or new version not serving | Latest `naileditkitchen-migrate-<revision>` Job logs, `wait-for-schema` init-container logs ([recovery](deployment.md#recovery)) |
| New recipes not appearing | Newest `recipes-*` release exists, `naileditkitchen-sync` Job logs, egress to GitHub ([recipe sync](deployment.md#recipe-sync)) |
| Submissions refused unexpectedly | `GET /api/submissions/availability`, then API logs (configuration errors are logged without values) |
| Backup stale | `naileditkitchen-backup` Job history, PVC `naileditkitchen-db-backups`, backup alerts |

Fix causes through a reviewed change in the right repository, not by editing the cluster.
