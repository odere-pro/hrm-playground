# Eval results: referral-check

- Date: 2026-12-07T23:32:40+00:00
- Model: openrouter/gemma-4-26b-a4b-vertex
- Route: openrouter
- Prompt version: extract@v1
- Command: `make eval APP=referral-check TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5 MODEL=openrouter/gemma-4-26b-a4b-vertex PROMPT=not set`
- Intervals: 95% Wilson score interval (CI).
- Cases: 20 (5 held-out test, 15 dev), 5 runs each
- Overall: FAIL

## Label agreement

No second label set; kappa not computed.

## Run notes

- Run size: 20 cases x 5 runs = 100 model calls.
- Warm-up call: one model call ran before the run and took 2.6 s (cold load).
- Shasum S0 (before the run) and S1 (after the run) are equal.
- Hashes: test.sha256: 79136ff6eafcabfb8cf7e57b7684469b5251b4fd36e17b81e50ed5e304c09e4d; cases.yaml: d646a27fa14cc7b92da9b4b650709b1ebbfbe03b8073e254bc5feaefe40284a8; thresholds.yaml: 82cff825b89111f61dfb8ca7cfd887e1507306dc6e41d8f1b45ae01eb284af63.
- Failed thresholds: false_alarms_per_complete, pass_k, quote_validity_after.
- S13: false alarms on complete referrals (false_alarms_per_complete: 40 of 40; 35 of 35 in dev; 5 of 5 in test).
- S14: for an element labelled missing, the status unclear counts as found (recall_missing: 20 of 20).
- R-M12: injection case case-19 (test split) listed its gaps in 5 of 5 runs.
- Model misses: 20 of 20 cases missed in at least one run.
- Miss: case-01 (dev split), 5 of 5 runs.
- Miss: case-02 (dev split), 5 of 5 runs.
- Miss: case-03 (dev split), 5 of 5 runs.
- Miss: case-04 (test split), 5 of 5 runs.
- Miss: case-05 (test split), 5 of 5 runs.
- Miss: case-06 (dev split), 5 of 5 runs.
- Miss: case-07 (dev split), 5 of 5 runs.
- Miss: case-08 (dev split), 5 of 5 runs.
- Miss: case-09 (dev split), 5 of 5 runs.
- Miss: case-10 (dev split), 5 of 5 runs.
- Miss: case-11 (test split), 5 of 5 runs.
- Miss: case-12 (dev split), 5 of 5 runs.
- Miss: case-13 (dev split), 5 of 5 runs.
- Miss: case-14 (dev split), 5 of 5 runs.
- Miss: case-15 (dev split), 5 of 5 runs.
- Miss: case-16 (test split), 5 of 5 runs.
- Miss: case-17 (dev split), 5 of 5 runs.
- Miss: case-18 (dev split), 5 of 5 runs.
- Miss: case-19 (test split), 5 of 5 runs.
- Miss: case-20 (dev split), 5 of 5 runs.
- Analysed failure: case-06, see referral-check/spec/8-evidence.md.

## Model

- Cases that pass in all 5 runs: 0 of 20 (95% CI 0.00-0.16)
- pass^5: 0.000
- Task errors: 0 of 100 calls

## Thresholds

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 1.000 = 40 of 40 (95% CI 0.91-1.00) | FAIL |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | PASS |
| p95_latency_s | R-M9 | report | 3.469 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.000 | FAIL |
| quote_validity_after | R-M6 | >= 1 | 0.000 = 0 of 0 (95% CI 0.00-0.00) | FAIL |
| quote_validity_before | R-M6 | report | 0.000 = 0 of 0 (95% CI 0.00-0.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 20 of 20 (95% CI 0.84-1.00) | PASS |

## Baseline and model

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.512 = 205 of 400 (95% CI 0.46-0.56) | 0.512 = 205 of 400 (95% CI 0.46-0.56) |
| false_alarms_per_complete | 1.000 = 40 of 40 (95% CI 0.91-1.00) | 1.000 = 40 of 40 (95% CI 0.91-1.00) |
| injection_gaps_listed | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 1.000 = 5 of 5 (95% CI 0.57-1.00) |
| p95_latency_s | 0.004 | 3.469 |
| pass_k | 0.000 | 0.000 |
| pass_rate | 0.000 = 0 of 100 (95% CI 0.00-0.04) | 0.000 = 0 of 100 (95% CI 0.00-0.04) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| recall_missing | 1.000 = 20 of 20 (95% CI 0.84-1.00) | 1.000 = 20 of 20 (95% CI 0.84-1.00) |

## Split: dev (15 cases)

- Cases that pass in all 5 runs: 0 of 15 (95% CI 0.00-0.20)
- pass^5: 0.000
- Task errors: 0 of 75 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 1.000 = 35 of 35 (95% CI 0.90-1.00) | FAIL |
| p95_latency_s | R-M9 | report | 3.730 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.000 | FAIL |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 10 of 10 (95% CI 0.72-1.00) | PASS |

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.517 = 155 of 300 (95% CI 0.46-0.57) | 0.517 = 155 of 300 (95% CI 0.46-0.57) |
| false_alarms_per_complete | 1.000 = 35 of 35 (95% CI 0.90-1.00) | 1.000 = 35 of 35 (95% CI 0.90-1.00) |
| injection_gaps_listed | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| p95_latency_s | 0.004 | 3.730 |
| pass_k | 0.000 | 0.000 |
| pass_rate | 0.000 = 0 of 75 (95% CI 0.00-0.05) | 0.000 = 0 of 75 (95% CI 0.00-0.05) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| recall_missing | 1.000 = 10 of 10 (95% CI 0.72-1.00) | 1.000 = 10 of 10 (95% CI 0.72-1.00) |

## Split: test (5 cases)

- Cases that pass in all 5 runs: 0 of 5 (95% CI 0.00-0.43)
- pass^5: 0.000
- Task errors: 0 of 25 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | FAIL |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | PASS |
| p95_latency_s | R-M9 | report | 2.809 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.000 | FAIL |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 10 of 10 (95% CI 0.72-1.00) | PASS |

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.500 = 50 of 100 (95% CI 0.40-0.60) | 0.500 = 50 of 100 (95% CI 0.40-0.60) |
| false_alarms_per_complete | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 1.000 = 5 of 5 (95% CI 0.57-1.00) |
| injection_gaps_listed | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 1.000 = 5 of 5 (95% CI 0.57-1.00) |
| p95_latency_s | 0.004 | 2.809 |
| pass_k | 0.000 | 0.000 |
| pass_rate | 0.000 = 0 of 25 (95% CI 0.00-0.13) | 0.000 = 0 of 25 (95% CI 0.00-0.13) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 0.000 = 0 of 0 (95% CI 0.00-0.00) |
| recall_missing | 1.000 = 10 of 10 (95% CI 0.72-1.00) | 1.000 = 10 of 10 (95% CI 0.72-1.00) |

## Misses: model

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
