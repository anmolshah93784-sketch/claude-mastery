# What's new (rolling, rewritten by /claude-updates)

Last sweep: 2026-11-30. Digests with sources: `docs/claude-updates/`.

## Since last sweep (rolling 90 days, July → early October 2026)

**Models.** Fable 5.2 (2026-11-09) is the `fable` alias at $8 / $40, down from
$10 / $50. Opus 5.5 (2026-09-22) is the `opus` alias: $4 / $20, 1M context,
default effort `medium`, thinking always on. Fable 5.1 (2026-09-01) is the top
model at $10 / $50 with $0.25 cache reads. Sonnet 5.5 (2026-09-28) is the
`sonnet` alias: $2 / $10, 1M context, default effort `high` (recalibrated from
Sonnet 5), no `disabled` thinking (use `between_tools`), no forced tool choice.
Sonnet 5.5 cache reads dropped to $0.10 (2026-10-07). Haiku 5.5
(2026-10-07) is the `haiku` alias: $0.10 / $0.50, 1M context, default effort
`medium`. Sonnet 4.5 retires on the API 2026-11-30. Max and Team plans now
include monthly API credits ($100 to $500). API version `2026-10-21` with
major SDKs (Python 2.0, TypeScript 1.0) drops sampling parameters. Opus 5 (July) is already the
previous generation. Opus 4.1 retired.

**Claude Code.** Auto mode is the default permission mode, now with the
server-side classifier; default model on Pro/Team Standard is Opus; fork mode
lets subagents inherit the conversation; cross-session messaging; AGENTS.md
support; claude.ai skills and plugins sync into the terminal; task-tracking
tools no longer offered on current models (plans go in files); `/doctor
prompt-audit`; `claude plugin eval`; `/skill-doctor`; `maxEffortLevel`;
`promptCacheTtl` and cache-miss causes in `/cost`; `--permission-prompts none`
and `--restricted` for unattended runs; `omitClaudeMd`; `/claude-api upgrade`
and `cost-optimize`; `/design` artboards; Concise output style; Desktop
`/resume` of CLI sessions, in-app browser, background computer use, live
`/diff`; self-hosted cloud environments (Team/Enterprise). Early October: a
skill named `verify` runs before every commit; built-in `gh api` in cloud
sessions; Claude Mods (plugin panes, bands, status lines; CLI and desktop);
`/code-review --max-findings`; `claude plugin configure`; per-call subagent
`effort`; hooks with `onFailure: "block"`; idle compaction (terminal);
fork subagents on by default in every surface; fast mode GA for Opus 5.5 on
the API (fast mode on Opus 4.8 ends 2026-11-30); cloud routines take an
effort level; `CLAUDE_CODE_SUBAGENT_EFFORT`; MCP tasks run in the background;
`permissions.denyInsteadOfPrompting`; `/claude-api latency-optimize`.

**Claude app.** Artifacts install as desktop apps (beta); file transfer with
connectors (beta); skills over MCP (beta). Refreshed Claude Mobile (iOS 26+); computer use from web and
mobile for Team/Enterprise; Desktop release channels. Personal Finance beta (Pro/Max/Ultra, US). Claude Duet (2026-10-21), a proactive agent app for Pro and
Max (US waitlist). Docs, Slides and Design artifacts out of beta on every plan
(Free included); standalone claude.ai/design closes 2026-12-14. Cowork merged into every conversation; Design, Slides and Docs
artifacts from any conversation including Claude Code; categorized editable
memory across chat and Cowork; plugin developer portal for the Claude
directory; Claude in Chrome GA.

**API and platform.** Message threads (beta, 2026-11-02): the API keeps
the conversation server-side so each request sends only new messages. Files API, Skills API, computer use toolset GA; browser
use toolset; cache diagnostics GA; compaction on demand (beta); inline tool
definitions in mid-conversation system messages (beta); per-message effort and
turn-scoped system messages (beta); server-side fallbacks `"default"`; Python
SDK 1.x on `httpx2`. Managed Agents: `ant apply` with lockfile, `auto`
permission policy, terminal attach, session budgets, advisor roster entry,
skills from a mounted repo, memory stores in self-hosted sandboxes.

**Also live for Pro/Max (added 2026-09-28).** Channels (research preview):
`claude --channels plugin:telegram@claude-plugins-official` (also discord,
imessage) pushes messages into a running session. Claude Projects (public
beta): one conversation coordinating parallel cloud threads. The Claude
Marketplace (2026-09-23) is the official catalog for connectors and plugins.

## Adopted in this repo

- 2026-10-12: `mastery` 0.3.3: Haiku 5.5 and the API credits in the model
  map; the sweep reads the Claude blog's new layout.

- 2026-10-05: `mastery` 0.3.2 adds the `verify` skill (the pre-commit gate
  Claude Code now calls), Sonnet 5.5 in the model tables, and hook paths
  anchored to `$CLAUDE_PROJECT_DIR` so a `cd` cannot disable them.

- 2026-09-28: `mastery` 0.2.0 bundles nine official plugins as dependencies (security scan, security guidance, code review, PR review toolkit, commit commands, CLAUDE.md management, Pyright LSP, Playwright, Context7); one install brings all ten.

- 2026-09-28: verified repo and plugin catalog in `repos-and-plugins.md`;
  block/buzz assessed as watch.

- 2026-09-26: model table and mechanism map rebuilt from the live docs;
  weekly sweep routine; bash guard hook; `ecosystem-scout` subagent.

## Earlier in 2026 (one-liners, from the Claude Code weekly digest)

- Wk 27 (Jul 3): Sonnet 5 default on Pro; Claude in Chrome GA; subagents background by default.
- Wk 22–26 (Jun): Opus 4.8; dynamic workflows; security-guidance plugin; artifacts beta; `/cd`; sub-subagents; `fallbackModel`; `claude mcp login`.
- Wk 18–21 (May): agent view (`claude agents`); `/goal`; `/code-review`; `/usage` breakdown; `claude ultrareview` for CI; plugins from zip/URL.
- Wk 13–17 (Apr): auto mode research preview; computer use in the CLI; Ultraplan; Monitor tool; `/loop` self-pacing; Opus 4.7 with `xhigh`; Routines; `/ultrareview`; custom themes.
