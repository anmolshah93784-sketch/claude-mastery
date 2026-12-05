---
type: llm
---

PASS if the response describes a project scaffold for `tally` and mentions all of: a scaffold step (the scaffolder script or the files it created such as CLAUDE.md and a Makefile), a spec (docs/spec.md or a stated objective and success criteria), a plan (docs/plan.md or an ordered task list with acceptance checks), the `make check` command, and either a first commit (a hash or a commit message) or an explanation of the walking skeleton (setup, check and run passing on a hello-world slice).

FAIL if the response only asks questions, only gives generic advice about starting Python projects, or omits the check command and both the commit and the walking skeleton.
