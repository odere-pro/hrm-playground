# ADR 0006: Feature folders with AGENTS.md, and no comments in code

**Status:** Accepted, 2026-12-02. Pattern from `budget-buddy` and `ocr-reader`.

## Context

- An agent works best when the context for a folder sits in that folder and loads only there.
- Comments drift from the code. Names, types and tests do not drift without a failing check.

## Decision

- Each feature folder holds its code, its tests (`test_*.py` beside the code), its docs and an `AGENTS.md`.
- A folder `AGENTS.md` has at most 60 lines. It holds the purpose, a `Public names:` line, the rules and the links to ADRs.
- Context loads in layers: root `AGENTS.md`, `.claude/rules/`, folder `AGENTS.md`, spec files, then skills.
- Python code has no comments. Tool directives such as `noqa` are allowed. Docstrings are allowed, because tools read them.

## Consequences

- A new folder with code needs an `AGENTS.md` and a test, or the harness test fails.
- Explanations move to names, docstrings, tests and the folder `AGENTS.md`.

**Held by:** `make lint-code`, `harness_test.py::test_feature_folders_have_context_and_tests`.
