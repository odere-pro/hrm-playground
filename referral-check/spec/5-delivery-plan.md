# 5. Delivery plan (180 min)

Step 1 (this setup) is preparation, reported apart from the 3 h.

Before the clock: decide the values in [10-decide-before-build.md](10-decide-before-build.md).

| Min | Block | You | Coding agent | Output |
|---:|---|---|---|---|
| 10 | Frame | Intended purpose, riskiest assumption | – | Slide 1 text |
| 35 | Data + labels | Write 20 cases, label every element | Draft bundle wording | `eval/cases.yaml`, bundles |
| 40 | Core | Review each step | R-M1 to R-M9 test-first (`/build-step`) | CLI runs |
| 25 | Eval + fix | Read misses, pick the failure | Run `/eval-run`, propose fix | `RESULTS.md` before/after |
| 10 | Page | Check wording | R-S1 | Web page |
| 20 | Architecture | ADR, NFRs | Draft diagram | `docs/adr/0001`, slide |
| 10 | Part 5 | Guardrails, team | – | 2 slides |
| 20 | Slides + backup | Record demo | – | Deck + video |
| 10 | Log + buffer | AI work log, hours | – | `docs/ai-work-log.md` |
| **180** | | | | |

## Rehearsal check

**Bottom line:** the rehearsed numbers fit this plan. Keep the block sizes. Source: [`docs/rehearsal.md`](../../docs/rehearsal.md).

| Measure | Value |
|---|---|
| Agent time per Must (rehearsed pair) | R-M1 121 s, R-M5 109 s |
| Agent time for the core block | about 17 min of 40 min |
| Time left in the core block for your review | about 23 min |
| Gate time per requirement | 21 to 29 s per run; a red run adds one round |

1. Run `make gates APP=referral-check` after each requirement. It formats first and runs regcheck early.
2. Put PII-shaped test strings only in `tests/fixtures/`.
3. If one requirement takes more than 4 min, review once per block instead of once per requirement.

## Stop points

- 45 min: cases not labelled → cut to 15 cases.
- 85 min: core not running → drop the page and the ladder.
- 110 min: eval not run → stop building, run eval.

## Cut order

Page → model ladder → second specialty → HL7. **Never cut:** eval, one failure, fallback, work log.
