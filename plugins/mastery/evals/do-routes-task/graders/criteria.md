---
type: llm
---

PASS if the final response does all of the following:
1. Classifies the task on size (S, M, or L), risk (high or not), and novelty (high or not), or states those three judgements in equivalent words.
2. Gives either a short plan (intent plus an acceptance check) or an actual implementation of the --version flag, and names the check command that proves it (`make check` or the test/lint command it found).
3. Decides on its own. It may say what it assumed.

FAIL if the response presents a menu of options or alternatives and asks the user to choose between them, asks more than one clarifying question, or contains no classification and no plan or implementation.
