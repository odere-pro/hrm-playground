# Target product

**[Design]**, with EHR features marked in [architecture](../../01-shared/3-architecture.md) as **[Assumption]**.

## Data flow

1. GP presses sign/send. EHR calls the service: CDS Hooks `order-sign` with a SMART on FHIR user token.
2. Service reads the draft and the patient's MedicationStatement, Observation, Condition **as that user**.
3. Rules engine loads the receiving unit's versioned checklist, by unit id.
4. Minimiser. Only free text + element list go to the Gateway.
5. Validate, merge, return a card in time.
6. Write FHIR AuditEvent. Provenance marks AI findings.
7. Telemetry without patient data: latency, degraded rate, finding counts, GP action (accept, dismiss, override).

HL7 v2 lab results reach the record and are read as Observation.

## ADR-001. Rules decide, AI only extracts

- **Context:** completeness depends on rules and free text. Misses delay care. False alarms cause fatigue. PDL and QA/RA need traceability.
- **Options:** (A) AI judges everything. (B) Rules on structured fields only. (C) Rules decide; AI only extracts status per element with a quote.
- **Decision:** C.
- **Consequences:**
  - \+ Decision logic is deterministic, versioned and testable. The AI job is small and measurable.
  - − Each checklist needs a clinical owner. "Question too vague" stays hard.

## NFRs

| Area | Requirement |
|---|---|
| Access | User context. No service-account reads. Limited scopes |
| PDL / HSLF-FS 2016:40 log | AuditEvent per check, linked to user and patient, open to customer log follow-up |
| Minimisation | Text + element list only, identifiers as tokens |
| Latency | p95 < 2 s; hard timeout 4 s, then do not block. **Test early; 2 s is hard for an LLM** |
| Availability | Never blocks sending. Gateway down = rules-only card, labelled |
| Cost | One short call per referral. Budget with Gateway owner, per tenant |
| Residency | Swedish data centre only, no public AI |
| Security | Untrusted text, no tools, schema check |
| Explainability | Evidence or rule on every finding |

## Test and release

- CI: unit tests for rules and merge; eval on each prompt, model or rule change, stored per version.
- Shadow at one clinic (logged, not shown) → small GP group → wider. QA/RA sign-off each step. Versions pinned.
- Monitor: accept/dismiss per element, degraded rate, latency, **return rate vs baseline**. More dismissals on one element → review that rule or prompt.
