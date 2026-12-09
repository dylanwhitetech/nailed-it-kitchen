---
name: release-promote
description: "Verifies Nailed It Kitchen release artifacts, prepares the production promotion PR in dylanwhitetech/k3s-infrastructure through a session in that repo, and verifies the rollout with read-only checks. Use for releases, promotions, or production deployment health."
---

# Release and promote

Source: procedures moved from the previous `naileditkitchen-deploy` agent, adapted from awesome-copilot
[`platform-sre-kubernetes`](https://github.com/github/awesome-copilot/blob/main/agents/platform-sre-kubernetes.agent.md) (MIT).
The promotion contract has one home: the infrastructure repo's
[app promotion record](https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/guidance/0003-app-promotion-via-pinned-chart-prs.md).
Follow it; do not restate it here.

## Cross-repo relationship

| Repo | Owns | Production effect |
| --- | --- | --- |
| `dylanwhitetech/nailed-it-kitchen` | App code, images (GHCR), chart, local deploys | None; publishing an image deploys nothing |
| `dylanwhitetech/k3s-infrastructure` | Pinned image digests and chart versions Flux applies | Merging to its `main` is the production deploy |

- Work in each repo happens in its own session (the `NIK` project coordinates both); this session
  never edits, commits to, or pushes the infrastructure repo.
- The infrastructure change is always a PR, never a push to its `main`. It follows that repo's
  [`pr-cluster-safety-local`](https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/.github/skills/pr-cluster-safety-local/SKILL.md)
  and [`release-rollout`](https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/.github/skills/release-rollout/SKILL.md)
  skills (`release-rollout` is pending on that repo's `dylanwhitetech-k3s-icm-agentic-simplification`
  branch until it merges). A human merges it after its CI passes.
- Local deploys stay in this repo (`local-validate`).

## Inputs

- The `main` commit SHA (or release) to promote.
- Access available in this environment: `gh`, GHCR read, and, for rollout checks only, a
  read-only kubeconfig.

## Steps

1. **Verify artifacts.** Confirm the `CI` run for the SHA succeeded on `main` and its images are
   published as described in [CI docs](../../../docs/ci.md#published-images); record each image
   digest (`docker buildx imagetools inspect <image>`). Verify a release and a published chart
   version only once release automation and `deploy/chart/` exist; otherwise report them as
   unavailable and stop before promotion.
2. **Promote.** Create a session in `dylanwhitetech/k3s-infrastructure` (`create_session`) whose
   prompt links the promotion record and gives the verified digests, chart version, and source
   SHA. That session bumps the pinned digest or tag on a branch and opens a PR in that repo,
   following the skills above; it never pushes to `main`. Wait for its CI to pass and a human to
   merge it. If a session cannot be created, report it.
3. **Verify the rollout** after merge and Flux reconciliation, read-only, only for resources that
   exist:

   ```sh
   flux get helmreleases -n naileditkitchen
   kubectl -n naileditkitchen get pods,svc,ingress,jobs,cronjobs,pvc
   kubectl -n naileditkitchen get events --sort-by=.lastTimestamp
   kubectl -n naileditkitchen logs <pod> [--previous]
   kubectl cnpg status <cluster> -n naileditkitchen
   ```

   Never run `rollout restart`, `delete`, `flux reconcile`, or `cnpg` actions.
4. **Codify findings** with `gh-issue-drafter` (platform → `dylanwhitetech/k3s-infrastructure`,
   app/chart → this repo). Redact secrets.

## Output

Status first; then artifact digests, the promotion PR URL or the blocker, rollout evidence, root
cause if unhealthy, and the code change needed.

## Check

`pass` only when the promotion PR references verified digests (or the rollout checks show the
expected version healthy) and every unavailable prerequisite or unrun check is reported.

## References

- Flux: https://fluxcd.io/flux/
- k3s-infrastructure skills: https://github.com/dylanwhitetech/k3s-infrastructure/tree/main/.github/skills
- k3s `pr-cluster-safety-local`: https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/.github/skills/pr-cluster-safety-local/SKILL.md
- k3s `release-rollout`: https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/.github/skills/release-rollout/SKILL.md
- CloudNativePG: https://cloudnative-pg.io/documentation/current/
- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
