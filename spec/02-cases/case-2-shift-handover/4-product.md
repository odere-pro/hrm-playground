# Target product

**[Design]**. EHR features are **[Assumption]**, see [architecture](../../01-shared/3-architecture.md).

## Data flow

1. Nurse starts it from the EHR handover view (SMART launch), or a job runs 30 min before shift change.
2. Read patients with an active Encounter: notes, vitals, medicines for the shift, under the nurse's access rights (PDL).
3. Code makes facts. Minimised text goes to the Gateway (extract, compose).
4. Validator removes unsupported sentences. Draft is shown, **not saved**.
5. Nurse edits and confirms. Only then store a Composition + Provenance (AI help, signing nurse).
6. AuditEvent per patient read and per draft. Telemetry: edit distance, dropped events, degraded rate.

**Open conflict:** a scheduled job has no logged-in nurse. The safe default is nurse-triggered. Pre-generation needs a legal and access design (which nurse, which patients). Structured vitals come as Observation. HL7 v2 brings lab results to the EHR.

## ADR-001. Extract, then compose, with sources

- **Context:** omission and fabrication; fast checking; full traceability.
- **Options:** (A) one-shot summary. (B) Extract and reorder only. (C) AI extracts events, code computes vitals and medicines, AI composes with sources, validator enforces.
- **Decision:** C.
- **Consequences:**
  - \+ Each step is tested alone. Numbers come from code or match a source. Review is fast.
  - − Two calls per patient. More prompts. Less fluent than A.

## NFRs

| Area | Requirement |
|---|---|
| Access | Nurse's context; only allowed patients; no ward-wide service reads |
| Record | Draft is transient until confirmed. Confirmed version + Provenance |
| Log | AuditEvent per patient read, for log follow-up |
| Latency | 30 patients ready in 10 min; one patient p95 < 15 s |
| Availability | Gateway down = plain view. Handover never blocked |
| Cost | 2 calls × 30 patients × 3 shifts = **180 calls per ward per day**. Agree budget |
| Relatives | Names tokenised; role + practical info only |
| Security | Untrusted notes, no tools, schema check |
| Usability (IEC 62366-1) | "AI draft - verify", clickable sources, visible not-covered list |

## Test and release

- CI: tests for windows, corrections, vitals; eval on each change. **Any new critical miss blocks release.**
- Classification review and QA/RA before anyone sees drafts. Shadow on one ward (compare with real handover) → a few opt-in nurses → ward.
- Monitor: edits per section, "something is missing" clicks, sentences caught by validator, preparation time.
