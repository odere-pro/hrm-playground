# 9. Decide before build

**Bottom line:** the owner decides the values below before the 180 min clock starts. The spec does not fix them yet. The rehearsal agent had to guess each one. The guesses are not decisions. Do not build from a row with an empty "Decision" cell.

| # | Requirement | Question | Rehearsal guess (not decided) | Decision |
|---|---|---|---|---|
| S2 | T-M3 | Which greeting lines and e-mail sign-offs does the normaliser strip? | Greetings: hej, hejsan, hi, hello, hallå, dear, god morgon. Sign-offs: `--`, mvh, med vänliga hälsningar, hälsningar, best regards, kind regards, regards, thanks, tack. | |
| S3 | T-M5 | How long is a release window, and which release does a ticket belong to? | The latest release at or before the ticket. The window is 72 h or until the next release. Other tickets go under `none` and get no burst test. | |
| S4 | T-M6 | Which baseline period, floor and Poisson alpha? What does "by ticket 5" mean? | Baseline: 7 days before the release. Floor: 0.1 per hour. Burst: P < 0.01 with λ = 2 h × baseline, and ≥ 3 distinct customers. "By ticket 5": the 5th ticket of the group. | |
| S7 | T-M9 | Which tickets do `count` and `first_seen` cover? | The whole group after the release. | |
| S8 | T-M9 | Which rule sets `safety_flag`? | `object` in {lab_result, prescription, medication_list, referral, note} and `symptom` in {missing_or_empty, wrong_content}. | |
| S9 | T-M1, T-M9 | Which owner component does each `object` map to? Which team gets an unknown component? | lab_result → lab-list, prescription → prescription-print, medication_list → medication-list, referral → referral-send, appointment → appointment-calendar, note → note-editor, login → login. Unknown → Triage. | |
| S10 | T-M8 | What is the CLI form for confirm and dismiss? | `radar replay <stream> --decide a-001=confirm` (or `=dismiss`). No decision → `pending`, and nobody is paged. | |
| S13 | T-M11 | Which keyword lists and key format? What counts as "model down"? | Any degraded gateway result. Key: `kw:<product_area>/<missing\|wrong\|error\|slow\|crash\|other>`. The alert has `degraded: true` and `source: rules`. | |
| S16 | T-M12 | Which data and which code compute each threshold in `eval/thresholds.yaml`? | `detect_by_ticket`, `detect_minutes`, `alert_precision` and `false_alerts_per_noise_day` need the 72 h stream. The cases cannot compute them. | |

## Related fixes in the spec

The rehearsal also found contradictions. These are fixed, not open:

- T-M3 strips greeting lines and e-mail sign-offs, not the ticket signature.
- T-M7 has a test and an eval.
- T-M10 allows enum values and ids in the audit file.
- T-M12 has a test, because no threshold traces to it.
- The alert JSON in [3-design](3-design.md) matches `radar.contracts.Alert`.
