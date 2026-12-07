# 9. Decide before build

Decide these 15 values before the clock starts; each one cost the rehearsal a pause and a guess.

- The owner fills the **Decision** column. The agent does not.
- A rehearsal guess is a record of what the throwaway build did. It is not a decision.
- When a row has a decision, copy the value into the requirement or the checklist file before the build starts.

| # | Requirement | Question | Rehearsal guess (not decided) | Decision |
|---|---|---|---|---|
| S2 | R-M2 | Which checklist elements and fields? Which maximum lab age and codes? Which `absent_ok` values? Which error code for a bad checklist? | Elements `clinical_question`, `current_medication`, `ecg`, `recent_labs`; 90 days; 8 LOINC codes |  [Assumption] Use the rehearsal guess: 4 elements, 90 days, 8 LOINC codes. The checklist file holds the `absent_ok` values (see S16). |
| S3 | R-M3 | Is a lab exactly at the age limit recent or outdated? What shape has the finding for active medicines? | Older than the limit gives `outdated`; at the limit is recent |  [Assumption] Use the rehearsal guess: a lab at the limit is recent; older than the limit gives `outdated`. |
| S4 | R-M4 | What result does the check give when the gateway refuses unmasked PII? | Rules-only result, `degraded: true`, audit `result=pii_refused` |  [Assumption] Use the rehearsal guess: rules-only result, `degraded: true`, audit `result=pii_refused`. |
| S5 | R-M5 | What status does an element get when the model skips it? What happens to an element that is not on the checklist? | Skipped gives `unclear` with source `rule`; unknown element is dropped |  [Assumption] Use the rehearsal guess: a skipped element gives `unclear` with source `rule`; code drops an element that is not on the checklist. |
| S6 | R-M6 | What does a bad quote give? Does the quote check ignore whitespace differences? | `unclear` with evidence `null`; collapse whitespace before the compare |  [Assumption] Use the rehearsal guess: a bad quote gives `unclear` with evidence `null`; code collapses whitespace before the compare. |
| S7 | R-M7 | Which rule decides `conflict` and which decides `outdated` when text and record disagree? | None recorded |  [Assumption] Source: engineering manager. Code decides both; neither rule calls a model. `outdated`: the newest record lab for the element has `effectiveDateTime` older than `max_lab_age`; the record wins even if the text says the labs are recent. `conflict`: the model gives `stated_absent` and the record holds at least one matching active item; the finding keeps the quote as evidence and the record count as `ehr_hint`. Text `present` with no record item is not a conflict. |
| S9 | R-M9 | What status does a text-only element get in a degraded result? | `unclear` with source `rule` |  [Assumption] Use the rehearsal guess: `unclear` with source `rule`. |
| S10 | R-M10 | Where does the audit `user` come from? What goes into `in_hash` and `out_hash`? Which file path? How many lines for a failure? | User from deps; SHA-256 of the masked fenced text and of the result JSON; `out/audit.jsonl`; one line per failure |  [Assumption] Use the rehearsal guess: user from deps; SHA-256 of the masked fenced text and of the result JSON; path `out/audit.jsonl`; one line per failure. |
| S13 | R-M5 | Keep "false alarms per complete referral ≤ 0.2" as a mean count, or change it to a share? | Share: complete referrals with any false alarm ≤ 20% |  [Assumption] Source: engineering manager. Share: complete referrals with at least one false alarm, 0.2 or less. The runner accepts only shares. `eval/thresholds.yaml` does not state the form. Only the owner edits that file. |
| S14 | R-M5 | Does `unclear` count as found when the eval computes recall on missing elements? | Yes |  [Assumption] Use the rehearsal guess: yes, `unclear` counts as found. |
| S15 | R-M12 | Is a quote evidence if the model finds it only inside an instruction-like sentence? | No: such a quote is not evidence |  [Assumption] Use the rehearsal guess: no; a quote inside an instruction-like sentence is not evidence. |
| S16 | R-M2 | Which `absent_ok` value has each element? | Medication true, ECG true, labs false, question false |  [Assumption] Use the rehearsal guess: medication true, ECG true, labs false, question false. |
| S17 | R-M11 | Add a sample case where "Please assess." is labelled `present`, or wait for the owner's case set? | Not decided |  [Assumption] Source: engineering manager. Add one dev-split case with a vague clinical question. Its `clinical_question` label is `unclear`, not `present`. The case is not in the test split. It is the planned failure for task 10b. |
| S18 | R-M8 | Does the output hold one finding per checklist element, in checklist order? | Yes |  [Assumption] Use the rehearsal guess: yes, one finding per checklist element, in checklist order. |
| S20 | All Musts | In which order does the agent build the Musts? | R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12 |  [Assumption] Use the rehearsal guess: R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12. |
| S21 | NIS2-03 | Are code-system URIs suppliers? Does `code_systems.yaml` fall in the NIS2-03 scan? | None recorded |  [Assumption] Source: engineering manager. Code-system names are identifiers and code never fetches them; they are not suppliers, and `data/code_systems.yaml` is outside the NIS2-03 scan, which reads only `.py` files. |
| S22 | R-M5, R-M11 | Accept the FAIL of a threshold in `eval/RESULTS.md` as the honest result, or loop until all pass? | None recorded |  [Assumption] Source: product manager, close-out 2026-12-07. Accept the result as it is. Two runs after the task 31 fix (2026-12-07): pass_k is 0.950 at 13:26Z (PASS) and 0.900 at 13:55Z (FAIL); recall_missing is 20 of 20 in both runs (PASS). Keep `eval/thresholds.yaml` as it is. Do not loop until all thresholds pass. Task 31 fixes one analysed miss. The owner reviews this row. |

## Notes

- **S13:** the runner accepts only shares. A mean count and a share differ when one referral has two false alarms, so the rewrite can change the bar. The spec keeps "≤ 0.2" until the owner decides.
- **S20:** regcheck needs the audit line early. Later Musts need the output contract from R-M8.
