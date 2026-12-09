---
applyTo: "AGENTS.md,.github/**,guidance/**,scripts/check_agentic_structure.py"
---

# Agentic structure review rules

Source: written from scratch for the ICM structure in
[guidance/0022](../../guidance/0022-icm-agentic-context-structure.md).

Flag, with the file that should own the content instead:

- Procedures, step lists, or command blocks added to `AGENTS.md` or an `.agent.md` file. They
  belong in a skill; `AGENTS.md` routes and holds hard rules, agents hold role and boundaries.
- A rule or fact stated in more than one file. Keep one home and link to it.
- A rule restated that a ruleset, `.github/CODEOWNERS`, or CI already enforces; name the enforcing
  file in one line instead.
- A new agent or skill without a cited field note, observed failure, or guidance record.
- A skill without Inputs, Steps, Output, and Check sections, or a decision without a `guidance/`
  record.
- Placement that contradicts the table in the `copilot-authoring` skill.

`scripts/check_agentic_structure.py` (CI job `Agentic structure`) enforces line budgets, skill
sections, guidance status, and path resolution; do not comment on what it already catches.

## References

- Interpretable Context Methodology: https://arxiv.org/html/2603.16021v2
- Code review instructions: https://docs.github.com/en/copilot/tutorials/customize-code-review
