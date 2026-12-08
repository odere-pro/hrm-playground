# 9. Open items

**Bottom line:** 8 items stay open. The owner decides items 1, 2, 5 and 8. Each item names its source.

Source: `FUTURE-PLANS.md`, `docs/model-comparison.md`, `docs/build-report.md`.

| # | Item | Owner action | Source |
|---|---|---|---|
| 1 | R-M5 and R-M11 show `eval failed` in `make verify`, because the run it read failed `pass_k` | Run `make eval` again and read `make verify` | `docs/build-report.md` section 1 |
| 2 | case-13 label (`ecg`, `unclear`): almost every model says `present` | Review the label; the 20 labels still carry the `unchecked` tag | `FUTURE-PLANS.md` section 1 |
| 3 | `pass_k` moves by 0.050 between runs | Add cases; get a second label set to compute kappa | `FUTURE-PLANS.md` section 1 |
| 4 | R-S1 (web page), R-S2 (model ladder), R-S3 (second specialty) are optional items (tier "Should") | Build after the Musts, in the cut order | `referral-check/spec/2-requirements.md` |
| 5 | The 10 s limit (ADR 0003) is an **[Assumption]** | Confirm it, or choose a faster route | `FUTURE-PLANS.md` section 2 |
| 6 | Each model ran 1 eval on 20 cases | Run each model 2 times or more before a final choice | `docs/model-comparison.md` |
| 7 | Local p95 is 2.4 s in the last run, 8.5 s to 10.9 s in earlier runs | Find the cause (machine, load or model build) | `RESULTS.md`, `spec/8-evidence.md` |
| 8 | Real EHR, CDS Hooks, HL7, DPIA and the ticket-radar build | Plan them in `FUTURE-PLANS.md` and `referral-check/docs/future.md` | `FUTURE-PLANS.md` |

## Numbers without a source in the files read

- The time analysis gives a build of 988 clock min and a harness build of about 340 min. The plan file text that I read holds the 711 work min and the 180 min plan. It does not hold 988 or 340. The 988 min match the 16.5 hours in `docs/build-report.md`. The owner confirms the source.

## Hours

- Preparation: 40 min stored; 627 active min measured but not stored (`docs/hours.md`).
- The build clock shows 0 min, because `make worklog-start` never ran. The work log has no honest single total yet.
