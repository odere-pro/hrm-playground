# 1. Users

Needs are **[Assumption]** from the brief. No real users were asked.

| Who | Wants | Fears |
|---|---|---|
| **GP (main user)** | Send once, get it right, no extra clicks | Nagging, false alarms |
| Specialist clinic | Complete referrals; owns its checklist | Wrong or old checklist |
| Referral coordinator | Fewer returns | Trust in the check |
| Patient | Faster care | Data used for other things |
| Region (data controller) | Lawful, logged | Liability |

## Stories

- **U1** As a GP, I see what is missing **before** I send.
- **U2** As a GP, I see **why**: the quote, the record entry, or the rule.
- **U3** As a GP, I dismiss a finding or **send anyway**. I decide.
- **U4** As a GP, when AI is down I still get the record checks, clearly labelled.
- **U5** As a clinic, I edit my checklist as a file.

## Happy path

1. GP pastes or opens the draft. Presses **Check**.
2. Page shows: "Medication: missing. Record has 3 active medications." and "Question: unclear: 'Please assess.'"
3. GP fixes both. **Check** is clean. **Send**.

## Failure path

Model down → "AI text check unavailable. Record checks only." Send still works.

## Screen (text sketch)

```text
Referral to: Cardiology            [Check]   [Send anyway]
-----------------------------------------------------------
MISSING   Current medication   record: 3 active (add?)   [Dismiss]
UNCLEAR   Clinical question    "Please assess."           [Dismiss]
OK        ECG                  "ECG normal sinus rhythm"
-----------------------------------------------------------
AI-assisted check · rules cardiology-v1 · model local/e4b · prompt extract@v1
```

## UX rules

- Words: Missing, Unclear, Conflict. Never "Error".
- Most important first; at most 5 findings shown.
- "No findings" is **not** "approved".
- Text and colour together; keyboard works.
