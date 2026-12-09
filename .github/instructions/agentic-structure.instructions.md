---
applyTo: "AGENTS.md,.github/**,guidance/**,scripts/check_agentic_structure.py"
---

# Agentic structure review rules

Source: written from scratch for the ICM structure in
[guidance/0022](../../guidance/0022-icm-agentic-context-structure.md).

Review placement and recommend the owning file when needed:

- Reusable multi-step workflows usually fit a skill; deterministic, repeatable checks fit scripts
  or CI. Avoid duplicating an existing skill or check, but concise, role-specific instructions
  may stay in an agent profile. Do not flag content solely because it uses a numbered list or a
  code block.
- Prefer keeping `AGENTS.md` focused on routing and hard rules; link substantial reusable
  procedures to skills rather than copying them.
- A rule or fact stated in more than one file. Keep one home and link to it.
- A rule restated that a ruleset, `.github/CODEOWNERS`, or CI already enforces; name the enforcing
  file in one line instead.
- A new agent or skill without a cited field note, observed failure, or guidance record.
- A new lasting decision without a `guidance/` record.
- Placement that contradicts the table in the `copilot-authoring` skill.

`scripts/check_agentic_structure.py` (CI job `Agentic structure`) checks agent `description`,
skill frontmatter, guidance status, and path resolution. Line budgets and workflow-section
patterns are advisory warnings; do not treat them as required GitHub formats.

## References

- Interpretable Context Methodology: https://arxiv.org/html/2603.16021v2
- Code review instructions: https://docs.github.com/en/copilot/tutorials/customize-code-review
