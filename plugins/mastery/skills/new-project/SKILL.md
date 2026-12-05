---
name: new-project
description: One command that takes a new tool, app, or project from an idea to a verified, committed walking skeleton with Claude Code fully wired in (CLAUDE.md, hooks, spec, plan, tests, CI). Use when the user says "new project", "start a project", "build me X from scratch", "set up a repo for X", or invokes /new-project.
argument-hint: "<name> [brief in quotes] [--lang python|node|go|static|generic] [--standalone]"
allowed-tools: Bash(python3 .claude/skills/new-project/scripts/scaffold.py*), Bash(make *), Bash(git *), Bash(cd *), Read, Write, Edit, Glob, Grep, WebFetch
effort: high
user-invocable: false
---

# New project, end to end, in one invocation

You take `$ARGUMENTS` and stop only when a fresh clone passes `make setup`,
`make check` and `make run`, the spec and plan are written, the first real
slice is committed, and the user has a three-line summary. Do not ask
questions mid-way unless the brief is genuinely empty; make the routine calls
yourself and record them in `docs/decisions.md`.

Arguments: the first token is the project name. Anything in quotes is the
brief. Flags pass through to the scaffolder. If `--lang` is absent, decide it
in step 2 and pass it explicitly. If `--standalone` is absent and the current
directory is this workspace, create the project under `projects/<name>/`; when
the user clearly wants a separate repository (says "repo", "GitHub", "its own"),
use `--standalone`.

## 1. Scaffold (deterministic)

```bash
python3 .claude/skills/new-project/scripts/scaffold.py <name> --brief "<brief>" --lang <lang> [--standalone]
```

It creates CLAUDE.md, `docs/spec.md`, `docs/plan.md`, `docs/decisions.md`,
`.claude/settings.json` with three hooks (destructive-command guard, lint
after every edit, session banner), `.claude/rules/verification.md`, a
Makefile with `setup / check / run`, a CI workflow, and a hello-world skeleton
with one passing test for the language. Read the JSON summary it prints.
Existing files are never overwritten unless `--force` is given.

## 2. Define and decide

- Fill `docs/spec.md` from the brief: objective, users, must-haves, non-goals,
  constraints, observable success criteria. If the brief is one line, expand it
  with sensible assumptions and list them under "Open questions" for the user.
  Only if the brief is empty, ask one question and wait.
- Stack: pick with `project-kickstart`'s `references/stack-picker.md` and the
  brief's constraints. Prefer boring and well-documented. If your choice
  differs from the `--lang` used in step 1, re-run the scaffolder with the
  right `--lang` and `--force` only on the language files it names.
- Model and effort for the build: follow
  `.claude/skills/claude-ecosystem/references/new-project-recipe.md` Part 2
  and note the choice in `docs/decisions.md` (for example "build on Opus 5.5
  at xhigh; Sonnet 5.5 for test-writing subagents").
- Write one line per decision in `docs/decisions.md`.

## 3. Plan into `docs/plan.md`

Replace the template tasks with 4 to 8 small tasks in dependency order, each
with an observable acceptance check. T1 is always the walking skeleton. T2 is
the smallest thing a user could actually try.

## 4. Walking skeleton, observed

```bash
cd <root> && make setup && make check && make run
```

Fix anything that fails. Then tick T1 in the plan and commit:
`Walking skeleton: setup, check and run pass` (in a standalone project this
is the first commit; in the workspace, commit on the current branch).

## 5. First vertical slice (T2)

Implement T2 with the failing test first. Ground every library call in its
current docs (fetch them; do not rely on memory). Lint feedback arrives
automatically after each edit; fix it before moving on. When `make check`
passes and `make run` shows the result, tick T2 and commit with a message
that states what was observed.

## 6. Review

Run `/code-review` on the diff. If the project handles auth, secrets, user
input, or money, also run `/security-review`. Apply the confirmed findings and
commit.

## 7. Automation the project will keep

- CI is already in `.github/workflows/ci.yml`; push it if there is a remote.
- If the user asked for anything recurring (nightly tests, a daily report,
  dependency audits), create it as a cloud routine bound to a session that has
  the repository, following the pattern in
  `.claude/skills/claude-ecosystem/references/building-blocks.md` §5, and
  record the routine name in `docs/decisions.md`.
- Add project-specific skills under `<root>/.claude/skills/` for any procedure
  you repeated twice while building.

## 8. Report

At most six lines: the root path, the stack, what `make run` showed, the
commit hashes, the open questions from the spec, and the next task in the plan.

## Rules

- Never skip the observation in step 4 and 5; "tests pass" is not "seen working".
- Never `--force` over a file the user wrote.
- Do not push to a remote the user did not name.
- Keep the project's own `CLAUDE.md` under 40 lines: commands, invariants,
  pointers. Everything else goes in `docs/`.
