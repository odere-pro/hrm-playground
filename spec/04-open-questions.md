# Open questions

Use the **default** if there is no answer. None of these stops you.

## For you

| # | Question | Default |
|---|---|---|
| 2 | Interview date? Open. Rule: send by 12:00 on the interview day. | Send the evening before |
| 3 | Which model for the prototype? | Any model, **synthetic data only**, behind `GatewayClient` |
| 4 | Demo language? | English slides; add at least one Swedish case |
| 5 | PowerPoint, PDF or link? | PDF (and source file) |
| 6 | Company name in slides? | "Acme", as in the brief |

## Product decisions (each with a default)

| # | Question | Default |
|---|---|---|
| 13 | Push unconfirmed safety clusters to QA/RA? | Visible to QA/RA at once; team paging needs confirm |
| 14 | Is the "≥ 3 customers" rule too strict? | Use 3 for alerts; list smaller clusters for triage |

## For Acme experts (say as assumptions in the interview)

| # | Ask | Question |
|---|---|---|
| 17 | Gateway owner | Latency, cost, models, embeddings? What is stored in the call log, for how long? |
| 18 | QA/RA | Is the intended purpose outside MDR? |
| 19 | DPO | Legal basis and DPIA for a pilot? |
