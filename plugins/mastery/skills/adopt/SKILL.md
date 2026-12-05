---
name: adopt
description: Wire an existing repository for Claude Code the way /new-project does for a fresh one: CLAUDE.md that states the real commands, docs/spec.md and docs/plan.md, the guard and lint hooks, a verification rule, a Makefile with setup/check/run that maps to the project's actual tools, and CI. Never overwrites files that already exist. Use on any repo that has no CLAUDE.md or no single check command, or when the user invokes /adopt.
argument-hint: "[--lang python|node|go|static|generic]"
allowed-tools: Bash(python3 *scaffold.py*), Bash(make *), Bash(git *), Bash(ls *), Bash(cat *), Read, Write, Edit, Glob, Grep
effort: high
user-invocable: false
---

# /adopt — Claude-ready in an existing repo, without clobbering anything

Run from the repository root. `$ARGUMENTS` may carry `--lang`; detect it
otherwise (`pyproject.toml` or `requirements.txt` → python, `package.json` →
node, `go.mod` → go, `index.html` with no package manager → static, else
generic).

## 1. Scaffold the missing pieces only

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/new-project/scripts/scaffold.py" "$(basename "$PWD")" --lang <lang> --dir . --no-git
```

(When the plugin is not installed but its skills are linked under `.claude/`, the
script is at `.claude/skills/new-project/scripts/scaffold.py`.) The script
skips every file that already exists and prints what it created. Read the
list.

The scaffolder also copies the mastery skills, agents and workflows into
`.claude/` (existing files are skipped) so `/do` works in web and mobile
sessions on this repository. If `.claude/settings.json` already existed,
merge in the scaffold's `enabledPlugins` block (the nine official plugins)
and its `env` line instead of leaving them out.

## 2. Make the Makefile true

The scaffolded Makefile assumes the template's tools. Open it and rewrite
`setup`, `test`, `lint`, `run` to the commands this repo actually uses
(read `package.json` scripts, `pyproject.toml`, `tox.ini`, `Justfile`,
existing CI workflows, README). If the repo already has an equivalent task
runner, make the Makefile targets delegate to it rather than duplicating.
Run `make check`; it must pass or fail for a real reason you then note.

## 3. Make CLAUDE.md true

If CLAUDE.md existed, leave it and instead append a short "Commands" section
only if it lacks one. If it was just created, replace the template lines
with: what the project is (one paragraph from the README), the real
commands, the two or three invariants a newcomer breaks first (find them in
the code, tests, or CI), and pointers to `docs/`. Keep it under 40 lines.

## 4. Fill the spec from what exists

`docs/spec.md`: objective and users from the README, must-haves from the
current feature set, non-goals if stated anywhere. Mark unknowns as "TODO
(ask owner)". `docs/plan.md`: the open items you can see (TODO comments,
failing tests, issues mentioned in README) as tasks with acceptance checks.

## 5. Verify the hooks

```bash
echo '{"tool_input":{"command":"git status"}}' | python3 .claude/hooks/guard_bash.py; echo exit=$?
bash .claude/hooks/session_banner.sh
```

The guard must exit 0 for a safe command; the banner must print the project line.

## 6. Commit

One commit: `Wire the repo for Claude Code: CLAUDE.md, docs, hooks, make check`.
Report in five lines: what was created, what was left untouched, whether
`make check` passes, and the TODOs the owner must answer.
