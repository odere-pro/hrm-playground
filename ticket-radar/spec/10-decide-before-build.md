# 10. Decisions

**Bottom line:** each open value has a proposed decision, so the build does not stop. The coding agent proposed them on 2026-12-22. The owner has not confirmed one yet, so each row is an **[Assumption]**. Read S4, S8, S16 and S21 first: they decide which alerts a person sees.

To change a row, edit "Decision" and write `[Owner, date]` in it. Then change the test of that row before the code.

## Decisions

| # | Requirement | Question | Decision **[Assumption]** | Basis |
|---|---|---|---|---|
| S2 | T-M3 | Which greeting lines and e-mail sign-offs does the normaliser strip? | Greetings: hej, hejsan, hi, hello, hallå, dear, god morgon. Sign-offs: `--`, mvh, med vänliga hälsningar, hälsningar, best regards, kind regards, regards, thanks, tack. | Rehearsal guess, kept |
| S3 | T-M5 | How long is a release window, and which release does a ticket belong to? | The latest release at or before the ticket. The window is 72 h or until the next release. Other tickets go under `none`, get no burst test, and show in the counts. | Rehearsal guess, kept. The count is new |
| S4 | T-M6 | Which baseline period, floor and Poisson alpha? What does "by ticket 5" mean? | Baseline: tickets with the same key before the release, at most 7 days, divided by the hours that the stream covers. Floor: 0.1 per hour. Burst: P < **0.001** with λ = 2 h × baseline, and ≥ 3 distinct customers. "By ticket 5": the 5th ticket of the **planted incident**. | Changed. The guess of 0.01 gave 1.68 false alerts per noise day in a [simulation](8-evidence.md#burst-settings-simulation). 0.001 gave 0.27 |
| S7 | T-M9 | Which tickets do `count` and `first_seen` cover? | `count`, `customers`, `first_seen` and `examples` cover the 2 h window that raised the alert. `raised_at` is the time of the last ticket in that window. `total` is the size of the group at the end of the replay. | Changed. The guess was the whole group. Then "5 tickets in 92 min" is false after ticket 6 |
| S8 | T-M9 | Which rule sets `safety_flag`? | `object` in {lab_result, prescription, medication_list, referral, note} and `symptom` in {missing_or_empty, wrong_content}. The keyword path uses the same rule on area and symptom. | Rehearsal guess, kept. QA/RA must confirm |
| S9 | T-M1, T-M9 | Which owner component does each `object` map to? Which team gets an unknown component? | lab_result → lab-list, prescription → prescription-print, medication_list → medication-list, referral → referral-send, appointment → appointment-calendar, note → note-editor, login → login. Unknown → Triage. | Rehearsal guess, kept |
| S10 | T-M8 | What is the CLI form for confirm and dismiss? | `radar replay <stream> --user <id> --decide a-001=confirm` (or `=dismiss`). No decision → `pending`, and nobody is paged. An alert ID is valid for one stream and one set of versions. | Changed: `--user` is new, because the audit must show who decided |
| S13 | T-M11 | Which keyword lists and key format? What counts as "model down"? | Any degraded gateway result. Key: `kw:<product_area>/<missing\|wrong\|error\|slow\|crash\|other>`. The alert has `degraded: true` and `source: rules`. | Rehearsal guess, kept |
| S16 | T-M12 | Which data and which code compute each threshold in `eval/thresholds.yaml`? | The streams are eval cases with the tag `stream`. The scorer gives counts. See [Thresholds](#thresholds-s16). | Changed. Two of today's thresholds cannot fail |
| S17 | T-M11 | What happens when some calls fail and some work? | Code computes the keyword key of every ticket. If one ticket has no signature, the keyword groups of all tickets also run through the burst test. A `rules` alert that shares a ticket with an `ai` alert is dropped. | New. The rehearsal build missed the incident when each second call failed |
| S18 | T-M2 | Which forms of a personnummer must the scrubber find? | 10 or 12 digits with: no separator, `-`, `+`, a space, a no-break space, a hyphen with spaces, a dash of another kind, or an invisible character. The clean step makes one form first: it joins the parts only when the check digit is right. Then the shared mask runs. | New. The shared mask misses 9 of 14 tested forms ([evidence](8-evidence.md#personnummer-forms)) |
| S19 | T-M11 | When does the replay stop to call a model that is down? | After 3 time-outs or model errors in a row. A bad answer does not count. | New. 300 tickets × 8 s = 40 min with no result |
| S20 | T-M4 | What is the cache key, and what does the cache hold? | Key: SHA-256 of the prompt version, the enum version, the model and the normalised text. It holds the signature only. A failed call is never stored. | New. With the text hash alone, a new prompt gives old answers |
| S21 | T-M10 | What happens when the audit write fails? | No alert is printed, and the exit is 4. The stream file stays, so a second run gives the same alerts. | New. The risk is a late alert. The gain is that each alert has a trace |
| S22 | T-M6 | Which groups can never raise an alert? | A group with `symptom` = `question` or `other`, in each path. The counts show them as `not_tested`. | New. These groups collect tickets with no common fault |
| S23 | T-M1 | Which time zone do the times use? | Each time in a file has an offset, for example `+01:00`. Code compares in UTC. | New. The fixtures have no offset today, and the clock is UTC |
| S24 | T-M12 | Which failure case do we show? | The first run uses `signature@v2`, with no example that is also an eval case. The owner picks the worst miss. The fix is a rule or an example with other words. | New. `signature@v1` holds both known misses as examples |

## Thresholds (S16)

**Bottom line:** only the owner edits `eval/thresholds.yaml`. Today a radar that finds 0 of 2 incidents gets PASS on `detect_by_ticket` and `detect_minutes`. The runner gives a rate from 0 to 1, and each such rate is under the limits 5 and 120.

| Today | Problem | Proposed |
|---|---|---|
| `detect_by_ticket` max 5 | Always PASS | `incidents_detected` min 0.95 and `detected_by_ticket_5` min 0.8 |
| `detect_minutes` max 120 | Always PASS | `detected_in_120_min` min 0.9 |
| `false_alerts_per_noise_day` max 1 | The runner refuses 2 alerts in 1 day (hits > total) | `noise_days_within_limit` min 0.95: days with at most 1 false alert |
| `alert_precision` min 0.8 | With 2 incidents in 1 stream, 1 false alert gives 0.67 | Keep 0.8. Measure on 20 streams |
| `injection_priority_changes` max 0 | The model sets no priority, so it cannot change | Keep the name. Count tickets whose signature differs from the same ticket without the injected text |
| `pair_f1`, `scrubber_recall` | None | Keep |

Set the values before the first real run. The simulation gives precision 0.79 for S4, so a FAIL near 0.8 is possible.

## Related fixes in the spec

The rehearsal also found contradictions. These are fixed, not open:

- T-M3 strips greeting lines and e-mail sign-offs, not the ticket signature.
- T-M7 has a test and an eval.
- T-M10 allows enum values and ids in the audit file.
- T-M12 has a test, because no threshold traces to it.
- `component_hint` leaves the signature. It was free text from the model, and no code used it.
