---
name: session-handoff
description: "Hands Nailed It Kitchen work to the test or deploy agent in a separate session or background subagent, sends revisions, and combines parallel results. Use when delegating, revising delegated work, or claiming parallel workstreams compose."
---

# Session handoff

Source: procedure moved from the previous `naileditkitchen-main` agent, where a curator field note
had added it after reused assignments and partial session IDs broke follow-ups.

## Inputs

- The issue, branch, and change to hand off, and the target agent (`naileditkitchen-test` or
  `naileditkitchen-deploy`).
- For a revision or follow-up: the child's full session ID and its last report.

## Steps

1. **Hand off with complete context.** Give the issue, branch, changed files, and what to verify or
   deploy. The child cannot delegate, so include everything it needs.
2. **Address children by full ID.** Pass full session IDs from `list_sessions_and_chats` to
   `get_session`; never prefixes or names.
3. **Treat a revision after a completed report as new work.** Start a new assignment; do not reuse
   the closed assignment ID.
4. **Before claiming parallel work composes,** confirm each producer's output signature matches its
   consumer's input, and that each file has one owner.

## Output

The child's pass/fail report relayed outcome-first, or, for parallel work, a statement that the
workstreams compose with the signatures and owners checked.

## Check

`pass` when every child was addressed by full session ID, each revision used a new assignment, and
every composition claim names the signatures checked; otherwise report what is unverified.

## References

- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
