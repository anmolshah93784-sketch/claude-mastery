# Claude ecosystem: building blocks (verified 2026-11-16)

Every row below was read on the live docs on the date above, Claude Code
v2.1.325. Fetch any page with `Accept: text/markdown` to get plain markdown.
Index of every Claude Code page: <https://code.claude.com/docs/llms.txt>.
Platform (API) docs: <https://platform.claude.com/docs/en/>.

## 1. Models (Anthropic API, 2026-11-16)

| Model | API id | Price in/out per MTok | Context / max out | Default effort | Use for |
|---|---|---|---|---|---|
| Claude Fable 5.2 | `claude-fable-5-2` | $8 / $40 | 1M / 128K | high | Hardest reasoning, longest agentic runs. Default `fable` alias since v2.1.321 (2026-11-09); 20% below Fable 5.1, cache reads $0.20, fast mode $16 / $80. Its thinking blocks are read by no other model, and the prefix check is enforced for every account. Thinking always on, effort is the only dial. |
| Claude Opus 5.5 | `claude-opus-5-5` | $4 / $20 | 1M / 128K | **medium** | Default `opus` alias since v2.1.280. Fable-5.1-level on most work at 40% below Opus 5. Set effort explicitly; medium is one notch below what you are used to. |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | $2 / $10 | 1M / 128K | high | Daily coding, subagents, bulk work. Default `sonnet` alias since 2026-09-28 (v2.1.284). Effort recalibrated vs Sonnet 5: re-test, start at `high`. Cache reads $0.10 since 2026-10-07 (0.05x input), min cacheable prompt 512 tokens. |
| Claude Haiku 5.5 | `claude-haiku-5-5` | $0.10 / $0.50 ($0.50 / $2.50 over 100K input) | 1M / 128K | medium | Cheap workers, classification, triage, high-volume fan-out. Default `haiku` alias since v2.1.293 (2026-10-07). Adaptive thinking on by default; `budget_tokens`, `temperature`/`top_p`/`top_k` and prefill return 400. Cache reads $0.01. |

Source: <https://platform.claude.com/docs/en/about-claude/models/overview>.
Older models (Fable 5.1, Opus 5, 4.8, 4.7, 4.6, Sonnet 5, 4.6, Haiku 4.5) are still served; do not
pick them for new work unless a feature is pinned to them. Sonnet 4.5
(`claude-sonnet-4-5-20250929`) is deprecated and retires on the API on
2026-11-30; move it to Sonnet 5.5.

Claude Code aliases (`/model`): `fable`, `best`, `opus`, `sonnet`, `haiku`,
`opusplan` (Opus for plan mode, Sonnet to execute), `sonnet[1m]`, `opus[1m]`.
Effort (`/effort`): `low` · `medium` · `high` · `xhigh` · `max`; `max` is prone
to overthinking, test before adopting. Source: <https://code.claude.com/docs/en/model-config>.

## 2. Ways to run Claude (pick the surface first)

| Surface | What it is | Reach for it when | Doc |
|---|---|---|---|
| Claude app (web/desktop/mobile) | Chat plus Cowork tasks, projects, connectors, skills, artifacts (Design, Slides, Docs) in one conversation since 2026-09-16 | Thinking, writing, documents, anything not in a repo | <https://claude.com/docs/cowork/overview> |
| Claude Code CLI | The terminal agent: tools, hooks, skills, subagents, MCP, sessions | Anything touching a codebase on your machine | <https://code.claude.com/docs/en/overview> |
| Claude Code Desktop | CLI plus parallel panes with git isolation, in-app browser, computer use, iOS simulator, visual diff, scheduled tasks, side chats | Several sessions at once; GUI verification; local schedules | <https://code.claude.com/docs/en/desktop> |
| Claude Code on the web (cloud sessions) | Same agent in an Anthropic-managed container cloned from GitHub; environments control network, secrets, setup script | Work that must outlive your laptop; phone-started work; routines | <https://code.claude.com/docs/en/claude-code-on-the-web> |
| Remote Control | Drive a *local* session from phone or browser | You are away but the machine with the files is on | <https://code.claude.com/docs/en/remote-control> |
| Claude Projects (cloud) | One conversation that coordinates parallel cloud sessions sharing repos, instructions, memory | Ongoing multi-session work with one thread of control | <https://code.claude.com/docs/en/claude-projects> |
| Claude in Chrome | Browser extension; GA on all direct plans | Testing web apps, forms, scraping, debugging with console logs | <https://code.claude.com/docs/en/chrome> |
| Claude Duet (research preview, 2026-10-21) | Proactive agent app on iOS, Android and claude.ai: a morning brief from your connected apps, background checks every few hours, tasks run in its own VM browser. Pro/Max, US waitlist, shares plan limits | Hands-off personal automation from the phone | <https://claude.com/resources/articles/claude-duet> |
| Claude Tag (Slack) | `@Claude` as a channel teammate with org-governed connections | Team-visible triage, incident handling, doc Q&A | <https://claude.com/docs/claude-tag/overview> |
| GitHub Actions / GitLab CI | `claude-code-action`: `@claude` mentions, issue-to-PR, review | Repo automation that must run on every event | <https://code.claude.com/docs/en/github-actions> |
| Agent SDK (Python/TS) | Claude Code as a library: same loop, tools, hooks, subagents, sessions, MCP; you host | Your own product or service needs the harness | <https://code.claude.com/docs/en/agent-sdk/overview> |
| Managed Agents (API, beta) | Anthropic hosts the loop *and* a per-session sandbox; versioned agents, scheduled deployments, memory stores, vaults | A hosted agent with no infra to run | <https://platform.claude.com/docs/en/managed-agents/overview> |
| Messages API + Tool Runner | Raw `POST /v1/messages`; the SDK's `tool_runner` loops over your tools | Single calls, pipelines, custom agents you fully control | <https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner> |

## 3. Steering Claude Code: the extension mechanisms

Rule of thumb from the docs: CLAUDE.md is context, not enforcement. If it must
never be skipped, it is a hook.

| Mechanism | Surface | Loads when | Use for | Doc |
|---|---|---|---|---|
| CLAUDE.md / AGENTS.md | `./CLAUDE.md`, `.claude/CLAUDE.md`, `~/.claude/CLAUDE.md`; `@path` imports | Every session | What the project is, invariants, exact commands. Every line must change behaviour. | <https://code.claude.com/docs/en/memory> |
| Rules | `.claude/rules/*.md`, optional `paths:` frontmatter | Every session, or when a matching file is opened | Topic-scoped conventions (testing, security) | same |
| Auto memory | `~/.claude/...` per repo; `/memory` toggle | Every session (first 200 lines) | Claude's own notes: your preferences, corrections, project context not derivable from code | same |
| Skill | `.claude/skills/<name>/SKILL.md` (+ `references/`, `scripts/`) | On `/name`, or when Claude judges the description matches | A repeatable way of doing a kind of work. Frontmatter: `description`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `background`, `hooks`, `paths`. `$ARGUMENTS`, `$0..$N`, and `` !`cmd` `` inline shell. `/skill-doctor` shows context cost and usage. | <https://code.claude.com/docs/en/skills> |
| Subagent | `.claude/agents/<name>.md` | When Claude delegates, or via `--agent` | Isolated context for research, review, testing. Frontmatter: `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills` (preload), `mcpServers`, `hooks`, `memory: user/project/local`, `background`, `isolation: worktree`, `effort`. Background by default since 2.1.2xx; can spawn sub-subagents (5 deep). | <https://code.claude.com/docs/en/sub-agents> |
| Hook | `settings.json` → `hooks.<Event>[].{matcher, hooks[]}`; also in skill/agent frontmatter | Deterministically at the event | Gates and automation that must always happen. Events include `SessionStart`, `Setup`, `UserPromptSubmit`, `PreToolUse` (exit 2 blocks), `PermissionRequest`, `PermissionDenied`, `PostToolUse`, `PostToolUseFailure`, `PostToolBatch`, `SubagentStart/Stop`, `TaskCreated/Completed`, `Stop`, `StopFailure`, `PreCompact/PostCompact`, `FileChanged`, `ConfigChange`, `WorktreeCreate/Remove`, `PreModelSwitch`, `SessionEnd`. Prompt-based hooks let a model judge instead of a script. | <https://code.claude.com/docs/en/hooks> |
| Output style | `/output-style`; built-in **Concise** | Session | How Claude talks, not what it does | <https://code.claude.com/docs/en/output-styles> |
| Plugin | `plugin.json` + skills/agents/hooks/MCP/workflows; marketplaces | Every session where enabled (costs context every turn) | Packaging a setup for reuse or for others. `claude plugin eval` scores it against a no-plugin baseline. | <https://code.claude.com/docs/en/plugins/overview> |
| MCP server | `claude mcp add` (scopes: local, project `.mcp.json`, user); `claude mcp login`; connectors on claude.ai | Session | Access to external tools and data. Channels push events *into* a session. | <https://code.claude.com/docs/en/mcp> |
| Permissions | `permissions.allow/deny/ask` rules incl. `Tool(param:value)`; modes `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`; sandbox | Session | Auto mode = classifier reviews every call, default on Pro/Max/Team since Aug 2026. Deny rules hold in every mode. | <https://code.claude.com/docs/en/permission-modes> |
| Settings | `~/.claude/settings.json` > `.claude/settings.json` > `.claude/settings.local.json`; `/config key=value` | Session | Model, effort caps (`maxEffortLevel`), `fallbackModel`, `advisorModel`, `autoMemoryEnabled`, `promptCacheTtl` (1h) / `subagentPromptCacheTtl`, `modelPicker`, `syncClaudeAiSkills`, hooks, env | <https://code.claude.com/docs/en/settings-reference> |

Notes that trip people up (Sep 2026): the `opus` alias is Opus 5.5 with default
effort `medium`; Pro and Team Standard default to Opus, not Sonnet; a saved
effort does not carry to a newly released model; task-tracking tools
(TaskCreate, TodoWrite) are not offered on current models, so plans belong in
files; skills and plugins enabled on claude.ai appear in terminal sessions
signed in with the same account.

Added 2026-10-05 (v2.1.284–2.1.289): a project or user skill named `verify`
is run by Claude Code right before each commit (docs-only and tests-only
commits excepted); cloud sessions without the GitHub CLI get a built-in
`gh api` (REST only) through the session's GitHub proxy; Claude Mods let a
plugin add panes, bands, status lines and function hooks (the bundled
`plugin-authoring` skill writes them; CLI and desktop only); `/code-review
--max-findings <n>|all`; `claude plugin configure <plugin>`;
`CLAUDE_CODE_DISABLE_WEB_FETCH`; a background Bash command now honours
`timeout` (default 30 min, max 2 h).

Added 2026-10-12 (v2.1.290–2.1.296): the Agent tool takes an `effort`
parameter per subagent call; `autoCompactWindow` in subagent frontmatter;
`CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` pins every workflow agent to one model;
hooks accept `onFailure: \"block\"` (fail closed when the hook cannot run);
`claude plugin install --marketplace <source>`; `claude attach|logs <name>`.

**Free API credits (2026-10-07).** Max 5x ($100), Max 20x ($200) and Team
(up to $500 pooled) get monthly Claude API credits. They cover the API,
Managed Agents, the Agent SDK and the playground, not Claude Code; no
rollover; Pro is not eligible. Claim once by linking a Console organization
(Settings > Billing on claude.ai, in a web browser). This is the free route
for any project here that calls the API. <https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers>

**API version `2026-10-21` (2026-10-21).** New major SDKs send it by default:
Python 2.0.0, TypeScript 1.0.0, `ant` CLI 2.0.0 (Apache 2.0). It removes
`temperature`/`top_p`/`top_k` (400 on the API, gone from the SDKs), rejects
`document` blocks in assistant messages and `citations` in user messages,
removes Text Completions, and sends keys as `Authorization: Bearer`. Pin
`anthropic<2` until code is migrated; `/claude-api api-version` does the move.
<https://platform.claude.com/docs/en/api/migration-2026-10-21>

## 4. Scaling work: who holds the plan

From <https://code.claude.com/docs/en/workflows>:

| | Subagents | Skills | Agent teams | Workflows |
|---|---|---|---|---|
| What | A worker Claude spawns | Instructions Claude follows | A lead supervising peer sessions | A script the runtime executes |
| Who decides next | Claude, turn by turn | Claude | The lead | The script |
| Scale | A few per turn | same | A handful of long-running peers | Dozens to hundreds per run |
| Best for | Focused tasks, only the result matters | Repeatable procedure | Work needing discussion and challenge | Audits, migrations, cross-checked research, adversarial review |

- **Workflows**: `/workflows` to run bundled ones, "write a workflow" in a
  prompt, or the `ultracode` keyword to let Claude decide. Saved under
  `.claude/workflows/`, resumable, distributable in plugins.
- **Agent teams**: shared task list, direct messaging, quality gates via
  `TeammateIdle`/`TaskCompleted` hooks. <https://code.claude.com/docs/en/agent-teams>
- **Cross-session messaging**: sessions on one machine, other machines, or the
  cloud can message each other (`ListAgents`, `SendMessage`). <https://code.claude.com/docs/en/cross-session-messaging>
- **Worktrees**: `--worktree`, `isolation: worktree` on subagents, Desktop
  parallel panes. <https://code.claude.com/docs/en/worktrees>
- **Checkpoints**: `/rewind`, "Summarize up to here", `/fork` to branch a
  conversation into a background session. <https://code.claude.com/docs/en/checkpointing>

## 5. Keeping Claude working without you

| Need | Mechanism | Doc |
|---|---|---|
| Keep this session going until a condition holds | `/goal <condition>`; a separate evaluator checks after every turn; `--goal` for `-p` | <https://code.claude.com/docs/en/goal> |
| Re-run a prompt on an interval inside a session | `/loop [interval] <prompt>`; self-paces without an interval | <https://code.claude.com/docs/en/scheduled-tasks> |
| Run after every turn in every session | `Stop` hook (prompt-based hooks can judge) | <https://code.claude.com/docs/en/hooks-guide> |
| Scheduled work with no machine on | **Routines** (cloud): cron, API trigger, or GitHub event; fresh clone; pushes to `claude/*`; 1-hour minimum; daily run cap; `/schedule` in the CLI | <https://code.claude.com/docs/en/routines> |
| Scheduled work needing local files | Desktop scheduled tasks (1-minute minimum, optional worktree) | <https://code.claude.com/docs/en/desktop-scheduled-tasks> |
| React to external events | Channels (MCP server pushes CI, chat, monitoring into a session) | <https://code.claude.com/docs/en/channels> |
| Hosted agent on a schedule, no Claude Code at all | Managed Agents scheduled deployments | <https://platform.claude.com/docs/en/managed-agents/scheduled-deployments> |
| Watch a PR to green | Cloud session `subscribe_pr_activity`; GitHub Action review; `/autofix-pr` | <https://code.claude.com/docs/en/code-review> |

## 6. Verification and review

| Tool | What | Doc |
|---|---|---|
| `/code-review [level]` | Correctness review of the diff; `--comment` posts to the PR, `--fix` applies | <https://code.claude.com/docs/en/code-review> |
| `/code-review ultra` (ultrareview) | Fleet of bug-hunting agents in the cloud; `claude ultrareview` for CI | <https://code.claude.com/docs/en/ultrareview> |
| `/security-review`, Claude Security plugin | Vulnerability scan of the changes / whole codebase | <https://code.claude.com/docs/en/security> |
| `/simplify` | Reuse, simplification, efficiency pass | built-in skill |
| Advisor | A stronger model consulted at key moments (`/advisor`, `advisorModel`, `--advisor`) | <https://code.claude.com/docs/en/advisor> |
| `/doctor`, `/doctor prompt-audit`, `/skill-doctor`, `claude plugin eval` | Setup checkup; audit CLAUDE.md/skills/agents for stale prompting patterns; skill cost and usage; plugin scoring | <https://code.claude.com/docs/en/plugin-evals> |
| Computer use, Chrome, Desktop browser, iOS simulator | Let Claude *see* the result instead of assuming | <https://code.claude.com/docs/en/computer-use> |
| Artifacts | Publish output as a live page: dashboards, digests, comment threads Claude answers, MCP-connector-backed data, a shared database (`ArtifactData`) | <https://code.claude.com/docs/en/artifacts> |

## 7. Headless and programmatic

- `claude -p "prompt" --output-format json|stream-json --json-schema ...`,
  `--bare` for fastest start, `--allowedTools`, `--permission-mode`,
  `--permission-prompts none` (unattended: auto-deny what would prompt while
  auto mode still decides), `--restricted` (no command tools, settings files
  ignored), `--append-system-prompt`, `--agents '{...}'`, `--resume`,
  `--continue`, `--from-pr`, `--goal`. <https://code.claude.com/docs/en/headless>
- Agent SDK: `query(prompt, options)` in Python or TypeScript with the same
  hooks, subagents, sessions, MCP. <https://code.claude.com/docs/en/agent-sdk/overview>
- Messages API essentials for builders: tool use, `strict: true`, structured
  outputs (`output_config.format`), prompt caching (`cache_control`, model-scoped),
  effort (`output_config.effort`), adaptive thinking, compaction (beta) and
  context editing, memory tool, code execution / web search / web fetch server
  tools, Files API and Skills API (GA), MCP connector, batches (50% off),
  task budgets (beta), mid-conversation system messages, advisor tool.
  Start at <https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview>.
- Fable 5.2, Opus 5.5 and Sonnet 5.5 specifics: thinking cannot be disabled
  (on Sonnet 5.5 the lowest setting is `thinking: {"type": "between_tools"}`,
  `high` effort or below), forced `tool_choice` is rejected, non-default
  `temperature`/`top_p`/`top_k` return 400 on Sonnet 5.5, thinking blocks are bound to the model and the
  conversation ("preserved thinking"), handle `stop_reason: "refusal"` and
  enable server-side fallbacks. Details in the bundled `claude-api` skill.

## 8. Where to read first

| Question | Page |
|---|---|
| What changed this week in Claude Code | <https://code.claude.com/docs/en/whats-new> (weekly digest) and <https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md> |
| What changed in the API | <https://platform.claude.com/docs/en/release-notes/api> |
| What changed in the Claude app | <https://docs.claude.com/en/release-notes/claude-apps> |
| How Anthropic itself works with Claude Code | <https://code.claude.com/docs/en/best-practices>, <https://www.anthropic.com/engineering> |
| Model and effort choice | <https://claude.com/blog/claude-model-and-effort-level-in-claude-code> |
