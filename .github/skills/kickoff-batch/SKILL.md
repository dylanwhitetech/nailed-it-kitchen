---
name: kickoff-batch
description: "Creates Nailed It Kitchen child sessions as few, large, autopilot assignments that inherit the owner's selected model baseline, with a bounded reason and stop condition for any escalation. Use when creating or kicking off child sessions, coordinating several tasks, or when asked how to cut session cost."
---

# Kickoff batch

Source: written from scratch after a session-store review: a premium model dominated cost and
the top sessions called `task_complete` 76 times across many short loops. Model names and
billing rates change, so none are hard-coded here; check the current
[supported models](https://docs.github.com/en/copilot/reference/ai-models/supported-models) and
[Copilot Fusion](https://docs.github.com/copilot/concepts/models/copilot-fusion) docs before
relying on a model name or rate.

## Inputs

- The set of open issues or tasks to delegate, with each one's type.

## Steps

1. **Group before creating.** One child per coherent batch (for example all open docs issues, or
   one recipe import), not one per small task. Create a child only when the work needs its own
   checkout or context.
2. **Inherit the baseline.** Omit `kickoff.model` and `kickoff.auto_tier` so the child uses the
   model the owner selected (the owner's default is Copilot Fusion Standard: automatic
   single-model selection for everyday work). Repository guidance cannot enforce runtime
   routing; if a session did not start on the baseline, report it instead of working around it.
3. **Escalate only with a bounded reason, at creation.** Tier selection applies to new children
   only; leave running sessions' settings alone. For design, a lasting decision, or debugging
   that already failed on the baseline, the coordinator may set `kickoff.model` at creation (for
   example Fusion High or Max); `kickoff.auto_tier` applies only with `model: "auto"`, and
   its values are the tier IDs the app lists, not display names. Record in the kickoff the
   reason and the stop condition (for example "diagnose X, then stop"). For mid-task escalation,
   leave the running session unchanged and create one focused new child with the findings so far,
   failed approaches and the remaining question; it does not restart the assignment or duplicate
   implementation, stops at its bounded objective, and returns its result to the original owner. Do not
   raise the tier "to be safe", and do not escalate mechanical work: use the scripts instead
   ([`recipe-import`](../recipe-import/SKILL.md), [`pr-status`](../pr-status/SKILL.md)).
4. **Write a complete, standalone kickoff** with the verbatim request, issue links, the stop
   condition, and pointers to those skills and [`local-validate`](../local-validate/SKILL.md).
   Tell the child to follow [`child-report`](../child-report/SKILL.md) and to call
   `task_complete` once, at the end.
5. **Create with `notify_on_idle: "once"`** rather than `always`. After the one handoff arrives,
   do not re-read the child with `get_session` or `get_sessions_status`.

## Output

The child sessions created, each with its model source (inherited or the escalation reason) and
its one-line stop condition.

## Check

`pass` when every child has a stop condition and `notify_on_idle: "once"`, and every model or
tier override states its bounded reason.

## References

- Copilot Fusion: https://docs.github.com/copilot/concepts/models/copilot-fusion
- Use subagents in your IDE: https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-subagents
- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
