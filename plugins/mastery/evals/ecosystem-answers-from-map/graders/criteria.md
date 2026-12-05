---
type: llm
---

PASS if the response does all of the following:
1. Distinguishes the three by who holds the plan: with a subagent Claude decides what happens next turn by turn; with an agent team a lead session supervises peer sessions that can discuss and challenge; with a workflow a script the runtime executes decides the next step.
2. Mentions scale: a subagent is a few workers per turn, an agent team is a handful of long-running peers, a workflow runs dozens to hundreds of agents per run.
3. Says when to use each (for example: subagent for a focused task where only the result matters; agent team for work that needs discussion; workflow for audits, migrations, cross-checked research, or adversarial review).
4. Cites a source: a code.claude.com docs URL (such as /docs/en/workflows, /docs/en/sub-agents, or /docs/en/agent-teams) or the plugin's `claude-ecosystem` skill / `building-blocks.md` reference.

FAIL if any of the three is missing or described wrongly (for example calling a workflow something Claude improvises turn by turn), or if no source is cited.
