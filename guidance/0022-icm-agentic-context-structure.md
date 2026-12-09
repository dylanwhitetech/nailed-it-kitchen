# 0022: ICM agentic context structure

## Status
Accepted

## Context
The [0008](0008-lightweight-agentic-baseline.md) baseline kept `AGENTS.md` canonical, but it grew to
hold procedures, code-documentation conventions, Git conventions, and local-environment notes. Agents
repeated those rules, so one fact had several homes and every agent loaded context it did not need.
Interpretable Context Methodology (ICM) keeps the entry file small, gives each fact one home, loads
only what a task needs, and ends every step at a check.

## Decision
- `AGENTS.md` is a router under 80 lines: product line, layout, task routing table, and hard
  non-discoverable rules. Rules enforced by `.github/rulesets/main.json`, `.github/CODEOWNERS`, or CI
  get one line naming the enforcing file. `.github/copilot-instructions.md` points to it.
- Three thin role agents (body under 40 lines; only role, boundaries, and skills used):
  `naileditkitchen-main` (development), `naileditkitchen-test` (tests and verifies development
  changes, usually in a separate session), and `naileditkitchen-deploy` (local deployment for
  testing; production only through the GitOps promotion PR to `dylanwhitetech/k3s-infrastructure`).
- Procedures and checks are codified as skills or scripts, never as long-form text in agent files.
  Procedures live in skills written as contracts (`Inputs`, `Steps`, `Output`, `Check`), including
  `local-validate`, `release-promote`, and `session-handoff`; Git conventions live in `gh-pr-drafter`.
- Path rules live in `.github/instructions/*.instructions.md`; the placement table lives in the
  `copilot-authoring` skill.
- `scripts/check_agentic_structure.py` runs in CI and fails on size limits, agents without `name`
  and `description` frontmatter or with numbered steps or code blocks, missing skill contract
  sections, guidance records without a Status, and unresolved paths.

## Consequences
- Agents load a short router and only the skill or instruction the task needs.
- Growth is checked mechanically; new agents or skills still need a field note or guidance reason.
- Contributors must look up procedures in skills, not `AGENTS.md`.
- The checker's path heuristic ignores paths in other repositories and session folders.

## References
- Issue: https://github.com/dylanwhitetech/nailed-it-kitchen/issues/107
- Supersedes [0008](0008-lightweight-agentic-baseline.md).
- ICM paper: https://arxiv.org/html/2603.16021v2
- icm-architect skill (MIT): https://github.com/RinDig/icm-architect/blob/main/SKILL.md
- [`copilot-authoring` skill](../.github/skills/copilot-authoring/SKILL.md)
