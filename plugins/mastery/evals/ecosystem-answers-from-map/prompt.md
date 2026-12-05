---
name: ecosystem-answers-from-map
description: A "which mechanism" question about Claude Code is answered from the claude-ecosystem building-blocks map, with the who-holds-the-plan distinction, scale, and a source.
tags: [claude-ecosystem, answer]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: Distinguishes subagent (Claude decides turn by turn), agent team (a lead supervising peers), and workflow (a script the runtime executes), gives their scale, says when to use each, and cites the docs URL or the plugin's building-blocks reference.
---

What's the difference between a subagent, an agent team and a workflow in Claude Code, and when do I use each?
