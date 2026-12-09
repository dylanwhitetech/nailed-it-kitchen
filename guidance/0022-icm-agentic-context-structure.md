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
- `AGENTS.md` is a concise router: product line, task routing table, and hard non-discoverable
  rules. Rules enforced by `.github/rulesets/main.json`, `.github/CODEOWNERS`, or CI get one line
  naming the enforcing file. `.github/copilot-instructions.md` points to it.
- Three focused role agents:
  `naileditkitchen-main` (development), `naileditkitchen-test` (tests and verifies development
  changes, usually in a separate session), and `naileditkitchen-deploy` (local deployment for
  testing; production only through the GitOps promotion PR to `dylanwhitetech/k3s-infrastructure`).
- Reusable workflows and deterministic checks are usually codified as skills and scripts. Keep
  concise, role-specific instructions in agent profiles when useful; do not impose a required
  body format. A contract structure (`Inputs`, `Steps`, `Output`, `Check`) is a local convention
  that can help complex workflows, not a required skill format. Skills include
  `local-validate`, `release-promote`, and `session-handoff`; Git conventions live in `gh-pr-drafter`.
- Path rules live in `.github/instructions/*.instructions.md`; the placement table lives in the
  `copilot-authoring` skill.
- `scripts/check_agentic_structure.py` runs in CI and fails on missing agent `description` or skill
  frontmatter, mismatched skill names, guidance records without a Status, and unresolved paths.
  Line budgets and skill contract sections are recommendations only.

## Consequences
- Agents load a short router and only the skill or instruction the task needs.
- The checker reports local size and workflow-structure recommendations without rejecting valid
  agent instructions or skill formats.
- New agents or skills still need a field note or guidance reason.
- The checker's path heuristic ignores paths in other repositories and session folders.

## References
- Issue: https://github.com/dylanwhitetech/nailed-it-kitchen/issues/107
- Supersedes [0008](0008-lightweight-agentic-baseline.md).
- ICM paper: https://arxiv.org/html/2603.16021v2
- icm-architect skill (MIT): https://github.com/RinDig/icm-architect/blob/main/SKILL.md
- [`copilot-authoring` skill](../.github/skills/copilot-authoring/SKILL.md)
