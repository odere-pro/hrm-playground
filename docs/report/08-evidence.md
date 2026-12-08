# 8. Evidence

**Bottom line:** the gates are green. The last eval run passed every threshold. The first run failed two, and one code fix cleared them. case-13 still fails.

Source: `docs/build-report.md`, `referral-check/spec/8-evidence.md`, `referral-check/eval/RESULTS.md`.

## Gate output (`docs/build-report.md`, section 1)

| Command | Result |
|---|---|
| `make check` | exit 0; 380 tests pass |
| `make verify APP=referral-check` | R-M1 to R-M12 each have 1 or more tests; 10 traced, R-M5 and R-M11 `eval failed` |
| `make regcheck REG=all APP=all` | PASS 38, ANSWERED 15, SKIP 4, no FAIL |
| `make export APP=referral-check` | 647 files; no `.docx`, no `.env` |

R-M5 and R-M11 show `eval failed` because `pass_k` failed in the run that `make verify` read. The latest `RESULTS.md` (2026-12-07T18:27) passes.

## Eval runs of the same code

| Metric | Before fix (07:11Z) | After (13:26Z) | After (13:55Z) |
|---|---|---|---|
| `pass_k` | 0.850 | 0.950 | 0.900 |
| `recall_missing` | 15 of 20 | 20 of 20 | 20 of 20 |
| `false_alarms_per_complete` | 0 of 40 | 0 of 40 | 1 of 40 |

Source: `referral-check/spec/8-evidence.md`. The spread of 0.050 on `pass_k` comes from the model, not from the code.

## The shown failure: case-06

- The model marked `clinical_question` as `present`. Its quote was a complaint, not a question. The label is `unclear`.
- Cause: the validate step checked that the quote exists. It did not check that the quote holds a question.
- Fix, in code: a `present` question whose quote holds no question mark becomes `unclear` (`validate/question.py`). The prompt stayed `extract@v1`.
- The fix also cleared case-07, which had the same cause.

## The failure that stays: case-13

The ECG label is `unclear`. The default model says `present` in 5 of 5 runs. Almost every model misses it (`docs/model-comparison.md`, finding 1). It is a hard case or a wrong label. Nobody has reviewed the label yet.

## Latency

- Runs before the fix: p95 8.5 s (`make cost`, 100 calls). Runs after the fix: 9.8 s to 10.9 s (`spec/8-evidence.md`).
- The last run: p95 2.4 s (`RESULTS.md`). The reason for the gap is not measured. Open item 7.
- Target: p95 under 2 s (`spec/6-product.md`).
