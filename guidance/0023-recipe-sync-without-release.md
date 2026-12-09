# 0023: Recipe sync from the reviewed branch without a release

## Status
Accepted

## Context
Reviewed recipes reached PostgreSQL only through the release seed in
[0020](0020-hookless-chart-lifecycle-and-backups.md): merge, release PR, chart publication,
promotion PR and Flux rollout. Recipe content is data, already validated by CI and reviewed by a
CODEOWNER before it merges, so a full app release for each recipe adds delay and human steps
without adding review. The owner asked for one strategy, shipped with the submission flow, that
publishes recipes without re-releasing the app.

## Decision
- The chart runs CronJob `<release>-sync` (`recipeSync`, enabled by default, every 5 minutes).
  It uses the deployed API image to run `python -m backend.app.manage sync-recipes`.
- Each run resolves the protected `main` branch of the public repository to one commit SHA and
  downloads only that commit's top-level `recipes/*.yaml` files, within count and size limits.
  It needs no credentials.
- The run validates every file with the image's recipe schema and upserts all of them by slug in
  one transaction. Any invalid file writes nothing; the next run retries.
- The sync writes only when the database is at the image's schema head, and never waits for the
  lifecycle advisory lock. A migration, a rollback or a newer-schema recipe therefore causes a skip
  or a failure, never a partial or mismatched write.
- With the sync enabled, the release migration/seed Job inserts only missing recipes
  (`RECIPE_SEED_EXISTING=keep`), so a release or rollback cannot revert newer reviewed content.
- Removal stays manual: a deleted file or changed slug does not delete a row, as in 0020.

## Consequences
- Merged recipes appear within minutes; releases are only for code, schema and chart changes.
- Production depends on egress to `api.github.com` and `raw.githubusercontent.com` and on
  GitHub's unauthenticated rate limit (two API requests per run).
- Production content can be newer than the recipes inside the running image; `main` is the
  source of truth. A recipe needing a new schema waits for that release, and the sync fails
  visibly until then.
- Setting `recipeSync.enabled=false` restores release-only publishing.

## References
- [Deployment guide: recipe sync](../docs/deployment.md#recipe-sync)
- [0020: Hookless chart lifecycle and verified pg_dump backups](0020-hookless-chart-lifecycle-and-backups.md)
- [0011: Direct beta recipe PRs](0011-direct-beta-recipe-prs.md)
- [Issue #39](https://github.com/dylanwhitetech/nailed-it-kitchen/issues/39)
- [GitHub REST API rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)
