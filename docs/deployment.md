# Deployment (Helm chart)

The `naileditkitchen` Helm chart in [`deploy/chart/naileditkitchen`](../deploy/chart/naileditkitchen)
deploys the API, web app, ingress, a CloudNativePG PostgreSQL cluster, the migration/seed Job and
the nightly backup CronJob. Production releases are installed by Flux from
`dylanwhitetech/k3s-infrastructure`; this page documents the chart contract, ordering, recovery
and the local smoke test. [`values.yaml`](../deploy/chart/naileditkitchen/values.yaml) documents
every value.

## Prerequisites

- Kubernetes with ingress-nginx and the CloudNativePG operator and CRDs (`postgresql.cnpg.io/v1`).
  CI uses CloudNativePG chart 0.29.2 (operator 1.30.2).
- The release namespace exists; the chart does not create it.
- A StorageClass for the database volume (`database.storage.storageClass`, default `local-path`).
- For the backup PVC created by the chart (`backup.storage.storageClass`, default `ssd-nfs`), a
  StorageClass that binds immediately. Helm `--wait` and Flux wait for chart PVCs to bind, so a
  `WaitForFirstConsumer` class blocks the release until the first backup runs. Otherwise supply
  `backup.storage.existingClaim`.
- Optional existing Secrets, referenced by name and never stored in values:

| Secret | Keys | Used when |
| --- | --- | --- |
| `submissions.turnstile.existingSecret` (default `naileditkitchen-turnstile`) | `submissions.turnstile.secretKey` (default `secret-key`) | Always referenced as optional; required before enabling submissions |
| `githubApp.existingSecret` (default `naileditkitchen-github-app`) | `app-id`, `installation-id`, `private-key` | `githubApp.enabled=true` |

CloudNativePG generates the database credentials in Secret `<release>-db-app`; the chart reads
`password` from it. No database password is set in values.

## Names and images

With release name `naileditkitchen`, resources are named `naileditkitchen-*`: Deployments and
Services `-api` (port 8000) and `-web` (port 8080), Cluster `-db` (services `-db-rw`), Job
`-migrate-<revision>`, CronJobs `-backup` and `-sync` and PVC `-db-backups`. Every resource carries
`app.kubernetes.io/name`, `app.kubernetes.io/instance` and `app.kubernetes.io/component`.

Images come from `api.image` and `web.image` (`repository`, `tag`, `digest`). A digest renders
`repository@digest`; otherwise `repository:tag`, with an empty tag defaulting to the chart
`appVersion`. The committed chart has `appVersion: unreleased`, so it renders only after a release
sets the appVersion or tags; `latest` is rejected. The migration Job uses the API image. The
`Chart.yaml` `version` line carries the release-please marker.

## Install and upgrade ordering

The chart uses no Helm hooks. A pre-install hook cannot wait for the Cluster created by the same
release, and a post-install hook would deadlock with API pods that wait for the schema. Instead,
every install and upgrade applies these ordinary resources together:

1. CloudNativePG creates the Cluster and its `-db-app` Secret.
2. Job `<release>-migrate-<revision>` waits up to `migration.databaseWaitSeconds` for PostgreSQL,
   then runs Alembic `upgrade head` and the recipe seed under a PostgreSQL advisory lock. If the
   database schema is newer than the image (a rollback), it leaves the schema and recipes untouched.
   With `recipeSync.enabled` (the default) the Job sets `RECIPE_SEED_EXISTING=keep`, so it only
   inserts missing recipes and never replaces content the [recipe sync](#recipe-sync) published.
3. Each new API pod's `wait-for-schema` init container waits up to `api.schemaWaitSeconds` for
   both a compatible schema and this installation and revision's completion marker. The Job
   writes the marker only after successful migration and seeding, or after intentionally skipping
   them for a newer schema. The init container also checks that the current revision's Kubernetes
   Job has completed, so a Helm rollback cannot reuse an old marker before its recreated Job
   completes. Older pods can restart from their marker when a newer revision is being rolled out.
   The API rolls with `maxUnavailable: 0`, so old pods keep serving until new ones are ready on
   `/api/readyz`.

Helm `--wait --wait-for-jobs` (and Flux's default health checks) therefore succeed only after the database,
the migration Job and the new pods are ready. Jobs are immutable, so each revision has a new Job
and Helm deletes the previous revision's Job. The chart's `<release>-lifecycle` ConfigMap holds
the installation identity used to distinguish markers after uninstall and reinstall. Helm must be
able to read this ConfigMap during upgrades; do not delete or change it while a release is active.
Only the init container receives a projected service-account token, with permission to read the
API Deployment and current revision's migration Job. It fails closed if either check is unavailable.

## Recovery

- **Migration Job failed or timed out:** read `kubectl logs job/<release>-migrate-<revision>`.
  New API pods stay in `Init` and old pods keep serving. Fix the cause and apply a new revision
  (for example a Flux reconcile or `helm upgrade`); the next revision creates a new Job.
- **API pod stuck in `Init`:** the init container fails after `api.schemaWaitSeconds` and is
  retried; check the migration Job and its access to the Kubernetes API first.
- **Rollback to an older image:** when the schema is newer, the Job skips migration and seeding
  and records completion; the older API starts if its code is compatible with the newer schema.
  Schema downgrades are a deliberate manual recovery with a tested backup (see the
  [backend guide](backend.md)).
- **Uninstall:** the Cluster and the backup PVC have `helm.sh/resource-policy: keep`, so
  uninstalling never deletes the database or backups. Delete them deliberately.

## Backups

CronJob `<release>-backup` (`backup.schedule`, default `30 3 * * *`, `concurrencyPolicy: Forbid`)
runs `pg_dump --format=custom` with the PostgreSQL operand image into the backup PVC as
`naileditkitchen-<UTC yyyymmddThhmmssZ>.dump`. It first deletes stale `.partial` files (older than
an hour) left by interrupted runs, so they cannot fill the volume and block later backups. It then
writes `.partial`, verifies the file with `pg_restore --list`, renames it and logs
`wrote /backups/<file>`. Only after a successful, verified dump does it delete completed dumps
older than `backup.retentionDays` (default 14, `find -mtime`). Failed Jobs are kept (`backup.failedJobsHistoryLimit`) for inspection; backup
freshness alerting and the restore runbook live in `dylanwhitetech/k3s-infrastructure`. A Job
created manually from the CronJob does not update the CronJob's last successful time.

Restore a dump into an empty database with `pg_restore --clean --if-exists --no-owner
--dbname=<target> <file>`; always rehearse against a disposable database first.

## Recipe sync

Reviewed recipes go live without an app release, as versioned recipe bundles.

**Publish.** After CI passes on a push to `main`, the trusted
[`Recipe bundle`](../.github/workflows/recipes.yml) workflow builds `recipes-bundle.json` with
`python -m recipes.bundle build`. The build validates every `recipes/*.yaml` file and records the
source commit and a `content_sha256` of the recipes. If the content differs from the newest bundle,
the workflow publishes a GitHub Release tagged `recipes-<UTC yyyymmddHHMMSS>-<short commit>` (not
marked Latest) with that one asset. It skips when nothing changed or when `main` has already moved
on, because the newer commit's run publishes it. Run it from the Actions tab on `main` to
republish manually.

**Sync.** CronJob `<release>-sync` (`recipeSync.schedule`, default every 5 minutes,
`concurrencyPolicy: Forbid`) runs `python -m backend.app.manage sync-recipes` with the API image:

1. It lists the public `recipeSync.repository`'s releases (one unauthenticated API request; 12 an
   hour at the default schedule, the limit is 60) and picks the highest non-draft `recipes-*` tag.
2. It downloads that release's `recipes-bundle.json`, size-limited, and requires its SHA-256 to
   equal the asset digest GitHub reports. It then checks the bundle's format and tag, revalidates
   every recipe with the image's schema, rejects duplicate slugs and recomputes `content_sha256`.
   Any failure fails the Job and writes nothing.
3. It takes the lifecycle advisory lock without waiting; if a migration/seed Job holds it, the run
   exits successfully and the next run retries.
4. It writes only when the database is at this image's schema head. During a release (schema
   behind) or after a rollback (schema newer) it logs a warning and skips.
5. It upserts every recipe by slug in one transaction and logs the bundle tag and source commit.

Removing a file or changing a slug does not delete a row, as with the release seed. A recipe that
needs a newer schema than the running image fails the sync until that release is promoted. To roll
recipe content back, revert the recipe change on `main` so a new bundle is published; do not
delete bundle releases by hand. The pods need egress to `api.github.com`, `github.com` and
`release-assets.githubusercontent.com` (where asset downloads redirect). Failed Jobs are kept
(`recipeSync.failedJobsHistoryLimit`); read `kubectl logs job/<name>`. Trigger a run with
`kubectl create job --from=cronjob/<release>-sync <name>` through your normal access process.
Set `recipeSync.suspend=true` to pause scheduled sync runs without changing release seeding.
Set `recipeSync.enabled=false` to publish recipes only through releases again; the migration Job
then updates existing recipes from the image.

Trust rests on the repository: only accounts with write access can create releases, the workflow
publishes only reviewed `main` content that passed CI, and the sync revalidates everything. The
sync does not verify who created a release, so a maintainer could hand-publish a `recipes-*`
release; never do so outside the workflow.

Compose does not run the sync. Locally, `docker compose run --rm api python -m backend.app.manage
sync-recipes` with `RECIPE_SYNC_REPOSITORY` set applies that repository's newest published bundle
to the local database.

## Monitoring

`monitoring.serviceMonitor.enabled` (default `true`) renders a ServiceMonitor for
`/api/metrics` only when the `monitoring.coreos.com/v1` API is available. Add
`monitoring.serviceMonitor.labels` if your Prometheus selects ServiceMonitors by label.

## Smoke test

[`deploy/chart/smoke-test.sh`](../deploy/chart/smoke-test.sh) runs in CI (`Helm chart
applicability` job, see [CI](ci.md)) against a disposable kind cluster with CloudNativePG. It
installs the chart, checks the Cluster, the completed migration Job, the web page, `/api/readyz`
and the seeded recipe count, upgrades to a second image tag (new Job, old Job removed, rollout),
then runs a backup Job and checks its output. Finally it holds the migration lock while rolling
back and verifies that the new API pod stays in initialization and the old pod remains ready
until the rollback Job can finish. To run it locally against a disposable cluster with the images
loaded, always target an explicit context and never a shared cluster:

```bash
KUBE_CONTEXT=kind-nik-chart API_REPOSITORY=naileditkitchen-api WEB_REPOSITORY=naileditkitchen-web \
  FIRST_TAG=smoke-1 SECOND_TAG=smoke-2 bash deploy/chart/smoke-test.sh
```

The script creates namespace `naileditkitchen-smoke` and fails if it already exists; delete the
namespace between runs.
