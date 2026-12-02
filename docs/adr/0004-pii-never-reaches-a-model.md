# ADR 0004: Personal data never reaches a model

**Status:** Accepted, 2026-12-02.

## Context

- The brief allows synthetic or public data only. Only the AI Gateway may carry patient data to a model.
- Two models can see text here: the app's model and Claude, which writes the code.

## Decision

Several layers, each tested:

| Layer | Stops |
|---|---|
| App: `mask()` then `Gateway.run` | The gateway refuses text that still holds PII |
| Hook: `prompt_pii_guard` | A prompt with PII never reaches Claude |
| Hook: `read_pii_guard` | Claude cannot read a file with PII outside synthetic data |
| Hook: `pii_guard` | Claude cannot write PII outside synthetic data |
| Hook: `output_pii_alert` | Tool output with PII: the user is warned, Claude is told not to use it |
| Gate: `make pii-scan` | PII in the repo fails the gate |

- The gate hooks fail closed. Reports name the kind of data, never the value.
- Synthetic PII lives only in `*/data/synthetic/` and `*/tests/fixtures/`, or in a file marked `pii-scan: synthetic`.

## Consequences

- The output alert cannot take back output that Claude has already seen. The read guard is the real stop.
- Pattern matching misses names outside the synthetic list. The gateway and the scan reduce that risk; they do not remove it.

**Held by:** `.claude/hooks/*_test.py`, `make test-claude` (0 turns, 0 cost), `GDPR-02` and `GDPR-03`.

**Update 2026-12-02:** The PII hooks, the policy and the scan moved to the `pii-guard` plugin (`regkit_privacy`). `caseshared.privacy` re-exports `regkit_privacy`.
