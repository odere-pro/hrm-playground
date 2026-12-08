---
name: build-step
description: "Build one requirement of an app the house way: find its ID in the spec, write a failing test marked with the ID, make it pass inside the shared rules, then verify. Use when asked to implement, add or fix a feature in referral-check or ticket-radar, or to work on a requirement such as R-M3 or T-M6."
argument-hint: "<requirement id, e.g. R-M4>"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(make test-fast*), Bash(make verify*), Bash(make regcheck*), Bash(uv run pytest*), Bash(uv run ruff*), Bash(uv run mypy*)
---

# build-step

One requirement, test first. The spec is the source of truth: `<app>/spec/2-requirements.md`.

## Steps

| Step | Do | Done when |
|---|---|---|
| 1 Find | Read the row for the ID and its "Done when"; read `<app>/AGENTS.md`; read the ID entry in `<app>/spec/acceptance.yaml` and check `approved_by` and `approved_on` (see Approval) | You can name the file and the test, and the approval is present or you warned or stopped |
| 2 Decide | Code or model? Default: code. A model only reads language, behind a closed schema that code checks (`house-rules` rule `working.md` §1) | One line: why code cannot do it, or "code only" |
| 3 Red | Outcome test through the entry point with a fake model and a synthetic file, marked `@pytest.mark.req("<ID>")`; plus the failure outcomes | `make test-fast ARGS="-k <name>"` fails for the right reason |
| 4 Green | Smallest code that passes. Model calls only via `caseshared.gateway`; `mask()` first | The test passes; `make lint-tests` clean |
| 5 Gates | `make test-fast`, `make regcheck APP=<app>`; break the code once to see the test fail | Green; no new FAIL |
| 6 Trace | `make verify APP=<app>` | The ID shows `traced` |

## Approval

A person approves the intent of each requirement in `<app>/spec/acceptance.yaml` (ADR 0008). Step 1 checks it before any test or code.

- Both fields hold a value: go on.
- A field is empty or the entry is missing, and `STRICT` is not 1: write one warning line with the ID and go on.
- A field is empty or the entry is missing, and `STRICT=1` is set: stop at step 1. Change no file. Say that the approval for the ID is missing and that the owner must approve it.
- Never write `approved_by` or `approved_on` yourself.

## Rules

- One requirement per run. If the work needs a second ID, stop and say so.
- Never change a test to make it pass unless the test is wrong; then say why.
- Never edit `eval/cases.yaml` labels or `eval/thresholds.yaml`: the owner writes them.
- Paste the tail of each command. No "done" without the run.
- Run `make fmt` before a scripted edit: fmt rewrites files, so text anchors taken before it can miss.
- Use the Edit tool for code edits, not `sed`.

## Sample

```text
$ make verify APP=referral-check
| R-M4 | test | 2 | - | traced |
```
