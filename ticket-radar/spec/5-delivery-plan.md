# 5. Delivery plan

**Before the build:** decide the values in [10-decide-before-build.md](10-decide-before-build.md).

| Order | Block | You | Coding agent | Output |
|---:|---|---|---|---|
| 1 | Frame | Purpose, riskiest assumption | – | Slide 1 text |
| 2 | Stream + labels | Plan incidents, label 25 cases | Generate noise themes, paraphrases | `stream.jsonl`, `cases.yaml` |
| 3 | Core | Review each step | T-M1 to T-M11 test-first, T-M10 (audit) early | Replay prints alerts |
| 4 | Eval + fix | Read misses, pick the failure | `/eval-run`, propose fix | `RESULTS.md` |
| 5 | Architecture | ADR, NFRs | Draft diagram | `docs/adr/0001`, slide |
| 6 | Part 5 | Guardrails, team | – | 2 slides |
| 7 | Slides + backup | Record demo | – | Deck + video |

## Build rules

1. Run `make gates APP=ticket-radar` after each requirement. It formats first and runs regcheck early.
2. Put PII-shaped test strings only in `tests/fixtures/`.
3. Build T-M10 (audit) early. Regcheck at stage build needs the audit.
4. Review each requirement before the next one starts.

## Cut order

If a block does not work, cut in this order: HL7 signal → model ladder → slow-burn → embeddings hints. **Never cut:** eval, one failure, fallback, scrubber.
