# claude-mastery

Source of the `mastery` Claude Code plugin and the marketplace that ships it.

- Plugin: `plugins/mastery/` (skills, agents, workflows, hooks, scripts, evals).
  Its README holds the full table of contents.
- Marketplace manifest: `.claude-plugin/marketplace.json`.
- Check everything: `bash plugins/mastery/scripts/selfcheck.sh` (must end
  `selfcheck: all green` before any commit).
- Facts about Claude go in `plugins/mastery/skills/claude-ecosystem/references/`
  with the doc URL they came from.
- Keep `plugins/mastery/templates/github/*.yml` identical to `.github/workflows/`
  (selfcheck compares them).
