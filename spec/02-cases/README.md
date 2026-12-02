# Case files: superseded

**Bottom line:** the case files in this folder are superseded. The app folders [referral-check](../../referral-check/spec/README.md) and [ticket-radar](../../ticket-radar/spec/README.md) hold the current requirements. Keep these files as the record of how we chose. Do not add requirements here.

- Case 1 became `referral-check/` with IDs `R-…`.
- Case 3 became `ticket-radar/` with IDs `T-…`.
- Case 2 and Case 4 were not picked. Their IDs (`C2-…`, `C4-…`) have no new ID.

## Case 1 to referral-check

| Old ID | New ID | Change |
|---|---|---|
| C1-M1 | R-M1 | Adds `error_code=bad_bundle` for a bad bundle |
| C1-M2 | R-M2 | Schema check; an unknown field fails |
| C1-M3 | R-M3 | Same |
| C1-M4 | R-M4 | Adds phone; the gateway refuses unmasked text |
| C1-M5 | R-M5 | Same, through the gateway |
| C1-M6 | R-M6 | Same |
| C1-M7 | R-M7 | Same |
| C1-M8 | R-M8 | Adds versions and `degraded` |
| C1-M9 | R-M9 | Adds the 4 s timeout |
| C1-M10 | R-M10 | Adds traces without content |
| C1-M11 | R-M11 | 20 cases × 5 runs, 5 held out, rules-only baseline |
| – | R-M12 | New: injection text cannot mark a referral complete |
| C1-S1 | R-S3 | One second specialty instead of two |
| C1-S2 | R-S2 | Model ladder on OpenRouter |
| C1-S3 | R-S1 | Web page |

## Case 3 to ticket-radar

| Old ID | New ID | Change |
|---|---|---|
| C3-M1 | T-M1 | Adds: a bad line is counted and skipped |
| C3-M2 | T-M2 | Adds email; the gateway refuses unmasked text |
| C3-M3 | T-M3 | Language detection dropped |
| C3-M4 | T-M4 | Embeddings replaced by a closed-list signature ([ADR](../../ticket-radar/docs/adr/0001-signatures-decide-grouping.md)); embeddings move to T-S4 |
| C3-M5 | T-M5 | Group by signature, not by nearest cluster |
| C3-M6 | T-M6 | Same |
| C3-M7 | – | Dropped: code builds the alert, no title call |
| C3-M8 | T-M8 | Same |
| C3-M9 | T-M9 | Same |
| C3-M10 | T-M11 | Same |
| C3-M11 | T-M12 | 25 labelled cases + 72 h stream, keyword baseline |
| – | T-M7 | New: ticket text never sets priority or team |
| – | T-M10 | New: audit per alert, no raw text |
| C3-S1 | – | Moved to "Not now" (nightly re-clustering) |
| C3-S2 | T-S1 | Same |
| C3-S3 | – | Dropped (routing accuracy) |
| – | T-S2, T-S3, T-S4 | New: HL7 v2 signal, model ladder, embedding hints |
