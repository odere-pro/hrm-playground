# ADR 0001 (ticket-radar): Closed-list signatures decide grouping

**Status:** Accepted, 2026-12-02. Evidence: `spec/8-evidence.md`.

## Context

- Hundreds of tickets arrive after a release. Alerts must be fast and explainable.
- A spike with `embeddinggemma-2` gave "same bug" pairs 0.70–0.84 and "different bug" pairs 0.77–0.87. No threshold separates them.

## Options

- (A) Embeddings and clustering.
- (B) Keyword rules.
- (C) A small model returns a signature from closed lists; code groups and tests bursts.

## Decision

C. Embeddings only suggest merges to a person.

## Consequences

- Alerts explain themselves: "5 in 92 min vs 0.25/h".
- The enum lists need versions; unknown tickets land in `other`.

**Held by:** T-M4 to T-M6 tests, pair F1 and time-to-detect in the eval.
