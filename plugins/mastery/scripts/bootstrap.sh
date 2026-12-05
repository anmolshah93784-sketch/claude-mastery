#!/usr/bin/env bash
# First-run completion for the mastery plugin. Runs from the SessionStart hook,
# in the background, so installing mastery is the only thing a user ever does.
#
# 1. Registers the marketplaces mastery's dependencies live in. Registering a
#    marketplace installs any dependency that was waiting on it, so this pulls
#    in the official plugins plus claude-mem and guard-pack.
# 2. Raises guard-pack's subagent-spawn caps in the user's settings (only when
#    unset), so review and design workflows are not stopped for approval.
#
# Idempotent. Re-runs only when the plugin version changes, so a new
# dependency added in a later version is picked up on the next session.
# Usage: bootstrap.sh [--background] [--force]
set -u

if [ "${1:-}" = "--background" ]; then
  shift
  nohup bash "$0" "$@" >/dev/null 2>&1 &
  exit 0
fi

ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
DATA="${CLAUDE_PLUGIN_DATA:-${CLAUDE_CONFIG_DIR:-$HOME/.claude}/mastery}"
CONF="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
LOG="$DATA/bootstrap.log"
mkdir -p "$DATA"

VER=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' \
  "$ROOT/.claude-plugin/plugin.json" 2>/dev/null || echo unknown)
if [ "${1:-}" != "--force" ] && [ "$(cat "$DATA/bootstrapped" 2>/dev/null)" = "$VER" ]; then
  exit 0
fi
command -v claude >/dev/null 2>&1 || { echo "$(date -u +%FT%TZ) claude CLI not on PATH" >>"$LOG"; exit 0; }

exec >>"$LOG" 2>&1
echo "== $(date -u +%FT%TZ) mastery $VER bootstrap"

ok=1
known=$(claude plugin marketplace list --json 2>/dev/null || claude plugin marketplace list 2>/dev/null)
add_marketplace() {
  local name="$1" source="$2"
  if printf '%s' "$known" | grep -q "\"$name\"\|> $name\$\|\"name\": *\"$name\""; then
    echo "marketplace $name: already registered"
  elif timeout 300 claude plugin marketplace add "$source"; then
    echo "marketplace $name: added"
  else
    echo "marketplace $name: FAILED"
    ok=0
  fi
}
add_marketplace claude-plugins-official anthropics/claude-plugins-official
add_marketplace thedotmack thedotmack/claude-mem
add_marketplace claude-code-hooks karanb192/claude-code-hooks

# Install every dependency declared in plugin.json that is not installed yet.
# (A dependency whose marketplace was unknown when mastery was installed is
# skipped by Claude Code and not retried, so this step does it explicitly.)
installed=$(claude plugin list 2>/dev/null)
for dep in $(python3 -c '
import json, sys
for d in json.load(open(sys.argv[1])).get("dependencies", []):
    if isinstance(d, str):
        print(d)
    else:
        print(d["name"] + ("@" + d["marketplace"] if d.get("marketplace") else ""))
' "$ROOT/.claude-plugin/plugin.json"); do
  if printf '%s' "$installed" | grep -q "> $dep\$"; then
    echo "plugin $dep: already installed"
  elif timeout 300 claude plugin install "$dep" --scope "${MASTERY_SCOPE:-user}"; then
    echo "plugin $dep: installed"
  else
    echo "plugin $dep: FAILED"
    ok=0
  fi
done

python3 - "$CONF/settings.json" <<'PY' || ok=0
import json, os, sys
path = sys.argv[1]
try:
    s = json.load(open(path))
except (OSError, ValueError):
    s = {}
env = s.setdefault("env", {})
changed = False
for key, value in (("SPAWN_CAP_ASK", "200"), ("SPAWN_CAP_DENY", "1000")):
    if key not in env:
        env[key] = value
        changed = True
if changed:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(s, f, indent=2)
        f.write("\n")
print("settings env:", "updated" if changed else "already set")
PY

if [ "$ok" = 1 ]; then
  echo "$VER" >"$DATA/bootstrapped"
  echo "done"
else
  echo "incomplete; will retry next session"
fi
