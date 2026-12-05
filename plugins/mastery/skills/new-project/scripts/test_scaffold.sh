#!/usr/bin/env bash
# Scaffold every template into a temp dir and prove setup/check/run and the hooks work.
# Usage: bash .claude/skills/new-project/scripts/test_scaffold.sh [workdir]
set -u
SC="$(cd "$(dirname "$0")" && pwd)/scaffold.py"
WORK="${1:-$(mktemp -d)}"
mkdir -p "$WORK" && cd "$WORK" || exit 1
fail=0
note() { printf '%s\n' "$*"; }
check() { if [ "$1" -eq 0 ]; then note "ok   $2"; else note "FAIL $2"; fail=$((fail+1)); fi; }

for l in python node static go generic; do
  rm -rf "demo-$l"
  python3 "$SC" "demo-$l" --lang "$l" --brief "A $l demo" --standalone > "out-$l.json" 2> "err-$l.txt"
  check $? "scaffold $l"
  n=$(python3 -c "import json;d=json.load(open('out-$l.json'));print(len(d['created']), d['git'])")
  note "     $n"
done

note "== python: setup/check/run"
( cd demo-python && make setup >/dev/null 2>&1 && make check >/dev/null 2>&1 && [ "$(make -s run ARGS=Bernard)" = "Hello, Bernard!" ] )
check $? "python setup+check+run"

note "== static: check"
( cd demo-static && make check >/dev/null 2>&1 ); check $? "static check"

note "== node: setup/check/run (needs npm registry access)"
( cd demo-node && timeout 240 make setup >/dev/null 2>&1 && make check >/dev/null 2>&1 && make -s run ARGS=Bernard 2>/dev/null | grep -q "Hello, Bernard!" )
check $? "node setup+check+run"

if command -v go >/dev/null 2>&1 && go version >/dev/null 2>&1; then
  ( cd demo-go && make check >/dev/null 2>&1 ); check $? "go check"
else
  note "skip go check (no go toolchain)"
fi

note "== hooks (python demo)"
cd demo-python || exit 1
python3 -c "import json;json.load(open('.claude/settings.json'))"; check $? "settings.json parses"
python3 - <<'PY'
import json, subprocess, sys
def guard(cmd):
    p = subprocess.run([sys.executable, ".claude/hooks/guard_bash.py"], input=json.dumps({"tool_input": {"command": cmd}}), capture_output=True, text=True)
    return p.returncode
bad = "git push " + "--force origin main"
ok = guard(bad) == 2 and guard("git push -u origin claude/x") == 0
print("ok   guard blocks force-push, allows normal push" if ok else "FAIL guard")
sys.exit(0 if ok else 1)
PY
check $? "guard"
printf 'import os\ndef f( ):\n  return 1\n' > src/demo_python/bad.py
echo '{"tool_input":{"file_path":"src/demo_python/bad.py"}}' | python3 .claude/hooks/lint_after_edit.py 2>/dev/null
[ $? -eq 2 ]; check $? "lint hook flags a bad file (exit 2)"
rm -f src/demo_python/bad.py
echo '{"tool_input":{"file_path":"src/demo_python/main.py"}}' | python3 .claude/hooks/lint_after_edit.py 2>/dev/null
check $? "lint hook passes a clean file"
bash .claude/hooks/session_banner.sh | grep -q "Plan: 0 done, 3 open"; check $? "session banner"
python3 -c "import json; h=json.load(open('.claude/settings.json'))['hooks']; cmds=[x['command'] for e in h.values() for m in e for x in m['hooks']]; assert cmds and all('\"\$CLAUDE_PROJECT_DIR\"/.claude/hooks/' in c for c in cmds), cmds"; check $? "hook paths survive a cd into a subfolder"
[ -x .claude/hooks/guard_bash.py ]; check $? "hooks are executable"

note "== result: $fail failure(s) in $WORK"
exit $fail
