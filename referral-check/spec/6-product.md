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

**Bottom line:** three NFRs are measured, four are targets, and two rest on assumptions about other systems. Each assumption has a question for its owner. **Source:** `measured` = [evidence](8-evidence.md), `target` = our goal, `assumption` = not confirmed.

| Area | Requirement | Source | Question for the owner |
|---|---|---|---|
| Access | User context only; no service-account reads | assumption | EHR team: does the EHR give a SMART on FHIR user token at sign? |
| Logging (PDL, HSLF-FS 2016:40) | Audit per check, open to the region's log follow-up | assumption | EHR team: can we write AuditEvent and Provenance into the EHR log? |
| Minimisation | Masked text + element list only | target | – |
| Latency | p95 < 2 s, hard timeout 10 s ([R-M9](2-requirements.md), [ADR 0003](../docs/adr/0003-model-time-limit-10s.md)), then rules-only | measured, local `gemma4:e4b-mlx`, 100 calls: p50 7.65 s, p95 8.52 s. **Not met on local route:** p95 is above the 2 s target (valid measurement: RESULTS.md, not the dress rehearsal) ([evidence](8-evidence.md#latency-and-cost)) | Gateway owner: what is the p95 latency for a 1,200-token call? |
| Availability | Never blocks sending | target | – |
| Cost | One short call per referral; 0 USD on the local model, about $0.0000545 at list price (below); tracked per tenant | measured tokens (`make cost`), list price | Gateway owner: what is the price per 1M tokens, and who pays? |
| Residency | AI Gateway only in production | target | – |
| Security | Untrusted text, no tools, schema check | target | – |
| Explainability | Evidence or rule on every finding | measured: quote validity after the validator is 200 of 200 ([evidence](8-evidence.md)) | – |

## Cost per call (measured tokens)

**Bottom line:** on the local model one extract call costs 0 USD. At the recorded list price it costs about **$0.0000545**, so 1,000 referrals cost about $0.0545.

| Input | Value | Source |
|---|---|---|
| Input tokens | mean 454.1 | measured, `make cost APP=referral-check`, 100 calls |
| Output tokens | mean 127.0 | measured, same run |
| Latency | p50 7,649 ms, p95 8,508 ms | measured, same run |
| Price | $0.05 in / $0.25 out per 1M tokens | `models.yaml` `price` of `openrouter/gpt-oss-120b`: OpenRouter list price, 25 Nov 2026 |

Arithmetic: 454.1 × $0.05 / 1,000,000 = $0.0000227. 127.0 × $0.25 / 1,000,000 = $0.0000318. Sum = $0.0000545 per call.

- `make cost APP=referral-check` prints the tokens and latency from `eval/calls.jsonl` after an eval run.
- The tokens come from `gemma4:e4b-mlx`. Another model counts tokens in a different way, so the priced model can differ by some percent.
- The 20 cases are short. A real referral is longer: measure again on real volume.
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
