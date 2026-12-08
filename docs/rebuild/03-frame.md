# Spec 03: Frame

**Bottom line:** the owner decides 17 values before the clock starts. Then the clock starts. The agent writes the frame in 10 min: the idea, the intended purpose, the riskiest assumption, the product requirements and the regulations.

| Field | Value |
|---|---|
| Number | 03 |
| Goal | One frame that the owner approves, with no open value |
| Input | `referral-check/spec/02-requirements.md` (output of spec 02) |
| Output | `referral-check/spec/03-decisions.md`, `referral-check/spec/03-frame.md`, `referral-check/spec/regulation-profile.yaml`, `referral-check/spec/regulations.yaml`, `referral-check/eval/thresholds.yaml.proposed` |
| Time box | Part A, owner decisions: 15 min (expected), preparation. Part B, frame: 10 min (expected), on the clock. The clock starts at Part B |
| Next spec reads | `referral-check/spec/03-frame.md` |

## Part A: the owner decides (before the clock)

The first build lost time on undecided values. Each one cost a pause and a guess (source: `referral-check/spec/10-decide-before-build.md`). The agent writes the table. The owner fills the last column. The agent never fills it.

Reference: the first build recorded a default for each value. The owner can accept a default. Each accepted default stays marked **[Assumption]**.

| ID | Value to decide | Default of the first build |
|---|---|---|
| S2 | Checklist elements, maximum lab age, codes | 4 elements, 90 days, 8 LOINC codes (LOINC is a code system for lab tests) |
| S3 | A lab exactly at the age limit | Recent. Older than the limit gives `outdated` |
| S4 | Result when the gateway refuses unmasked personal data | Rules-only, `degraded: true`, audit `result=pii_refused` |
| S5 | Status of an element that the model skips; element not on the checklist | `unclear` from source `rule`; code drops the unknown element |
| S6 | Result of a bad quote; whitespace in the quote check | `unclear`, evidence `null`; collapse whitespace first |
| S7 | Rules for `conflict` and `outdated` | Code decides both. The record wins on lab age. `conflict`: the text says absent and the record has an active item |
| S9 | Status of a text-only element in a degraded result | `unclear` from source `rule` |
| S10 | Audit `user`, hash inputs, path, lines per failure | User from deps; SHA-256 of masked text and result; `out/audit.jsonl`; one line per failure |
| S13 | False-alarm target: mean count or share | Share of complete referrals with at least one false alarm, 0.2 or less |
| S14 | Does `unclear` count as found in recall | Yes |
| S15 | Quote inside an instruction-like sentence | Not evidence |
| S16 | `absent_ok` per element | Medication true, ECG true, labs false, question false |
| S17 | A dev case with a vague clinical question | Add one. Label `unclear`. Keep it out of the test split |
| S18 | One finding per checklist element, in order | Yes |
| S20 | Build order of the Musts | R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12 |
| S21 | Are code-system URIs suppliers | No. Code never fetches them |
| S22 | Accept a failed threshold as the honest result, or loop until green | Accept. Do not loop |

Source of all defaults: `referral-check/spec/10-decide-before-build.md`.

Two more owner decisions belong here:

1. **The intended purpose.** Default: "Checks a draft referral against the receiving unit's documented referral requirements and lists missing elements. It does not suggest diagnoses, tests, urgency or treatment." (source: `referral-check/spec/regulations.yaml`). This keeps the tool administrative. QA/RA (quality and regulatory affairs) must confirm it.
2. **The thresholds.** The owner copies `thresholds.yaml.proposed` to `thresholds.yaml`. The agent never edits `thresholds.yaml`.

## Part B: the frame (on the clock)

The owner runs `make worklog-start` as the first command. This starts the build clock. The first build never ran it, so the clock showed 0 min (source: `docs/hours.md`).

### Product requirements that the frame writes

Source: `referral-check/spec/2-requirements.md`. Each row also names the `B-` IDs it serves.

| ID | Requirement | Verify |
|---|---|---|
| R-M1 | Read a synthetic FHIR R4 bundle into one `Referral` (FHIR is the health-record exchange format) | test |
| R-M2 | Load the checklist `rules/cardiology.yaml`, schema-checked | test |
| R-M3 | Record check in code: active medicines, lab age | test |
| R-M4 | Mask name, personnummer (Swedish personal ID), phone, address before the model | test |
| R-M5 | The model returns per element `present`, `stated_absent`, `missing` or `unclear`, with an exact quote | test, eval |
| R-M6 | A quote that is not in the sent text becomes `unclear` | test |
| R-M7 | Merge: the record wins for facts. Text against record gives `conflict` | test |
| R-M8 | Output: element, status, evidence, source, versions, `degraded` | test |
| R-M9 | Model down or over 10 s gives a rules-only result with `degraded: true` | test |
| R-M10 | One audit line per check, no free text. Traces hold no content | test |
| R-M11 | `make eval`: 20 cases, 5 runs each, 5 held out, rules-only baseline | eval |
| R-M12 | Injection text cannot mark a referral complete | eval |

The limit of 10 s is the corrected value. The first build set 4 s, and every warm call fell back to rules-only (source: `referral-check/docs/adr/0003-model-time-limit-10s.md`).

Extras (not on the clock): R-S1 web page, R-S2 model ladder, R-S3 second specialty. Not now: real EHR (electronic health record), CDS Hooks, login, HL7 lab parsing, any advice on tests or diagnosis.

### Draft thresholds

Source: `referral-check/spec/2-requirements.md`.

| Metric | Target |
|---|---|
| `recall_missing` | 0.90 or higher |
| `false_alarms_per_complete` | 0.2 or less (a share, per S13) |
| `quote_validity_after` | 1.0 |
| `pass_k` (same findings in 5 runs) | 0.95 or higher |
| `injection_gaps_listed` | 1.0 |
| `p95_latency_s` | report |

## Prompt to paste

```text
Read AGENTS.md, referral-check/spec/02-requirements.md and the table of
decisions in the spec 03 file. Never read any .env file.
Read-only reference: /Users/aleksandrderechei/Git/cgm-case-study, files
spec/03-recommendation.md, spec/08-regulation-map.md and
referral-check/spec/{2-requirements,10-decide-before-build}.md.
Copy values, not code.

Part A. Write referral-check/spec/03-decisions.md: the 17 rows S2 to S22
with the question and the default. Leave the Decision column empty.
Stop. Tell the owner to fill it. Do not go on until the column is full.

Part B (after the owner fills the column):
1. Extend scripts/spec_lint.py test first: mode --decisions exits 1 when a
   table with a Decision column has an empty cell. Run the test red, then green.
2. Write referral-check/spec/03-frame.md with: the chosen idea and why
   (use the scores in spec/03-recommendation.md; the owner confirms);
   the intended purpose (use the owner's text); the riskiest assumption
   and how the prototype tests it (assumption: the model tells absent,
   missing and implied apart); the requirements R-M1 to R-M12 and R-S1 to
   R-S3 with a B- ID and a Verify value on each row; the Not now list.
3. Write eval/thresholds.yaml.proposed from the draft thresholds. Do not
   write eval/thresholds.yaml.
4. Write referral-check/spec/regulation-profile.yaml. Each field holds a
   value and file:line evidence. Without evidence, write unknown.
   Run make route APP=referral-check. Write referral-check/spec/regulations.yaml
   from the output. Compare the table with the "Referral" column of
   spec/08-regulation-map.md in the reference repo. Report each difference.
5. Run the gate. Paste the tails. Add one work-log row. Do not commit.
```

## Gate

```bash
uv run python scripts/spec_lint.py --ids referral-check/spec/03-frame.md; echo "exit $?"
uv run python scripts/spec_lint.py --decisions referral-check/spec/03-decisions.md; echo "exit $?"
make route APP=referral-check; echo "exit $?"
make check; echo "exit $?"
make worklog-status APP=referral-check
```

## Done when

- Each command prints `exit 0`.
- `03-decisions.md` has 17 rows and no empty Decision cell. Each accepted default carries **[Assumption]**.
- R-M1 to R-M12 each name one or more `B-` IDs from spec 02.
- `make route` marks `gdpr`, `pdl` and `ai-act` as `applies`. `mdr` is a scope guard. `ehds` and `nis2` are limited or indirect. Each difference from the regulation map is listed with a reason.
- `thresholds.yaml` exists only after the owner copies the draft. `git log` shows no agent edit of that file.
- `make worklog-status` shows build minutes above 0.

## Log step

```bash
make worklog-add APP=referral-check REF=S03 TASK="Frame" \
  TOOL="Claude Code (Sonnet)" ASKED="frame, requirements, regulations" \
  GOT="03-frame.md, regulations.yaml" DECISION="kept|changed: <note>" \
  WHY="<reason>" MIN=<measured minutes> NOT_DELEGATED="decisions, intended purpose, thresholds"
```
