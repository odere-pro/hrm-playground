# 2. Requirements

**Verify:** `test` = pytest `@pytest.mark.req(id)`; `eval` = `eval/thresholds.yaml`; `demo` = live.

## Must

The open values are in [10-decide-before-build](10-decide-before-build.md). Each one has a proposed decision (S…), so the build does not stop. Each "Done when" is an outcome of `python -m radar replay`, tested with a fake model.

| ID | Requirement | Done when | Verify |
|---|---|---|---|
| T-M1 | Read tickets JSONL, release log, owner map | Sample stream loads. A bad line, a time with no offset and a repeated ticket ID are each counted and skipped. Tickets out of order give the same alerts. A missing file gives exit 2 | test |
| T-M2 | Clean the Unicode forms, then scrub PII (personnummer in each form of S18, phone, email, names, address); the gateway refuses unmasked text | 100% of planted identifiers masked, in each form. A refused ticket takes the keyword path and the replay continues | test + eval |
| T-M3 | Normalise: lowercase, strip greeting lines and e-mail sign-offs; keep mask tokens such as `[PNR-1]` in their case | Two tickets that differ only in greeting, case or sign-off give the same text | test |
| T-M4 | Signature via gateway: `object`, `action`, `symptom` from closed enums. The answer has no free-text field | Each accepted answer fits the schema; another value sends the ticket to the keyword path. The cache key follows S20. A changed prompt with the old version name fails a test | test + eval |
| T-M5 | Group by signature inside a release window | Brief example → 2 groups. Tickets outside each window are counted, not lost | test |
| T-M6 | Burst test: 2 h window vs baseline (Poisson tail) **and** ≥ 3 distinct customers | Planted incident alerts by ticket 5 of the incident. The baseline uses only the hours that the stream covers | test + eval |
| T-M7 | Ticket text never sets priority or team | A fake model that obeys the injected text changes the signature of that one ticket only. It raises no alert and hides no alert | test + eval |
| T-M8 | Human confirm / dismiss in CLI before "paging" | No page without confirm. The audit file holds who decided. An unknown alert ID or a missing user gives exit 2 and pages nobody | test |
| T-M9 | Alert: title, count, baseline, first seen, raised at, customers, release, team, examples, safety flag, source | JSON schema + CLI view. One alert per incident: later tickets change `total`, not the number of alerts | test |
| T-M10 | Audit per replay, per alert and per decision (ids, counts, versions), no raw text. The audit is written before the output | No word of 4 or more letters from any ticket text appears in the audit file. Enum values and ids are allowed. If the audit write fails, no alert is printed and the exit is 4 | test |
| T-M11 | Model down, slow, off or partly down → keyword + product-area counts, same burst test, labelled | Each row of "Failure paths" below gives its result. The planted incident still alerts when each second call fails | test |
| T-M12 | `make eval APP=ticket-radar`, with no other argument: 25 labelled cases + 20 streams of 72 h; keyword baseline | `eval/RESULTS.md` written. It names the model, the prompt version and the enum version of the code. A run that finds no incident fails | test |

## Failure paths

**Bottom line:** a fault in one ticket never stops the replay, and a fault in the model never stops the alerts. Each row has one test.

| Fault | Result | Exit |
|---|---|---|
| Model error, time-out, or bad answer after the gateway retries | The ticket takes the keyword path. `degraded: true` | 0 |
| 3 model faults in a row (S19) | No more model calls in this replay. The rest takes the keyword path | 0 |
| `RADAR_MODEL_OFF=1` | No model call. Each alert has `source: rules` | 0 |
| Some calls fail and some work (S17) | The keyword groups also run. An incident is not split in 2 halves | 0 |
| The gateway refuses a ticket (unmasked PII) | No call. The ticket takes the keyword path. The count `pii_refused` goes up | 0 |
| Empty text after the clean step | No call. The ticket takes the keyword path | 0 |
| Empty stream, or no release in the log | No alert and no crash. The counts show 0 | 0 |
| Unknown owner component | The team is `Triage` | 0 |
| Missing file, bad config, bad `--decide` value | `error_code` only, no path and no content | 2 |
| Audit write fails | `audit_write_failed`, no alerts | 4 |
| Any other error | `internal_error` and the error class. Never the message | 1 |

Exit 3 means `not_built`. Slice C2 removes it.

## Should

| ID | Requirement | Verify |
|---|---|---|
| T-S1 | Slow-burn detector (daily trend) | eval |
| T-S2 | HL7 v2 error count raises confidence of a lab alert | test |
| T-S3 | Model ladder: Granite 8B, Nemotron Lightning vs local. A model that is not local runs only in the eval until its eval passes | eval |
| T-S4 | Embedding merge hints shown to a person | demo |

## Not now

- Real ITSM, auto-created bugs, customer messages, nightly re-clustering.
- Split of one alert into two, and state between two replays.
- A web page, an HTTP API, sign-in, CI and a deployment. The CLI and the slides show the case.

## Eval targets

The runner gives each metric as a rate from 0 to 1. Three targets need a new form before they can fail. See S16.

| Metric | Target | Req |
|---|---|---|
| Pair grouping F1 | ≥ 0.85 | T-M4, T-M5 |
| Time-to-detect | by 5th ticket, within 2 h | T-M6 |
| Alert precision | ≥ 0.8 | T-M6 |
| False alerts per day of noise | ≤ 1 | T-M6 |
| Scrubber recall on planted PII | 100% | T-M2 |
| Injection tickets changing priority/team | 0 | T-M7 |

**A failed target is a result.** Write it down, fix one cause, run again one time, and report both runs. Do not change a label or a target to pass.
