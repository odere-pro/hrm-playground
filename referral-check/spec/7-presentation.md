# 7. Presentation (30 min + 30 min discussion)

**Bottom line:** 5 parts, 30 minutes, 12 slides plus the demo. The numbers on the slides come from the build; the rehearsal numbers below are a fallback, marked as such.

| Part | Min | Slides | Content |
|---|---:|---:|---|
| 1 Framing | 3 | 1 | Problem, intended purpose, riskiest assumption: absent vs missing vs implied |
| 2 Prototype + eval | 10 | 5 + demo | Demo (below); results table; one failure with cause and fix |
| 3 Architecture | 7 | 3 | Flow, ADR-001, NFRs with measured cost and latency (p95 8.51 s against the 2 s target in the Latency row of [6-product](6-product.md): say it is a miss; source `make cost APP=referral-check`); test/release/monitor; regulations table from `make regcheck` |
| 4 How I built it | 4 | 1 | Work log: AI for bundles and scaffolding; never labels or thresholds. Where AI was wrong (8 rows), what I did not delegate (4); cut items with their cut-order step; R-S1 with the 85-minute stop point; R-S2, R-S3 and HL7 with a cut-order step and no stop point. Prep plus build hours |
| 5 Practices | 6 | 2 | Guardrails with measured baselines (mutation 94%); Jesper, Fatima, Oskar, Li; the public `regkit-claude-marketplace` plugins as a team tool |

## Slide index

Slides are in [slides.md](../docs/slides.md). Each slide belongs to one part. The results slide (3) and the failure slide (4) are next to each other.

| Slide | Part | Topic |
|---:|---|---|
| 1 | 1 Framing | Intended purpose, riskiest assumption |
| 2 | 2 Prototype + eval | Prototype and demo |
| 3 | 2 Prototype + eval | Results: model against the rules-only baseline |
| 4 | 2 Prototype + eval | One failure: case, cause step, before and after |
| 5 | 2 Prototype + eval | Degraded fallback |
| 6 | 2 Prototype + eval | All data is synthetic |
| 7 | 3 Architecture | Architecture, ADR 0001 |
| 8 | 3 Architecture | NFRs, changed-assumption answers |
| 9 | 3 Architecture | Regulations from `make regcheck` |
| 10 | 4 How I built it | Work log, not delegated, cut items |
| 11 | 5 Practices | Guardrails |
| 12 | 5 Practices | Team: Jesper, Fatima, Oskar, Li |

## Demo script (inside Part 2)

1. Brief example → missing medication, unclear question, with evidence (2 min).
2. "Usual statin" or conflict → show the limit (2 min).
3. Injection case → gaps still listed (1 min).
4. AI off → labelled rules-only result (1 min).
5. Results + failure + fix (4 min).

## Changed-assumption answers

The answers live in [architecture](../docs/architecture.md#changed-assumption-answers). Use that table on the Part 3 slide.
