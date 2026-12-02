# Users

Needs are **[Assumption]** from the brief. Rules are **[Design]**.

| Who | Wants | Worries |
|---|---|---|
| **GP (main user)** | Send once, fast | More clicks, nagging |
| Specialist clinic | Complete referrals. Owns the criteria, which differ by clinic | Wrong rules |
| Referral coordinator / triage nurse | Fewer returns | Can I trust the check? |
| Patient | Faster care | Data used only for this |
| Region / care provider | Data controller: lawful, logged | Liability |
| Acme | Manufacturer and processor: purpose, QA/RA, support | Scope creep |
| DPO (data protection officer), security, QA/RA | DPIA, class, release gate | – |

## User stories

- **U1** As a GP, I see what is missing before I send, so it does not come back in weeks.
- **U2** As a GP, I see *why* it is flagged, so I can check in seconds.
- **U3** As a GP, I can dismiss or send anyway. I decide.
- **U4** As a GP, I can add facts already in the record with one action (product, not prototype).
- **U5** As a clinic, I own my checklist.

## Happy path

1. GP writes "chest pain... please assess".
2. Check shows: "Medication: missing. Record has 3 active medications. Add them?" and "Question: unclear".
3. GP adds both. Check is green. GP sends.

## Failure path

AI is down → "AI text check unavailable. Record checks only." **Send still works.**

## UX rules

- Most important finding first. Few, specific, actionable.
- Words: "Missing", "Unclear", "Conflict". Not "Error".
- A conflict shows both sides. The tool does not choose.
- "No missing items found" does **not** mean "approved".

## Success

| Prototype can show | Pilot must show |
|---|---|
| ≤ 0.2 false alarms per complete referral | Return rate below the clinic baseline (~20% overall) |
| Every finding has evidence or a rule | Accept / dismiss rate, seconds added per referral |
