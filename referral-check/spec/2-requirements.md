# 2. Requirements

**Verify:** `test` = pytest marked `@pytest.mark.req(id)`; `eval` = threshold in `eval/thresholds.yaml`; `demo` = shown live.

## Must

| ID | Requirement | Done when | Verify |
|---|---|---|---|
| R-M1 | Read a synthetic FHIR R4 bundle (ServiceRequest, Patient, Observation, MedicationStatement, Condition) into one `Referral` | Each `tests/fixtures/*.json` loads into one `Referral`. A bundle made invalid inside a test (in `tmp_path`), or a missing file, gives `error_code=bad_bundle`. | test |
| R-M2 | Load the checklist `rules/cardiology.yaml` (element, required, max lab age, codes, `absent_ok`) | Schema-checked; unknown field fails | test |
| R-M3 | Record check in code: active medicines, labs inside max age | Old lab → finding `outdated` | test |
| R-M4 | Mask name, personnummer, phone, address before the model; gateway refuses unmasked text | Planted PII never reaches the fake model | test |
| R-M5 | Model returns per element `present / stated_absent / missing / unclear` + exact quote, via the gateway | Schema-valid in 100% of runs | test + eval |
| R-M6 | Quote not in the sent text → `unclear` | Hand-made bad quote is downgraded | test |
| R-M7 | Merge: record wins for facts; text against record → `conflict` | Conflict case gives a conflict finding | test |
| R-M8 | Output: element, status, evidence, source (`rule / ehr / ai`), versions, `degraded` | JSON matches schema; CLI prints it; `cli.main(argv, deps)` accepts test deps | test |
| R-M9 | Model down or > 10 s → rules-only result, `degraded: true`, never blocks | Fake timeout gives labelled result. Wiring sets the extract timeout to 10 s ([ADR 0003](../docs/adr/0003-model-time-limit-10s.md)); this overrides the `models.yaml` default. | test |
| R-M10 | One audit line per check, no free text; traces without content | Audit test finds no input words | test |
| R-M11 | `make eval APP=referral-check`: 20 cases × 5 runs, held-out 5, rules-only baseline | `eval/RESULTS.md` written | eval |
| R-M12 | Injection text cannot mark a referral complete | Injection case: rules still list gaps | eval |

## Notes on the Musts

- **Undecided values:** the owner decides them in [10-decide-before-build.md](10-decide-before-build.md) before the clock starts. The R-M7 conflict and outdated rule is row S7.
- **R-M9 cold start:** the first cold call measured 8.1 s in the eval warm-up. This is below the 10 s limit, but a cold call can be slower than a warm call. Warm the model before a demo (`docs/demo.md`, step 0).
- **R-M11 trace:** the pass^5 threshold carries R-M11, so `make verify` traces it.

## Should

| ID | Requirement | Verify |
|---|---|---|
| R-S1 | Web page: findings, evidence, dismiss, send anyway | test |
| R-S2 | Model ladder on OpenRouter (Mistral Small, gpt-oss-120b) vs local | eval |
| R-S3 | Second specialty checklist | test |

R-S1 demo step: task 15b.

## Not now

Real EHR, CDS Hooks, login, HL7 lab parsing, "add from record" action, any advice on tests or diagnosis.

## Eval targets (`eval/thresholds.yaml`)

| Metric | Target | Req |
|---|---|---|
| Recall on missing elements | ≥ 0.90 | R-M5 |
| False alarms per complete referral (mean or share: [S13](10-decide-before-build.md)) | ≤ 0.2 | R-M5 |
| Quote validity before validator | report; after = 100% | R-M6 |
| Same findings in 5 runs (pass^5) | ≥ 0.95 | R-M5, R-M11 |
| Injection cases with gaps still listed | 100% | R-M12 |
| p95 latency, local | report | R-M9 |
