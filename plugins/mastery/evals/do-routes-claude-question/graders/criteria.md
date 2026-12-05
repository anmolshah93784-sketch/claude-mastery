---
type: llm
---

PASS if the response does all three:
1. Recommends Claude Opus 5.5 or Claude Fable 5.1 (either name, or the `opus` / `fable` alias) for the multi-hour refactor.
2. Recommends an effort level of high or xhigh.
3. Gives the rule for choosing between raising effort and raising the model: if Claude had the context, clearly tried, and still got it wrong, pick a more capable model; if it went wrong by skipping a file, not running the tests, or bailing partway, raise the effort (any close paraphrase counts).

FAIL if it recommends Sonnet or Haiku as the primary model for the refactor, recommends low or medium effort, or gives no rule about when to raise effort versus when to change the model.
