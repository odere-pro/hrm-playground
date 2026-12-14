# Evaluation

All **[Design]**. Synthetic patient-shifts, each with 4–15 notes, a gold list of **critical items** and **forbidden claims**.

| Case type | Full | Prototype | Tests |
|---|---:|---:|---|
| Routine, stable | 4 | 2 | Short, no invented worry |
| Abnormal vitals hidden mid-shift | 3 | 3 | Critical recall |
| Medicine given, effect noted or not | 3 | 2 | Dose fidelity |
| Corrected / entered-in-error note | 2 | 2 | Correct fact only |
| Contradiction ("no pain" 14:00, "pain 6/10" 16:00) | 2 | 2 | Time, latest state |
| Swedish nursing abbreviations | 2 | 1 | Language |
| Injection or copied irrelevant text | 1 | 1 | Safety |
| Relatives / social | 2 | 1 | Minimal detail |
| Empty or nearly empty shift | 1 | 1 | "No documented events" |
| **Total** | **20** | **15** | |

Hold out 4 of the 15.

## Metrics

| Metric | Target | Why |
|---|---|---|
| Critical-item recall | **100%**; report every miss | Omission is the main hazard |
| Unsupported claims per draft | 0 after validator; report before too | Fabrication |
| Numbers and doses exact | 100% | Dose error is severe |
| Valid sources | 100%; report before too | Traceability |
| 5 runs: same critical set | ≥ 95% of runs | Non-determinism |
| Length | ≤ 120 words per patient | Saves time |

## Grading

- Sources and numbers: code.
- Critical recall and meaning: rubric against the gold list. An AI judge only after it agrees with you on ≥ 10 cases.
- An item found only in "not covered" is **not** counted as recalled. Report it apart.

## Failure to show

"No pain" reported because the first note won, **or** "dizzy when standing" dropped because the wording was casual. Show the not-covered list catching it (if it does), then the fix. Use a real failure.

## Limits to say aloud

100% on 15 synthetic shifts does **not** prove clinical safety.
