---
name: dataset
description: "Make the synthetic data set and eval cases of an app with a seeded generator: tag counts from the data spec, labels from the spec, PII-shaped values only in data/synthetic, the same bytes for the same seed. Use when asked to make, extend or fix synthetic data, test bundles, ticket streams or eval cases for referral-check or ticket-radar."
argument-hint: "<app, e.g. referral-check>"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(make pii-scan*), Bash(make test-fast*), Bash(make lint-tests*), Bash(make label-check*), Bash(make worklog-add*), Bash(uv run python *), Bash(uv run pytest*)
---

# dataset

The data spec is the source of truth: `<app>/spec/4-data-and-eval.md`.

## Steps

| Step | Do | Done when |
|---|---|---|
| 1 Read | Read the tag list, the counts, the split and the labels in the data spec | You can name each tag and its count |
| 2 Test | Write tests: the same seed gives the same bytes; the tag counts match; the split matches; each file is valid for its schema | The tests fail, because the generator does not exist |
| 3 Generate | Write `<app>/data/generate.py` with one fixed seed. Write the files to `<app>/data/synthetic/` and the cases to `<app>/eval/cases.yaml` | The tests pass |
| 4 Labels | Write each expected label from the spec rule that makes the case. Never from a model run | Each case has `expected` for each element |
| 5 Privacy | `make pii-scan` | No PII-shaped value outside `data/synthetic/` and `tests/fixtures/` |
| 6 Check | `make label-check APP=<app>` | Green |
| 7 Log | `make worklog-add APP=<app> REF=<ID> TASK="synthetic data" TOOL="claude-code document-author" ...` | One row in `docs/work-log.jsonl` |

## Rules

- Synthetic values only: invented names, test personal numbers, `example.se` addresses.
- Keep the `sample: true` cases.
- Never freeze the test split. The owner runs `make eval-freeze APP=<app>`.
- Never put a generated value in a message. Use counts and paths.
