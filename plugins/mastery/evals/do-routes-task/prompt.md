---
name: do-routes-task
description: A small code task in a repo must go through /do's task loop, classified and planned, with no menu of options offered to the user.
tags: [do, task, expensive]
runs: 1
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
expected_outcome: The do skill fires, the reply states size/risk/novelty, and gives a plan or an implementation that names the check command. It never asks the user to pick between alternatives.
---

Add a --version flag to the CLI in this repo. It is a small Python argparse CLI (src/tally/cli.py) and the version string lives in pyproject.toml; `make check` runs the tests and the linter. Do it the way this workspace does things.
