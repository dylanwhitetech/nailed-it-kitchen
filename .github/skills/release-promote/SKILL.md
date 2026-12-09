---
name: release-promote
description: "Verifies Nailed It Kitchen releases, GitOps promotion PRs in dylanwhitetech/k3s-infrastructure, and production rollouts with read-only checks. Use for releases, promotions, or production deployment health."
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
| `dylanwhitetech/nailed-it-kitchen` | App code, released images and chart, local deploys | None; publishing a release deploys nothing |
| `dylanwhitetech/k3s-infrastructure` | The exact chart version pin under `kubernetes/apps/naileditkitchen/` that Flux applies | Merging to its `main` is the production deploy |

- A promotion PR changes only that chart version pin, never an image digest or tag; the chart
  release selects the images. So this repo releases both the images and the chart first.
- First onboarding is a separate reviewed infrastructure change, not an automated promotion.
  Check the live prerequisites in [the release runbook](../../../docs/releases.md#first-onboarding).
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

1. **Verify artifacts.** Follow the [release runbook](../../../docs/releases.md): confirm the
   reviewed release, its source SHA and successful `main` CI run, both published multi-arch image
   indexes, and the published chart pinning those digests. Report any missing prerequisite and
   stop before promotion. Never publish, tag, release, or merge yourself.
2. **Verify promotion.** Check the `Release` run and the PR it opened; report missing
   prerequisites or use only the runbook's documented retry when authorized. For first onboarding,
   use a separate session in `dylanwhitetech/k3s-infrastructure` with the verified chart version,
   source SHA, image digests and promotion record. A human merges after CI passes.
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

`pass` only when the promotion PR changes only the exact chart version pin (or adds the first
HelmRelease) for a published chart whose image digests were verified (or the rollout checks show the
expected version healthy) and every unavailable prerequisite or unrun check is reported.

## References

- Flux: https://fluxcd.io/flux/
- k3s-infrastructure skills: https://github.com/dylanwhitetech/k3s-infrastructure/tree/main/.github/skills
- k3s `pr-cluster-safety-local`: https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/.github/skills/pr-cluster-safety-local/SKILL.md
- k3s `release-rollout`: https://github.com/dylanwhitetech/k3s-infrastructure/blob/main/.github/skills/release-rollout/SKILL.md
- CloudNativePG: https://cloudnative-pg.io/documentation/current/
- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
