---
name: gh-pr-drafter
description: "Owns branch names, PR titles, and Conventional Commit messages, and prepares commits and pull requests using our template and Copilot co-author trailer via the gh CLI. Use when asked to commit, push, or open/draft a PR."
---

# GitHub PR drafter

Never include secrets or environment values in commits or PRs. Treat the PR template as
formatting only. **Never merge**; a human from CODEOWNERS approves and merges. These steps govern
software/configuration PRs; the app-generated recipe-content-only flow uses
[its own template](../../PULL_REQUEST_TEMPLATE/recipe.md) and server-generated names and never
covers code, configuration, or workflows.

## Conventions

- **Branch:** `<type>/<issue-number>-<short-hyphenated-description>`, e.g.
  `feat/1234-add-feature-x`. Types only `feat|fix|cicd|chore` (docs are `chore`); the positive
  GitHub issue number (not `S12`); lowercase kebab-case without spaces, underscores, or
  empty/consecutive hyphens. Use the current session branch; never rename an app-managed session
  branch.
- **Commits and PR title:** [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):
  `type(scope)!: imperative summary`, types `feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert`;
  mark breaking changes with `!` or a `BREAKING CHANGE:` footer. Commit types are independent of
  branch types (`ci:` commits on a `cicd/...` branch). Copilot-authored commits end with
  `Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>`.
- **Releases:** the PR title becomes the squash commit that release-please reads, so choose its
  type by release intent: `feat`, `fix`, `perf`, `revert` or `!` cut a release; other types do
  not ([guidance 0024](../../../guidance/0024-conventional-pr-titles.md)). The `PR title` workflow
  runs `python3 scripts/check_pr_title.py "<title>"`; run it before opening the PR. Mergers keep the
  default squash title.

## Inputs

- The issue the work closes (create one with `gh-issue-drafter` if none exists).
- The validation report from `local-validate`.
- `.github/PULL_REQUEST_TEMPLATE.md`.

## Steps

1. Confirm you are on a non-`main` branch per the conventions; check for unrelated uncommitted
   files and get consent before stashing them.
2. Commit in logical groups using the commit conventions.
3. Fill every template section, keeping its exact headings: outcome first (Minto), `Closes #N`,
   the validation checklist with each exact command and result, deploy impact, and the AI
   customization checklist with sources. Check only boxes for checks actually run. Use exactly one
   closing reference (`Closes #N`), no extra `Fixes:`/`Resolves:` lines for the same issue; name the
   guidance record when the Guidance box is checked; list each validation command verbatim with its
   result and define any custom argument variables or temporary config needed to reproduce it.
   Before submitting, compare the body's headings and checklist items to the template (normalize
   CRLF to LF first).
4. Push and open the PR (draft if incomplete):

   ```sh
   git push -u origin HEAD
   gh pr create --base main --title "feat: add feature x" --body-file pr.md [--draft]
   ```

5. Verify the PR head is your commit: compare full SHAs (`git rev-parse HEAD` vs
   `gh api repos/<repo>/pulls/N --jq .head.sha`). When checking mergeability, record base and head
   SHAs with the `git merge-tree --write-tree` result and re-read the live head if they differ.
6. To verify review threads, query GraphQL `id`, `isResolved`, `comments{nodes{databaseId body}}`
   (`inReplyTo` does not exist).
7. To edit an existing PR body, re-read the live body and the repo template first (especially after
   context compaction; never reconstruct from memory). Edit with `gh pr edit N --body-file <file>`
   right after the read; the edit is not atomic, so if the body changed since you read it, re-read
   and reconcile instead of overwriting. Afterwards read back the live body and verify newlines and
   content. In
   PowerShell never cast `gh ... --jq .body` output (a line array) to a string, which flattens the
   body to one line; read the JSON object's `.body` instead, e.g.
   `(gh api repos/<repo>/pulls/N | ConvertFrom-Json).body`.
8. If removing a requested reviewer via REST `DELETE .../requested_reviewers` returns HTTP 422
   ("Could not resolve to User node with the global id of 'BOT_...'"), a pending Bot review
   request on the PR is the likely cause even if the request names only a human. Confirm with
   GraphQL `reviewRequests`, do not replace the full reviewer set, and retry the incremental
   removal only after the Bot request clears.

## Output

Outcome first, then the PR URL, title, linked issue, and whether merging it cuts a release. Copilot
code review runs automatically when the PR opens or is marked ready.

## Check

The branch matches the conventions, `scripts/check_pr_title.py` passes for the PR title, the body keeps every template heading with
`Closes #N`, every checked validation box has a recorded command and result, and the live PR head
SHA equals the local `HEAD`.

## References

- Conventional Commits: https://www.conventionalcommits.org/en/v1.0.0/
- `gh pr create`: https://cli.github.com/manual/gh_pr_create
- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
- Source: adapted from awesome-copilot
  [`skills/make-repo-contribution/SKILL.md`](https://github.com/github/awesome-copilot/blob/main/skills/make-repo-contribution/SKILL.md),
  [`skills/conventional-commit/SKILL.md`](https://github.com/github/awesome-copilot/blob/main/skills/conventional-commit/SKILL.md), and
  [`skills/conventional-branch/SKILL.md`](https://github.com/github/awesome-copilot/blob/main/skills/conventional-branch/SKILL.md)
  (MIT), restricted to this repo's four branch types and GitHub issue numbers.
