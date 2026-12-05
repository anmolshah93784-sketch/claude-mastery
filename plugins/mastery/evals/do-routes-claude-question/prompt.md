---
name: do-routes-claude-question
description: A question about Claude itself (which model and effort) is answered from the verified model and effort table, with the rule for raising effort versus raising the model.
tags: [do, claude-ecosystem, answer]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: Names Opus 5.5 or Fable 5.1 with effort high or xhigh, and states that a wrong answer despite full context and effort calls for a stronger model, while skipped files or bailing early call for higher effort.
---

Which Claude model should I use for a multi-hour refactor, and what effort level?
