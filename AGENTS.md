# AGENTS.md

Nailed It Kitchen: a public recipe site (React/Vite web, FastAPI API, PostgreSQL on CloudNativePG,
Helm on k3s via GitOps). This file routes and records hard rules; link reusable workflows to skills.
Read only what the task needs.

## Layout

| Path | Holds |
| --- | --- |
| `frontend/`, `backend/`, `recipes/`, `compose.yaml` | App, API, reviewed recipes, local stack ([README](README.md)) |
| `docs/` | How-to docs for contributors and operators |
| `guidance/` | Why: one lasting decision per record ([index](guidance/README.md)) |
| `.github/agents/` | Specialist roles, behavior, boundaries, and tools |
| `.github/skills/` | Reusable workflows, with scripts and references as needed |
| `.github/instructions/` | Path-specific rules, loaded only for matching files |
| `scripts/check_agentic_structure.py` | CI checks required structure and reports advisory recommendations |
| `dylanwhitetech/k3s-infrastructure` (separate repo) | Input: published images and chart. Output: a promotion PR there; its merge deploys ([`release-promote`](.github/skills/release-promote/SKILL.md)) |

## Route by task

| Task | Agent | Skill or file |
| --- | --- | --- |
| Plan, implement, fix, document | `naileditkitchen-main` | `gh-issue-drafter`, `gh-pr-drafter` |
| Test or verify a change (separate session) | `naileditkitchen-test` | `local-validate` |
| Hand off, revise, or combine delegated work; offload noisy or unrelated work | `naileditkitchen-main` | `session-handoff` |
| Create or report as a child session | any | `kickoff-batch`, `child-report` |
| Import or remove recipes in bulk | any | `recipe-import` |
| Check PR, review-thread, CI or release status | any | `pr-status` |
| Run the stack locally for testing | `naileditkitchen-deploy` | `local-validate` |
| Release or promote to production | `naileditkitchen-deploy` | `release-promote` |
| Draft or update an issue | any | `gh-issue-drafter` |
| Commit, branch, open a PR | any | `gh-pr-drafter` |
| Change agents, skills, instructions, templates | any | `copilot-authoring` |
| Explain visually ("show me") | any | `visual-explanation` |
| An agent or skill was wrong or blocked | any | `field-notes` |
| New scope or lasting decision | any | [guidance/README.md](guidance/README.md) |
| Code review | built-in Copilot review | [code-review rules](.github/instructions/code-review.instructions.md) |

Agents live in `.github/agents/<name>.agent.md`; skills in `.github/skills/<name>/SKILL.md`.
Select `naileditkitchen-main` per session ([README](README.md#selecting-the-main-agent)).
Subagents get complete context and cannot delegate further.

## Hard rules

- **Issue first.** Every software or configuration change maps to a GitHub issue. Exception: the
  app-generated, recipe-content-only PR flow uses [its own review template](.github/PULL_REQUEST_TEMPLATE/recipe.md)
  and server-generated names without a synthetic submission issue. This does not apply to code,
  configuration, or workflow changes.
- **Never merge to `main`.** Enforced by [`.github/rulesets/main.json`](.github/rulesets/main.json)
  and [`.github/CODEOWNERS`](.github/CODEOWNERS); admins can bypass, agents must not.
- **No secrets, sensitive personal data, or private host details** anywhere in Git, issues, PRs,
  prompts, or logs. Secrets live in SOPS in `dylanwhitetech/k3s-infrastructure` or repo secrets.
- **Never mutate the cluster directly.** Production changes go through a GitOps PR in
  `dylanwhitetech/k3s-infrastructure`.
- **Codify every manual change** (cluster, Cloudflare, GitHub settings) as code or docs; if done by
  hand, open an issue (platform → `dylanwhitetech/k3s-infrastructure`, app/chart → this repo).
- **Guidance ships with the PR.** A change to a lasting decision updates `guidance/` in the same
  PR; supersede, never delete. Do not change the decided stack without an issue and a record.
- **Public repo, private contributions.** Only collaborators or the authorized app open issues and
  PRs; the public submits recipes through the app.
- **Validate before pushing** with `local-validate`; never claim an unrun check passed. CI
  ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) re-runs the checks on every PR.
- **Outcome first** in replies, plans, issues, and PRs (Minto: answer, key points, evidence, next).

## References

- Interpretable Context Methodology: https://arxiv.org/html/2603.16021v2
- AGENTS.md format: https://agents.md/
- Evaluating AGENTS.md: https://arxiv.org/html/2602.11988v3
- Source: rewritten from the previous `AGENTS.md` as an ICM entry file, following
  [icm-architect](https://github.com/RinDig/icm-architect/blob/main/SKILL.md) (MIT).
