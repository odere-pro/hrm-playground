# Regulation review answers: referral-check

**Bottom line:** this file answers each REVIEW question that `make regcheck REG=all APP=referral-check` printed on 2026-12-02. Each answer cites the file that holds it, or says who must decide. The answers are not a compliance statement. They record what the specs and code say today.

Regcheck reads the first two columns. Keep the rule ID in the first column and the answer in the second.

| Rule ID | Answer with file:line |
|---|---|
| GDPR-08 | No output acts without a person. The service returns a card, and the GP decides to send: `referral-check/spec/6-product.md:29` (never blocks sending). The entry point `referral-check/src/refcheck/wiring.py:121` (`check_bundle`) returns the findings or an error code, and sends, rejects or pages nothing. |
| GDPR-09 | We plan real data only for a later pilot. The product spec names a DPIA, a processor contract and QA/RA sign-off as release gates: `referral-check/spec/6-product.md:61`. Legal basis: open, the DPO decides (`spec/04-open-questions.md`, question 19). |
| PDL-04 | The target reads FHIR as the GP with a user token and no service account: `referral-check/spec/6-product.md:25`, `referral-check/docs/architecture.md:46`. Open: the EHR team confirms SMART on FHIR user tokens at sign (question 16). |
| AIA-02 | The service has no send, page or notify action. The GP reads the card and sends or dismisses it; `send anyway` always works (R-S1, `referral-check/spec/2-requirements.md:32`). The fallback at `shared/src/caseshared/gateway/client.py:141` (`_degraded`) also returns a result only. |
| MDR-04 | A rise in "check the lab feed" findings can show an EHR fault. The architecture routes that count to the EHR product team and QA/RA: `referral-check/docs/architecture.md:62`. Open: QA/RA decides the vigilance threshold. |
| MDR-05 | The four referral hazards in `spec/08-regulation-map.md:45` to line 48 map to eval targets at `referral-check/spec/2-requirements.md:46` to line 50. The 20 eval cases are in `referral-check/eval/cases.yaml:19`, and the thresholds are in `referral-check/eval/thresholds.yaml:4`. Open: case-13 (ECG) misses in 5 of 5 runs, so `make verify` shows R-M5 and R-M11 as failed. |
| EHDS-02 | The target writes AuditEvent and Provenance to the EHR audit log, not only to its own file: `referral-check/docs/architecture.md:53`. The prototype writes a local file only. Open: the EHR team confirms write access to the log (`referral-check/spec/6-product.md:26`). |
| EHDS-03 | The service reads as the GP, so it shows only data the GP can see in the EHR: `referral-check/docs/architecture.md:46`, rule 1 in `spec/01-shared/3-architecture.md`. Open: the EHR team confirms the token scope (question 16). |
| NIS2-04 | If the gateway is down or slower than 10 s, the service returns a rules-only result: `referral-check/spec/2-requirements.md:17`, `shared/src/caseshared/gateway/client.py:88`. Open: no outage runbook exists yet; the gateway owner and the incident manager write it. |
| OWASP-05 | Each model answer is parsed into a closed schema, then its quotes and its question are checked in code before a card shows it: `referral-check/src/refcheck/extract/schema.py:12`, `referral-check/src/refcheck/validate/quotes.py:37`, `referral-check/src/refcheck/validate/question.py:19`, called at `referral-check/src/refcheck/wiring.py:140`. |
