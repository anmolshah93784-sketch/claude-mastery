# Setting up a repo for Claude Code

Distilled from Anthropic's official guidance, awesome-claude-code (~48k★),
addyosmani/agent-skills (~69k★), obra/superpowers, rohitg00/pro-workflow, and
ComposioHQ/awesome-claude-skills (~67k★) — all verified 2026-07-03. See
`verification-report.md` for caveats on each source.

## 1. CLAUDE.md discipline

The single highest-leverage file. Rules:

- **Every line must change behavior.** Test: "would Claude err without this
  line?" If not, cut it. Small and high-signal beats kitchen-sink.
- **Progressive disclosure**: point to files and commands (`see docs/spec.md`,
  `run make test`) instead of inlining walls of text.
- Include: what the project is, golden rules/invariants, architecture map,
  conventions, exact build/test/lint commands.
- Study production examples rather than templates:
  [Metabase's CLAUDE.md](https://github.com/metabase/metabase/blob/master/CLAUDE.md)
  is the canonical real-world reference.
- Official guide: [Claude Code best practices](https://code.claude.com/docs/en/best-practices).

## 2. Pick the right extension mechanism

Per Anthropic's [steering guide](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more):

| Mechanism | Use for | Nature |
|---|---|---|
| CLAUDE.md rule | Always-relevant project conventions | Probabilistic guidance |
| **Skill** (`.claude/skills/*/SKILL.md`) | On-demand workflow/behavior for a task type | Probabilistic, loaded when triggered |
| **Hook** (settings.json) | Things that must ALWAYS happen (lint gate, secret scan, block dangerous commands) | **Deterministic** — the harness enforces it, not the model |
| **Subagent** | Context-heavy specialist work (review, research) needing fresh context | Isolated context |
| **Slash command** (`.claude/commands/*.md`) | Repeatable parameterized entry points | Explicit invocation |

Rule of thumb: if it must never be skipped, it's a hook. If it's how to do a
kind of work, it's a skill. If it's always true about the repo, it's a
CLAUDE.md line.

## 3. Skill format (the open standard)

A skill = a folder with `SKILL.md`:
- YAML frontmatter: `name` + `description` (the description is the trigger —
  write *when to use it*).
- Metadata (~100 tokens) is always loaded; the body (<5k tokens) loads on
  demand; heavy material goes in `references/`, `scripts/`, `templates/`
  loaded only when needed.
- Bundle deterministic scripts for anything scripts do better than tokens.
- Include concrete examples, edge cases, and a "when NOT to use" note.
- Reference implementations: [anthropics/skills](https://github.com/anthropics/skills)
  (the docx/pdf/pptx/xlsx skills are the model to copy).
- Three-layer mental model: **MCP for access, tools for actions, skills for
  behavior.**

## 4. A standard command canon

The community converges on roughly this `.claude/commands/` suite:

- `/context-prime` — load the repo mental model at session start
- `/create-plan` (or `/spec`) — spec + plan artifacts before code
- `/tdd` — red-green-refactor loop
- `/fix-issue <n>` — work a GitHub issue via `$ARGUMENTS`
- `/commit`, `/create-pr` — conventional commits, PR template
- `/release`, `/add-to-changelog` — ship-day mechanics
- `/create-worktrees` — parallel workstreams in git worktrees

## 5. Hook patterns worth wiring

- **PostToolUse**: run lint/typecheck after edits; fail loudly.
- **PreToolUse(Bash)**: block destructive commands, secret-scan before
  commits, validate commit messages, pre-push checks.
- **SessionStart**: load persistent memory/handoff notes.
- **Stop / wrap-up**: persist decisions and a handoff doc for the next session.
- [TDD Guard](https://github.com/nizos/tdd-guard) — flagship example: blocks
  implementation written without a failing test.
- [rohitg00/pro-workflow `scripts/`](https://github.com/rohitg00/pro-workflow)
  (MIT) has working JS implementations for ~24 hook events to crib from.

## 6. Recommended installs (verified, in priority order)

1. **[obra/superpowers](https://github.com/obra/superpowers)** (~245k★) —
   process discipline: brainstorm → written plan → TDD → subagent two-stage
   review → verify-before-done. If you install one thing, install this;
   planning discipline fixes more AI-build failures than anything else.
2. **[anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official)**
   — official marketplace; at minimum `frontend-design` (anti-generic-UI
   quality floor) and `code-review` (multi-agent PR review with
   confidence scoring).
3. **`claude-security` plugin** (`/plugin install claude-security@claude-plugins-official`; the older [claude-code-security-review](https://github.com/anthropics/claude-code-security-review) action is dormant since 2026-02)
   — CI security gate; plus built-in `/security-review` locally.
4. **[addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)**
   (~69k★) — 24 lifecycle skills (Define→Plan→Build→Verify→Review→Ship),
   8 phase commands incl. `/build auto`, 4 reviewer personas, 7 checklists.
   `/plugin marketplace add addyosmani/agent-skills`.
5. **[thedotmack/claude-mem](https://github.com/thedotmack/claude-mem)**
   (~86k★) — persistent cross-session memory; kills cold starts on
   long-running projects.
6. **[garrytan/gstack](https://github.com/garrytan/gstack)** (~119k★) —
   product-level gates: `/office-hours` forcing questions, 10-star UX review,
   one-command ship, weekly retro.
7. **[eyaltoledano/claude-task-master](https://github.com/eyaltoledano/claude-task-master)**
   or **[automazeio/ccpm](https://github.com/automazeio/ccpm)** — PRD →
   dependency-ordered tasks → parallel agents in worktrees.
8. **[ccusage/ccusage](https://github.com/ccusage/ccusage) (moved from ryoppippi in 2026)** — know what
   your sessions cost.
9. **[SawyerHood/dev-browser](https://github.com/SawyerHood/dev-browser)** or
   Playwright-based webapp-testing skills — give the agent eyes on the app it
   builds.

Directories to mine (with salt): [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)
(community list, one pseudonymous curator, partly self-submitted entries; the
classic canon lives in `README_ALTERNATIVES/README_CLASSIC.md`) and
[ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills)
(useful taxonomy + ~38 real local skills, but heavily Composio lead-gen and
~half its "App Automation" links are dead).

## 7. Workflow stack (Plan / Build / Ship)

A sensible composition of the above:

- **Plan**: superpowers brainstorm + write-plan; gstack `/office-hours` for
  product forcing-questions.
- **Build**: agent-skills build loop (thin slices, TDD); frontend-design for
  UI; claude-mem carrying decisions across sessions.
- **Ship**: code-review + `/security-review` (mandatory when auth/data/input
  touched) + changelog + staged rollout.

New-feature pipeline: office-hours → brainstorm → write-plan → execute-plan →
code-review → security-review → ship.

Re-entering an old codebase: load memory → retro on recent history → baseline
security scan → then per-feature pipeline.

## 8. Session memory patterns (from pro-workflow)

- Persist corrections as **one-line categorized rules**
  (category/mistake/correction) in durable storage (SQLite), auto-loaded by a
  SessionStart hook — memory must outlive the context window.
- Gate rule persistence on explicit user approval; reject vague rules
  ("write good code").
- Scope rules/research to a project slug to prevent cross-project pollution.
- Inject only top-k relevant stored knowledge per prompt (search-match), never
  dump everything.
- End sessions with a wrap-up ritual: audit changes, persist learnings, write
  a handoff doc.
- Give any autonomous loop a filesystem kill switch (STOP file) and an audit log.

## 9. Autonomous loops

For long unattended builds, the community pattern is "Ralph"
([ClaytonFarr/ralph-playbook](https://github.com/ClaytonFarr/ralph-playbook)):
run Claude Code in a loop against a plan file with explicit completion
criteria — plus the guardrails above (kill switch, budget, audit log).
`/build auto` in agent-skills is the supervised version: plan everything,
one approval, then autonomous execution.

## 10. Re-verified 2026-09-28

The catalog above was re-checked against live pages on 2026-09-28. Verdicts,
corrections (ccusage moved, `anthropics/courses` archived, tdd-guard on
maintenance), and the new candidates (Anthropic's Claude Marketplace,
karanb192/claude-code-hooks, claude-mem) are in
`../../claude-ecosystem/references/repos-and-plugins.md`.
