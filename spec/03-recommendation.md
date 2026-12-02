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
| Fits 3 h | One specialty, CLI, 20 cases |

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
| Fits 3 h | 5 | 3 | 4 | 2 |
| Objective eval | 5 | 3 | 4 | 3 |
| EHR integration | 5 | 5 | 2 | 1 |
| User value easy to show | 5 | 5 | 4 | 3 |
| Low regulatory risk | 4 | 2 | 4 | 4 |
| Safe fallback | 5 | 4 | 4 | 4 |
| **Sum of 30** | **29** | **22** | **22** | **17** |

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
- **Case 4.** Best for developer practices. Setup and mutation testing eat the 3 h, and there is almost no FHIR/HL7. Choose it only with a repository that **already builds**.
- **Case 5, own idea [Brief].** Only if you know the problem well, can explain where it comes from and why it matters, and it has real integration and data. You must build the framing yourself, inside the same 3 h.

## Final choice rule

**Bottom line:** the timed rehearsal decides, not the scores above. Pick by the result in [`docs/rehearsal.md`](../docs/rehearsal.md).

1. Rehearse the build of each app with a timer. Record the minutes per requirement in `docs/rehearsal.md`.
2. Add up the rehearsed minutes for each app's Must requirements.
3. Compare each total with the [3-hour plan](01-shared/1-three-hour-plan.md).
4. If only one app fits the plan with ≥ 15 min buffer, choose that app.
5. If both apps fit with ≥ 15 min buffer, or neither does, choose referral-check.

**Result on 2026-12-02:** both apps fit. Referral-check has about 23 min left in its core block, ticket-radar about 32 min. The rule gives **referral-check**. The numbers are agent seconds, a lower bound. If you time a requirement yourself, apply the rule again.

## Change the choice if

- If no model runs within 10 minutes, Case 1 still works as the rules-only baseline with a stub. Say that AI is **not proven**, and fix the model first.
- You have strong real knowledge of another user → passion and honest detail can win.

## The 3-hour core of Case 1

[Requirements](../referral-check/spec/2-requirements.md): R-M1 to R-M12, cardiology, CLI, 20 cases × 5 runs, one real failure fixed, AI-off demo.

## Demo (inside the 10 min of Part 2)

1. Brief's example → findings with sources (2 min)
2. "Usual statin" or a conflict → show limits (2 min)
3. Injection case → ignored (1 min)
4. AI off → labelled fallback, send not blocked (1 min)
5. Results, failure, fix (4 min)
