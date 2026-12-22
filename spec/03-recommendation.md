# Why ticket radar

**Bottom line:** build **ticket radar (case 3)**. It is the only case in this repo. Its spec, its scaffold and its [delivery plan](../ticket-radar/spec/5-delivery-plan.md) are ready. The owner still confirms the [decisions](../ticket-radar/spec/10-decide-before-build.md). See [ticket-radar](../ticket-radar/spec/README.md).

Opinion, **[Design]**.

## Reasons

| Why | Detail |
|---|---|
| Real, measurable problem | Hundreds of tickets after a release; days before anyone sees that twenty describe the same bug [Brief] |
| Fair evaluation | Each ticket pair is the same incident or not. You can label by hand. |
| Best split of code and AI | The model gives a signature from closed lists. Code groups, runs the burst test and builds the alert. |
| Measured design choice | Embeddings separated 5 of 9 hard pairs; the closed-list signature got 7 of 9 |
| Safe fallback | Model down → keyword and product-area counts with the same burst test |
| Safe scope | Internal triage tool, not a medical device. A confirmed safety cluster feeds vigilance; it does not decide it. |
| Good team story | Li: the gateway bypass is the risk that this tool shows how to avoid |

## Its weak sides (say them first)

- The EHR link is weak: tickets, not FHIR data.
- Patient data arrives by accident, pasted into tickets. The scrubber must catch it first.
- Time-based evaluation needs 20 synthetic streams of 72 h. They do not exist yet.
- The 25 labelled cases do not exist yet. Only 3 sample cases are in `eval/cases.yaml`.
- Noise can kill trust. A person confirms each alert before a team is paged.

## If no model runs

- Ticket radar still works in keyword mode. Say that AI is **not proven**, and fix the model first.

## Demo (inside the 10 min of Part 2)

1. Replay 72 h fast: first alert after ticket 5 (2 min).
2. Show why: counts, baseline, examples (1 min).
3. The worst miss of the first run, and its fix (2 min).
4. AI off → keyword mode still alerts (1 min).
5. Results table (4 min).
