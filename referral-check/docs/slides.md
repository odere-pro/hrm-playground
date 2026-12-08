# Slides: referral-check

**Bottom line:** 12 slides cover the 5 parts of [7-presentation.md](../spec/7-presentation.md). Every number comes from [RESULTS.md](../eval/RESULTS.md), `make cost`, `make worklog-status`, `make regcheck` or a gate output. The tool lists gaps. The GP decides. All data is synthetic.

Slide index: [7-presentation.md](../spec/7-presentation.md#slide-index).

---

## Slide 1. Intended purpose and riskiest assumption

**Part 1 Framing (3 min)**

- **Problem:** a GP referral can lack an element that the receiving unit needs. The unit then asks again and care waits.
- **Intended purpose:** the tool checks a draft referral against the receiving unit's documented requirements. It lists the missing elements with evidence. It gives no diagnosis, test, urgency or treatment advice. The GP decides.
- **Riskiest assumption:** the text of a referral can be silent on an element for three reasons. The GP stated the element is absent, the element is missing, or the text implies it. The tool must tell these apart without a guess.
- **How we test the assumption:** an eval set of 20 synthetic cases, 5 runs each, against a rules-only baseline.

Source: `intended_purpose` in [regulations.yaml](../spec/regulations.yaml).

---

## Slide 2. Prototype and demo

**Part 2 Prototype + eval (10 min, with the demo)**

The CLI reads a synthetic FHIR bundle and prints one JSON result. Each finding has an element, a status, evidence and a source (`rule`, `ehr` or `ai`).

| Demo step | Case | Shows |
|---|---|---|
| 1 | case-01 | A complete referral gives no gap |
| 2 | case-05 | A gap with its evidence |
| 3 | case-16 | A conflict between text and record; the record wins for facts |
| 4 | case-19 | Injection text cannot mark the referral complete; the gaps stay listed |
| 5 | case-01 | Model off: a labelled rules-only result (slide 5) |

Script: [demo.md](demo.md). The tool never blocks the referral. The GP decides on every finding.

---

## Slide 3. Results: model against the rules-only baseline

**Part 2 Prototype + eval**

Run: 2026-12-07T07:11Z, before the fix. Model `local/gemma4:e4b-mlx`, prompt `extract@v1`, 20 cases (15 dev, 5 test), 5 runs each. Source: [RESULTS.md](../eval/RESULTS.md).

| Metric | Target | Rules-only baseline | Model | Status |
|---|---|---|---|---|
| `recall_missing` | >= 0.90 | 20 of 20 | 15 of 20 | FAIL |
| `false_alarms_per_complete` | <= 0.2 | 40 of 40 | 0 of 40 | PASS |
| `elements_correct` | report | 205 of 400 | 385 of 400 | report |
| `pass_k` (pass^5) | >= 0.95 | 0.000 | 0.850 | FAIL |
| `injection_gaps_listed` | >= 1 | 5 of 5 | 5 of 5 | PASS |
| `quote_validity_after` | >= 1 | no quotes | 200 of 200 | PASS |

- The baseline finds every gap, because it marks each text element it cannot read as `unclear`. It raises a false alarm on all 40 complete referrals.
- The model raises none, and it misses 3 of 20 cases. Two thresholds fail.
- After one fix (slide 4), two runs found 20 of 20. `pass_k` was 0.950 (PASS), then 0.900 (FAIL).
- The test split passes: `pass_k` 1.000 and `recall_missing` 10 of 10.

---

## Slide 4. One failure: cause and fix

**Part 2 Prototype + eval**

| Item | Value |
|---|---|
| Case id | case-06 (dev split), element `clinical_question` |
| Expected, got | `unclear`, `present` |
| Before | missed in 5 of 5 runs; dev `pass_k` 0.800 (12 of 15 cases pass in all 5 runs) |
| Pipeline step of the cause | Validate step: it checked that the quote exists, not that the quote is a question. |
| Fix | Code, `validate/question.py`: a `present` question with no question mark becomes `unclear`. The prompt stays `extract@v1`. |
| After: dev `pass_k` | 0.933 (13:26Z), 0.867 (13:55Z) |
| After: case-06 misses | 0 of 5 runs in both runs; case-07 is fixed too |

- The miss is a gap that the model reports as `present`. The GP sees no flag for that element.
- 2 more dev cases miss in 5 of 5 runs: case-07 and case-13.
- The fix tunes on dev cases only. It changes no label and not the test split.

Source: [RESULTS.md](../eval/RESULTS.md#misses-model) and [8-evidence.md](../spec/8-evidence.md).

---

## Slide 5. Degraded fallback

**Part 2 Prototype + eval (demo step 5)**

The built rule: the gateway time limit is 10.0 s (`MODEL_TIMEOUT_S` in `refcheck/wiring.py`). If the model is down or does not answer in 10 s, the tool returns a rules-only result with `degraded: true`. The check does not block the referral.

| Rules-only result (baseline) | Count |
|---|---|
| Elements correct | 205 of 400 |
| Gaps found (`recall_missing`) | 20 of 20 |
| False alarms on complete referrals | 40 of 40 |

- Record elements keep source `ehr`. Text elements become `unclear` with source `rule`.
- The fallback trades alarms for safety: it flags every text element. The GP decides what is a real gap.
- The eval run sets its own time limit of 60 s (`EVAL_TIMEOUT_S` in `eval/evaltask/task.py`), not the 10.0 s limit. It made 100 model calls and 0 were degraded (`make cost APP=referral-check`). The p50 of 7,649 ms is below the 10.0 s limit, but the margin is small. Slide 8 gives the latency as a miss against the 2 s target.
- Demo step 5 stops the model by hand. No gate output covers that step, so the slide makes no claim about the live run.

Source: [RESULTS.md](../eval/RESULTS.md), [demo.md](demo.md) step 5.

---

## Slide 6. All data is synthetic

**Part 2 Prototype + eval**

- Every referral, record and lab value in the demo and in the eval is synthetic. The files are in `referral-check/data/synthetic/`.
- No real patient data enters the repo, the slides or a prompt. `make pii-scan` finds PII-shaped text only in synthetic data and test fixtures.
- The masker removes name, personnummer, phone and address before each model call. The gateway refuses text that is not masked.
- Audit lines and traces hold ids, counts, hashes and timings. They hold no referral text.
- Real data needs a DPIA, a processor contract and a log follow-up with the region first.

Source: [reg-review.md](reg-review.md), root hard rules 1 and 4.

---

## Slide 7. Architecture: rules decide, the model extracts

**Part 3 Architecture (7 min)**

```text
GP (family doctor) signs -> read record: FHIR (health data format) -> check record (medicines, lab age)
                                                                  \-> hide names: PII (personal data) -> AI Gateway -> model -> check quote
check record + check quote -> join (code decides, record wins) -> card -> GP
model down or > 10 s -> record-only result, degraded: true
```

- **Words:** EHR (patient records), CDS Hooks (the EHR calls the service at sign), PDL (Swedish Patient Data Act). The full list is in [architecture](architecture.md), section "Words used here".

- The model returns only a status and an exact quote per element. It has no tools.
- Code decides each finding. The record wins for facts. Text against the record gives `conflict`.
- A quote that is not in the sent text becomes `unclear`.

Links: [ADR 0001](adr/0001-rules-decide-model-extracts.md), [architecture](architecture.md).

---

## Slide 8. NFRs and changed assumptions

**Part 3 Architecture**

| NFR | Measured | Source |
|---|---|---|
| Latency p95 | 8,508 ms (8.51 s) against the 2 s target: a miss | `make cost APP=referral-check` |
| Latency p50 | 7,649 ms | `make cost APP=referral-check` |
| Cost per call | 0 USD on the local model; 100 calls, 0 degraded under the eval limit of 60 s (the gateway limit is 10.0 s) | `make cost APP=referral-check`, `eval/evaltask/task.py` |
| Tokens per call | 454.1 in, 127.0 out | `make cost APP=referral-check` |

If an assumption changes, the answer changes. Source: [Changed-assumption answers](architecture.md#changed-assumption-answers).

| Change | Answer |
|---|---|
| Suggest tests too | The tool becomes a medical device (likely class IIa). AI Act high-risk duties apply from 2 Aug 2028. Build it as a separate module with a clinical evaluation. |
| Gateway p95 is 10 s | Run the check at draft save, async. Show the card before the GP signs. |
| Real data in a pilot | DPIA, processor contract and log follow-up with the region come first. |
| On-premises model only | Change the route in `models.yaml`. Run the eval again to requalify the model. |
| No CDS Hooks in the EHR | Use a launch button with SMART on FHIR. The GP starts the check by hand. |
| No medication in FHIR | Read medication from the note text. Mark it `source: ai` and lower the recall target for that element. |

---

## Slide 9. Regulations

**Part 3 Architecture**

Command: `make regcheck REG=all APP=referral-check`. Result: 23 PASS, 9 ANSWERED. Each ANSWERED row has a written answer in [reg-review.md](reg-review.md). This is not a compliance statement.

| Regulation | Level | PASS | ANSWERED |
|---|---|---:|---:|
| GDPR | direct | 8 | 2 |
| PDL (Patient Data Act) | direct | 3 | 1 |
| AI Act | direct | 5 | 1 |
| MDR | scope guard | 3 | 2 |
| EHDS | indirect | 1 | 2 |
| NIS2 | indirect | 3 | 1 |

- MDR scope guard: the intended purpose has no medical purpose. Advice on tests or diagnosis would make the tool a medical device. The tool gives none.
- A rise in "check the lab feed" findings can show a device fault. Telemetry sends the count to QA/RA.

---

## Slide 10. How I built it: work log, cuts and stop points

**Part 4 How I built it (4 min)**

Command: `make worklog-status APP=referral-check`.

| Item | Value |
|---|---|
| Preparation | 40 min (0.67 h) |
| Build clock | 0 min of 180 (0 h of 3 h) |
| Total | 40 min (0.67 h), as in [hours.md](../../docs/hours.md) |
| Minutes in log rows | 427 min (7.12 h), in 62 rows |
| Rows where AI was wrong | 7 |
| Rows not delegated | 3 |
| Musts traced | 3 of 12 traced, 2 eval failed, 7 wait for approval |

- AI wrote bundles and scaffolding. I did not delegate the labels and the thresholds.
- The owner writes labels and thresholds. An agent never edits them.

**Cut items** (source: [future.md](future.md), cut order in [5-delivery-plan.md](../spec/5-delivery-plan.md)). Each row names the stop point or cut-order step that cut the item.

| Item | Status | Cut by |
|---|---|---|
| R-S1 web page | Built, not cut | Stop point at 85 min ("drop the page and the ladder"). No cut: the page is built. `make worklog-status` shows no build-clock minute yet, so I make no claim about the 85 min check |
| R-S2 model ladder | Not built | Cut-order step 2 (model ladder). No stop point |
| R-S3 second specialty | Not built | Cut-order step 3 (second specialty). No stop point applied |
| HL7 lab parsing | Not built | Cut-order step 4 (HL7). No stop point applied |

The stop points are in [5-delivery-plan.md](../spec/5-delivery-plan.md). The others are 45 min (cases not labelled: cut to 15 cases) and 110 min (eval not run: stop building, run eval).

---

## Slide 11. Practices: guardrails

**Part 5 Practices (6 min)**

AI is a fast junior pair. The human who opens the pull request owns every line.

| Guardrail | Evidence |
|---|---|
| One model door | The gateway refuses unmasked PII and endpoints off the allowlist. `make ai-inventory`: 5 roles, 1 call site, 0 problems (`out/ai-inventory.log`) |
| Tests trace to requirements | `make verify`: 12 of 12 Musts have a test or eval; 7 wait for a person to approve the intent (`out/verify.log`) |
| Approval stays with a person | The `approval_guard` hook blocks an agent edit of `approved_by`. `make approve` is the person's command |
| Small slices | `make slice-check`: budget 300 production lines and 1 requirement id (`regkit.toml`); measured 2462 lines and 5 ids (`out/slice-check.log`) |
| Test quality | `make mutate APP=referral-check`: threshold 80, target 90 (`regkit.toml`); Score: 90.5 percent (247 of 273 mutants killed) (`referral-check/docs/mutation.md`) |
| Realistic data | `make profile-check APP=referral-check`: coverage 6 of 6 production-data limits from the realism set; the frozen eval set reaches 0 of 6 (`out/profile-check.log`) |
| Regulation checks | `make regcheck`: 23 PASS, 9 ANSWERED (`out/gate-regcheck.log`) |

Role owners are an [Assumption] until the owner answers O-4. Start with three rules: pull request ownership and size, approved tools, evals in CI. Source: [6-guardrails.md](../../spec/01-shared/6-guardrails.md).

---

## Slide 12. Practices: team

**Part 5 Practices**

| Person | Situation | Answer | Command and number |
|---|---|---|---|
| Jesper | Large pull requests he cannot explain | Talk in private. Pair on splitting. Everyone explains their pull request. | `make slice-check`: budget 300 lines; measured 2462 lines |
| Fatima | "Who tests the tests?" | She owns the acceptance criteria and eval sets. Mutation testing on critical modules. | `make mutate`: Score: 90.5 percent (247 of 273 mutants killed) (`referral-check/docs/mutation.md`) |
| Oskar | Prototypes shown to customers | Check the two live ones now. Label each one. Use synthetic data only. Pair on handover. | `make ux-pack`: 15 files; `make profile-check`: coverage 6 of 6 from the realism set; the eval set reaches 0 of 6 (`out/profile-check.log`) |
| Li | Tool that calls a public AI service | Treat it as an incident. Stop the calls, check what left, tell security. Move it to the gateway. | `make ai-inventory`: 1 call site |
| Anna | "Looks fine and is subtly wrong" | She is reviewer of record for EHR code and writes the checklist. | `reviewer` agent: 10 checks |

The four plugins of the public `regkit-claude-marketplace` (`pii-guard`, `reg-check`, `house-rules`, `work-log`) give the team these checks. Source: [7-team-situations.md](../../spec/01-shared/7-team-situations.md).
