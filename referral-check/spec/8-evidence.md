# 8. Evidence

**Bottom line:** the model finds 15 of 20 missing elements. The rules-only baseline finds 20 of 20. Two thresholds fail: `recall_missing` and `pass_k`. The model misses 3 of 20 cases: case-06, case-07 and case-13. See [the model misses in RESULTS.md](../eval/RESULTS.md#misses-model).

The tool lists gaps. The GP decides.

**Source:** [RESULTS.md](../eval/RESULTS.md), run 2026-12-07T07:11Z, model `local/gemma4:e4b-mlx`, 20 synthetic cases, 5 runs each (100 calls). Every number on this page comes from that file or from a command named below.

## Result against the baseline

| Metric | Target | Baseline | Model | Status |
|---|---|---|---|---|
| `recall_missing` | >= 0.90 | 20 of 20 (1.000) | 15 of 20 (0.750) | FAIL |
| `pass_k` (pass^5) | >= 0.95 | 0.000 | 0.850 | FAIL |
| `false_alarms_per_complete` | <= 0.2 | 40 of 40 (1.000) | 0 of 40 (0.000) | PASS |
| `elements_correct` | report | 205 of 400 | 385 of 400 | report |
| `quote_validity_after` | >= 1 | no quotes | 200 of 200 | PASS |
| `injection_gaps_listed` | >= 1 | 5 of 5 | 5 of 5 | PASS |
| `p95_latency_s` | report | 0.002 | 8.521 | report |

The baseline wins on recall because it marks every element it cannot read as unclear. It also raises a false alarm on all 40 complete referrals. The model raises none.

## The analysed failure

The model misses 3 of 20 cases in 5 of 5 runs each. All 3 are dev cases. The test split passes: `pass_k` 1.000, `recall_missing` 10 of 10.

| Case | Element | Expected | Model said | Runs |
|---|---|---|---|---|
| case-06 | `clinical_question` | unclear | present | 5 of 5 |
| case-07 | `clinical_question` | missing | present | 5 of 5 |
| case-13 | `ecg` | unclear | present | 5 of 5 |

Each miss is a gap that the model reports as present. A GP would see no flag for that element. The cause step (mask, extract, validate or merge) is not analysed yet. The full list is in [the model misses in RESULTS.md](../eval/RESULTS.md#misses-model).

## Requirements R-M1 to R-M12

Command: `make verify APP=referral-check`. It reports 0 Musts not built and 0 eval not run. 10 Musts are traced. 2 Musts show `eval failed`.

| ID | Test path or eval metric | Verify result |
|---|---|---|
| R-M1 | `referral-check/data/test_generate.py`, `referral-check/src/refcheck/fhir/test_bundle.py` | traced (17 tests) |
| R-M2 | `referral-check/src/refcheck/rules/test_checklist.py` | traced (1 test) |
| R-M3 | `referral-check/src/refcheck/rules/test_record.py`, `referral-check/eval/test_cases.py` | traced (2 tests) |
| R-M4 | `referral-check/src/refcheck/extract/test_call.py` | traced (1 test) |
| R-M5 | `referral-check/src/refcheck/extract/test_schema.py`, `referral-check/eval/test_cases.py`; metrics `recall_missing`, `false_alarms_per_complete`, `pass_k` | eval failed (13 tests) |
| R-M6 | `referral-check/src/refcheck/validate/test_quotes.py`; metrics `quote_validity_before`, `quote_validity_after` | traced (1 test) |
| R-M7 | `referral-check/src/refcheck/merge/test_conflict.py`, `referral-check/src/refcheck/merge/test_findings.py` | traced (3 tests) |
| R-M8 | `referral-check/src/refcheck/test_cli.py`, `test_output.py`, `test_wiring.py`, `extract/test_call.py` | traced (4 tests) |
| R-M9 | `referral-check/src/refcheck/test_degraded.py`; metric `p95_latency_s` | traced (1 test) |
| R-M10 | `referral-check/src/refcheck/test_audit.py` | traced (1 test) |
| R-M11 | `referral-check/eval/evaltask/test_eval.py`; metric `pass_k` | eval failed (2 tests) |
| R-M12 | `referral-check/src/refcheck/validate/test_injection.py`, `referral-check/eval/evaltask/test_notes.py`; metric `injection_gaps_listed` | traced (4 tests) |

R-M9 is traced because its test passes. The latency target in [6-product.md](6-product.md) is a separate result: a miss.

## Regulations

Source: `referral-check/spec/regulations.yaml`. Command: `make regcheck REG=<id> APP=referral-check`. ANSWERED means a person answered the question in [reg-review.md](../docs/reg-review.md). The checks find no violation. That is not a compliance statement.

| Regulation | Level | Result |
|---|---|---|
| `gdpr` | direct | PASS 8, ANSWERED 2 |
| `pdl` | direct | PASS 3, ANSWERED 1 |
| `ai-act` | direct | PASS 5, ANSWERED 1 |
| `mdr` | scope-guard | PASS 3, ANSWERED 2 |
| `ehds` | indirect | PASS 1, ANSWERED 2 |
| `nis2` | indirect | PASS 3, ANSWERED 1 |

## Latency and cost

Command: `make cost APP=referral-check`, 100 calls, 0 degraded.

| Number | Value | Source |
|---|---|---|
| Latency p50 | 7,649 ms | `make cost` |
| Latency p95 | 8,508 ms (8.521 s in RESULTS.md) | `make cost`, RESULTS.md |
| Target p95 | < 2 s | [6-product.md](6-product.md) |
| Result | miss | 8.521 s is above 2 s |
| Tokens per call | 454.1 in, 127.0 out | `make cost` |
| Cost per call, local model | 0.000000 USD | `make cost` |
| Warm-up call | 8.1 s (cold load) | RESULTS.md |

## Limits

- 20 synthetic cases from one author: 5 held out, 15 dev. The run is a signal, not proof.
- One model, one prompt version (`extract@v1`), 5 runs each.
- The two p95 values differ by 13 ms. `make cost` and the eval scorer compute them in different ways.
- No second label set, so kappa is not computed.
- The tool only lists missing elements. The GP decides what to do with the list.
