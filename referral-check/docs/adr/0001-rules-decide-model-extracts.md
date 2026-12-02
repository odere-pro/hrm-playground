# ADR 0001 (referral-check): Rules decide; the model only extracts

**Status:** Accepted, 2026-12-02. Root decision: `docs/adr/0002`.

## Context

- Completeness depends on the clinic's rules and on free text.
- A missed gap delays care. A false alarm causes alert fatigue. PDL and QA/RA need traceability.

## Options

- (A) The model judges completeness.
- (B) Rules on structured fields only.
- (C) Rules decide; the model returns a status and an exact quote per element.

## Decision

C.

## Consequences

- Decision logic is deterministic, versioned and testable. The model job is small and measurable.
- Each checklist needs a clinical owner. "Question too vague" stays hard.

**Held by:** R-M5 to R-M7 tests, the quote check, eval recall and false alarms.
