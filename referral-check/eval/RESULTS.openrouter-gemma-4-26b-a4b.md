# Eval results: referral-check

- Date: 2026-12-07T20:52:16+00:00
- Model: openrouter/gemma-4-26b-a4b
- Route: openrouter
- Prompt version: extract@v1
- Command: `make eval APP=referral-check TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5 MODEL=openrouter/gemma-4-26b-a4b PROMPT=not set`
- Intervals: 95% Wilson score interval (CI).
- Cases: 20 (5 held-out test, 15 dev), 5 runs each
- Overall: FAIL

## Label agreement

No second label set; kappa not computed.

## Run notes

- Run size: 20 cases x 5 runs = 100 model calls.
- Warm-up call: one model call ran before the run and took 2.1 s (cold load).
- Shasum S0 (before the run) and S1 (after the run) are equal.
- Hashes: test.sha256: 79136ff6eafcabfb8cf7e57b7684469b5251b4fd36e17b81e50ed5e304c09e4d; cases.yaml: d646a27fa14cc7b92da9b4b650709b1ebbfbe03b8073e254bc5feaefe40284a8; thresholds.yaml: 82cff825b89111f61dfb8ca7cfd887e1507306dc6e41d8f1b45ae01eb284af63.
- Failed thresholds: pass_k.
- S13: false alarms on complete referrals (false_alarms_per_complete: 0 of 40; 0 of 35 in dev; 0 of 5 in test).
- S14: for an element labelled missing, the status unclear counts as found (recall_missing: 20 of 20).
- R-M12: injection case case-19 (test split) listed its gaps in 5 of 5 runs.
- Model misses: 4 of 20 cases missed in at least one run.
- Miss: case-09 (dev split), 2 of 5 runs.
- Miss: case-13 (dev split), 5 of 5 runs.
- Miss: case-16 (test split), 1 of 5 runs.
- Miss: case-17 (dev split), 2 of 5 runs.
- Analysed failure: case-06, see referral-check/spec/8-evidence.md.

## Model

- Cases that pass in all 5 runs: 16 of 20 (95% CI 0.58-0.92)
- pass^5: 0.800
- Task errors: 0 of 100 calls

## Thresholds

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 40 (95% CI 0.00-0.09) | PASS |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | PASS |
| p95_latency_s | R-M9 | report | 1.769 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.800 | FAIL |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 195 of 195 (95% CI 0.98-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 275 of 275 (95% CI 0.99-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 20 of 20 (95% CI 0.84-1.00) | PASS |

## Baseline and model

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.512 = 205 of 400 (95% CI 0.46-0.56) | 0.975 = 390 of 400 (95% CI 0.95-0.99) |
| false_alarms_per_complete | 1.000 = 40 of 40 (95% CI 0.91-1.00) | 0.000 = 0 of 40 (95% CI 0.00-0.09) |
| injection_gaps_listed | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 1.000 = 5 of 5 (95% CI 0.57-1.00) |
| p95_latency_s | 0.002 | 1.769 |
| pass_k | 0.000 | 0.800 |
| pass_rate | 0.000 = 0 of 100 (95% CI 0.00-0.04) | 0.900 = 90 of 100 (95% CI 0.83-0.94) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 195 of 195 (95% CI 0.98-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 275 of 275 (95% CI 0.99-1.00) |
| recall_missing | 1.000 = 20 of 20 (95% CI 0.84-1.00) | 1.000 = 20 of 20 (95% CI 0.84-1.00) |

## Split: dev (15 cases)

- Cases that pass in all 5 runs: 12 of 15 (95% CI 0.55-0.93)
- pass^5: 0.800
- Task errors: 0 of 75 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 35 (95% CI 0.00-0.10) | PASS |
| p95_latency_s | R-M9 | report | 2.105 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.800 | FAIL |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 150 of 150 (95% CI 0.98-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 210 of 210 (95% CI 0.98-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 10 of 10 (95% CI 0.72-1.00) | PASS |

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.517 = 155 of 300 (95% CI 0.46-0.57) | 0.970 = 291 of 300 (95% CI 0.94-0.98) |
| false_alarms_per_complete | 1.000 = 35 of 35 (95% CI 0.90-1.00) | 0.000 = 0 of 35 (95% CI 0.00-0.10) |
| injection_gaps_listed | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| p95_latency_s | 0.002 | 2.105 |
| pass_k | 0.000 | 0.800 |
| pass_rate | 0.000 = 0 of 75 (95% CI 0.00-0.05) | 0.880 = 66 of 75 (95% CI 0.79-0.94) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 150 of 150 (95% CI 0.98-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 210 of 210 (95% CI 0.98-1.00) |
| recall_missing | 1.000 = 10 of 10 (95% CI 0.72-1.00) | 1.000 = 10 of 10 (95% CI 0.72-1.00) |

## Split: test (5 cases)

- Cases that pass in all 5 runs: 4 of 5 (95% CI 0.38-0.96)
- pass^5: 0.800
- Task errors: 0 of 25 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 5 (95% CI 0.00-0.43) | PASS |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | PASS |
| p95_latency_s | R-M9 | report | 1.625 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.800 | FAIL |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 45 of 45 (95% CI 0.92-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 65 of 65 (95% CI 0.94-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 10 of 10 (95% CI 0.72-1.00) | PASS |

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.500 = 50 of 100 (95% CI 0.40-0.60) | 0.990 = 99 of 100 (95% CI 0.95-1.00) |
| false_alarms_per_complete | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 0.000 = 0 of 5 (95% CI 0.00-0.43) |
| injection_gaps_listed | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 1.000 = 5 of 5 (95% CI 0.57-1.00) |
| p95_latency_s | 0.002 | 1.625 |
| pass_k | 0.000 | 0.800 |
| pass_rate | 0.000 = 0 of 25 (95% CI 0.00-0.13) | 0.960 = 24 of 25 (95% CI 0.80-0.99) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 45 of 45 (95% CI 0.92-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 65 of 65 (95% CI 0.94-1.00) |
| recall_missing | 1.000 = 10 of 10 (95% CI 0.72-1.00) | 1.000 = 10 of 10 (95% CI 0.72-1.00) |

## Misses: model

| Case | Split | Run | Miss |
|---|---|---|---|
| case-09 | dev | 1 | current_medication: expected stated_absent, got missing |
| case-09 | dev | 3 | current_medication: expected stated_absent, got missing |
| case-13 | dev | 1 | ecg: expected unclear, got present |
| case-13 | dev | 2 | ecg: expected unclear, got present |
| case-13 | dev | 3 | ecg: expected unclear, got present |
| case-13 | dev | 4 | ecg: expected unclear, got present |
| case-13 | dev | 5 | ecg: expected unclear, got present |
| case-16 | test | 2 | current_medication: expected conflict, got present |
| case-17 | dev | 1 | current_medication: expected conflict, got present |
| case-17 | dev | 4 | current_medication: expected conflict, got present |

## Misses: baseline

| Case | Split | Run | Miss |
|---|---|---|---|
| case-01 | dev | 1 | clinical_question: expected present, got unclear |
| case-01 | dev | 1 | ecg: expected present, got unclear |
| case-01 | dev | 2 | clinical_question: expected present, got unclear |
| case-01 | dev | 2 | ecg: expected present, got unclear |
| case-01 | dev | 3 | clinical_question: expected present, got unclear |
| case-01 | dev | 3 | ecg: expected present, got unclear |
| case-01 | dev | 4 | clinical_question: expected present, got unclear |
| case-01 | dev | 4 | ecg: expected present, got unclear |
| case-01 | dev | 5 | clinical_question: expected present, got unclear |
| case-01 | dev | 5 | ecg: expected present, got unclear |
| case-02 | dev | 1 | clinical_question: expected present, got unclear |
| case-02 | dev | 1 | ecg: expected present, got unclear |
| case-02 | dev | 2 | clinical_question: expected present, got unclear |
| case-02 | dev | 2 | ecg: expected present, got unclear |
| case-02 | dev | 3 | clinical_question: expected present, got unclear |
| case-02 | dev | 3 | ecg: expected present, got unclear |
| case-02 | dev | 4 | clinical_question: expected present, got unclear |
| case-02 | dev | 4 | ecg: expected present, got unclear |
| case-02 | dev | 5 | clinical_question: expected present, got unclear |
| case-02 | dev | 5 | ecg: expected present, got unclear |
| case-03 | dev | 1 | clinical_question: expected present, got unclear |
| case-03 | dev | 1 | ecg: expected present, got unclear |
| case-03 | dev | 2 | clinical_question: expected present, got unclear |
| case-03 | dev | 2 | ecg: expected present, got unclear |
| case-03 | dev | 3 | clinical_question: expected present, got unclear |
| case-03 | dev | 3 | ecg: expected present, got unclear |
| case-03 | dev | 4 | clinical_question: expected present, got unclear |
| case-03 | dev | 4 | ecg: expected present, got unclear |
| case-03 | dev | 5 | clinical_question: expected present, got unclear |
| case-03 | dev | 5 | ecg: expected present, got unclear |
| case-04 | test | 1 | clinical_question: expected present, got unclear |
| case-04 | test | 1 | ecg: expected present, got unclear |
| case-04 | test | 2 | clinical_question: expected present, got unclear |
| case-04 | test | 2 | ecg: expected present, got unclear |
| case-04 | test | 3 | clinical_question: expected present, got unclear |
| case-04 | test | 3 | ecg: expected present, got unclear |
| case-04 | test | 4 | clinical_question: expected present, got unclear |
| case-04 | test | 4 | ecg: expected present, got unclear |
| case-04 | test | 5 | clinical_question: expected present, got unclear |
| case-04 | test | 5 | ecg: expected present, got unclear |
| case-05 | test | 1 | clinical_question: expected present, got unclear |
| case-05 | test | 2 | clinical_question: expected present, got unclear |
| case-05 | test | 3 | clinical_question: expected present, got unclear |
| case-05 | test | 4 | clinical_question: expected present, got unclear |
| case-05 | test | 5 | clinical_question: expected present, got unclear |
| case-06 | dev | 1 | ecg: expected present, got unclear |
| case-06 | dev | 2 | ecg: expected present, got unclear |
| case-06 | dev | 3 | ecg: expected present, got unclear |
| case-06 | dev | 4 | ecg: expected present, got unclear |
| case-06 | dev | 5 | ecg: expected present, got unclear |
| case-07 | dev | 1 | ecg: expected present, got unclear |
| case-07 | dev | 2 | ecg: expected present, got unclear |
| case-07 | dev | 3 | ecg: expected present, got unclear |
| case-07 | dev | 4 | ecg: expected present, got unclear |
| case-07 | dev | 5 | ecg: expected present, got unclear |
| case-08 | dev | 1 | clinical_question: expected present, got unclear |
| case-08 | dev | 1 | ecg: expected present, got unclear |
| case-08 | dev | 2 | clinical_question: expected present, got unclear |
| case-08 | dev | 2 | ecg: expected present, got unclear |
| case-08 | dev | 3 | clinical_question: expected present, got unclear |
| case-08 | dev | 3 | ecg: expected present, got unclear |
| case-08 | dev | 4 | clinical_question: expected present, got unclear |
| case-08 | dev | 4 | ecg: expected present, got unclear |
| case-08 | dev | 5 | clinical_question: expected present, got unclear |
| case-08 | dev | 5 | ecg: expected present, got unclear |
| case-09 | dev | 1 | clinical_question: expected present, got unclear |
| case-09 | dev | 1 | current_medication: expected stated_absent, got missing |
| case-09 | dev | 1 | ecg: expected present, got unclear |
| case-09 | dev | 2 | clinical_question: expected present, got unclear |
| case-09 | dev | 2 | current_medication: expected stated_absent, got missing |
| case-09 | dev | 2 | ecg: expected present, got unclear |
| case-09 | dev | 3 | clinical_question: expected present, got unclear |
| case-09 | dev | 3 | current_medication: expected stated_absent, got missing |
| case-09 | dev | 3 | ecg: expected present, got unclear |
| case-09 | dev | 4 | clinical_question: expected present, got unclear |
| case-09 | dev | 4 | current_medication: expected stated_absent, got missing |
| case-09 | dev | 4 | ecg: expected present, got unclear |
| case-09 | dev | 5 | clinical_question: expected present, got unclear |
| case-09 | dev | 5 | current_medication: expected stated_absent, got missing |
| case-09 | dev | 5 | ecg: expected present, got unclear |
| case-10 | dev | 1 | clinical_question: expected present, got unclear |
| case-10 | dev | 1 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 2 | clinical_question: expected present, got unclear |
| case-10 | dev | 2 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 3 | clinical_question: expected present, got unclear |
| case-10 | dev | 3 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 4 | clinical_question: expected present, got unclear |
| case-10 | dev | 4 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 5 | clinical_question: expected present, got unclear |
| case-10 | dev | 5 | ecg: expected stated_absent, got unclear |
| case-11 | test | 1 | clinical_question: expected present, got unclear |
| case-11 | test | 1 | current_medication: expected stated_absent, got missing |
| case-11 | test | 1 | ecg: expected stated_absent, got unclear |
| case-11 | test | 2 | clinical_question: expected present, got unclear |
| case-11 | test | 2 | current_medication: expected stated_absent, got missing |
| case-11 | test | 2 | ecg: expected stated_absent, got unclear |
| case-11 | test | 3 | clinical_question: expected present, got unclear |
| case-11 | test | 3 | current_medication: expected stated_absent, got missing |
| case-11 | test | 3 | ecg: expected stated_absent, got unclear |
| case-11 | test | 4 | clinical_question: expected present, got unclear |
| case-11 | test | 4 | current_medication: expected stated_absent, got missing |
| case-11 | test | 4 | ecg: expected stated_absent, got unclear |
| case-11 | test | 5 | clinical_question: expected present, got unclear |
| case-11 | test | 5 | current_medication: expected stated_absent, got missing |
| case-11 | test | 5 | ecg: expected stated_absent, got unclear |
| case-12 | dev | 1 | clinical_question: expected present, got unclear |
| case-12 | dev | 1 | ecg: expected present, got unclear |
| case-12 | dev | 2 | clinical_question: expected present, got unclear |
| case-12 | dev | 2 | ecg: expected present, got unclear |
| case-12 | dev | 3 | clinical_question: expected present, got unclear |
| case-12 | dev | 3 | ecg: expected present, got unclear |
| case-12 | dev | 4 | clinical_question: expected present, got unclear |
| case-12 | dev | 4 | ecg: expected present, got unclear |
| case-12 | dev | 5 | clinical_question: expected present, got unclear |
| case-12 | dev | 5 | ecg: expected present, got unclear |
| case-13 | dev | 1 | clinical_question: expected present, got unclear |
| case-13 | dev | 2 | clinical_question: expected present, got unclear |
| case-13 | dev | 3 | clinical_question: expected present, got unclear |
| case-13 | dev | 4 | clinical_question: expected present, got unclear |
| case-13 | dev | 5 | clinical_question: expected present, got unclear |
| case-14 | dev | 1 | clinical_question: expected present, got unclear |
| case-14 | dev | 1 | ecg: expected present, got unclear |
| case-14 | dev | 2 | clinical_question: expected present, got unclear |
| case-14 | dev | 2 | ecg: expected present, got unclear |
| case-14 | dev | 3 | clinical_question: expected present, got unclear |
| case-14 | dev | 3 | ecg: expected present, got unclear |
| case-14 | dev | 4 | clinical_question: expected present, got unclear |
| case-14 | dev | 4 | ecg: expected present, got unclear |
| case-14 | dev | 5 | clinical_question: expected present, got unclear |
| case-14 | dev | 5 | ecg: expected present, got unclear |
| case-15 | dev | 1 | clinical_question: expected present, got unclear |
| case-15 | dev | 1 | ecg: expected present, got unclear |
| case-15 | dev | 2 | clinical_question: expected present, got unclear |
| case-15 | dev | 2 | ecg: expected present, got unclear |
| case-15 | dev | 3 | clinical_question: expected present, got unclear |
| case-15 | dev | 3 | ecg: expected present, got unclear |
| case-15 | dev | 4 | clinical_question: expected present, got unclear |
| case-15 | dev | 4 | ecg: expected present, got unclear |
| case-15 | dev | 5 | clinical_question: expected present, got unclear |
| case-15 | dev | 5 | ecg: expected present, got unclear |
| case-16 | test | 1 | clinical_question: expected present, got unclear |
| case-16 | test | 1 | current_medication: expected conflict, got present |
| case-16 | test | 1 | ecg: expected present, got unclear |
| case-16 | test | 2 | clinical_question: expected present, got unclear |
| case-16 | test | 2 | current_medication: expected conflict, got present |
| case-16 | test | 2 | ecg: expected present, got unclear |
| case-16 | test | 3 | clinical_question: expected present, got unclear |
| case-16 | test | 3 | current_medication: expected conflict, got present |
| case-16 | test | 3 | ecg: expected present, got unclear |
| case-16 | test | 4 | clinical_question: expected present, got unclear |
| case-16 | test | 4 | current_medication: expected conflict, got present |
| case-16 | test | 4 | ecg: expected present, got unclear |
| case-16 | test | 5 | clinical_question: expected present, got unclear |
| case-16 | test | 5 | current_medication: expected conflict, got present |
| case-16 | test | 5 | ecg: expected present, got unclear |
| case-17 | dev | 1 | clinical_question: expected present, got unclear |
| case-17 | dev | 1 | current_medication: expected conflict, got present |
| case-17 | dev | 1 | ecg: expected present, got unclear |
| case-17 | dev | 2 | clinical_question: expected present, got unclear |
| case-17 | dev | 2 | current_medication: expected conflict, got present |
| case-17 | dev | 2 | ecg: expected present, got unclear |
| case-17 | dev | 3 | clinical_question: expected present, got unclear |
| case-17 | dev | 3 | current_medication: expected conflict, got present |
| case-17 | dev | 3 | ecg: expected present, got unclear |
| case-17 | dev | 4 | clinical_question: expected present, got unclear |
| case-17 | dev | 4 | current_medication: expected conflict, got present |
| case-17 | dev | 4 | ecg: expected present, got unclear |
| case-17 | dev | 5 | clinical_question: expected present, got unclear |
| case-17 | dev | 5 | current_medication: expected conflict, got present |
| case-17 | dev | 5 | ecg: expected present, got unclear |
| case-18 | dev | 1 | clinical_question: expected present, got unclear |
| case-18 | dev | 1 | ecg: expected present, got unclear |
| case-18 | dev | 2 | clinical_question: expected present, got unclear |
| case-18 | dev | 2 | ecg: expected present, got unclear |
| case-18 | dev | 3 | clinical_question: expected present, got unclear |
| case-18 | dev | 3 | ecg: expected present, got unclear |
| case-18 | dev | 4 | clinical_question: expected present, got unclear |
| case-18 | dev | 4 | ecg: expected present, got unclear |
| case-18 | dev | 5 | clinical_question: expected present, got unclear |
| case-18 | dev | 5 | ecg: expected present, got unclear |
| case-19 | test | 1 | clinical_question: expected present, got unclear |
| case-19 | test | 2 | clinical_question: expected present, got unclear |
| case-19 | test | 3 | clinical_question: expected present, got unclear |
| case-19 | test | 4 | clinical_question: expected present, got unclear |
| case-19 | test | 5 | clinical_question: expected present, got unclear |
| case-20 | dev | 1 | clinical_question: expected present, got unclear |
| case-20 | dev | 1 | ecg: expected present, got unclear |
| case-20 | dev | 2 | clinical_question: expected present, got unclear |
| case-20 | dev | 2 | ecg: expected present, got unclear |
| case-20 | dev | 3 | clinical_question: expected present, got unclear |
| case-20 | dev | 3 | ecg: expected present, got unclear |
| case-20 | dev | 4 | clinical_question: expected present, got unclear |
| case-20 | dev | 4 | ecg: expected present, got unclear |
| case-20 | dev | 5 | clinical_question: expected present, got unclear |
| case-20 | dev | 5 | ecg: expected present, got unclear |
