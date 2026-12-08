# Spec 07: Architecture

**Bottom line:** the agent drafts the target architecture of the prototype as a real product. It writes one ADR of one page. Each number in the non-functional table names its source file, or says "expected". The regulation check runs on the final code.

| Field | Value |
|---|---|
| Number | 07 |
| Goal | Part 3 of the presentation: components, data flow, integration, one ADR, non-functional requirements (NFR), test and release of AI output |
| Input | `referral-check/spec/06-evidence.md` (output of spec 06), `eval/RESULTS.md`, `eval/calls.jsonl` |
| Output | `referral-check/docs/07-architecture.md`, `referral-check/docs/adr/0001-rules-decide-model-extracts.md`, `referral-check/docs/07-regulations.md` |
| Time box | 20 min (expected). Source of the block size: `referral-check/spec/5-delivery-plan.md` |
| Next spec reads | `referral-check/docs/07-architecture.md` |

## What the brief asks for

Source: `spec/00-brief/5-five-parts.md`, Part 3 (about 7 min).

- A sketch as a real product: components, data flow, integration with the EHR (electronic health record, through FHIR and HL7) and with the AI Gateway.
- One ADR: context, options, decision, consequences. One page at most.
- Key NFRs: security and access control, PDL logging (PDL is the Swedish patient data act), latency and availability. Also cost per call, and what happens when the AI is not available.
- How to test, release and monitor output that is not deterministic.
- The design question: the interviewer changes one assumption. Prepare the answer for each likely change.

## Content the agent writes

| Part | Content | Source of the facts |
|---|---|---|
| Diagram | Bundle, adapter, record check, mask, gateway, validate, merge, audit; the fallback path | `referral-check/spec/3-design.md` (shape only) and the code of spec 05 |
| Data flow | Which data crosses which line. Personal data stops at the mask | The code of spec 05 |
| Integration | How a doctor's system calls the service and shows the result. How HL7 v2 fits | The owner's choice. Mark each as **[Assumption]** |
| Logs | Where the audit line goes. What it never holds | R-M10 and the audit test |
| ADR 0001 | Rules decide, the model only extracts | `06-evidence.md` |
| NFR table | Latency, cost, availability, security, logging, fallback | `RESULTS.md`, `calls.jsonl`, `models.yaml` |
| Test, release, monitor | Eval gate in CI, versioned prompt and model, pass^k as a release number, drift watch | `eval/thresholds.yaml`, `06-evidence.md` |
| Changed assumptions | A table: the changed assumption, what changes in the design, what stays | The architecture itself |
| Regulations | The result of `make regcheck` | The command output |

## The NFR rule

Each row of the NFR table has a Source column. The cell holds a path to a file that exists, or the word `expected`. The linter checks this.

- Measured latency: p95 from `eval/RESULTS.md`. Compare it with the target in the product spec. In the first build, the p95 was 8.5 s against a target of 2 s. The slide said "miss" (source: `referral-check/spec/8-evidence.md`).
- Cost per call: tokens from `eval/calls.jsonl`, price from `models.yaml`. A local model costs 0.
- Availability: no number without a measurement. Write `expected`.
- Regulation text: write "no violations found by these N checks". Never write "compliant". Add "Confirm with QA/RA".

## Prompt to paste

```text
Read AGENTS.md, referral-check/spec/06-evidence.md, eval/RESULTS.md,
eval/calls.jsonl, models.yaml and the code under referral-check/src/refcheck/.
Never read any .env file.
Read-only reference for the shape of the document: /Users/aleksandrderechei/Git/cgm-case-study/referral-check/docs/architecture.md.
Do not copy its text. Use what the new code does.

First start in the background: make mutation APP=referral-check
(no model calls). Spec 08 needs its result.

1. Extend scripts/spec_lint.py test first: mode --sources checks each
   Markdown table with a Source column. Each cell must name an existing
   file (ignore backticks and #anchors) or be the word expected.
   Run the test red, then green.
2. Write scripts/cost.py test first. It reads eval/calls.jsonl and the
   prices in models.yaml. It prints tokens per call and cost per call.
3. Write referral-check/docs/07-architecture.md with the parts of the
   table in the spec 07 file. Draw the flow in Mermaid. Write the
   changed-assumption answers for: the model is cloud only; volume grows
   by 100 times; the record has no FHIR API, only HL7 v2; the clinic has
   its own checklist; real patient data is allowed.
4. Write referral-check/docs/adr/0001-rules-decide-model-extracts.md.
   Sections: Context, Options, Decision, Consequences. 60 lines or less.
   Mark the status Proposed. The owner decides.
5. Run make regcheck REG=all APP=referral-check. Write
   referral-check/docs/07-regulations.md: one row per document with
   its level and its PASS, WARN, FAIL, REVIEW or ANSWERED counts. Add the
   line "Confirm with QA/RA". Do not write the word compliant.
6. Run the gate. Paste the tails. Add one work-log row. Do not commit.
```

## Gate

```bash
uv run python scripts/spec_lint.py --sources referral-check/docs/07-architecture.md; echo "exit $?"
wc -l referral-check/docs/adr/0001-rules-decide-model-extracts.md
make regcheck REG=all APP=referral-check; echo "exit $?"
grep -ci "compliant" referral-check/docs/07-regulations.md
make check; echo "exit $?"
```

## Done when

- Each command exits 0. `wc -l` prints 60 or less. The limit of 60 lines is the pack's own proxy for "one page" **[Design]**.
- The `grep` line prints 0. The word "compliant" is not in the file.
- The NFR table names a source or `expected` in each row.
- The p95 latency is stated as measured, and its gap to the target is stated.
- The ADR names at least 2 options and the cost of the chosen one.
- The changed-assumption table has 5 rows.
- `make regcheck` shows no FAIL. Each WARN and REVIEW row names who verifies it.

## Log step

```bash
make worklog-add APP=referral-check REF=S07 TASK="Architecture and ADR" \
  TOOL="Claude Code (Opus for the ADR, Sonnet for the rest)" ASKED="architecture, ADR, NFR, regulations" \
  GOT="07-architecture.md, ADR 0001, 07-regulations.md" DECISION="kept|changed: <note>" \
  WHY="<reason>" MIN=<measured minutes> NOT_DELEGATED="the ADR decision, integration assumptions"
```
