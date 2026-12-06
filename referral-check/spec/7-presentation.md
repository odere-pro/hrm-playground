# 7. Presentation (30 min + 30 min discussion)

**Bottom line:** 5 parts, 30 minutes, 10 slides plus the demo. The numbers on the slides come from the build; the rehearsal numbers below are a fallback, marked as such.

| Part | Min | Slides | Content |
|---|---:|---:|---|
| 1 Framing | 3 | 1 | Problem, intended purpose, riskiest assumption: absent vs missing vs implied |
| 2 Prototype + eval | 10 | 3 + demo | Demo (below); results table; one failure with cause and fix |
| 3 Architecture | 7 | 3 | Flow, ADR-001, NFRs with measured cost and latency (p95 2.01 s against 2 s: say it is a miss); test/release/monitor; regulations table from `make regcheck` |
| 4 How I built it | 4 | 1 | Work log: AI for bundles and scaffolding; never labels or thresholds. Where AI was wrong (7 rows), what I did not delegate (3). Prep plus build hours |
| 5 Practices | 6 | 2 | Guardrails with measured baselines (mutation 94%); Jesper, Fatima, Oskar, Li; the public `regkit-claude-marketplace` plugins as a team tool |

## Demo script (inside Part 2)

1. Brief example → missing medication, unclear question, with evidence (2 min).
2. "Usual statin" or conflict → show the limit (2 min).
3. Injection case → gaps still listed (1 min).
4. AI off → labelled rules-only result (1 min).
5. Results + failure + fix (4 min).

## Changed-assumption answers

The answers live in [architecture](../docs/architecture.md#changed-assumption-answers). Use that table on the Part 3 slide.
