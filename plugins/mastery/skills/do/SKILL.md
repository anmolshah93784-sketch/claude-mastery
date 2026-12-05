---
name: do
description: The single entry point for getting things done. Say what you want in plain words and it decides the rest: a brand-new project, wiring an existing repo, a task in a repo, or a question about Claude itself (what's new, which model, how to use a feature). It picks model and effort per step, researches docs, plans, builds with agents, tests, reviews adversarially, verifies by running the thing, commits, and sets up automation. Use when the user invokes /do, when a routine or automation hands over a task, or when a request asks to build, change, fix, or set up something. Not for a quick factual question or a conversational reply.
argument-hint: "<anything: a task, a project idea, or a question>"
effort: high
---

# /do — one command for everything

Input: `$ARGUMENTS`. You own the whole loop and never offer the user a menu.
Ask at most one question, and only if the request is empty or two readings
of it would produce different products. Otherwise decide and proceed.

## 0. Route (no tools yet)

Look at the request and the current directory, then pick exactly one path:

| Signal | Path |
|---|---|
| Asks about Claude itself: what's new, which model or effort, how to use a Claude feature, skill vs hook vs agent, whether a repo or plugin is worth adding | **Answer**: load the `claude-ecosystem` skill (its references hold the verified map, the model and effort table, the playbook, and `repos-and-plugins.md` with adopt/watch/skip verdicts). For "what's new", run the `claude-updates` skill. For a repo or tool not in the list, delegate to `ecosystem-scout` to verify it on its live page before judging. Answer, then stop. |
| Describes something new to build (a tool, app, script, project) and the directory is not that project's repo | **New project**: read `../new-project/SKILL.md` and follow it end to end. Pick `--lang` yourself. Create it under `projects/<name>` in the current repository (so it opens straight away in web and mobile sessions, where nothing can be installed); use `--standalone` only when the user asks for its own repository. |
| A repo with no `CLAUDE.md`, or no single check command (`make check` or commands named in CLAUDE.md) | **Adopt, then continue**: read `../adopt/SKILL.md`, do it, commit, then treat the request as a task below. |
| Anything else in a repo | **Task**: the loop below. |

## 1. Classify the task (still no tools)

- **Size**: S (one file, under 50 lines), M (a feature, several files), L (multi-day, architecture, migration).
- **Risk**: high if it touches auth, user input, files, network, money, personal data, migrations, or production config.
- **Novelty**: high if it needs a library, API, or tool you are not certain about.

Setup by size (say it in the report):

| Size | Plan | Build | Tests | Review |
|---|---|---|---|---|
| S | inline | yourself | yourself | `reviewer` agent only if risk is high |
| M | `planner` agent | `builder` agent per task; parallel when files are disjoint | `tester` agent | `reviewer`; plus `security-reviewer` if risk is high |
| L | `planner` agent; `/mastery:design-panel` when the design is open | `builder` agents per task; an agent team when tasks must be negotiated | `tester` agent | `/mastery:review-verify` workflow; plus `security-reviewer` if risk is high |

Two more levers for L work, both to be used rather than described:

- **Keep going until done**: in an interactive session, after the plan is
  written, set `/goal <the check command> exits 0 and every task in
  docs/plan.md under today's heading is ticked, or stop after 40 turns`.
  The evaluator then drives the session across turns without the user
  re-prompting. In headless runs pass the same condition with `--goal`.
- **Agent team** instead of independent builders when tasks share an
  interface or a data model that the workers have to agree on. It needs
  `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` in `settings.json` `env` and an
  interactive session; otherwise fall back to sequential builders and say so.

Models and effort are fixed in the agents: planner and builder inherit the
session model, tester and docs-researcher run on Sonnet, both reviewers run
on Opus at xhigh. If the session model is Sonnet and the size is L, say in
the report that `/model opus` and `/effort xhigh` would raise quality; do not
stop for it. The full model and effort table is in the `claude-ecosystem`
skill, `references/new-project-recipe.md` Part 2.

## 2. Ground

- Read CLAUDE.md, `docs/plan.md`, `docs/decisions.md` when present.
- Novelty high: `docs-researcher` agent per unfamiliar library (it uses the
  Context7 docs tool from the `context7` plugin first); keep its report in
  context. Never write code against an API from memory. For Claude's own API
  or SDK, load the bundled `claude-api` skill instead.
- Identify the check command (`make check`, else the commands in CLAUDE.md).

## 3. Plan

- S: one sentence of intent plus the acceptance check, in your head.
- M/L: `planner` agent; append its output to `docs/plan.md` under a dated
  heading; record forced decisions in `docs/decisions.md`.
- L with an open design: run `/mastery:design-panel "<brief>"` first.

## 4. Build

- One `builder` per task with its id, description, acceptance check, and the
  docs notes it needs. Parallel only when the planner marked tasks disjoint.
- Read every builder report; resolve any "blocked" before moving on.
- M/L: `tester` agent afterwards; route bugs it finds back to a builder.
- M/L: then the `pr-review-toolkit:code-simplifier` agent on the changed
  files, and re-run the check command after its edits.

## 5. Verify by observation

Run the check command, then run the thing: invoke the CLI, hit the
endpoint, or open the page with the Playwright browser tools (from the
`playwright` plugin) and take a screenshot. Python edits also get type
feedback from `pyright-lsp` as you go. Quote the observed output in the
commit message.

## 6. Review

Per the table, plus these from the bundled official plugins:

- Changes with error handling, retries, or fallbacks → the
  `pr-review-toolkit:silent-failure-hunter` agent.
- M/L → the `pr-review-toolkit:pr-test-analyzer` agent on the tests.
- Risk high → a Claude Security scan of this branch's changes: invoke the
  `claude-security:claude-security` skill and choose "scan changes". It
  runs its own adversarial panel; treat its confirmed findings like the
  reviewer's. If it needs an answer only the user can give (an
  unattended run), fall back to the `security-reviewer` agent and say so.
  `security-guidance` also warns on risky patterns as you edit.

Fix confirmed high and medium findings, re-run the check command,
re-review only the fix. L: `/mastery:review-verify` before the commit.
Low findings that widen scope go under "Later" in `docs/plan.md`.

## 7. Commit

If the current branch is `main` or `master`, first create and switch to
`claude/<short-task-slug>`: the `guard-pack` git-safety guard denies commits
on protected branches, and work belongs on a branch anyway.

Right before each commit run the `verify` skill (Claude Code also calls a
skill named `verify` on its own before committing); it must pass.

Small commits on the current branch; message states what changed and what
was observed (the `commit-commands:commit` skill drafts it from the diff;
edit it to include the observation). Push only when the branch tracks a
remote and the request implies shipping; when the request asks for a pull
request, use `commit-commands:commit-push-pr`, and the repository's
`claude-code-review.yml` workflow reviews it on GitHub.

After an M or L task, run `claude-md-management:revise-claude-md` so what
this session learned (a command, an invariant, a gotcha) lands in CLAUDE.md
for the next session. Keep the file short; the skill proposes, you prune.

## 8. Automate what the request implies

- A procedure repeated twice → a skill under `.claude/skills/`.
- Anything recurring (nightly, weekly, "keep an eye on") → a cloud routine
  bound to a session that holds the repo (pattern in the `claude-ecosystem`
  skill, building-blocks §5); record it in `docs/decisions.md`.
- A gate that must never be skipped → a hook in `.claude/settings.json`.
  `guard-pack`'s config-guard blocks agent edits to settings and hook files
  unless `CONFIG_GUARD_ALLOW=true` is set; if it blocks, write the hook
  into the report for the user to apply instead of working around it.
- Something that should start on its own from a GitHub event (an issue
  labelled for Claude, a PR opened) → tell the user in the report to add a
  GitHub-trigger routine at claude.ai/code/routines with the prompt
  `/mastery:do <event text>`; it cannot be created from inside a session.
- Anything the repo should review or answer on GitHub → the
  `.github/workflows/claude.yml` and `claude-code-review.yml` workflows that
  ship with this repository (one-time secret and GitHub App setup is in
  `plugins/mastery/README.md`).

## 9. Report (at most 8 lines)

Path taken and setup used, what was built, check command result, what you
observed running it, review findings fixed and deferred, commit hashes, next
open task.

## Rules

- Nothing is done until observed working; tests passing is necessary, not sufficient.
- Scope is the request; adjacent improvements go to `docs/plan.md`.
- Never bypass the guard hook; find the safe route or report.
- Never present alternatives to the user when you can decide; record the decision instead.
