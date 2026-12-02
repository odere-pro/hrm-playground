# 9. Decide before build

Decide these 15 values before the clock starts; each one cost the rehearsal a pause and a guess.

- The owner fills the **Decision** column. The agent does not.
- A rehearsal guess is a record of what the throwaway build did. It is not a decision.
- When a row has a decision, copy the value into the requirement or the checklist file before the build starts.

| # | Requirement | Question | Rehearsal guess (not decided) | Decision |
|---|---|---|---|---|
| S2 | R-M2 | Which checklist elements and fields? Which maximum lab age and codes? Which `absent_ok` values? Which error code for a bad checklist? | Elements `clinical_question`, `current_medication`, `ecg`, `recent_labs`; 90 days; 8 LOINC codes | |
| S3 | R-M3 | Is a lab exactly at the age limit recent or outdated? What shape has the finding for active medicines? | Older than the limit gives `outdated`; at the limit is recent | |
| S4 | R-M4 | What result does the check give when the gateway refuses unmasked PII? | Rules-only result, `degraded: true`, audit `result=pii_refused` | |
| S5 | R-M5 | What status does an element get when the model skips it? What happens to an element that is not on the checklist? | Skipped gives `unclear` with source `rule`; unknown element is dropped | |
| S6 | R-M6 | What does a bad quote give? Does the quote check ignore whitespace differences? | `unclear` with evidence `null`; collapse whitespace before the compare | |
| S7 | R-M7 | Which rule decides `conflict` and which decides `outdated` when text and record disagree? | None recorded | |
| S9 | R-M9 | What status does a text-only element get in a degraded result? | `unclear` with source `rule` | |
| S10 | R-M10 | Where does the audit `user` come from? What goes into `in_hash` and `out_hash`? Which file path? How many lines for a failure? | User from deps; SHA-256 of the masked fenced text and of the result JSON; `out/audit.jsonl`; one line per failure | |
| S13 | R-M5 | Keep "false alarms per complete referral ≤ 0.2" as a mean count, or change it to a share? | Share: complete referrals with any false alarm ≤ 20% | |
| S14 | R-M5 | Does `unclear` count as found when the eval computes recall on missing elements? | Yes | |
| S15 | R-M12 | Is a quote evidence if the model finds it only inside an instruction-like sentence? | No: such a quote is not evidence | |
| S16 | R-M2 | Which `absent_ok` value has each element? | Medication true, ECG true, labs false, question false | |
| S17 | R-M11 | Add a sample case where "Please assess." is labelled `present`, or wait for the owner's case set? | Not decided | |
| S18 | R-M8 | Does the output hold one finding per checklist element, in checklist order? | Yes | |
| S20 | All Musts | In which order does the agent build the Musts? | R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12 | |

## Notes

- **S13:** the runner accepts only shares. A mean count and a share differ when one referral has two false alarms, so the rewrite can change the bar. The spec keeps "≤ 0.2" until the owner decides.
- **S20:** regcheck needs the audit line early. Later Musts need the output contract from R-M8.
