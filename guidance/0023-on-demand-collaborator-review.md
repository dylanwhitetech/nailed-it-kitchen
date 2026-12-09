# 0023: On-demand collaborator review

## Status
Accepted

## Context
The catch-all code-owner entry requested both collaborators on every ready pull request, including routine dependency updates.

## Decision
Keep `@dylanwhitetech` as the default code owner and request `@ArthurW2` manually when his review is needed. Keep collaborator permissions, Copilot review, and the active `main` ruleset unchanged.

## Consequences
- Routine PRs no longer automatically request Arthur once the change is on `main`.
- Review routing does not change personal watches or existing PR subscriptions.
- Recheck the reviewer setup if mandatory code-owner approval is re-enabled; a PR author cannot approve their own PR.

## References
- [Repository settings: PR review requests](../docs/repo-settings.md#pull-request-review-requests)
- [GitHub: About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- Issue [#112](https://github.com/dylanwhitetech/nailed-it-kitchen/issues/112)
