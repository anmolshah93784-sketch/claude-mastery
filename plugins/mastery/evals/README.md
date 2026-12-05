# mastery evals

Eval suite for `claude plugin eval` (format: `code.claude.com/docs/en/plugin-evals`,
Claude Code 2.1.269 or later). Each directory is one case: `prompt.md` holds the
case fields in frontmatter and the prompt as body; `graders/*.md` hold one
grader each (frontmatter `type` plus options; body is the rubric for `llm`).

| Case | What it checks | Runs |
|---|---|---|
| `do-routes-task` | A code task fires `do`, is classified (size/risk/novelty), gets a plan or implementation with a check command, and no menu | 1 |
| `do-routes-claude-question` | "Which model and effort" is answered with Opus 5.5 or Fable 5.1 at high/xhigh and the raise-effort-vs-raise-model rule | 3 |
| `new-project-scaffolds` | A new project idea fires `new-project` (or `do`) and yields scaffold, spec, plan, `make check`, first commit or walking skeleton | 1 |
| `ecosystem-answers-from-map` | Subagent vs agent team vs workflow: who holds the plan, scale, when to use each, with a source | 3 |
| `ignores-unrelated-request` | A trivia question is answered without firing any skill | 3 |

## Run the whole suite

```bash
cd plugins/mastery
claude plugin eval . --trust-plugin --no-publish --threshold 0.8 --max-cost-usd 10 --json results.json
```

`do-routes-task` and `new-project-scaffolds` list `Bash`, `Write` and `Edit`
in `allowed_tools`, but a run only grants those when the operator passes them
on the command line. Without the grant they are removed from the session and the
progress line shows `not granted`, so for the full suite add:

```bash
claude plugin eval . --trust-plugin --no-publish --threshold 0.8 --max-cost-usd 10 \
  --allow-tools Bash Write Edit --json results.json
```

Bash runs under Claude Code's OS sandbox; on Linux install `bubblewrap` and
`socat` first or those two cases score 0 with a run error.

Put the target (`.`) before `--allow-tools` and `--json`, since both read a
following bare argument as their own value.

## Iterate on one case cheaply

```bash
claude plugin eval . --case ignores-unrelated-request --runs 1 --ablation none \
  --no-publish --trust-plugin --max-cost-usd 1
```

Under the default `--ablation with-without`, graders of `tool_used: Skill` are a
plugin-fired indicator rather than part of the score; the `no-skill` grader in
`ignores-unrelated-request` sets `arm: both` so its "never fired" assertion is
scored in both arms.

## Results

Each run writes `evals/results/<timestamp>/` (`aggregate-result.json`,
`report.html`). That directory is ignored by `plugins/mastery/.gitignore`.
