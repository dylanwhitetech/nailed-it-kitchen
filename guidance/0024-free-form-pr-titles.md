# 0024: Free-form PR titles; a feat or fix title cuts a release

## Status
Accepted

## Context
release-please ([0018](0018-release-please-and-trusted-promotion.md)) versions `main` from
Conventional Commits and ignores any commit it cannot parse. The repository squash-merges with
the PR title as the commit title. PR titles used the slash form `<type>/<issue>-<description>`, and
the rule that the merger retypes a Conventional squash message was missed on every beta merge.
release-please parsed nothing, and the first Release published nothing. Requiring every PR title
to follow a format, with a CI check, adds rules for contributors without making releases more
deliberate.

## Decision
- PR titles are free-form. No format is required or checked, and the merger keeps the default
  squash title.
- A merge cuts a release only when its squash title is a Conventional `feat:` or `fix:` header
  (or a breaking `!`). To ship, give the PR that should release such a title, or edit the squash
  title when merging. Other merges wait for the next release.
- release-please then opens its release-only PR, `chore(main): release X.Y.Z`. Merging that PR,
  with its title, creates the tag and GitHub Release.
- Branch names and commit messages keep their conventions in the
  [`gh-pr-drafter` skill](../.github/skills/gh-pr-drafter/SKILL.md).

## Consequences
- The changelog lists only merges with Conventional titles. Other merges still ship in the next
  release but are not listed.
- A `chore:` title with only a `Release-As:` footer does not release: release-please skips a
  release whose changelog would be empty.
- Recipe PRs keep `Add recipe: <slug>` ([0016](0016-idempotent-recipe-pr-publisher.md)) and do not
  cut releases; recipes ship through bundle releases ([0023](0023-recipe-sync-without-release.md)).

## References
- [Releases and promotion](../docs/releases.md#versions)
- Issue [#120](https://github.com/dylanwhitetech/nailed-it-kitchen/issues/120); Release run
  [48234876848](https://github.com/dylanwhitetech/nailed-it-kitchen/actions/runs/48234876848)
- [release-please: how should I write my commits?](https://github.com/googleapis/release-please#how-should-i-write-my-commits)
- [GitHub Docs: configuring commit squashing](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests)
