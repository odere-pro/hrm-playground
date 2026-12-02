# Open questions

Use the **default** if there is no answer. None of these stops you.

## For you

| # | Question | Default |
|---|---|---|
| 1 | Which case? | Case 1 |
| 2 | Interview date? Open. Rule: send by 12:00 on the interview day. | Send the evening before |
| 3 | Which model for the prototype? | Any model, **synthetic data only**, behind `GatewayClient` |
| 4 | Demo language? | English slides; add at least one Swedish case |
| 5 | PowerPoint, PDF or link? | PDF (and source file) |
| 6 | Company name in slides? | "Acme", as in the brief |
| 7 | Count spec time in hours? | Report it apart, honestly |

## Product decisions (each with a default)

| # | Case | Question | Default |
|---|---|---|---|
| 8 | 1 | Does "ECG not done" count as complete? | No if required; show "stated as not done". "No regular medication" counts as complete (`absent_ok`). |
| 9 | 1 | Is an `unclear` item missing? | Show as "unclear", not counted as complete. Report apart in eval. |
| 10 | 1 | Who owns the checklists? | Receiving clinic |
| 11 | 2 | Who is the user when a job runs before the shift? | Nurse starts it. No job until access is solved. |
| 12 | 2 | Are out-of-range flags a medical function? | Keep them minimal, ask QA/RA |
| 13 | 3 | Push unconfirmed safety clusters to QA/RA? | Visible to QA/RA at once; team paging needs confirm |
| 14 | 3 | Is the "≥ 3 customers" rule too strict? | Use 3 for alerts; list smaller clusters for triage |
| 15 | 4 | Does the approved assistant support MCP? | Assume no: CLI first |

## For Acme experts (say as assumptions in the interview)

| # | Ask | Question |
|---|---|---|
| 16 | EHR team / Anna | Do we have SMART on FHIR and CDS Hooks? Medication data in FHIR? |
| 17 | Gateway owner | Latency, cost, models, embeddings? What is stored in the call log, for how long? |
| 18 | QA/RA | Is the intended purpose outside MDR? |
| 19 | DPO | Legal basis and DPIA for a pilot? |
