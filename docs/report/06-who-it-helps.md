# 6. Who it helps

**Bottom line:** the GP gets a list of gaps before sending. The clinic gets complete referrals. The patient waits less. The dev team and QA/RA get proof for each claim.

Source: `referral-check/spec/1-users.md`. The needs are **[Assumption]**: nobody asked a real user.

QA/RA means quality assurance and regulatory affairs.

| Person | Need | What the tool gives |
|---|---|---|
| GP | Send once, get it right, no extra clicks | A list of gaps with the quote or record entry as evidence. Dismiss and send anyway always work. |
| Specialist clinic | Complete referrals, own checklist | A checklist as a file (`rules/cardiology.yaml`). The clinic edits it. |
| Referral coordinator | Fewer returns | Fewer incomplete referrals reach the clinic (expected; not measured). |
| Patient | Faster care, no secondary use of data | Masked text before any model call. No content in logs. |
| Region (data controller) | Lawful, logged use | One audit line per check, without free text (R-M10). |
| Dev team | Safe AI-assisted work | Gates (`make check`), a single model door, evals with thresholds. |
| QA/RA | Traceable evidence | `make verify`, `make regcheck`, the regulation answers in `referral-check/docs/reg-review.md`. |

## What the GP sees

- Words: Missing, Unclear, Conflict. Never "Error".
- At most 5 findings, most important first.
- "No findings" does not mean "approved".
- When AI is down, the GP sees "AI text check unavailable. Record checks only." Send still works.

## What the tool does not do

- It does not suggest diagnoses, tests, urgency or treatment.
- It does not block the send.
- It does not decide for the GP.
