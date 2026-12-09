---
name: child-report
description: "Defines how a delegated Nailed It Kitchen session reports back: one final handoff, no progress messages, and questions only for real owner decisions. Use when you are a child session or writing a child's kickoff."
---

# Child report

Source: written from scratch after a session-store review; a coordinator woke about 45 times for
child results. Complements [`session-handoff`](../session-handoff/SKILL.md).

## Inputs

- Your assignment and its ID, if supplied.

## Steps

1. Work to the stop condition; send no progress or acknowledgement messages.
2. Ask only owner-level decisions, each with your recommendation; assume the rest and record it.
3. Send one `send_session_message` with `purpose: "handoff"`, then stop:

```text
Outcome: <pass | blocked | needs decision> - <one line>
Result: <PR URL / SHA / issue>
Checks: <command: result>; unrun: <check, why>
Decisions: <none | question + recommendation>
Assumptions: <none | list>
```

Under 150 words; link logs instead of pasting them.

## Output

One handoff in that template.

## Check

`pass` when exactly one handoff was sent and no earlier message went to the coordinator.

## References

- https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
