---
name: claude-updates
description: Sweep every primary Claude source (Claude Code changelog and weekly dev digest, API and Claude-app release notes, Agent SDK and Anthropic SDK changelogs, Anthropic news/engineering/Claude blogs) for what shipped since the last recorded check, then write a dated digest under docs/claude-updates/ that says what changed, why it matters to this workspace, and what to adopt. Use when asked "what's new in Claude", "anything new this week", or when the weekly update routine fires.
argument-hint: "[--since-days N]"
allowed-tools: Bash(python3 .claude/skills/claude-updates/scripts/check_updates.py*), Bash(python3 plugins/mastery/skills/claude-updates/scripts/render_digest.py*), Bash(bash plugins/mastery/scripts/selfcheck.sh*), Bash(git *), Read, Write, Edit, WebFetch
effort: high
user-invocable: false
---

# Claude ecosystem update sweep

You are producing the digest a power user reads on Monday morning to stay ahead
of the Claude ecosystem. The mechanical part is a script; the judgement is yours.

## 1. Collect (deterministic)

```bash
python3 .claude/skills/claude-updates/scripts/check_updates.py $ARGUMENTS
```

- The script compares 12 primary sources with `docs/claude-updates/state.json`
  and prints every entry newer than the stored markers, grouped by source.
  It never touches the state file unless `--commit-state` is passed.
- Sources with `**ERROR:**` mean a fetch failed or a page's structure changed.
  Say so in the digest under "Sources not checked"; never invent content for them.
- First run in a fresh checkout with no state file: pass `--since-days 14`
  (default) or larger; the script then reports only entries inside that window.

## 2. Judge

Read the report and sort every item into exactly one bucket:

| Bucket | Test |
|---|---|
| **Adopt now** | Changes how work in this workspace should be done this week (new tool, new mode, a default that changed, a deprecation that breaks something here). |
| **Know about** | Real capability or model change worth one sentence, but no action here. |
| **Noise** | Bug fixes, enterprise/admin-only, third-party-provider-only, marketing posts. List counts only. |

For each **Adopt now** item write: what changed, the exact surface (flag,
setting key, slash command, API field), the doc link the script printed, and
the concrete change to make in this repo (edit a skill, add a hook, update
`references/building-blocks.md`, update the model table, etc.). Apply those
changes to the repo's own docs in the same run when they are documentation
edits; do not change project code.

When a model changes (new model, price change, default change), update the
model table in `.claude/skills/claude-ecosystem/references/building-blocks.md`
and check the fetched models page before writing numbers:
`https://docs.claude.com/en/docs/about-claude/models/overview` (request it with
`Accept: text/markdown`).

## 3. Write

Create `docs/claude-updates/YYYY-MM-DD.md` (today's date, UTC) with this shape:

```markdown
# Claude ecosystem digest — YYYY-MM-DD
Window: <previous check date> → <today>. Sources: N checked, M errored.

## Adopt now
- **<item>** — what changed. Surface: `...`. Do: <change in this repo>. [doc](url)

## Know about
- <one line each, with link>

## Sources not checked
- <source: reason>   (omit section if none)

## Noise
<n> bug-fix or out-of-scope entries skipped (Claude Code x, SDKs y, ...).
```

Then prepend a two-line entry (date + top adoption) to the "Log" section of
`docs/claude-updates/README.md`, and rewrite the "Since last sweep" section of
`.claude/skills/claude-ecosystem/references/whats-new.md` so it describes the
current quarter accurately (rolling; drop items older than ~90 days into the
"Earlier in 2026" list as one-liners).

## 3b. Upgrade the plugin itself

On the first sweep of each month also re-verify
`plugins/mastery/skills/claude-ecosystem/references/repos-and-plugins.md`:
delegate to `ecosystem-scout` to re-fetch each row's page, move rows between
adopt / watch / skip only on evidence, and add anything the digest's
Adopt-now items name (a new official plugin, a new marketplace). Never add a
repository you could not fetch.

The digest is only useful if the plugin under `plugins/mastery/` moves with
it. Walk this checklist for **every Adopt-now item**:

- **(a) New model, price, or default effort** → patch the model table in
  `plugins/mastery/skills/claude-ecosystem/references/building-blocks.md` and
  `references/new-project-recipe.md`. Agents use aliases (`opus`, `sonnet`)
  so they track new releases automatically, but check the `model:` and
  `effort:` lines of every `plugins/mastery/agents/*.md` against the new
  defaults.
- **(b) New or renamed CLI flag, slash command, hook event, skill or agent
  frontmatter field** → update the mechanism tables in `building-blocks.md`
  and every skill or agent that still uses the old surface.
- **(c) Deprecated or removed feature** → remove it from skills, agents,
  hooks and docs the same day; do not leave a "still works for now" note.
- **(d) New capability worth wiring** (new tool, connector, workflow
  primitive) → add it to `docs/claude-updates/adoption-log.md` as
  "candidate" with a one-line plan. Implement it in the same run only if it
  is a documentation or configuration change under 50 lines; otherwise leave
  it as a candidate for the user's next `/do`.

Then:

1. `bash plugins/mastery/scripts/selfcheck.sh` and fix anything red (tests,
   ruff, manifest validation, workflow syntax, JSON, frontmatter). If it is
   still red after one fix attempt, revert the adoption edits with
   `git checkout -- plugins/mastery .claude`, keep the digest, and write
   "Adoption blocked: <reason>" in the digest's Adopt-now section and in the
   adoption log. An unattended run never leaves the plugin broken.
2. If any file under `plugins/mastery/` changed, bump the patch version in
   `plugins/mastery/.claude-plugin/plugin.json`.
3. Append a dated row to `docs/claude-updates/adoption-log.md`: what was
   adopted, what was left as a candidate, the version bumped to (or
   "unchanged").

## 3c. Publish the phone page

```bash
python3 plugins/mastery/skills/claude-updates/scripts/render_digest.py --out <scratchpad>/digest.html
```

Republish that file with the Artifact tool to the fixed URL
<https://claude.ai/artifact/65KyhgSWGj6c8a2U2No51G> (pass `url`, omit
`icon`) so the address never changes. Read it first (`action: "read"` on
that URL): a publish to an artifact this conversation has not viewed is
refused. The live page is only the previous render, so the new render
replaces it; publish again unchanged if the first attempt is refused. The phone-summary routine reads that
page at 07:32 UTC on Mondays; if publishing fails, say so in the report
rather than creating a new artifact.

## 4. Commit the markers, the digest and the plugin

```bash
python3 .claude/skills/claude-updates/scripts/check_updates.py --commit-state > /dev/null
git add docs/claude-updates docs/claude-updates/adoption-log.md plugins/mastery
git commit -m "Claude ecosystem digest YYYY-MM-DD: <top adoption in a few words>"
```

`plugins/mastery` covers the ecosystem references (`whats-new.md`,
`building-blocks.md`), which `.claude/skills` only symlinks to.

Push only when the invoking context says to (the weekly routine does; an
interactive `/claude-updates` leaves the commit local for the user to push).

## 5. Report

Finish with at most seven lines: the Adopt-now items (one line each), the digest
path, the plugin version (bumped or unchanged) and selfcheck result, and any
source that errored. Nothing else.

## Rules

- Primary sources only. If a blog link needs context, fetch that page; do not
  search the wider web for commentary.
- Never delete or rewrite older digests.
- Do not touch `state.json` by hand; only the script writes it.
- If the script itself fails (traceback), fix the parser if the cause is an
  obvious page-structure change, otherwise report the failure and stop.
