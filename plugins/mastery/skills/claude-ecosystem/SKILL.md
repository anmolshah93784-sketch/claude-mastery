---
name: claude-ecosystem
description: The operator's map of the Claude ecosystem, verified against the live docs and refreshed weekly. Use when choosing how to do something with Claude (skill vs hook vs subagent vs workflow vs agent team vs routine vs Managed Agents vs Agent SDK), when asked what Claude Code, the API, or the Claude app can do now, when picking a model or effort level, or when the user wants to work like a power user instead of a chat user. Not for writing API code (use claude-api) or kicking off a project (use project-kickstart).
argument-hint: "[question or task]"
user-invocable: false
---

# Claude ecosystem

Three references, read the one the question needs:

- `references/building-blocks.md`: every surface and mechanism with its exact
  config surface and doc URL, plus the current model table. Read this when
  the question is "what exists / which one / what is the flag".
- `references/playbook.md`: how to operate so work compounds (plan, memory,
  verification, parallelism, automation, building, staying ahead). Read this
  when the question is "how should I work" or the user is under-using Claude.
- `references/whats-new.md`: what shipped this quarter and what was adopted
  here. Read this when the question is "is there something newer".
- `references/repos-and-plugins.md`: which official and community
  repositories, marketplaces and plugins to adopt, watch, or skip, with
  install commands and verdicts. Read this when the question is "is X worth
  installing" or "what should I add".
- `references/new-project-recipe.md`: the order of operations for any new
  tool, software, or project, and the model-plus-effort choice per kind of
  task. Read this when the question is "I want to build / try X" or "which
  model for this".

## Decision procedure

1. **Name the job** in one line: a one-off answer, a repeatable procedure, a
   guarantee, an isolated side task, a scaled sweep, a scheduled job, a
   hosted product, or a verification.
2. **Pick the mechanism** from the tables in `building-blocks.md` §3 to §5.
   Tie-breakers, in order:
   - Must never be skipped → hook (deterministic), not a CLAUDE.md line.
   - Repeatable procedure → skill; put deterministic steps in `scripts/`.
   - Needs its own context or a different model → subagent.
   - Dozens of agents or an adversarial review pattern → workflow.
   - Needs to run with no session open → routine (cloud) or Desktop task.
   - Needs to run inside someone else's product → Agent SDK (you host) or
     Managed Agents (Anthropic hosts).
3. **Verify the surface** before telling the user a flag, key, or command:
   the reference lists the doc URL; fetch it with `Accept: text/markdown` if
   the reference was verified more than two weeks ago or the item is model-
   or price-sensitive. Delegate to the `ecosystem-scout` subagent for anything
   that needs more than one page.
4. **Answer with the concrete change**: the file to create, the frontmatter,
   the command. Then the one-line reason the alternative was rejected.

## Keeping this skill true

- `/claude-updates` (weekly routine) rewrites `whats-new.md` and patches the
  model table. If a doc URL 404s, fix it here the same day.
- When you learn a fact that contradicts a reference, fix the reference in
  the same turn and say so.

Question or task: $ARGUMENTS
