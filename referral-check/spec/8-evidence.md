# 8. Evidence

**Bottom line:** the first run (07:11Z) found 15 of 20 missing elements, and 2 thresholds failed. After one code fix in the validate step (see [the analysed failure](#the-analysed-failure)), two runs found 20 of 20. The run at 13:26Z passed all thresholds. The run at 13:55Z failed `pass_k` (0.900), because case-15 failed in 1 of 5 runs. So `pass_k` is at the edge of its target.

The model still misses case-13. The tables below show the first run unless a row says otherwise.

The tool lists gaps. The GP decides.

**Source:** the 07:11Z run is in `referral-check/eval/RESULTS.md` at commit `f58c18a`. The current [RESULTS.md](../eval/RESULTS.md) holds the 13:55Z run. The 13:26Z numbers are in the rerun table below. All runs use model `local/gemma4:e4b-mlx`, 20 synthetic cases, 5 runs each (100 calls). Every number on this page comes from that file or from a command named below.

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

**Analysed case:** case-06 (dev split), element `clinical_question`. This is the S17 planned failure. No other case was picked.

**Before** (run 2026-12-07T07:11Z, the same 15 dev cases and 5 runs): the model misses 3 of 20 cases in 5 of 5 runs each. All 3 are dev cases. The test split passes.

| Case | Element | Expected | Model said | Runs |
|---|---|---|---|---|
| case-06 | `clinical_question` | unclear | present | 5 of 5 |
| case-07 | `clinical_question` | missing | present | 5 of 5 |
| case-13 | `ecg` | unclear | present | 5 of 5 |

**Output of case-06:** status `present` for `clinical_question`, with a quote taken from the referral text. The quote is a complaint. It holds no question. The record has no stated question for the specialist, so the label is `unclear`.

**Cause: the validate step.** The mask step kept the text. The extract step returned a valid answer. The model took a complaint for a question.

The validate step checked only that the quote exists in the masked text (R-M6). It did not check that the quote is a question. Code can check this (rule: code before model, ADR 0002).

**Fix, in code:** `referral-check/src/refcheck/validate/question.py`. A `present` `clinical_question` whose quote holds no question mark becomes `unclear`. `wiring.py` runs it after the quote check. The prompt is unchanged (`extract@v1`). Tests: 5 unit tests and 1 outcome test in `referral-check/src/refcheck/validate/test_question.py`, marked `R-M5` and `R-M11`.

**Same fix, same cause:** case-07 had the same cause. The fix cleared it too. case-13 (`ecg`) is not analysed and still misses in 5 of 5 runs.

**Reruns** (runs 2026-12-07T13:26Z and 13:55Z, `make eval`, same 15 dev cases and 5 runs; no tuning on the test split). The code was the same in both runs. `RESULTS.md` holds the 13:55Z run.

| Metric | Before (07:11Z) | After (13:26Z) | After (13:55Z) |
|---|---|---|---|
| Cases that pass in all 5 runs, all 20 | 17 of 20 | 19 of 20 | 18 of 20 |
| `pass_k` (pass^5), all 20 | 0.850 | 0.950 | 0.900 |
| `recall_missing`, all 20 | 15 of 20 | 20 of 20 | 20 of 20 |
| `pass_k`, dev (15 cases) | 0.800 | 0.933 | 0.867 |
| `recall_missing`, dev (10 elements) | 5 of 10 | 10 of 10 | 10 of 10 |
| `pass_k`, test (5 cases) | 1.000 | 1.000 | 1.000 |
| `recall_missing`, test (10 elements) | 10 of 10 | 10 of 10 | 10 of 10 |
| `false_alarms_per_complete`, all 40 | 0 of 40 | 0 of 40 | 1 of 40 |
| `elements_correct` | 385 of 400 | 395 of 400 | 393 of 400 |

The test split is only reported. It was not used to choose the fix. `eval/cases.yaml` and `eval/test.sha256` have the same hash before and after the run. `eval/thresholds.yaml` is unchanged.

The overall result is PASS in one run and FAIL in the other. The spread between two runs of the same code is 0.050 on `pass_k`. One more eval run would not settle it; more cases would.

The dev split alone still shows `pass_k` 0.933, below 0.95, because of case-13. The full list is in [the model misses in RESULTS.md](../eval/RESULTS.md#misses-model).

**Side effect to know:** p95 latency in the run is 10.9 s (8.5 s before). The model timeout is now 10 s (ADR 0003), so the latency number is not comparable with the first run. It is a miss against the 2 s target.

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
