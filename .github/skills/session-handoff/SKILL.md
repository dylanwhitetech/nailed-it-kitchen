---
name: session-handoff
description: "Hands Nailed It Kitchen work to the test or deploy agent in a separate session or background subagent, spins unrelated work off into a focused child session, keeps child reports bounded so the main context stays lean, sends revisions, and combines parallel results. Use when delegating, offloading noisy output, revising delegated work, or claiming parallel workstreams compose."
---

# Session handoff

Source: procedure moved from the previous `naileditkitchen-main` agent, where a curator field note
had added it after reused assignments and partial session IDs broke follow-ups. Step 1 and the
bounded report (#114) adapt the fresh-context delegation idea from awesome-copilot
[`agents/rug-orchestrator.agent.md`](https://github.com/github/awesome-copilot/blob/main/agents/rug-orchestrator.agent.md).

## Inputs

- The issue, branch, and change to hand off, and the target agent (`naileditkitchen-test` or
  `naileditkitchen-deploy`).
- For a revision or follow-up: the child's full session ID and its last report.

## Steps

1. **Pick the smallest container that keeps the main context lean.**

   | Work | Use |
   | --- | --- |
   | Noisy work for the current task (tests, builds, logs, rollout checks) | Background subagent (`task`) with the test or deploy agent |
   | Unrelated work found mid-task | A new child session (`create_session`) on its own issue and branch; set `coordinate_with_creator: false` when no report-back is needed |
   | Short lookups the main session can finish in a few calls | No handoff |

   Keep each child short-lived and focused on one objective with a clear stop condition.
2. **Hand off with complete context.** Give the issue, branch, changed files, and what to verify or
   deploy. The child cannot delegate, so include everything it needs.
3. **Ask for a bounded report.** Request: outcome first, failing items, exact commands with
   results, unrun checks, and the path of any log file written to the session `files/` folder.
   No raw logs.
4. **Address children by full ID.** Pass full session IDs from `list_sessions_and_chats` to
   `get_session`; never prefixes or names.
5. **Treat a revision after a completed report as new work.** Start a new assignment; do not reuse
   the closed assignment ID.
6. **Before claiming parallel work composes,** confirm each producer's output signature matches its
   consumer's input, and that each file has one owner.

## Output

The child's pass/fail report relayed outcome-first, or, for parallel work, a statement that the
workstreams compose with the signatures and owners checked.

## Check

`pass` when each handoff used the container from step 1, every report was bounded (no raw logs),
every child was addressed by full session ID, each revision used a new assignment, and
every composition claim names the signatures checked; otherwise report what is unverified.

## References

- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
- Create custom agents for Copilot CLI (subagent context): https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli
