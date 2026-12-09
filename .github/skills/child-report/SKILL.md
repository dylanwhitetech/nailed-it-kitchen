---
name: child-report
description: "Defines how a delegated Nailed It Kitchen session reports back: one final handoff, no progress messages. Use when you are a child session."
---

# Child report

Source: written from scratch; a coordinator woke about 45 times for child results.

## Inputs

- Your assignment and its ID, if given.

## Steps

1. Work to the stop condition; send no progress or acknowledgement messages.
2. Ask only owner-level decisions, each with a recommendation; assume the rest.
3. Send one `send_session_message` with `purpose: "handoff"`, under 150 words, then stop:
   `Outcome | Result (PR/SHA) | Checks (command: result; unrun) | Decisions | Assumptions`.

## Output

One handoff.

## Check

`pass` when exactly one message went to the coordinator.

## References

- [`session-handoff`](../session-handoff/SKILL.md)
