---
name: golubika-test
description: Run Golubika's Python tests and explain failures.
disable-model-invocation: true
---

# Golubika Testing

1. Inspect the project's test setup.
2. Run:

   python -m pytest -v

3. Report the total number of passed, failed,
   skipped, and errored tests.
4. For failures, explain the root cause.
5. Suggest minimal fixes.
6. Distinguish application bugs from outdated tests.

Never run real OpenAI requests as part of unit testing.
Never modify personal profile or conversation files.

Do not change code unless the developer asks.
