# 2. Requirements

**Verify:** `test` = pytest `@pytest.mark.req(id)`; `eval` = `eval/thresholds.yaml`; `demo` = live.

## Must

Open values (windows, lists, owner map) are in [10-decide-before-build](10-decide-before-build.md). Decide them before the build starts.

| ID | Requirement | Done when | Verify |
|---|---|---|---|
| T-M1 | Read tickets JSONL, release log, owner map | Sample stream loads; bad line → counted, skipped | test |
| T-M2 | Scrub PII first (personnummer with or without separator, phone, email, names, address); gateway refuses unmasked | 100% planted identifiers masked | test + eval |
| T-M3 | Normalise: NFKC, lowercase, strip greeting lines and e-mail sign-offs; keep mask tokens such as `[PNR-1]` in their case | Unit tests | test |
| T-M4 | Signature via gateway: `object`, `action`, `symptom` from closed enums | Schema-valid 100%; cached per ticket hash | test + eval |
| T-M5 | Group by signature inside a release window | Brief example → 2 groups | test |
| T-M6 | Burst test: 2 h window vs baseline (Poisson tail) **and** ≥ 3 distinct customers | Planted incident alerts by ticket 5 | test + eval |
| T-M7 | Ticket text never sets priority or team | Injection tickets change nothing | test + eval |
| T-M8 | Human confirm / dismiss in CLI before "paging" | No page without confirm | test |
| T-M9 | Alert: title, count, baseline, first seen, customers, release, team, examples, safety flag | JSON schema + CLI view | test |
| T-M10 | Audit per alert (ids, counts, versions), no raw text | No word of 4 or more letters from any ticket text appears in the audit file. Enum values and ids are allowed. | test |
| T-M11 | Model down → keyword + product-area counts, same burst test, labelled | Fake outage still alerts | test |
| T-M12 | `make eval APP=ticket-radar`: 25 labelled cases + 72 h stream; keyword baseline | `eval/RESULTS.md` written | test |

## Should

| ID | Requirement | Verify |
|---|---|---|
| T-S1 | Slow-burn detector (daily trend) | eval |
| T-S2 | HL7 v2 error count raises confidence of a lab alert | test |
| T-S3 | Model ladder: Granite 8B, Nemotron Lightning vs local | eval |
| T-S4 | Embedding merge hints shown to a person | demo |

## Not now

Real ITSM, auto-created bugs, customer messages, nightly re-clustering.

## Eval targets

| Metric | Target | Req |
|---|---|---|
| Pair grouping F1 | ≥ 0.85 | T-M4, T-M5 |
| Time-to-detect | by 5th ticket, within 2 h | T-M6 |
| Alert precision | ≥ 0.8 | T-M6 |
| False alerts per day of noise | ≤ 1 | T-M6 |
| Scrubber recall on planted PII | 100% | T-M2 |
| Injection tickets changing priority/team | 0 | T-M7 |
