---
name: kickoff-batch
description: "Creates Nailed It Kitchen child sessions as few batched assignments that inherit the owner's model baseline, escalating only with a stated reason and stop condition. Use when creating child sessions."
---

# Kickoff batch

Source: written from scratch after a session-store review of many short premium-model loops.

## Inputs

- The tasks to delegate.

## Steps

1. One child per coherent batch, only if it needs its own checkout or context.
2. Omit `kickoff.model` and `kickoff.auto_tier` to inherit the owner's baseline.
3. Escalate only at creation, for design or failed debugging, with the reason and stop condition
   in the kickoff. `auto_tier` needs `model: "auto"` and an app-listed tier ID. Never change a
   running session; for mid-task help, create one focused child with findings, failed approaches
   and the open question.
4. Kickoff: verbatim request, issue links, stop condition, and "follow
   [`child-report`](../child-report/SKILL.md)". Use `notify_on_idle: "once"`; don't poll.

## Output

Each child with its model source and stop condition.

## Check

`pass` when every child has a stop condition and every override a reason.

## References

- https://docs.github.com/copilot/concepts/models/copilot-fusion
