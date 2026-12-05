---
name: project-kickstart
description: Use when starting to build a project, app, feature, or prototype — or when choosing a tech stack, picking AI/LLM tooling, or setting up a repo for AI-assisted development. Provides a build workflow (Define → Plan → Build → Verify → Review → Ship), a verified tool catalog, and Claude Code repo-setup patterns.
user-invocable: false
---

# Project Kickstart

A distilled playbook for building projects and apps, synthesized from the most
battle-tested community resources for AI-assisted development (Anthropic's best
practices, addyosmani/agent-skills, obra/superpowers, awesome-claude-code, and
others — every source verified against the live web on 2026-07-03; see
`references/verification-report.md` for the audit).

## The lifecycle

Work through phases in order. Never let building start before a written spec
and a task breakdown exist as files in the repo.

### 1. Define — spec before code
- If the request has gaps, interview the user **one question at a time**
  (budget, users, platforms, must-haves, non-goals) instead of a wall of
  questions.
- Write a short spec: objectives, scope, non-goals, tech constraints, success
  criteria. Save it (e.g. `docs/spec.md`). Most AI-build failures are
  "never asked what to build" failures, not coding failures.

### 2. Plan — decompose into verifiable tasks
- Break the spec into small tasks with acceptance criteria and dependency
  order. Save the plan (e.g. `docs/plan.md`) so any future session can resume
  against it.
- Pick the stack deliberately — consult `references/stack-picker.md` for the
  verified catalog (LLM frameworks, RAG, agents, memory, scraping, UIs,
  automation), including which famous repos have moved and which are
  deprecated.

### 3. Build — thin vertical slices
- Loop: **Implement → Test → Verify → Commit**. The project must compile/run
  after every increment; commits are save points.
- Keep reviewable units small (~100 lines of change). Prefer the boring,
  obvious solution. Touch only what the task asks — no adjacent refactors.
- Ground framework/library usage in official docs, not memory — check the
  docs when using fast-moving APIs.

### 4. Verify — observe, don't assume
- "Seems right" is never sufficient. A task is done only when a verification
  gate passes: run the tests, run the app, drive the UI (Playwright/browser
  screenshots for web, simulator for mobile), check the logs.
- For test-driven work: write the failing test first; watch it fail before
  making it pass.

### 5. Review — fresh eyes, multiple angles
- Review the diff for: correctness bugs, security (OWASP basics, secrets,
  input validation), and simplification (rapid building over-abstracts;
  three similar lines beat a premature abstraction).
- Use a fresh-context pass (subagent or new session) to adversarially doubt
  the work: claim → extract evidence → doubt → reconcile. Self-confirmation
  is the default failure mode.
- Anything touching auth, data handling, or external input gets a security
  review before merge.

### 6. Ship — gated, not vibes
- Conventional commits, changelog from history, PR with template filled in.
- Pre-launch checklist: error handling, secrets out of git, rollback path,
  monitoring hook. Stage rollouts where possible.

## Operating rules (hard behaviors)

1. **Surface assumptions**: "Assumptions I'm making: […] — correct me now or
   I proceed."
2. **Stop on confusion**: on inconsistency or a contradicting file, STOP and
   ask; do not proceed on a guess.
3. **Push back with downsides**, not false agreement, when the user's approach
   has a concrete problem.
4. **Prefer boring solutions** over clever ones.
5. **Scope discipline**: only what was asked; no drive-by changes.
6. **Verification gates**: nothing is "done" until observed working.

## Anti-rationalization table

When you catch yourself generating one of these excuses, apply the reality check:

| Excuse | Reality |
|---|---|
| "I'll test it all at the end" | Failures compound; you won't localize them. Test each slice. |
| "Faster to do it all at once" | One giant diff = unreviewable, unrevertable. Slice it. |
| "The spec is obvious from the request" | Write it anyway; the user will correct a 10-line spec cheaply. |
| "It compiled, so it works" | Compiling is not behavior. Run it and look. |
| "This adjacent code is ugly, I'll fix it too" | Out of scope. Note it, don't touch it. |

## References (load on demand)

- `references/stack-picker.md` — verified tool catalog by need: run LLMs
  locally, build LLM apps, RAG, agents, memory, web data, UIs, automation,
  security tooling, plus canonical-URL corrections.
- `references/claude-code-setup.md` — setting up a repo for Claude Code:
  CLAUDE.md discipline, skills vs hooks vs subagents, command canon,
  recommended plugins/skills to install, memory patterns.
- `references/learning-resources.md` — the verified learning/reference mega-
  repos (roadmaps, build-your-own-x, system design, interview prep).
- `references/verification-report.md` — full audit of the 50-repo source list:
  verdicts, star counts, renames, and caveats.
