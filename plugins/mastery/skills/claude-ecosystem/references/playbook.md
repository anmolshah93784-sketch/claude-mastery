# The power-user playbook: how to work so Claude compounds

"Using Claude like Google" means one prompt, one answer, nothing retained,
nothing verified, nothing automated. The alternative is a system: state that
persists, work that verifies itself, and automation that runs while you sleep.
Every pattern below maps to a mechanism in `building-blocks.md`.

## Principle 1: Write the plan down, then let Claude execute it

- Start real work in **plan mode** (`Shift+Tab`, or `permissionMode: plan`).
  Read, discuss, agree; then switch to `auto` and let it run.
- Non-trivial features get a spec and a task list *in the repo*
  (`docs/spec.md`, `docs/plan.md`). The in-session task tools are no longer
  offered on current models, and a file is what a future session, a routine,
  or a teammate can resume against. The `project-kickstart`
  skill in this repo enforces Define → Plan → Build → Verify → Review → Ship.
- Long tasks: state the full spec up front and run at `high`/`xhigh` effort.
  Fable 5.2 and Opus 5.5 do better with a complete brief than with drip-fed
  corrections.
- Pick model and effort *before* the first prompt and keep them for the
  session: the prompt cache is model-scoped and expires after an hour of
  idleness. `/cost` names the cause of a miss; `/compact` before a break.

## Principle 2: Make the repo teach every session

- `CLAUDE.md`: only lines that change behaviour. Point to files and commands
  rather than pasting them. `.claude/rules/` for topic files, `paths:` to scope
  them.
- **Auto memory** is on: correct Claude in words once and it records the
  correction. Check `/memory` occasionally; prune what is wrong.
- **Skills** for every recurring procedure you catch yourself re-explaining
  (release, digest, review checklist). Description = when to use it. Put
  deterministic steps in `scripts/`, not in prose.
- **Subagents** with `memory: project` for specialists that should get
  smarter over time (a reviewer, a researcher, a domain expert).
- Run `/doctor prompt-audit` after model upgrades: it flags instructions
  written for older models.

## Principle 3: Verify, never assume

- A change is done when it is *observed* working: tests run, app launched,
  screenshot taken (`run` skill, Chrome, Desktop browser, iOS simulator,
  computer use).
- Every PR: `/code-review` at least; `/code-review ultra` before merging
  anything risky; `/security-review` when auth, data, or input handling
  changed.
- Fresh eyes: a review subagent, or a second session, or an adversarial
  workflow (reviewers doubt each other's findings before reporting).
- Use the **advisor** (`/advisor`) when the main model is Sonnet and the
  decision is architectural.

## Principle 4: Parallelise deliberately

| Situation | Use |
|---|---|
| A side task whose result you need in this conversation | Subagent (background by default; fork mode inherits context) |
| Several independent features | Desktop parallel panes / `--worktree` sessions; cloud sessions from your phone |
| A repo-wide audit or migration touching hundreds of files | Dynamic workflow (`/workflows` or ask for one with `ultracode`) |
| Work that needs agents to argue | Agent team |
| A long build you want to babysit from elsewhere | Cloud session + Remote Control + push notifications |

Keep the main session's context clean: delegate reading-heavy work, and use
`/context` and `/usage` to see what is eating the window and the plan limits.

## Principle 5: Automate the boring loop

- **Routines** for anything periodic that needs no local files: weekly
  ecosystem digest (this repo), nightly test triage, dependency audits, PR
  babysitting, morning briefs. They push to `claude/*` branches and can notify
  by push or email.
- **Desktop scheduled tasks** when the job needs local files or tools.
- **Hooks** for things that must always happen: block force-push, run the
  linter after edits, load a handoff note at session start, persist a summary
  at `Stop`.
- **`/goal`** for "keep going until CI is green / until the benchmark passes".
- **Channels** to push CI results or alerts into a live session instead of
  polling.

## Principle 6: Build products with the same primitives

- Prototype in Claude Code; ship with the **Agent SDK** when you host, or
  **Managed Agents** when you want Anthropic to host the loop and sandbox
  (scheduled deployments, memory stores, vault credentials).
- Publish internal tools as **artifacts** (live pages with a shared database,
  comments Claude answers, connector-backed data) before building a UI.
- Package your setup as a **plugin** once two people or two repos need it;
  score it with `claude plugin eval` so changes do not regress it.
- On the API: prompt caching first, effort second, model third. Structured
  outputs instead of prefill. Batches for anything not latency-sensitive.

## Principle 7: Stay ahead on purpose

- `/claude-updates` weekly (automated by the routine): what shipped, what to
  adopt, applied to this repo's own docs the same day.
- Read the **weekly dev digest** page, not just the changelog; it is curated
  for "what changes how you work".
- Once a quarter re-run the verification report in `project-kickstart` on the
  community tools list; the ecosystem churns.
- When a model ships: update `building-blocks.md`, re-baseline effort
  (defaults moved: Opus 5.5 is `medium`), and run `/doctor prompt-audit`.

## Daily and weekly rhythm

**Each session**: read the SessionStart banner (latest digest), plan, execute
in auto mode, verify, commit small, end with a handoff note if unfinished.

**Each week** (Monday, automated): digest lands in `docs/claude-updates/`;
read the Adopt-now list; spend 30 minutes trying one new capability for real.

**Each month**: prune auto memory and skills (`/skill-doctor`), review
routines' run history and cost (`/usage`, claude.ai/settings/usage), retire
what you no longer use.
