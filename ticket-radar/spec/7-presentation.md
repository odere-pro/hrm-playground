# 7. Presentation (30 min + 30 min discussion)

**Bottom line:** 5 parts, 30 minutes, 10 slides plus the demo. The numbers on the slides come from the build; the rehearsal numbers are a fallback, marked as such.

| Part | Min | Slides | Content |
|---|---:|---:|---|
| 1 Framing | 3 | 1 | Problem, purpose, riskiest assumption: same bug vs same module |
| 2 Prototype + eval | 10 | 3 + demo | Replay demo; embeddings failure → signature design; results |
| 3 Architecture | 7 | 3 | Flow, ADR-001, NFRs with measured cost and latency, NIS2 + vigilance hand-off |
| 4 How I built it | 4 | 1 | Work log: AI for noise and harness; never labels or thresholds. Where AI was wrong, what I did not delegate. Prep plus build hours |
| 5 Practices | 6 | 2 | Guardrails with measured baselines (mutation 94%); Li's gateway bypass is exactly this risk; the public `regkit-claude-marketplace` plugins as a team tool |

## Demo script

1. Replay 72 h fast: first alert after ticket 5 (2 min).
2. Show why: counts, baseline, examples (1 min).
3. "Receptutskrift" trap and fix (2 min).
4. AI off → keyword mode still alerts (1 min).
5. Results table (4 min).

## Changed-assumption answers

The answers live in [architecture](../docs/architecture.md#changed-assumption-answers). Use that table on the Part 3 slide.
