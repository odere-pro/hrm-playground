# referral-check: the case study

- Idea: list what a GP referral misses, with evidence
- The GP decides. No medical advice.
- Last eval: 19 of 20 stable cases, 0 of 40 false alarms

Notes:
Bottom line first. All data is synthetic. The numbers come from RESULTS.md.

---

## Part 1: the problem

- A referral with a missing item delays the patient
- Core problem: read free text, prove each answer
- Why this idea: code checks the model

Notes:
GP means general practitioner. The brief asks for proof, not a demo.

---

## Part 1: the riskiest assumption

- Assumption: a small local model reads referral text well enough
- Test: 20 cases, 5 runs each, 5 cases held out
- Bar: 19 of 20 stable, 8 or fewer false alarms of 40

Notes:
The test fits one question: does the model miss gaps or invent them?

---

## Part 2: the prototype

- FHIR bundle, then mask, gateway, extract, validate, merge
- Code decides. The model returns status and quote.
- Model down or over 10 s: rules-only, `degraded: true`

Notes:
Demo: make run BUNDLE=05. Warm the model first. Show the fallback with the model stopped.

---

## Part 2: eval result

- Model: 395 of 400 elements correct (baseline 205)
- False alarms: 0 of 40 (baseline 40 of 40)
- pass_k 0.950; quote validity 200 of 200

Notes:
Source: referral-check/eval/RESULTS.md, 2026-12-07T18:27. One run of 5. Say the limits: 20 cases, one author.

---

## Part 2: the failure we show

- case-06: the model called a complaint a question
- Cause: the validate step did not check for a question
- Fix in code, not in the prompt. case-07 cleared too.

Notes:
First run: pass_k 0.850, recall 15 of 20. After the fix: 20 of 20. Source: spec/8-evidence.md.

---

## Part 2: the failure that stays

- case-13 (ECG): the model says present, the label says unclear
- Almost every model misses it
- Next step: review the label

Notes:
pass_k moved 0.950 to 0.900 between two runs of the same code. Say it is at the edge of the target.

---

## Part 2: model choice

- Default: local Gemma, p95 2.4 s, $0.00 per 1,000 referrals
- CHAIN=1: $0.08. CHAIN=2: $0.12. Open weights only.
- Closed models pass, but serve as comparison only

Notes:
Source: docs/model-comparison.md. Each model ran 1 eval; a 1-case gap is noise.

---

## Part 3: target architecture

- GP signs in the EHR; CDS Hooks calls the service
- The service reads FHIR as that GP
- Masked text goes to the AI Gateway in Sweden

Notes:
EHR is the patient record system. CDS Hooks is an assumption, not built. Source: architecture.md.

---

## Part 3: the ADR

- Decision: rules decide, the model extracts
- Options: model judges all; rules only; rules plus model
- Result: testable logic, narrow model job

Notes:
Context: misses delay care, false alarms cause fatigue, PDL needs traceability. Source: ADR 0001.

---

## Part 3: non-functional requirements

- Availability: never blocks sending
- Latency: target p95 under 2 s; limit 10 s
- Cost: $0.00 local; $0.0000545 per call at list price

Notes:
Local p95 was 8.5 s before the fix, 2.4 s in the last run; cause open. Release: a new model or prompt runs the full eval first.

---

## Part 4: how we built it

- Agent team: 988 clock min, 711 work min (plan 180)
- 380 tests pass; regcheck has no FAIL
- QA failed 166 of 217 checks; about 60 follow-ups cut

Notes:
Source: build-report.md. Be honest: the first build cost 5.5 times the plan.

---

## Part 4: where AI was wrong

- A draft rule for case-13 had no eval: we removed it
- An agent cut about 250 lines from the task file
- We did not let AI set thresholds or label the cases

Notes:
The lead ran each final check and did not trust agent summaries.

---

## Part 5: guardrails

- Humans own each line. PR small enough to review.
- Tests trace to a requirement; evals gate each AI feature
- Patient data goes through the Gateway only

Notes:
Start with 3 rules: PR ownership, approved tools, evals. Review after one month.

---

## Part 5: team situations

- Jesper: pair on small PRs. Li: treat as an incident.
- Fatima: she owns the acceptance criteria and the evals
- Oskar: label prototypes; check before customers

Notes:
Worked if: PR size stable, mutation score up, zero unapproved AI endpoints.

---

## Rebuild in 150 min

- 10 specs; 145 min plus 5 min buffer (expected)
- The kit replaces the harness build; no eval in a loop
- Stop points at 45, 85 and 110 min

Notes:
The 30 min cut from 180 is expected, not measured. Open items are in report 09.
