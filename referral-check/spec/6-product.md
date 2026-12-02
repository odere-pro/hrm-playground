# 6. Target product

## Data flow

1. GP signs the referral in the EHR. The EHR calls the service with the user's token **[Assumption: CDS Hooks, SMART on FHIR]**.
2. Service reads ServiceRequest, MedicationStatement, Observation, Condition **as that user**.
3. Checklist by receiving unit id (versioned, clinic-owned).
4. Mask → AI Gateway (Swedish data centre) → validate → merge.
5. Card back within 2 s; AuditEvent + Provenance to the EHR log.
6. Telemetry without patient data: latency, degraded rate, accept/dismiss per element.

## ADR-001: rules decide, the model only extracts

- **Context:** completeness depends on rules and free text. Misses delay care; false alarms cause fatigue; PDL and QA/RA need traceability.
- **Options:** (A) model judges all; (B) rules on structured fields only; (C) rules decide, model extracts status + quote per element.
- **Decision:** C.
- **Consequences:** testable, versioned logic; narrow model job. Each checklist needs a clinical owner. "Too vague" stays hard.

## NFRs

**Bottom line:** two NFRs are measured, four are targets, and three rest on assumptions about other systems. Each assumption has a question for its owner. **Source:** `measured` = [evidence](8-evidence.md), `target` = our goal, `assumption` = not confirmed.

| Area | Requirement | Source | Question for the owner |
|---|---|---|---|
| Access | User context only; no service-account reads | assumption | EHR team: does the EHR give a SMART on FHIR user token at sign? |
| Logging (PDL, HSLF-FS 2016:40) | Audit per check, open to the region's log follow-up | assumption | EHR team: can we write AuditEvent and Provenance into the EHR log? |
| Minimisation | Masked text + element list only | target | – |
| Latency | p95 < 2 s, hard timeout 4 s, then rules-only | measured in the dress rehearsal, local `gemma4:e4b-mlx`, n = 44 calls: p50 1.69 s, p95 2.01 s (just over the target); first cold call hit the 4 s timeout. Warm the model before a demo ([rehearsal](../../docs/rehearsal.md)) | Gateway owner: what is the p95 latency for a 1,200-token call? |
| Availability | Never blocks sending | target | – |
| Cost | One short call per referral, about $0.000054 (below); tracked per tenant | measured tokens, list price | Gateway owner: what is the price per 1M tokens, and who pays? |
| Residency | AI Gateway only in production | target | – |
| Security | Untrusted text, no tools, schema check | target | – |
| Explainability | Evidence or rule on every finding | measured: 0 invented quotes in 16 direct calls ([evidence](8-evidence.md)) | – |

## Cost per call (measured tokens)

**Bottom line:** one extract call costs about **$0.000054** at the recorded list price, so 1,000 referrals cost about $0.054. On the local model the cost per token is $0.

| Input | Value | Source |
|---|---|---|
| Input tokens | p50 415, p95 428 | measured, dress rehearsal, n = 44 calls on the 3 sample cases |
| Output tokens | p50 133, p95 141 | measured, same run |
| Price | $0.05 in / $0.25 out per 1M tokens | `models.yaml` `price` of `openrouter/gpt-oss-120b`: OpenRouter list price, 25 Nov 2026 |

Arithmetic: 415 × $0.05 / 1,000,000 = $0.0000208. 133 × $0.25 / 1,000,000 = $0.0000333. Sum = $0.000054 per call.

- `make cost APP=referral-check` prints these numbers from `eval/calls.jsonl` after an eval run.
- The tokens come from `gemma4:e4b-mlx`. Another model counts tokens in a different way, so the priced model can differ by some percent.
- The earlier estimate assumed 1,200 input tokens. The measured prompt is 415 tokens, because the sample referrals are short. A real referral is longer: measure again on your 20 cases.
- If the model reasons by default, output grows to about 750 tokens ([evidence](8-evidence.md)). The cost then grows to about $0.00021 per call.
- The production price comes from the gateway owner (open question 17 in [open questions](../../spec/04-open-questions.md)).

## Test, release and monitor output that is not deterministic

**Bottom line:** code decides each finding, so only the extract step varies. We test it with repeated eval runs, release it in steps, and watch it in production. Shared method: [test, release, monitor](../../spec/01-shared/5-test-release-monitor.md).

- **Test:** run 20 cases × 5 runs with temperature 0 and a pinned model and prompt. Report pass^5 (target ≥ 0.95), recall (≥ 0.90) and false alarms (≤ 0.2 per complete referral). Hold out 5 cases.
- **Test the safety net:** hand-made bad quotes must become `unclear`. Injection cases must still list the gaps.
- **Release:** a new model or prompt version runs the full eval first. A regression on any threshold stops the release.

## Release and monitor

**Release gates:** a DPIA, a processor contract and QA/RA sign-off come before any real data. Shadow mode with real data also needs them.

1. Shadow at one clinic. Nobody sees the card.
2. Small GP group, opt-in.
3. Wider roll-out. QA/RA signs off each step. Versions stay pinned, with a one-step rollback.

**Monitor:** accept and dismiss per element, degraded rate, latency, validator downgrades, and the **return rate against the baseline**. If the dismiss rate for one element passes 50% in a week, review that checklist element with the clinic.
