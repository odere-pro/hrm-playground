# Recommendation

**Bottom line:** build **Case 3, ticket radar**, next. Its spec and scaffold are ready in [ticket-radar](../ticket-radar/spec/README.md). Case 1, the referral check, is done and lives in its own repo, `acme-reference-check`. It is not on this list.

Opinion, **[Design]**. The scores are judgement, not measurement.

## Priority list

| Priority | Candidate | Score of 25 | Why this place | State |
|---:|---|:-:|---|---|
| 1 | Case 3, ticket radar | 18 | Good engineering and statistics story; no medical-device risk; safe keyword fallback | Spec and scaffold ready; 9 values to decide |
| 2 | Case 2, shift handover | 19 | Strongest patient-safety story and best EHR fit, but hard to grade and close to a medical device | Spec only |
| 3 | Case 4, legacy code companion | 15 | Best for developer practices, but almost no FHIR/HL7 and needs a repo that already builds | Spec only |

Case 3 is first with one point less than Case 2, because it is the only candidate with a spec and a working scaffold.

## Why Case 3: ticket radar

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
- Time-based evaluation needs a 72 h synthetic stream. It does not exist yet.
- The 25 labelled cases do not exist yet. Only 3 sample cases are in `eval/cases.yaml`.
- Noise can kill trust. A person confirms each alert before a team is paged.

## Compare (5 = best for you)

| | 2 Handover | 3 Radar | 4 Legacy |
|---|:-:|:-:|:-:|
| Objective eval | 3 | 4 | 3 |
| EHR integration | 5 | 2 | 1 |
| User value easy to show | 5 | 4 | 3 |
| Low regulatory risk | 2 | 4 | 4 |
| Safe fallback | 4 | 4 | 4 |
| **Sum of 25** | **19** | **18** | **15** |

| Fact | 2 | 3 | 4 |
|---|---|---|---|
| Patient data | Yes | Sometimes, pasted | No (code) |
| AI route | Gateway | Gateway | Approved assistant / Gateway |
| MDR risk | Medium | None for tool; feeds vigilance | None for tool; IEC 62304 |
| Main danger | Omission, invention | Missed incident, noise | Confident wrong answer |
| Team link | Fatima | Li | Jesper, Anna, Fatima |

## Why not the others first

- **Case 2, priority 2.** Strongest patient-safety story. But meaning is hard to grade, 100% recall is the target, and it drifts easily into a medical device. Choose it to show **evaluation depth**.
- **Case 4, priority 3.** Best for developer practices. Setup and mutation testing take most of the time, and there is almost no FHIR/HL7. Choose it only with a repository that **already builds**.

## Change the choice if

- If no model runs, Case 3 still works in keyword mode. Say that AI is **not proven**, and fix the model first.
- You have strong real knowledge of another user → passion and honest detail can win.

## Demo (inside the 10 min of Part 2)

1. Replay 72 h fast: first alert after ticket 5 (2 min).
2. Show why: counts, baseline, examples (1 min).
3. "Receptutskrift" trap and fix (2 min).
4. AI off → keyword mode still alerts (1 min).
5. Results table (4 min).
