# 0023: Recipe publishing through versioned bundles, without an app release

## Status
Accepted

## Context
Reviewed recipes reached PostgreSQL only through the release seed in
[0020](0020-hookless-chart-lifecycle-and-backups.md): merge, release PR, chart publication,
promotion PR and Flux rollout. Recipe content is data, already validated by CI and reviewed by a
CODEOWNER before it merges, so a full app release for each recipe adds delay and human steps
without adding review. The owner asked for one strategy, shipped with the submission flow, that
publishes recipes without re-releasing the app. Each published state must be identifiable,
verifiable and repeatable, rather than whatever a branch happens to contain when a job runs.

## Decision
- After CI passes on a push to `main`, the trusted `Recipe bundle` workflow validates every
  `recipes/*.yaml` file and builds one deterministic `recipes-bundle.json`
  (`python -m recipes.bundle`). It records the source commit and a `content_sha256` of the
  recipes. When that hash differs from the newest bundle, it publishes a GitHub Release tagged
  `recipes-<UTC yyyymmddHHMMSS>-<short commit>` with the bundle as its only asset, not marked
  Latest. It publishes only when the commit is still the tip of `main`.
- The chart runs CronJob `<release>-sync` (`recipeSync`, enabled by default, every 5 minutes)
  with the deployed API image. It selects the highest `recipes-*` release, downloads its asset,
  requires the asset's SHA-256 to match GitHub's reported digest, and requires the bundle to match
  its tag. It revalidates every recipe with the image's schema, rejects duplicate slugs and
  recomputes the content hash. It needs no credentials.
- The sync upserts all recipes by slug in one transaction, only when the database is at the image's
  schema head, and never waits for the lifecycle advisory lock. Any verification failure, a
  migration, a rollback or a newer-schema recipe causes a skip or a visible failure, never a
  partial or mismatched write.
- With the sync enabled, the release migration/seed Job inserts only missing recipes
  (`RECIPE_SEED_EXISTING=keep`), so a release or rollback cannot revert newer reviewed content.
- Removal stays manual: a deleted file or changed slug does not delete a row, as in 0020. Content
  rollback is a revert on `main`, which publishes a new bundle.

## Consequences
- Merged recipes appear within minutes; releases are only for code, schema and chart changes.
- Every production recipe state is a named, immutable-by-convention release with its source
  commit, and the sync logs which bundle it applied.
- Production depends on egress to `api.github.com`, `github.com` and
  `release-assets.githubusercontent.com`, and on GitHub's unauthenticated rate limit (one API
  request per run).
- Trust rests on repository write access and the reviewed workflow. The sync does not verify who
  created a release, so maintainers must not hand-publish `recipes-*` releases; artifact
  attestation could close this gap later.
- Production content can be newer than the recipes inside the running image. A recipe needing a
  new schema waits for that release, and the sync fails visibly until then.
- Setting `recipeSync.enabled=false` restores release-only publishing.

## References
- [Deployment guide: recipe sync](../docs/deployment.md#recipe-sync)
- [Recipe bundle workflow](../.github/workflows/recipes.yml)
- [0020: Hookless chart lifecycle and verified pg_dump backups](0020-hookless-chart-lifecycle-and-backups.md)
- [0011: Direct beta recipe PRs](0011-direct-beta-recipe-prs.md)
- [Issue #39](https://github.com/dylanwhitetech/nailed-it-kitchen/issues/39)
- [GitHub REST API: releases and asset digests](https://docs.github.com/en/rest/releases/releases)
- [GitHub REST API rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)
