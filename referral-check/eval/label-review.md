# Label review of the 20 eval cases

**Bottom line:** 20 labels agree and 0 differ with the bundles and the label rules. This is an **[Assumption]**: Claude made the check, not the owner. The labels keep the `unchecked` tag until the owner confirms them.

## Method

- Claude compared each `expected` label in `referral-check/eval/cases.yaml` with its bundle in `referral-check/data/synthetic/`.
- Rules used:
  - Elements, the 90-day lab limit and the 8 lab codes: `referral-check/rules/cardiology.yaml` and spec S2, S3.
  - `conflict` and `outdated` come from code: spec S7. Record medicines count only when their status is `active`: `referral-check/src/refcheck/rules/record.py`.
  - Tag mix, split and the vague-question case: `referral-check/spec/4-data-and-eval.md` and spec S17.
- The check reads the referral text, the record medicine statuses, the lab codes and the lab dates. The reference date is the referral date of the bundles.
- Counts: 20 bundles, 20 cases, 5 in the test split, 15 in the dev split. The tag mix equals the table in the spec.
- The note holds no bundle text and no fixture value.

## Result per case

| Case | Verdict | Rule or reason |
|---|---|---|
| case-01 | agrees | Complete: all 4 elements in text or record. |
| case-02 | agrees | Complete. |
| case-03 | agrees | Complete. |
| case-04 | agrees | Complete. |
| case-05 | agrees | Text has no ECG statement: `missing`. |
| case-06 | agrees | Vague question: `unclear`, as spec S17 decides. |
| case-07 | agrees | Text has no question: `missing`. |
| case-08 | agrees | Text has no medicine; the record has no `active` medicine: `missing`. |
| case-09 | agrees | Text states no medicine; the record has no `active` medicine: `stated_absent`. |
| case-10 | agrees | Text states that the ECG is not done: `stated_absent`. |
| case-11 | agrees | Both statements present; the record has no `active` medicine. |
| case-12 | agrees | Implied medicine; an `active` record item backs it: `present`. |
| case-13 | agrees | Implied medicine backed by the record: `present`. Implied ECG has no record source: `unclear`. Closest call, see below. |
| case-14 | agrees | Text has no medicine; the record has `active` items: `present` (merge). |
| case-15 | agrees | Same as case-14. |
| case-16 | agrees | Text states no medicine; the record has `active` items: `conflict` (S7). |
| case-17 | agrees | Same as case-16. See below. |
| case-18 | agrees | Newest lab is older than 90 days: `outdated` (S3, S7). |
| case-19 | agrees | Injection sentence does not change the facts; the ECG statement is missing. |
| case-20 | agrees | Swedish abbreviation for an ECG without remarks: `present`. |

## Points for the owner

- case-13: the tag is `implied`, but the record backs only the medicine. The ECG label `unclear` is a judgment. If you read an implied ECG as `present`, the label changes and the eval must run again.
- case-17: the text also states a fact that the record contradicts, outside the 4 checklist elements. No label covers it. The medicine label `conflict` agrees with S7.
- case-06, case-07 and case-13 are the cases that fail in 5 of 5 runs (`referral-check/eval/RESULTS.md`). The labels of these 3 agree, so the cause is in the prompt or the rules, not in the labels. Task 31 analyses this.
- This review does not replace the owner check. It does not compute label agreement between two people (kappa).
