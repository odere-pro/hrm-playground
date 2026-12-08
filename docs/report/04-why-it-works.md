# 4. Why it works

**Bottom line:** it works because code decides and the model extracts. Code checks each quote, and a rules-only fallback answers after 10 s. The eval proves this on 20 synthetic cases.

Source: `AGENTS.md` (hard rule 3), `referral-check/eval/RESULTS.md`, `referral-check/spec/8-evidence.md`.

## Four design choices

| Choice | Effect | Proof |
|---|---|---|
| Code before model | Code computes dates, decisions, grouping and masking. The model reads language only. | ADR 0001 `rules-decide-model-extracts` |
| Closed schema, no tools | The model returns one of 4 statuses and a quote. It cannot act. | R-M5 tests, `extract/test_schema.py` |
| Quote check | A quote that is not in the sent text becomes `unclear`. | `quote_validity_after` 200 of 200 (RESULTS.md) |
| Fallback | A failed or slow model gives a rules-only result with `degraded: true`. | R-M9 tests: 10 tests use a failing or hanging fake model (`docs/build-report.md`, task 9) |

## What the model adds

Source: `referral-check/eval/RESULTS.md`, run of 2026-12-07T18:27 with `local/gemma4:e4b-mlx`.

| Metric | Rules-only baseline | Model |
|---|---|---|
| `elements_correct` | 205 of 400 (0.512) | 395 of 400 (0.988) |
| `false_alarms_per_complete` | 40 of 40 | 0 of 40 |
| `recall_missing` | 20 of 20 | 20 of 20 |
| `pass_k` (cases correct in all 5 runs) | 0.000 | 0.950 |

The baseline finds every missing element, because it marks each unreadable element unclear. It also raises a false alarm on all 40 complete referrals. The model raises none.

## Why the numbers deserve care

- `pass_k` moved by 0.050 between two runs of the same code (0.950, then 0.900). It sits at the edge of its 0.95 target (`spec/8-evidence.md`).
- The 20 cases come from one author. The result is a signal, not proof.
- Injection text (R-M12) did not hide the gaps: case-19 listed them in 5 of 5 runs.
