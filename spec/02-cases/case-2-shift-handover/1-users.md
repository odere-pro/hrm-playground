# Users

Needs are **[Assumption]** from the brief. Rules are **[Design]**.

| Who | Wants | Worries |
|---|---|---|
| **Outgoing and incoming nurse (main users)** | Less reading, nothing lost, own the handover | Wrong facts |
| Ward manager | Safe, consistent routine | Staff acceptance |
| Ward physicians | Accurate reading | Must not replace medical notes |
| Patient | Correct, safe care | – |
| Relatives | Little exposure of their data | Named in notes |
| Region / care provider | Data controller, PDL record keeping | Is a draft part of the record? |
| Acme, DPO, QA/RA, security | Class, DPIA, release gate | Scope creep |

## User stories

- **U1** As a nurse, I get a short draft per patient, so I start from structure and not from zero.
- **U2** As a nurse, I open the source of each sentence.
- **U3** As a nurse, I see what was **left out**.
- **U4** As a nurse, I edit and confirm. My text is final.
- **U5** As a nurse, I press "something is missing" in one click (product).

## Happy path

1. Nurse opens the patient before shift change.
2. Draft with `[14:10][15:30]` references. "Not covered" list below.
3. Nurse checks, edits, confirms.

## Failure path

AI is down → notes in time order, vitals table, medicines, fluids. **Never worse than today.**

## UX rules

- Label: **"AI draft - verify"**. Always visible.
- Sources clickable. Not-covered list visible, not hidden.
- ≤ 120 words per patient.
- Empty shift: "No documented events". Never invent. Never write "patient is stable" unless noted.
- Relatives: role only ("daughter visits tomorrow").

## Success

| Prototype can show | Pilot must show |
|---|---|
| Every critical item found, or listed as missed | Less than 20–30 min reading |
| Zero unsupported claims after checks | Reported omissions, edit distance, trust |
