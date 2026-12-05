# Repositories, marketplaces and plugins worth having (verified 2026-10-05)

Every row was checked on the live page that day (raw READMEs, marketplace
manifests, docs). Star counts are only quoted where a page showed them.
Verdicts are for a solo Pro/Max developer who already runs the `mastery`
plugin, on subscription billing, with no API key.

## Adopt now (all free with the subscription)

| What | Why | Install |
|---|---|---|
| **`claude-plugins-official`** (auto-registered): `claude-security`, `code-review`, `pr-review-toolkit`, `commit-commands`, `claude-md-management`, `pyright-lsp` | Anthropic-maintained; `claude-security` v0.12.0 replaces the dormant security-review action; the LSP gives Python type feedback to every edit here | Installed automatically as dependencies of `mastery` (with `security-guidance`, `playwright`, `context7`); enabled for this workspace via `enabledPlugins`. Cloud caveat: the cloud-environments doc (2026-10-05) says a cloud session does not install a repo's `enabledPlugins`; this workspace's web sessions did load all nine official ones (third-party ones never), so treat that as undocumented behaviour that may stop. The vendored `.claude/skills`, `agents` and `hooks` are the part guaranteed on web and mobile |
| **`claude-api` skill** | The maintained API and SDK docs skill (Opus 5.5, Fable 5.2, `prompt-audit`, `cost-optimize`, SDK 1.x guide) | Already bundled with Claude Code; no install. The same skill is published in `anthropics/skills` for other surfaces |
| **ccusage** (moved: `ccusage/ccusage`) | Usage and cost visibility across Claude Code and other agents; zero overlap with anything else | `npx ccusage@latest` |
| **Claude Academy** (academy.claude.com) | Anthropic's free courses; the old `anthropics/courses` repo was archived 2026-09-15 | `academy-guide` skill in `anthropics/skills` |

## Bundled with `mastery` since 0.3.0 (installed by its bootstrap)

`claude-mem` and `guard-pack` moved here from Candidates on 2026-09-28. Both
load only in the installed Claude Code (desktop or terminal), never on web.

| What | Adds | Install |
|---|---|---|
| **thedotmack/claude-mem** (v13.31.0, 2026-10-05) | Persistent cross-session memory beyond auto memory | `/plugin marketplace add thedotmack/claude-mem`, or `npx claude-mem install` |
| **guard-pack** from karanb192/claude-code-hooks (active, last commit 2026-10-04) | Seven guards: secrets, protected branches, test deletion, config tampering, spawn caps, dangerous and case-collision deletes | `/plugin install guard-pack@claude-code-hooks` |

## Candidates (try one, keep it only if it earns its context cost)

| What | Adds | Install | Caveat |
|---|---|---|---|
| **karanb192/claude-code-hooks** | 22 installable hook plugins (OWASP-mapped guards, session lifecycle, config-change monitoring), 1,900+ tests | `/plugin marketplace add karanb192/claude-code-hooks` then `/plugin install <name>@claude-code-hooks` | Cherry-pick single guards; the `mastery` guard already covers destructive git and curl-pipe-shell |
| **`project-artifact@claude-plugins-official`** (Anthropic) | Publishes a self-contained project status page to a private claude.ai artifact, readable on web and mobile | `/plugin install project-artifact@claude-plugins-official` | Needs a claude.ai login; overlaps the digest page this setup already publishes |
| **anthropics/claude-cookbooks** | `claude_agent_sdk/`, `managed_agents/`, `patterns/agents/` recipes (Sep 2026: scheduled repository reviewer, multi-agent teams under budgets, Admin API) | clone and browse the tree; the README table of contents is stale | Reference, not an install |

## Watch (real, not for this setup today)

| What | Verdict |
|---|---|
| **block/buzz** (Apache-2.0, 122 releases, latest desktop-v0.5.26 on 2026-09-29) | Self-hosted workspace on a Nostr relay where humans and agents (Claude Code via `@agentclientprotocol/claude-agent-acp`, Codex, Goose) share signed channels, git events, workflows and one audit log. Needs Docker + Postgres + Redis + MinIO, the harness uses `ANTHROPIC_API_KEY` (API billing), and the README says not production-ready (approval gates, DMs from workflows, push notifications unfinished). For one developer, cross-session messaging, channels, routines and Projects already cover the need on the subscription. Revisit if you run several agent brands with a team that needs one audit log. |
| **obra/superpowers**, **addyosmani/agent-skills**, **garrytan/gstack**, **rohitg00/pro-workflow** | Full methodologies that overlap `/do`, the agents and `project-kickstart`; installing one on top gives two competing procedures. Mine their checklists as reading. |
| **eyaltoledano/claude-task-master**, **automazeio/ccpm** | Only if you want GitHub-Issues-driven task tracking; the planner plus `docs/plan.md` covers it here. |
| **nizos/tdd-guard** → **nizos/probity** | Sound deterministic TDD gate; its README says new projects should start on Probity (`npm install -D @nizos/probity`, MIT); TDD Guard stays maintained. |
| **ClaytonFarr/ralph-playbook** | Unattended long loops; `/goal` and routines do this inside Claude Code now. Pattern reference only. |
| **anthropics/claude-agent-sdk-demos** | Official sample apps; explicitly demo-only. |
| **Claude Mods** (v2.1.287+, incl. the built-in `cc-plugin-you-should-know@builtin`) | Plugins that draw panes, bands and status lines; terminal and desktop only, so nothing for a web-only setup. <https://code.claude.com/docs/en/plugins/mods/overview> |
| **Claude Marketplace** (claude.com/marketplace, 2,000+ connectors and plugins, 341 Claude Code plugins on 2026-10-05; claude.com/marketplace/plugins for the Claude Code catalog with "Anthropic verified" badges) | Check it before any community marketplace; the "Claude Code" button on a listing copies the install command. |

## Skip

| What | Why |
|---|---|
| **anthropics/claude-code-security-review** | Dormant since 2026-02-11, default model retired; use the `claude-security` plugin |
| **SawyerHood/dev-browser** | The official `playwright` plugin (a `mastery` dependency) already gives Claude eyes on the app |
| **ComposioHQ/awesome-claude-skills** | App-action skills through Composio's gateway; lead-gen heavy, many dead links |
| **xiaolai/claude-plugin-marketplace** | Value is Codex-CLI cross-porting |
| **anthropics/courses** | Archived; see Claude Academy |
| **`receipts`**, **`session-report`** (official) | Read local `~/.claude/projects` history; a fresh cloud session has none |
| **`mcp-tunnels`**, **`code-modernization`** (official) | Research preview needing Docker; legacy migration, not relevant here |
| **karanb192/claude-code-mods** | Small (35 stars) and Mods do not reach web sessions |
| **knowledge-work-plugins**, **life-sciences** marketplaces | Real and official, not relevant to a trading and Jira workspace |

## Corrections since the 2026-07-03 catalog

- `ryoppippi/ccusage` is now `ccusage/ccusage`.
- `anthropics/courses` archived 2026-09-15; `academy.claude.com` replaces it.
- `nizos/tdd-guard` is on maintenance track.
- The plugin catalog lives at `claude.com/marketplace/plugins`; the docs page
  `code.claude.com/docs/en/claude-directory` is the `.claude` folder reference, not a plugin list.
- Reserved official marketplace names (do not reuse): `claude-plugins-official`,
  `anthropic-agent-skills`, `knowledge-work-plugins`, `life-sciences`, `claude-community`, and others listed at
  <https://code.claude.com/docs/en/plugins/security#official-marketplace-names>.
