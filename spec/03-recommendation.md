# Recommendation

Opinion, **[Design]**. The scores are judgement, not measurement.

## Choose Case 1: referral completeness check

| Why | Detail |
|---|---|
| One clear user, one clear moment | GP, just before send. Easy to demo in a minute. |
| Real, measurable problem | About 1 in 5 returned, weeks of delay [Brief] |
| Fits the required technology | Referral and observation data are in the brief's FHIR API. Natural Gateway use. |
| Fair evaluation | Right or wrong per element. You can label by hand. |
| Best split of rules and AI | Rules decide, AI extracts. Easy to explain and audit. |
| Safe fallback | Rules-only still helps. Never blocks sending. |
| Safe scope | Administrative, likely outside MDR if it gives no medical advice |
| Good team story | Anna: FHIR. Fatima: eval. Both concerns become strengths. |

## Its weak sides (say them first)

- Synthetic text is cleaner than real text.
- False alarms can kill trust. 4 complete cases are few.
- Checklists need a clinical owner.
- Medication data through FHIR and calling at "sign" are assumptions.
- 2 s with an LLM is not proven.
- Other candidates may choose it too. Honest evaluation makes the difference.

## Compare (5 = best for you)

| | 1 Referral | 2 Handover | 3 Radar | 4 Legacy |
|---|:-:|:-:|:-:|:-:|
| Objective eval | 5 | 3 | 4 | 3 |
| EHR integration | 5 | 5 | 2 | 1 |
| User value easy to show | 5 | 5 | 4 | 3 |
| Low regulatory risk | 4 | 2 | 4 | 4 |
| Safe fallback | 5 | 4 | 4 | 4 |
| **Sum of 25** | **24** | **19** | **18** | **15** |

| Fact | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Patient data | Yes | Yes | Sometimes, pasted | No (code) |
| AI route | Gateway | Gateway | Gateway | Approved assistant / Gateway |
| MDR risk | Low if administrative | Medium | None for tool; feeds vigilance | None for tool; IEC 62304 |
| Main danger | Missed gap, alert fatigue | Omission, invention | Missed incident, noise | Confident wrong answer |
| Team link | Anna, Fatima | Fatima | Li | Jesper, Anna, Fatima |

## Why not the others

- **Case 2, second choice** (same score as Case 3; it wins on EHR fit and user value). Strongest patient-safety story. But meaning is hard to grade, 100% recall is the target, and it drifts easily into a medical device. Choose it to show **evaluation depth**.
- **Case 3.** Good engineering and statistics. EHR link is weak, and time-based evaluation takes time. Choose it if operations and data streams are **your strength**.
- **Case 4.** Best for developer practices. Setup and mutation testing take most of the time, and there is almost no FHIR/HL7. Choose it only with a repository that **already builds**.
- **Case 5, own idea [Brief].** Only if you know the problem well, can explain where it comes from and why it matters, and it has real integration and data. You must build the framing yourself.

## Status

**Bottom line:** Case 1 is done and lives in its own repo, `acme-reference-check`. The next candidate is **Case 3, ticket radar**: its spec and scaffold are ready in [ticket-radar](../ticket-radar/spec/README.md).

## Change the choice if

- If no model runs within 10 minutes, Case 1 still works as the rules-only baseline with a stub. Say that AI is **not proven**, and fix the model first.
- You have strong real knowledge of another user → passion and honest detail can win.

## Demo (inside the 10 min of Part 2)

1. Brief's example → findings with sources (2 min)
2. "Usual statin" or a conflict → show limits (2 min)
3. Injection case → ignored (1 min)
4. AI off → labelled fallback, send not blocked (1 min)
5. Results, failure, fix (4 min)
