---
name: golubika-review
description: Review Golubika code for bugs, architectural risks, security issues, and missing tests.
disable-model-invocation: true
---

# Golubika Code Review

## Review Scope

- Read CLAUDE.md before reviewing.
- Inspect git status, staged and unstaged diffs, and relevant untracked files.
- Focus on issues introduced by the current changes.
- Avoid speculative findings and unrelated refactoring suggestions.

## Review Checklist

1. Identify functional bugs and regressions.
2. Check state consistency and persistence behavior.
3. Review AI tool authorization and memory permissions.
4. Check that web requests never depend on console `input()` and that each session's user state stays isolated.
5. Check that secrets and personal data are protected.
6. Identify missing or outdated tests.

## Verification

- Run relevant pytest tests when possible. Never make live API calls during tests.
- Distinguish verified issues from assumptions.
- Do not claim tests passed unless they were executed.

## Output Format

Present findings in descending order of severity. If no issues are found, say so explicitly.

Classify findings:
- P1: Critical correctness or security problems.
- P2: Important reliability or maintainability problems.
- P3: Minor improvements.

For every finding, explain:
- What is wrong.
- Why it matters.
- Where the problem occurs, including the file path and line number.
- The smallest reasonable fix.

End with a summary of test results, any checks skipped and why, and remaining risks.

## Boundaries

- Do not modify code unless explicitly requested.
- Do not commit or push changes.
