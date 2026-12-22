# Regulation review answers: ticket-radar

**Bottom line:** this file answers each REVIEW question that `make regcheck REG=all APP=ticket-radar` printed on 2026-12-02. Each answer cites the file that holds it, or says who must decide. The answers are not a compliance statement. They record what the specs and code say today.

Regcheck reads the first two columns. Keep the rule ID in the first column and the answer in the second.

| Rule ID | Answer with file:line |
|---|---|
| GDPR-08 | The design lets no alert page, create a bug or notify without a person: `ticket-radar/spec/2-requirements.md:18` (T-M8), `ticket-radar/docs/architecture.md:58`. Today `ticket-radar/src/radar/wiring.py:59` returns `not_built` and has no paging code. Open: slice C10 builds the confirm step and its test. |
| GDPR-09 | We plan real tickets after shadow mode. The product spec names a DPIA as a release gate, because customers paste patient data into tickets: `ticket-radar/spec/6-product.md:62`. Legal basis: open, the DPO decides (`spec/04-open-questions.md`, question 19). |
| AIA-02 | Every page, bug and QA/RA hand-off waits for a person's confirm: `ticket-radar/spec/6-product.md:10`, `ticket-radar/spec/6-product.md:65`. Exception: QA/RA sees safety clusters at once, without paging (question 13). Open: T-M8 code and test do not exist yet. |
| MDR-04 | Yes. A confirmed safety cluster goes to QA/RA for vigilance; QA/RA decides reportability: `ticket-radar/spec/6-product.md:10`, `ticket-radar/docs/architecture.md:59`. The radar never decides reportability (`ticket-radar/spec/regulations.yaml`). |
| MDR-05 | The three radar hazards in `spec/08-regulation-map.md:37` to line 39 map to eval targets at `ticket-radar/spec/2-requirements.md:66` to line 69. Open: the eval cases do not exist yet (AIA-03 fails); T-M12 builds them. |
| NIS2-04 | The path is alert, then a person confirms, then the NIS2 incident process: `ticket-radar/spec/6-product.md:10`, `ticket-radar/docs/architecture.md:59`. Open: the incident manager confirms the hand-off and the contact before the live step (`ticket-radar/spec/6-product.md:62`). |
