# Starting anything new: the recipe, and which model for which task

Use this whenever the sentence starts with "I want to build / try / learn / set
up ...". It is the order of operations that makes the rest of the ecosystem
pay off, followed by the model and effort choice per kind of task.

## Part 1: the recipe (same for a tool, a script, an app, or a whole project)

The whole table below is automated as `/new-project <name> "<brief>"` (skill in
`.claude/skills/new-project/`). Run that; read on for what it does and why.

| Step | What you do | Ecosystem piece | Why it matters |
|---|---|---|---|
| 0. Ask what exists first | Before building, ask the `claude-ecosystem` skill (or the `ecosystem-scout` subagent) whether Claude already does this: a connector, a plugin from the Claude Marketplace, an artifact type, a built-in skill. | `/claude-ecosystem`, Marketplace, `/plugin` | Half of "new tools" are already a connector or a plugin away. |
| 1. Define in plan mode | Start the session in plan mode. Describe the outcome, users, constraints, non-goals. Let Claude interview you one question at a time. Save the result as `docs/spec.md`. | Plan mode (`Shift+Tab`), `project-kickstart` skill | Most failed builds never asked what to build. |
| 2. Pick the stack with evidence | Ask for a stack recommendation grounded in current docs, not memory. For anything fast-moving, have Claude fetch the library's docs into context. | `stack-picker.md` in `project-kickstart`, WebFetch, `ecosystem-scout` | The weights are frozen at training time; docs in context are how new tools get used correctly. |
| 3. Set up the repo for Claude before code | `CLAUDE.md` (commands, invariants), `.claude/settings.json` hooks (lint after edit, block destructive git), a `run` path so Claude can launch and see the thing. Copy this repo's hook and skills as the starting point. | CLAUDE.md, hooks, skills | Every later session starts ahead instead of cold. |
| 4. Plan into tasks in a file | `docs/plan.md`: small tasks, acceptance criteria, dependency order. | `project-kickstart` | Files survive sessions, routines, and teammates; the in-session task tool does not exist on current models. |
| 5. Build in thin slices, in auto mode | Switch to auto mode. Implement → test → verify → commit, ~100 lines at a time. Delegate reading-heavy side work to forked subagents; keep the main context clean. | Auto mode, subagents (`fork`), worktrees for parallel features | Small verified increments beat one big unverifiable drop. |
| 6. Verify by observing | Run it. For a UI: Chrome, Desktop browser, computer use, or the iOS simulator. For a service: hit the endpoint. Screenshots and logs, not "seems right". | `run` skill, Chrome, computer use | The model is confident whether or not it is right; observation is the tie-breaker. |
| 7. Review with fresh eyes | `/code-review`, `/security-review` when auth, data, or input is involved, `/code-review ultra` before merging anything risky. | Review skills, ultrareview | Self-confirmation is the default failure mode. |
| 8. Ship and automate | PR with a template, changelog, then wire the boring loop: a routine for the nightly check, a hook for the gate, `/goal` for "until CI is green". | Routines, hooks, `/goal`, GitHub Actions | Automation is where the ecosystem stops being a chat box. |
| 9. Package what you learned | Turn the repeatable parts into a skill; a subagent with `memory: project` for the domain; a plugin when a second repo or person needs it. | Skills, subagents, plugins (`claude plugin eval`) | This is how the next project starts faster than this one. |

When learning a new tool rather than building one: steps 0, 2 and 6 only.
Ask for a working example against the tool's real docs, run it, and have
Claude explain what it observed. Save the explanation next to the example.

## Part 2: which model, which effort

The docs' rule of thumb (Anthropic, July 2026): **if Claude had the context,
clearly tried, and still got it wrong, pick a more capable model; if it got it
wrong by skipping a file, not running the tests, or bailing partway, raise the
effort.** Effort is not "thinking time" alone: it is how many files Claude
reads, how much it verifies, and how far it pushes before checking in.

### Models (Anthropic API, 2026-11-16; `/model` aliases in brackets)

| Task | Model | Effort | Notes |
|---|---|---|---|
| Multi-hour autonomous build, outage or root-cause hunt, architecture decision, ambiguous problem | **Fable 5.2** [`fable`] | default `high`; `xhigh` for the hardest | Describe the outcome, not the steps; it verifies itself, so skip "remember to test". Never the plan default; select it explicitly. May bill usage credits and has its own weekly limit. |
| Everyday serious work: features, refactors, debugging, design docs, research synthesis | **Opus 5.5** [`opus`, the default on Pro/Max/Team] | **set `high` or `xhigh`**; its default is `medium` | Fable-5.1-level on most work at $4/$20. Medium is fine for routine edits; raise it for anything you would have given Fable last quarter. |
| Daily coding on a clear spec, tests, docs, scripts, subagent workers, bulk edits | **Sonnet 5.5** [`sonnet`] | default `high`; test `medium` for volume (levels were recalibrated from Sonnet 5) | $2/$10 with a native 1M window. The right worker model under an Opus or Fable planner. |
| Classification, triage, extraction, first-pass summaries, cheap parallel fan-out | **Haiku 5.5** [`haiku`] | default `medium` | $0.10/$0.50 with 1M context; $0.50/$2.50 for prompts over 100K tokens. |
| Plan carefully, execute cheaply | `opusplan` | as above | Opus in plan mode, Sonnet for execution. The budget-friendly pairing. |
| Sonnet doing the work but a hard call comes up | Sonnet 5.5 + **advisor** (`/advisor`, `advisorModel`) | | The advisor must be at least as capable as the main model: Opus 5.5 or Fable 5.2 (every executor accepts Fable 5.2; a Fable 5.2 executor accepts only Fable or Mythos 5.2). |

Effort levels, per the docs: `low` for short, scoped, latency-sensitive tasks;
`medium` to save tokens where some intelligence can be traded; `high` balances
both and is the default on every model except Opus 5.5, Haiku 5.5 and 4.7; `xhigh` for
deeper reasoning at higher spend; `max` can help on demanding tasks but is prone
to overthinking, so test before adopting. Set model and effort at the start of
a session and keep them: switching mid-session invalidates the prompt cache.

### When you are building the product itself (API or SDK code)

- Default to **Opus 5.5** for the main model; **Sonnet 5.5** for worker threads,
  extractors and LLM judges; **Haiku 5.5** for high-volume classification.
  Fable 5.2 only for the step that genuinely needs it (planner, final review).
- Order of cost levers: prompt caching first, effort second, model third.
  Measure the top model at lower effort before building a multi-model cascade.
- The bundled `claude-api` skill has the exact request shapes, the breaking
  changes per model (thinking always on, no forced tool choice, preserved
  thinking, refusal fallbacks) and the `migrate`, `upgrade`, `cost-optimize`,
  `build-eval` and `hillclimb` subcommands.

### Where to run it

| You want | Use |
|---|---|
| Try it now on your machine | Claude Code CLI or Desktop (parallel panes, browser, computer use) |
| Work that must continue when the laptop closes, or started from the phone | Claude Code on the web, Remote Control for a local session |
| A doc, a deck, a design, a spreadsheet | Ask in any conversation: Docs, Slides, Design artifacts (also from Claude Code) |
| A hosted agent with no infra | Managed Agents (`ant apply`, scheduled deployments) |
| Your own product with the Claude Code harness inside | Agent SDK |
| Team-visible automation | Claude Tag in Slack, GitHub Actions |

Sources: <https://code.claude.com/docs/en/model-config>,
<https://claude.com/blog/claude-model-and-effort-level-in-claude-code>,
<https://platform.claude.com/docs/en/about-claude/models/overview>.
