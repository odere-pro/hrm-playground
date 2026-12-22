# 7. Presentation (30 min + 30 min discussion)

**Bottom line:** 5 parts, 30 minutes, 10 slides plus the demo. The numbers on the slides come from the build; the rehearsal numbers are a fallback, marked as such.

| Part | Min | Slides | Content |
|---|---:|---:|---|
| 1 Framing | 3 | 1 | Problem, purpose, riskiest assumption: same bug vs same module |
| 2 Prototype + eval | 10 | 3 + demo | Replay demo; embeddings failure → signature design; results |
| 3 Architecture | 7 | 3 | Flow, ADR-001, NFRs with measured cost and latency, NIS2 + vigilance hand-off |
| 4 How I built it | 4 | 1 | AI for noise and harness; never labels or thresholds. Where AI was wrong, what I did not delegate |
| 5 Practices | 6 | 2 | Guardrails with measured baselines (mutation score of slice D5); Li's gateway bypass is exactly this risk; the `agentic-dev-kit` plugins as a team tool |

## Demo script

1. Replay `stream-01` (72 h) from the cache: first alert after ticket 5 (2 min).
2. Show why: counts, baseline, examples (1 min).
3. The worst miss of the first run, and its fix (2 min). Say what the second run did not fix.
4. `RADAR_MODEL_OFF=1` → keyword mode still alerts (1 min).
5. Results table (4 min).

## Changed-assumption answers

The answers live in [architecture](../docs/architecture.md#changed-assumption-answers). Use that table on the Part 3 slide.
