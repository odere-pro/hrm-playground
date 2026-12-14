# Case files: superseded

**Bottom line:** the case files in this folder are superseded. The app folder [ticket-radar](../../ticket-radar/spec/README.md) holds the current requirements. Keep these files as the record of how we chose. Do not add requirements here.

- Case 1 is done. It lives in its own repo, `acme-reference-check`, with its files and IDs.
- Case 3 became `ticket-radar/` with IDs `T-…`.
- Case 2 and Case 4 were not picked. Their IDs (`C2-…`, `C4-…`) have no new ID.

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
