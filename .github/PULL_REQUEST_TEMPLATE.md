## Summary

<!-- PR title: a Conventional Commit header, e.g. `feat: add recipe search`. It becomes the squash
commit that release-please reads; `feat`, `fix`, `perf`, `revert` or `!` cut a release
(guidance/0024-conventional-pr-titles.md). Keep the default squash title when merging. -->
<!-- Lead with the outcome in one or two lines (Minto: answer first), then key points. -->

- 

## Linked issue

- Closes #

## What changed

- 

## Validation

- [ ] Tested locally with Docker (README "Run & test locally (Docker)")
- [ ] `local-validate` skill checks passed for the changed paths
- [ ] Backend: `ruff check` + `pytest` (when backend changed)
- [ ] Frontend: `npm run lint` + `npm test` + `npm run build` (when frontend changed)
- [ ] Recipes: schema validation passed (when `recipes/` changed)
- [ ] `helm lint deploy/chart/naileditkitchen` (when chart changed)

## Deployment and ops impact

- [ ] No deployment impact
- [ ] Backend image impact
- [ ] Frontend image impact
- [ ] Database migration
- [ ] Helm chart / Flux handoff impact (k3s-infrastructure)
- [ ] Manual step needed (linked a "codify" issue)

## Guidance

- [ ] No lasting decision changed
- [ ] Added or updated a `guidance/` record for a changed architecture, stack, deployment, or constraint decision

## AI customization checklist

- [ ] Not applicable
- [ ] I updated the `AGENTS.md` routing table and README roster as needed, and `python scripts/check_agentic_structure.py` passes
- [ ] I checked `github/awesome-copilot` for prior art before adding a new skill or agent
- [ ] I noted the upstream `Source:` and the official GitHub docs used for any new agent or skill

## Screenshots or notes

- 
