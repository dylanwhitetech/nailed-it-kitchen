---
name: child-report
description: "Defines how a delegated Nailed It Kitchen session reports back: one final handoff, no progress or acknowledgements, and a question only for a real owner decision. Use when you are a child or delegated session, or when writing a child's kickoff."
---

# Child report

Source: written from scratch after a session-store review. A long-lived coordinator woke about 45
times for child results and input requests; each wake re-read its whole context. Complements [`session-handoff`](../session-handoff/SKILL.md).

## Inputs

- Your assignment, and the assignment ID if the kickoff supplied one.

## Steps

1. **Work to the stop condition without messaging.** Send no progress, acknowledgement, or
   "starting" messages; the coordinator does not need them.
2. **Ask only for a real owner decision.** Make reasonable assumptions for everything else and
   record them in the handoff. Put your recommended choice with each decision you do raise.
3. **Send exactly one `send_session_message` with `purpose: "handoff"`** when the stop condition is
   met or you are blocked, using the template below. Include the assignment ID when supplied.
4. **Stop after the handoff.** Do not follow up, restate it, or poll for a reply; a revision
   arrives as a new assignment.

```text
Outcome: <pass | blocked | needs decision> - <one line>
Result: <PR URL / commit SHA / issue>
Checks: <exact command: exit status> per command; unrun: <check and why>
Decisions for the owner: <none | question + recommendation>
Assumptions: <none | list>
```

Keep it under 150 words; link log files instead of pasting logs.

## Output

One handoff message in the template above.

## Check

`pass` when exactly one handoff was sent, no `progress` or acknowledgement messages preceded it,
and every question was a decision only the owner can make.

## References

- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
- Use subagents in your IDE: https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-subagents
