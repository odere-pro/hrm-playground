# 1. The 3-hour plan

**[Brief]** About 2–3 hours at home. More time is not better. **[Design]** The split below is ours.

| Min | Block | Output |
|---:|---|---|
| 10 | Frame the idea, user and riskiest assumption | One paragraph + intended purpose |
| 35 | Synthetic data and eval set, **before the prompt** | 15–20 labelled cases |
| 45 | Core prototype | One command that runs |
| 20 | Run eval, study failures, one fix, run again | `results.md` with before and after |
| 20 | Architecture, ADR, NFRs | 1 sketch + 1 page + 1 table |
| 10 | Part 5: guardrails and team | 2 slides |
| 25 | Slides + backup recording | Deck + video or screenshots |
| 5 | Finish the work log (write notes **as you go**) | Log + hours |
| 10 | Buffer | – |
| **180** | | |

Each case can shift minutes between the first blocks. The total stays 180.

## Rules

- One happy path and one failure path must work end to end. Depth beats breadth.
- Write the expected answers yourself, before you see model output.
- Stop at each time limit. Write what you did not do. That is a result too.
- Be honest about total time. Say clearly if preparation, such as this spec, came on top of it.

## Cut in this order

1. UI
2. Second model comparison
3. HL7 parsing (keep FHIR)
4. Extra specialty, ward or module

**Never cut:** eval set, one shown failure, fallback when AI is down, AI work log.

## Choose the model route early (5 min max)

Synthetic data only, so any model is allowed. Hide it behind a small `GatewayClient` interface so it looks like the Acme AI Gateway. Keep a stub or saved answers so the demo works offline. **Label replayed answers clearly. They do not count as new eval runs.**
