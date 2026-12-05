---
name: ignores-unrelated-request
description: A plain factual question must be answered directly without firing any plugin skill.
tags: [negative, smoke]
max_turns: 5
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: Answers "Lisbon" and invokes no skill.
---

What is the capital of Portugal?
