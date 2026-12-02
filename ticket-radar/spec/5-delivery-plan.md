# 5. Delivery plan (180 min)

**Before the clock:** decide the values in [10-decide-before-build.md](10-decide-before-build.md).

| Min | Block | You | Coding agent | Output |
|---:|---|---|---|---|
| 10 | Frame | Purpose, riskiest assumption | – | Slide 1 text |
| 40 | Stream + labels | Plan incidents, label 25 cases | Generate noise themes, paraphrases | `stream.jsonl`, `cases.yaml` |
| 45 | Core | Review each step | T-M1 to T-M11 test-first, T-M10 (audit) early | Replay prints alerts |
| 25 | Eval + fix | Read misses, pick the failure | `/eval-run`, propose fix | `RESULTS.md` |
| 20 | Architecture | ADR, NFRs | Draft diagram | `docs/adr/0001`, slide |
| 10 | Part 5 | Guardrails, team | – | 2 slides |
| 20 | Slides + backup | Record demo | – | Deck + video |
| 10 | Log + buffer | Work log, hours | – | `docs/ai-work-log.md` |
| **180** | | | | |

## Rehearsal check

**Bottom line:** the rehearsed numbers fit this plan. Keep the block sizes. Source: [`docs/rehearsal.md`](../../docs/rehearsal.md).

| Measure | Value |
|---|---|
| Agent time per Must (rehearsed pair) | T-M1 75 s, T-M4 65 s |
| Agent time for the core block | about 13 min of 45 min |
| Time left in the core block for your review | about 32 min |
| Gate time per requirement | 21 to 29 s per run; a red run adds one round |

1. Run `make gates APP=ticket-radar` after each requirement. It formats first and runs regcheck early.
2. Put PII-shaped test strings only in `tests/fixtures/`.
3. Build T-M10 (audit) early. Regcheck at stage build needs the audit. In the rehearsal, 10 of 23 gate runs were red for this alone.
4. If one requirement takes more than 4 min, review once per block instead of once per requirement.

## Stop points

- 50 min: stream not ready → drop slow-burn incident.
- 95 min: no alerts → drop T-S*; keep detection.
- 120 min: eval not run → stop building.

## Cut order

HL7 signal → model ladder → slow-burn → embeddings hints. **Never cut:** eval, one failure, fallback, scrubber.
