# 0024: Conventional PR titles drive releases

## Status
Accepted

## Context
release-please ([0018](0018-release-please-and-trusted-promotion.md)) versions `main` from
Conventional Commits. The repository squash-merges with the PR title as the commit title, but PR
titles used the branch form `<type>/<issue>-<description>`, which is not a Conventional Commit.
The rule that a human merger retypes a Conventional squash message was missed on every beta
feature merge, so release-please parsed none of them and published nothing. The `Add recipe:
<slug>` titles from the app's recipe PRs had the same problem. A rule that must be remembered at
merge time failed. The default merge path has to be correct on its own.

## Decision
- PR titles are Conventional Commit headers: `type(scope)!: description`, with types `feat`,
  `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` and `revert`. The
  default squash title is then the release-please commit. Mergers keep it.
- `feat`, `fix`, `perf`, `revert` and any breaking change (`!`) cut a release. Other types do
  not.
- Branch names keep `<type>/<issue-number>-<description>` (types `feat|fix|cicd|chore`). The
  issue is linked from the PR body with `Closes #N`, not from the title.
- The `PR title` workflow runs `scripts/check_pr_title.py` on every PR open, edit and push. The
  ruleset does not require it, because release-please PRs opened with the workflow token get no
  `pull_request` runs.
- The app's recipe PRs are titled `chore(recipes): add <slug>`. Under
  [0023](0023-recipe-sync-without-release.md), reviewed recipes reach production through
  `recipes-*` bundle releases, so recipe content does not cut an app release. This supersedes the
  `Add recipe: <slug>` title in [0016](0016-idempotent-recipe-pr-publisher.md). It is an owner
  decision: if recipe merges should release the app, use `feat(recipes): add <slug>` instead.

## Consequences
- Every squash merge with the default title is visible to release-please. Commits already on
  `main` with slash-form titles stay unparsed. The first release starts from the first
  Conventional merge after the bootstrap commit.
- Contributors lose the issue number in the title. The branch name and `Closes #N` still link the
  issue.
- A title can still be wrong if a merger overrides it at merge time. The check covers only the PR
  title.

## References
- [Releases and promotion](../docs/releases.md#versions), [`scripts/check_pr_title.py`](../scripts/check_pr_title.py), [`.github/workflows/pr-title.yml`](../.github/workflows/pr-title.yml)
- [`gh-pr-drafter` skill](../.github/skills/gh-pr-drafter/SKILL.md)
- Issue [#120](https://github.com/dylanwhitetech/nailed-it-kitchen/issues/120); Release runs
  [48234876848](https://github.com/dylanwhitetech/nailed-it-kitchen/actions/runs/48234876848) and
  [48241700203](https://github.com/dylanwhitetech/nailed-it-kitchen/actions/runs/48241700203)
- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- [release-please: how should I write my commits?](https://github.com/googleapis/release-please#how-should-i-write-my-commits)
- [GitHub Docs: configuring commit squashing](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests)
