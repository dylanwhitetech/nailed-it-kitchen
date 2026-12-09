---
name: session-handoff
description: "Adds Nailed It Kitchen-specific context and reporting requirements to Copilot's native agent and subagent handoffs. Use when handing off validation or deployment, requesting a revision, or assessing parallel results."
---

# Session handoff

Source: procedure moved from the previous `naileditkitchen-main` agent, where a curator field note
had added it after reused assignments and partial session IDs broke follow-ups. This skill
supplements Copilot's native delegation; it does not define a session lifecycle or replace the
platform's agent and subagent behavior.

## Inputs

- The issue, branch, and change to hand off, and the target agent (`naileditkitchen-test` or
  `naileditkitchen-deploy`).
- For a revision or follow-up: the child's full session ID and its last report.

## Steps

1. **Use Copilot's native delegation.** Choose the agent, subagent, or session mechanism appropriate
   to the task, following Copilot's own behavior. For repository validation or deployment, use
   `naileditkitchen-test` or `naileditkitchen-deploy` when applicable. Do not prescribe a session
   lifecycle here.
2. **Hand off with complete context.** Give the issue, branch, changed files, and what to verify or
   deploy. Include relevant prerequisites and constraints.
3. **Keep noisy results compact.** Ask for the outcome, failed checks with exact commands and
   results, unrun checks, and log file paths. Do not paste raw logs; use `local-validate` for
   repository check selection and reporting. Children report once, per
   [`child-report`](../child-report/SKILL.md); create them per
   [`kickoff-batch`](../kickoff-batch/SKILL.md).
4. **Address follow-up sessions by full ID.** Pass full session IDs from `list_sessions_and_chats` to
   `get_session`; never prefixes or names.
5. **Treat a revision after a completed report as new work.** Start a new assignment; do not reuse
   the closed assignment ID.
6. **Before claiming parallel work composes,** confirm each producer's output signature matches its
   consumer's input, and that each file has one owner.

## Output

The child's pass/fail report relayed outcome-first, or, for parallel work, a statement that the
workstreams compose with the signatures and owners checked.

## Check

`pass` when handoffs include enough context, noisy results are concise, follow-ups use full session
IDs and a new assignment after a completed report, and composition claims name the signatures
checked; otherwise report what is unverified.

## References

- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
- Create custom agents for Copilot CLI (subagent context): https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli
- Use subagents in your IDE: https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-subagents
