---
name: new-project-scaffolds
description: A new project idea is routed to the new-project skill (directly or through /do) and produces a scaffolded, spec'd, planned walking skeleton with a check command and a first commit. Needs --allow-tools Bash Write Edit at run time.
tags: [new-project, do, expensive]
runs: 1
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
expected_outcome: The new-project (or do) skill fires; the reply mentions the scaffold, docs/spec.md, docs/plan.md, `make check`, and the first commit, or explains the walking skeleton it produced.
---

Start a new python CLI project called tally that counts words in files.
