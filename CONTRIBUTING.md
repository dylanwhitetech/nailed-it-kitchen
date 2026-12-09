# Contributing

This repository is public, but only collaborators open issues and software pull requests.
The public contributes recipes through the app's submission page, which opens one recipe-only pull
request per recipe using the [recipe review template](.github/PULL_REQUEST_TEMPLATE/recipe.md).
Those app-generated PRs have no issue and no `Closes #N`; the exception never covers code,
configuration or workflow changes. Submissions require configured publishing and verification.

1. Start from an issue whose prerequisites are complete. Read the README and relevant
   `guidance/` records before changing the agreed scope or stack.
2. Work on an issue-specific branch or an existing session-managed branch, not `main`.
   Follow the branch naming rules in the [`gh-pr-drafter` skill](.github/skills/gh-pr-drafter/SKILL.md);
   do not rename a session-managed branch.
3. Run the checks applicable to the change before pushing, using the
   [local Docker workflow](README.md#run--test-locally-docker). For documentation-only changes,
   run the available documentation checks and say which application checks were not run.
4. Open a pull request using the repository template and link the issue with `Closes #N`.
   A human CODEOWNER reviews and merges it; agents never merge.

Commits use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/),
for example `chore: document contributor workflow`. PR titles follow the separate
issue-prefixed convention in that skill. A human doing a squash merge must use a
Conventional Commit squash message, not the slash-form PR title.

Never commit credentials, private keys, tokens, or real `.env` values. Use the
documented local placeholders and test values instead.
