# 1. Users

Needs are **[Assumption]** from the brief.

| Who | Wants | Fears |
|---|---|---|
| **Triage lead (main user)** | See a new problem after a few tickets | Alert noise |
| Development team | One alert with release and examples | Being paged for nothing |
| Release manager | Early signal for rollback | False trust |
| QA/RA (vigilance) | Safety clusters at once | A missed one |
| Customer staff | "We know about it" | Repeating themselves |

## Stories

- **U1** As a triage lead, I see a new problem after 3–5 tickets, not days.
- **U2** I see **why**: count, normal rate, examples, release.
- **U3** I confirm or dismiss **before** a team is paged.
- **U4** As QA/RA, I see safety-flagged clusters at once.
- **U5** When AI is down, I still get counts by area.

## Happy path

1. Five lab tickets from 3 customers within 2 h.
2. Alert: "Lab results: view: missing", 5 tickets, normal 0.25/h, release 24.2, team Lab, safety flag.
3. Triage lead confirms → team "paged" (printed).

## Alert view (CLI sketch)

```text
ALERT a-003  lab_result · view · missing_or_empty      possible safety impact
  5 tickets in 92 min (normal 0.25/h)  3 customers  since 07:40  release 24.2
  suggested team: Lab     examples: T-101, T-107, T-112
  confirm or dismiss: --user <id> --decide a-003=confirm
```

## UX rules

- One alert per incident; update it, never repeat it.
- Numbers and 3 examples on every alert.
- Safety flag means "possible". No flag does **not** mean safe.
