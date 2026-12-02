# Users

Needs are **[Assumption]** from the brief. Rules are **[Design]**.

| Who | Wants | Worries |
|---|---|---|
| **Support agent / triage lead (main users)** | Less manual pattern-spotting, correct groups | Losing customer contact |
| Development team | Few, accurate alerts with examples and release context | Noise |
| Release manager / on-call | Early signal for rollback or hotfix | False trust |
| QA/RA (vigilance) | Fast escalation of safety clusters | A missed one |
| Customer IT and clinicians | Faster fix, "we know about it" | Repeating themselves |
| Patients | Bugs in care fixed sooner | – |
| DPO, security | Pasted patient data is protected | Leaks |

## User stories

- **U1** As a triage lead, I see a new problem after a few tickets, not days.
- **U2** As a triage lead, I see **why**: count, normal level, examples.
- **U3** As a triage lead, I confirm or dismiss **before** a team is paged.
- **U4** As a developer, I get one alert with release and component.
- **U5** As QA/RA, I am told about confirmed safety clusters.

## Happy path

1. Five lab tickets arrive from 3 wards within 2 h.
2. Alert: "Lab results list empty", 5 tickets, normal 0.5/h, suggested team, safety flag.
3. Triage lead confirms. Team is paged.

## Failure path

AI is down → keyword and product-area counts, labelled. **No ticket lost.**

## UX rules

- One alert per incident. Update it, do not repeat it.
- Always show numbers and 3 example tickets.
- Wrong group? Split, merge and dismiss are easy (product).
- A safety flag is a "possible" flag, never a decision. No flag does **not** mean safe.

## Success

| Prototype can show | Pilot must show |
|---|---|
| Alert by ticket 5, within 2 h of the first | Earlier than human detection |
| Precision ≥ 0.8 | Confirm / dismiss rate, agents' trust |
