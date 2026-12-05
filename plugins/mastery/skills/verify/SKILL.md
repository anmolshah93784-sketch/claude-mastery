---
name: verify
description: Run this repository's check command and confirm it passes before a commit. Claude Code calls a skill named verify right before committing (docs-only and tests-only commits excepted). Use it then, or whenever asked to verify that the current changes work.
allowed-tools: Bash(make *), Bash(bash plugins/mastery/scripts/selfcheck.sh*), Bash(python3 *), Bash(python -m pytest*), Bash(npm *), Bash(go *), Bash(git *), Read, Grep, Glob
effort: medium
user-invocable: false
---

# verify: the gate before every commit

1. See what is about to be committed: `git diff --cached --stat`, or
   `git diff --stat` when nothing is staged yet.
2. Pick the check command, first match wins:
   - A `Makefile` with a `check` target in the repository root → `make check`.
   - A repository that carries the plugin source (it has `plugins/mastery/`):
     `bash plugins/mastery/scripts/selfcheck.sh` when the change touches `plugins/`,
     `.claude/` or `.github/`; for a sub-project with its own CLAUDE.md or README,
     the test command it lists, run from inside it.
   - Otherwise the check or test commands listed in `CLAUDE.md`.
   - None found → say so in one line and do not claim the change is verified.
3. Run it. It must exit 0. On a failure, fix the cause and run it again; never
   commit red, and never skip, disable or loosen a test to get green.
4. When the change is something you can run (a CLI, a page, an endpoint), run
   it once and note what you observed; the commit message quotes it.

Report one line: the command, pass or fail, and the observation.
