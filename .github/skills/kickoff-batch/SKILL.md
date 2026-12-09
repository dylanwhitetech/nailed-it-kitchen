---
name: kickoff-batch
description: "Creates Nailed It Kitchen child sessions as few, batched autopilot assignments that inherit the owner's model baseline, with a bounded reason and stop condition for any escalation. Use when creating child sessions or coordinating several tasks."
---

# Kickoff batch

Source: written from scratch after a session-store review (many short loops on a premium model).
Model names and rates change; see [Copilot Fusion](https://docs.github.com/copilot/concepts/models/copilot-fusion).

## Inputs

- The tasks to delegate.

## Steps

1. **Batch.** One child per coherent batch, only when it needs its own checkout or context.
2. **Inherit the baseline.** Omit `kickoff.model` and `kickoff.auto_tier`. Repo guidance cannot
   enforce routing; report a session that did not start on the baseline.
3. **Escalate only at creation, with a reason and stop condition** (design, a lasting decision, or
   debugging that failed on the baseline). `auto_tier` applies only with `model: "auto"`, using
   the tier IDs the app lists. Never change a running session; for mid-task help create one
   focused child with findings, failed approaches and the remaining question, whose result
   returns to the original owner. Mechanical work uses scripts, not a higher tier.
4. **Kickoff:** verbatim request, issue links, stop condition, and the skills to follow
   ([`child-report`](../child-report/SKILL.md), [`local-validate`](../local-validate/SKILL.md),
   [`recipe-import`](../recipe-import/SKILL.md), [`pr-status`](../pr-status/SKILL.md)).
5. **Create with `notify_on_idle: "once"`;** after the handoff, do not poll the child.

## Output

Each child with its model source (inherited or reason) and stop condition.

## Check

`pass` when every child has a stop condition and `notify_on_idle: "once"`, and every override
states its reason.

## References

- https://docs.github.com/copilot/concepts/models/copilot-fusion
- https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
