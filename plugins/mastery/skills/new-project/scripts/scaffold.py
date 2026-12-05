#!/usr/bin/env python3
"""Scaffold a new project that is set up for Claude Code from the first commit.

Deterministic half of the /new-project skill. Self-contained: every template is
in this file, so the skill works when copied to ~/.claude/skills/ too.

Usage:
  scaffold.py NAME [--brief TEXT] [--lang python|node|go|static|generic]
                   [--dir PATH] [--standalone] [--force] [--no-git]

Defaults: NAME becomes projects/NAME under the current directory (a folder in
the workspace). --standalone creates ./NAME as its own git repository.
Prints a JSON summary on stdout; human notes go to stderr.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import textwrap

LANGS = ("python", "node", "go", "static", "generic")


# ---------------------------------------------------------------- shared files

GUARD_BASH = r'''#!/usr/bin/env python3
"""PreToolUse(Bash) guard: block the handful of commands that must never run here.

Deterministic, so it holds even when the model is sure. Exit 2 = block; the
stderr message is shown to Claude so it can pick another route.
"""
import json
import re
import sys

try:
    cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
except Exception:  # noqa: BLE001
    sys.exit(0)

# Heredoc bodies are data (file contents), not commands: drop them before matching.
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(?=\n|$)", re.S)
cmd = HEREDOC.sub(" ", cmd)

BLOCKED = [
    (r"\bgit\s+push\b[^|;&]*\s--force\b(?!-with-lease)", "force-push: use --force-with-lease, and only on a branch you own"),
    (r"\bgit\s+push\b[^|;&]*\s-f\b", "force-push: use --force-with-lease, and only on a branch you own"),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f)", "destructive git reset/clean: stash or commit first, then ask"),
    (r"\brm\s+-[a-z]*r[a-z]*f?\s+(/|~|\$HOME|\.)(\s|$)", "recursive delete of a root, home, or the repo"),
    (r"\bgit\s+branch\s+-D\b", "branch delete with -D: use -d so unmerged work is protected"),
    (r"\bcurl\b.*\|\s*(sudo\s+)?(ba)?sh\b", "piping a download straight into a shell"),
]
for pattern, why in BLOCKED:
    if re.search(pattern, cmd):
        print(f"Blocked by .claude/hooks/guard_bash.py: {why}. Command: {cmd[:200]}", file=sys.stderr)
        sys.exit(2)
sys.exit(0)
'''

LINT_AFTER_EDIT = r'''#!/usr/bin/env python3
"""PostToolUse(Edit|Write) hook: lint the file Claude just changed.

Runs whichever linter the project has installed for that file type. Exit 2
feeds the problems back to Claude as the next thing to fix; exit 0 is silent.
Missing tools are not errors: the hook only reports what it could check.
"""
import json
import os
import shutil
import subprocess
import sys

try:
    path = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
except Exception:  # noqa: BLE001
    sys.exit(0)
if not path or not os.path.exists(path):
    sys.exit(0)

ext = os.path.splitext(path)[1]
cmds = []
if ext == ".py" and shutil.which("ruff"):
    cmds = [["ruff", "check", path], ["ruff", "format", "--check", path]]
elif ext in (".ts", ".tsx") and os.path.exists("tsconfig.json") and os.path.isdir("node_modules"):
    cmds = [["npx", "--no-install", "tsc", "--noEmit", "-p", "."]]
elif ext == ".go" and shutil.which("gofmt"):
    cmds = [["gofmt", "-l", path]]
    if shutil.which("go"):
        cmds.append(["go", "vet", "./..."])

problems = []
for c in cmds:
    try:
        r = subprocess.run(c, capture_output=True, text=True, timeout=90)
    except (subprocess.TimeoutExpired, OSError) as e:  # noqa: PERF203
        problems.append(f"{' '.join(c)}: {e}")
        continue
    out = (r.stdout + r.stderr).strip()
    # gofmt -l prints the file name when it is unformatted and exits 0
    if r.returncode != 0 or (c[0] == "gofmt" and out):
        problems.append(f"$ {' '.join(c)}\n{out[:3000]}")

if problems:
    print("Lint problems in the file you just edited (fix before moving on):\n\n" + "\n\n".join(problems), file=sys.stderr)
    sys.exit(2)
sys.exit(0)
'''

SESSION_BANNER = r"""#!/usr/bin/env bash
# SessionStart: show where the project stands so Claude does not start cold.
spec=$(sed -n '1s/^# //p' docs/spec.md 2>/dev/null)
open=$(grep -c '^- \[ \]' docs/plan.md 2>/dev/null); open=${open:-0}
done_=$(grep -c '^- \[x\]' docs/plan.md 2>/dev/null); done_=${done_:-0}
echo "Project: ${spec:-no spec yet}. Plan: ${done_} done, ${open} open (docs/plan.md). Commands: make setup | make check | make run."
"""

SETTINGS_JSON = {
    "hooks": {
        "SessionStart": [
            {
                "matcher": "startup|resume",
                "hooks": [
                    {
                        "type": "command",
                        "command": 'bash "$CLAUDE_PROJECT_DIR"/.claude/hooks/session_banner.sh',
                        "timeout": 5,
                    }
                ],
            }
        ],
        "PreToolUse": [
            {
                "matcher": "Bash",
                "hooks": [
                    {
                        "type": "command",
                        "command": 'python3 "$CLAUDE_PROJECT_DIR"/.claude/hooks/guard_bash.py',
                        "timeout": 5,
                    }
                ],
            }
        ],
        "PostToolUse": [
            {
                "matcher": "Edit|Write",
                "hooks": [
                    {
                        "type": "command",
                        "command": 'python3 "$CLAUDE_PROJECT_DIR"/.claude/hooks/lint_after_edit.py',
                        "timeout": 120,
                    }
                ],
            }
        ],
    }
}

# Official plugins every project turns on. Project settings can enable plugins
# from Anthropic's official marketplace in every Claude Code surface, including
# the web and mobile apps where nothing can be installed by hand.
OFFICIAL_PLUGINS = [
    "claude-security",
    "security-guidance",
    "code-review",
    "pr-review-toolkit",
    "commit-commands",
    "claude-md-management",
    "pyright-lsp",
    "playwright",
    "context7",
]
SETTINGS_JSON["enabledPlugins"] = {
    f"{n}@claude-plugins-official": True for n in OFFICIAL_PLUGINS
}
SETTINGS_JSON["env"] = {"CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"}


def vendor_mastery(root: str, force: bool, created: list[str]) -> None:
    """Copy the mastery plugin's skills, agents and workflows into the project's
    .claude/ so /do and its agents work in any session on that repository,
    including web and mobile sessions where plugins cannot be installed."""
    here = os.path.dirname(os.path.abspath(__file__))
    plugin = os.path.normpath(os.path.join(here, "..", "..", ".."))
    for part in ("skills", "agents", "workflows"):
        src_dir = os.path.join(plugin, part)
        if not os.path.isdir(src_dir):
            continue
        for dirpath, _dirs, fnames in os.walk(src_dir):
            if "__pycache__" in dirpath or "/results" in dirpath:
                continue
            for fn in fnames:
                if fn.endswith(".pyc"):
                    continue
                src = os.path.join(dirpath, fn)
                rel = os.path.join(".claude", part, os.path.relpath(src, src_dir))
                with open(src, encoding="utf-8") as f:
                    write(root, rel, f.read(), force, created)
                if os.access(src, os.X_OK):
                    os.chmod(os.path.join(root, rel), 0o755)


VERIFICATION_RULE = """# What "done" means here

- A task is done when it is observed working: `make check` passes and, for
  anything with a UI or an endpoint, `make run` was exercised and the result
  was seen (screenshot, curl output, or log line quoted in the commit).
- Write the failing test first when the change is testable; watch it fail.
- Keep each change under ~100 lines where possible; commit after every green
  increment with a message that states the observed result.
- Do not widen scope: adjacent refactors go in `docs/plan.md` as new tasks.
"""

EDITORCONFIG = """root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 2

[*.py]
indent_size = 4

[Makefile]
indent_style = tab
"""

GITIGNORE_COMMON = """.env
.env.*
!.env.example
*.log
.DS_Store
.claude/settings.local.json
.claude/agent-memory-local/
"""

GITIGNORE = {
    "python": GITIGNORE_COMMON
    + "__pycache__/\n*.pyc\n.venv/\n.pytest_cache/\n.ruff_cache/\ndist/\n",
    "node": GITIGNORE_COMMON + "node_modules/\ndist/\ncoverage/\n",
    "go": GITIGNORE_COMMON + "bin/\n",
    "static": GITIGNORE_COMMON,
    "generic": GITIGNORE_COMMON,
}


def claude_md(name: str, lang: str, brief: str) -> str:
    return textwrap.dedent(f"""\
        # {name}

        {brief or "One-line purpose: see docs/spec.md."}

        ## Read first
        - `docs/spec.md` — what we are building and what is out of scope.
        - `docs/plan.md` — ordered tasks with acceptance criteria; tick them as you go.
        - `docs/decisions.md` — why things are the way they are. Add a line when you decide something.
        - `.claude/rules/verification.md` — what "done" means.

        ## Commands (the only ones you need)
        - `make setup` — install dependencies
        - `make check` — lint + tests; must pass before every commit
        - `make run` — start the thing so you can observe it
        - `make test`, `make lint` — the two halves of `check`

        ## Conventions
        - Stack: {lang}. Ground any library usage in its current docs (fetch them), not memory.
        - Small verified increments; commit after each green `make check`.
        - Destructive git and curl-pipe-shell are blocked by a PreToolUse hook; ask instead.
        - Lint runs automatically after every edit; fix what it reports before moving on.
        """)


def spec_md(name: str, brief: str) -> str:
    return textwrap.dedent(f"""\
        # {name}

        ## Objective
        {brief or "TODO: one paragraph. What exists when this is done, for whom."}

        ## Users and the job they hire this for
        - TODO

        ## Must-haves (v1)
        - TODO

        ## Non-goals
        - TODO

        ## Constraints
        - Runtime / platform:
        - Data and privacy:
        - Budget / cost ceiling:

        ## Success criteria (observable)
        - TODO: the command or click that proves it works, and what you see.

        ## Open questions
        - TODO
        """)


def plan_md(name: str) -> str:
    return textwrap.dedent(f"""\
        # Plan: {name}

        Tasks in dependency order. Each one is small, has an acceptance check,
        and ends in a commit. Tick with `[x]` when observed working.

        - [ ] T1 Walking skeleton: `make setup && make check && make run` all pass on a fresh clone.
          Accept: CI green on the first push.
        - [ ] T2 TODO first real vertical slice (smallest thing a user could try).
          Accept: TODO observable result.
        - [ ] T3 TODO
          Accept: TODO

        ## Later / parked
        - TODO
        """)


DECISIONS_MD = """# Decisions

One line per decision, newest first: date, decision, reason, alternative rejected.

"""


def readme_md(name: str, lang: str, brief: str) -> str:
    return textwrap.dedent(f"""\
        # {name}

        {brief or "TODO: what this is, in one paragraph."}

        ## Quick start

        ```bash
        make setup
        make check
        make run
        ```

        Stack: {lang}. Built with Claude Code; see `CLAUDE.md`, `docs/spec.md`, `docs/plan.md`.
        """)


# ------------------------------------------------------------ language files


def pyname(name: str) -> str:
    n = re.sub(r"[^a-zA-Z0-9_]", "_", name).lower()
    return n if not n[0].isdigit() else "p_" + n


def python_files(name: str) -> dict[str, str]:
    pkg = pyname(name)
    return {
        "pyproject.toml": textwrap.dedent(f"""\
            [project]
            name = "{name}"
            version = "0.1.0"
            description = ""
            requires-python = ">=3.11"
            dependencies = []

            [project.optional-dependencies]
            dev = ["pytest>=8", "ruff>=0.5"]

            [project.scripts]
            {name} = "{pkg}.main:main"

            [build-system]
            requires = ["setuptools>=68"]
            build-backend = "setuptools.build_meta"

            [tool.setuptools.packages.find]
            where = ["src"]

            [tool.ruff]
            line-length = 100
            target-version = "py311"

            [tool.ruff.lint]
            select = ["E", "F", "I", "B", "UP"]

            [tool.pytest.ini_options]
            testpaths = ["tests"]
            pythonpath = ["src"]
            """),
        f"src/{pkg}/__init__.py": f'"""{name}."""\n\n__version__ = "0.1.0"\n',
        f"src/{pkg}/main.py": textwrap.dedent('''\
            """Entry point. Replace the greeting with the first real vertical slice."""

            import sys


            def greet(who: str = "world") -> str:
                return f"Hello, {who}!"


            def main(argv: list[str] | None = None) -> int:
                args = sys.argv[1:] if argv is None else argv
                print(greet(args[0] if args else "world"))
                return 0


            if __name__ == "__main__":
                raise SystemExit(main())
            '''),
        "tests/test_main.py": textwrap.dedent(f"""\
            from {pkg}.main import greet, main


            def test_greet_default():
                assert greet() == "Hello, world!"


            def test_main_prints(capsys):
                assert main(["you"]) == 0
                assert capsys.readouterr().out.strip() == "Hello, you!"
            """),
        "Makefile": textwrap.dedent(f"""\
            .PHONY: setup test lint fmt check run
            PY ?= python3

            setup:
            \t$(PY) -m pip install -q -e ".[dev]"

            test:
            \t$(PY) -m pytest -q

            lint:
            \truff check src tests && ruff format --check src tests

            fmt:
            \truff format src tests && ruff check --fix src tests

            check: lint test

            run:
            \t$(PY) -m {pkg}.main $(ARGS)
            """),
    }


def node_files(name: str) -> dict[str, str]:
    return {
        "package.json": json.dumps(
            {
                "name": name,
                "version": "0.1.0",
                "private": True,
                "type": "module",
                "scripts": {
                    "build": "tsc -p .",
                    "test": "vitest run",
                    "lint": "tsc --noEmit -p .",
                    "start": "tsx src/index.ts",
                },
                "devDependencies": {
                    "typescript": "^5.6.0",
                    "vitest": "^3.0.0",
                    "tsx": "^4.19.0",
                    "@types/node": "^22.0.0",
                },
            },
            indent=2,
        )
        + "\n",
        "tsconfig.json": json.dumps(
            {
                "compilerOptions": {
                    "target": "ES2022",
                    "module": "NodeNext",
                    "moduleResolution": "NodeNext",
                    "strict": True,
                    "outDir": "dist",
                    "rootDir": "src",
                    "types": ["node"],
                    "skipLibCheck": True,
                },
                "include": ["src"],
                "exclude": ["src/**/*.test.ts"],
            },
            indent=2,
        )
        + "\n",
        "src/index.ts": textwrap.dedent("""\
            // Entry point. Replace the greeting with the first real vertical slice.
            export function greet(who = "world"): string {
              return `Hello, ${who}!`;
            }

            if (import.meta.url === `file://${process.argv[1]}`) {
              console.log(greet(process.argv[2]));
            }
            """),
        "src/index.test.ts": textwrap.dedent("""\
            import { describe, expect, it } from "vitest";
            import { greet } from "./index.js";

            describe("greet", () => {
              it("greets the world by default", () => {
                expect(greet()).toBe("Hello, world!");
              });
            });
            """),
        "Makefile": textwrap.dedent("""\
            .PHONY: setup test lint check run build

            setup:
            \tnpm install --no-audit --no-fund

            test:
            \tnpm test --silent

            lint:
            \tnpm run --silent lint

            build:
            \tnpm run --silent build

            check: lint test

            run:
            \tnpm start --silent -- $(ARGS)
            """),
    }


def go_files(name: str) -> dict[str, str]:
    mod = re.sub(r"[^a-z0-9/._-]", "-", name.lower())
    return {
        "go.mod": f"module {mod}\n\ngo 1.22\n",
        "main.go": textwrap.dedent("""\
            // Entry point. Replace the greeting with the first real vertical slice.
            package main

            import (
            \t"fmt"
            \t"os"
            )

            func greet(who string) string {
            \tif who == "" {
            \t\twho = "world"
            \t}
            \treturn "Hello, " + who + "!"
            }

            func main() {
            \twho := ""
            \tif len(os.Args) > 1 {
            \t\twho = os.Args[1]
            \t}
            \tfmt.Println(greet(who))
            }
            """),
        "main_test.go": textwrap.dedent("""\
            package main

            import "testing"

            func TestGreet(t *testing.T) {
            \tif got := greet(""); got != "Hello, world!" {
            \t\tt.Fatalf("got %q", got)
            \t}
            }
            """),
        "Makefile": textwrap.dedent("""\
            .PHONY: setup test lint check run build

            setup:
            \tgo mod download

            test:
            \tgo test ./...

            lint:
            \ttest -z "$$(gofmt -l .)" && go vet ./...

            build:
            \tgo build -o bin/app .

            check: lint test

            run:
            \tgo run . $(ARGS)
            """),
    }


def static_files(name: str) -> dict[str, str]:
    return {
        "index.html": textwrap.dedent(f"""\
            <!doctype html>
            <html lang="en">
            <head>
              <meta charset="utf-8">
              <meta name="viewport" content="width=device-width, initial-scale=1">
              <title>{name}</title>
              <link rel="stylesheet" href="styles.css">
            </head>
            <body>
              <main>
                <h1>{name}</h1>
                <p id="greeting">Hello, world!</p>
              </main>
              <script type="module" src="app.js"></script>
            </body>
            </html>
            """),
        "package.json": json.dumps(
            {
                "name": name,
                "version": "0.1.0",
                "private": True,
                "type": "module",
                "scripts": {"test": "node --test tests/*.test.mjs"},
            },
            indent=2,
        )
        + "\n",
        "styles.css": textwrap.dedent("""\
            :root { color-scheme: light dark; font-family: system-ui, sans-serif; }
            body { margin: 0; padding: 16px; }
            main { max-width: 720px; margin: 0 auto; }
            """),
        "app.js": textwrap.dedent("""\
            // Replace with the first real vertical slice.
            export function greet(who = "world") {
              return `Hello, ${who}!`;
            }
            if (typeof document !== "undefined") {
              document.getElementById("greeting").textContent = greet();
            }
            """),
        "tests/smoke.test.mjs": textwrap.dedent("""\
            import test from "node:test";
            import assert from "node:assert/strict";
            import { readFileSync } from "node:fs";
            import { greet } from "../app.js";

            test("index.html has a title", () => {
              const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
              assert.match(html, /<title>.+<\\/title>/);
            });

            test("greet", () => {
              assert.equal(greet(), "Hello, world!");
            });
            """),
        "Makefile": textwrap.dedent("""\
            .PHONY: setup test lint check run

            setup:
            \t@echo "no dependencies"

            test:
            \tnode --test tests/*.test.mjs

            lint:
            \tnode --check app.js

            check: lint test

            run:
            \tpython3 -m http.server 8000
            """),
    }


def generic_files(name: str) -> dict[str, str]:
    return {
        "Makefile": textwrap.dedent("""\
            .PHONY: setup test lint check run

            setup:
            \t@echo "TODO: install dependencies"

            test:
            \t@echo "TODO: run the tests" && exit 1

            lint:
            \t@echo "TODO: run the linter"

            check: lint test

            run:
            \t@echo "TODO: start the thing"
            """),
    }


LANG_FILES = {
    "python": python_files,
    "node": node_files,
    "go": go_files,
    "static": static_files,
    "generic": generic_files,
}


def ci_yaml(lang: str) -> str:
    setup = {
        "python": "      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n",
        "node": "      - uses: actions/setup-node@v4\n        with:\n          node-version: '22'\n",
        "go": "      - uses: actions/setup-go@v5\n        with:\n          go-version: '1.22'\n",
        "static": "      - uses: actions/setup-node@v4\n        with:\n          node-version: '22'\n",
        "generic": "",
    }[lang]
    return (
        textwrap.dedent("""\
        name: ci
        on:
          push:
          pull_request:
        jobs:
          check:
            runs-on: ubuntu-latest
            steps:
              - uses: actions/checkout@v4
        """)
        + setup
        + textwrap.dedent("""\
              - run: make setup
              - run: make check
        """)
    )


# ------------------------------------------------------------------- driver


def write(root: str, rel: str, content: str, force: bool, created: list[str]) -> None:
    path = os.path.join(root, rel)
    if os.path.exists(path) and not force:
        print(f"skip (exists): {rel}", file=sys.stderr)
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    if rel.endswith((".py", ".sh")) and rel.startswith(".claude/hooks/"):
        os.chmod(path, 0o755)
    created.append(rel)


def hook_source(filename: str, embedded: str) -> str:
    """Prefer the plugin's live hook script (plugins/mastery/scripts/) so there is one
    source of truth; fall back to the embedded copy when the skill is used alone."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(here, "..", "..", "..", "scripts", filename)
    try:
        with open(candidate) as f:
            return f.read()
    except OSError:
        return embedded


def github_claude_workflows() -> dict[str, str]:
    """The @claude mention and PR review workflows from the plugin's templates,
    so every new or adopted project gets them. They authenticate with the
    subscription token secret CLAUDE_CODE_OAUTH_TOKEN (no API billing) and do
    nothing until that secret exists. Empty when the skill is used alone."""
    here = os.path.dirname(os.path.abspath(__file__))
    tdir = os.path.join(here, "..", "..", "..", "templates", "github")
    out = {}
    for name in ("claude.yml", "claude-code-review.yml"):
        try:
            with open(os.path.join(tdir, name)) as f:
                out[f".github/workflows/{name}"] = f.read()
        except OSError:
            pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("name")
    ap.add_argument("--brief", default="")
    ap.add_argument("--lang", choices=LANGS, default="generic")
    ap.add_argument(
        "--dir",
        help="target directory (default projects/NAME, or ./NAME with --standalone)",
    )
    ap.add_argument(
        "--standalone",
        action="store_true",
        help="own git repository instead of a workspace folder",
    )
    ap.add_argument(
        "--force", action="store_true", help="overwrite files that already exist"
    )
    ap.add_argument("--no-git", action="store_true")
    ap.add_argument(
        "--no-vendor",
        action="store_true",
        help="do not copy the mastery skills, agents and workflows into .claude/",
    )
    a = ap.parse_args()

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9._-]*$", a.name):
        print(
            "name must start with a letter and contain only letters, digits, . _ -",
            file=sys.stderr,
        )
        return 2
    root = a.dir or (a.name if a.standalone else os.path.join("projects", a.name))
    root = os.path.abspath(root)
    os.makedirs(root, exist_ok=True)
    created: list[str] = []

    files = {
        "README.md": readme_md(a.name, a.lang, a.brief),
        "CLAUDE.md": claude_md(a.name, a.lang, a.brief),
        "docs/spec.md": spec_md(a.name, a.brief),
        "docs/plan.md": plan_md(a.name),
        "docs/decisions.md": DECISIONS_MD,
        ".claude/settings.json": json.dumps(SETTINGS_JSON, indent=2) + "\n",
        ".claude/hooks/guard_bash.py": hook_source("guard_bash.py", GUARD_BASH),
        ".claude/hooks/lint_after_edit.py": hook_source(
            "lint_after_edit.py", LINT_AFTER_EDIT
        ),
        ".claude/hooks/session_banner.sh": hook_source(
            "session_banner.sh", SESSION_BANNER
        ),
        ".claude/rules/verification.md": VERIFICATION_RULE,
        ".editorconfig": EDITORCONFIG,
        ".gitignore": GITIGNORE[a.lang],
        ".github/workflows/ci.yml": ci_yaml(a.lang),
        **github_claude_workflows(),
    }
    files.update(LANG_FILES[a.lang](a.name))
    for rel, content in files.items():
        write(root, rel, content, a.force, created)
    if not a.no_vendor:
        vendor_mastery(root, a.force, created)

    git = None
    if not a.no_git:
        inside = (
            subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            ).stdout.strip()
            == "true"
        )
        if a.standalone and not inside:
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, check=False)
            git = "initialized"
        else:
            git = (
                "inside existing repository"
                if inside
                else "no repository (use --standalone or git init)"
            )

    summary = {
        "root": root,
        "lang": a.lang,
        "git": git,
        "created": created,
        "commands": {"setup": "make setup", "check": "make check", "run": "make run"},
        "next": [
            "fill docs/spec.md (interview the user if the brief is thin)",
            "choose the stack deliberately; re-run with --lang if it changes",
            "make setup && make check && make run",
            "replace the greeting with the first vertical slice from docs/plan.md T2",
            "commit: 'Walking skeleton: setup, check and run pass'",
        ],
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
