# Stage 2: Compiled spec, use case chosen

**Bottom line:** one pod writes one compiled spec. It scores both use cases with the scores from the input pack and chooses the referral check. It copies the 17 decided values and the intended purpose from the pack, and writes the product requirements. The PM checks the result.

| Field | Value |
|---|---|
| Goal | One spec with no open value |
| Input | `spec/01-requirements.md`; from the pack: `use-case/03-recommendation.md`, `decisions/10-decide-before-build.md`, `decisions/2-requirements.md`, `regulations/regulations.yaml` (intended purpose) |
| Output | `spec/02-compiled-spec.md`, `spec/02-decisions.md`, an `--decisions` mode in `scripts/spec_lint.py` |
| Pods | 1, then the PM accepts or rejects |
| Box | 10 min (expected), preparation |
| PRs | No. Local signed commits |
| Next stage reads | `spec/02-compiled-spec.md` |

## Cards

| Card | Kind | Files |
|---|---|---|
| S2-lint | code | `scripts/spec_lint.py`, `scripts/test_spec_lint.py` |
| S2-dec | doc | `spec/02-decisions.md` |
| S2-spec | doc | `spec/02-compiled-spec.md` (deps: S2-dec) |

## Decided values

The first build lost time on undecided values. Each one cost a pause and a guess. The pack now holds a decision for each one, so the run never stops for them. Card S2-dec copies the 17 rows (S2 to S22) with their decisions from `decisions/10-decide-before-build.md`. A decision marked `[Assumption]` in the pack keeps the mark.

| ID | Value | Decision in the pack (short) |
|---|---|---|
| S2 | Checklist elements, maximum lab age, codes | 4 elements, 90 days, 8 LOINC codes |
| S3 | A lab exactly at the age limit | Recent. Older than the limit gives `outdated` |
| S4 | The gateway refuses unmasked personal data | Rules-only, `degraded: true`, audit `result=pii_refused` |
| S7 | Rules for `conflict` and `outdated` | Code decides both. The record wins on lab age |
| S13 | False-alarm target | A share: complete referrals with a false alarm, 0.2 or less |
| S20 | Build order of the Musts | R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12 |
| S22 | A failed threshold | Accept it as the honest result. Do not loop |

The other rows (S5, S6, S9, S10, S14 to S18, S21) come from the pack in the same way.

**The intended purpose** comes from `regulations/regulations.yaml` in the pack: the tool checks a draft referral against documented referral requirements and lists missing elements. It does not suggest diagnoses, tests, urgency or treatment. QA/RA (quality and regulatory affairs) must confirm it. The spec says so.

## Product requirements

Each row names the `B-` IDs it serves.

| ID | Requirement | Verify |
|---|---|---|
| R-M1 | Read a synthetic FHIR R4 bundle into one `Referral` | test |
| R-M2 | Load the checklist `rules/cardiology.yaml`, schema-checked | test |
| R-M3 | Record check in code: active medicines, lab age | test |
| R-M4 | Mask name, personnummer, phone and address before the model | test |
| R-M5 | The model returns per element `present`, `stated_absent`, `missing` or `unclear`, with an exact quote | test, eval |
| R-M6 | A quote that is not in the sent text becomes `unclear` | test |
| R-M7 | Merge: the record wins for facts. Text against record gives `conflict` | test |
| R-M8 | Output: element, status, evidence, source, versions, `degraded` | test |
| R-M9 | Model down or over 10 s gives a rules-only result with `degraded: true` | test |
| R-M10 | One audit line per check, no free text. Traces hold no content | test |
| R-M11 | `make eval`: 20 cases, 5 runs each, 5 held out, rules-only baseline | eval |
| R-M12 | Injection text cannot mark a referral complete | eval |

The limit of 10 s is the corrected value. The first build set 4 s, and every warm call fell back to rules-only.

Extras: R-S1 web page (cut tag `page`), R-S2 model ladder (cut tag `model-ladder`), R-S3 second specialty (cut tag `second-specialty`). Not now: real EHR, CDS Hooks, login, HL7 lab parsing (cut tag `hl7`), any advice on tests or diagnosis.

## What the cards do

1. **S2-lint, test first.** Mode `--decisions` exits 1 when a table with a Decision column has an empty cell.
2. **S2-dec.** The 17 rows, each with its question and the decision from the pack.
3. **S2-spec.** The compiled spec holds:
   - Both use cases (referral check and ticket radar) with the scores of `use-case/03-recommendation.md`, and the choice: the referral check.
   - The intended purpose, word for word from the pack.
   - The riskiest assumption: the model tells absent, missing and implied apart. The eval tests it.
   - R-M1 to R-M12 and R-S1 to R-S3, each with `B-` IDs and a Verify value.
   - The "Not now" list.

## Acceptance commands

```bash
uv run python scripts/spec_lint.py --ids spec/02-compiled-spec.md
uv run python scripts/spec_lint.py --decisions spec/02-decisions.md
uv run pytest scripts -q
```

## Done when

- Each command exits 0.
- `02-decisions.md` has 17 rows and no empty Decision cell.
- R-M1 to R-M12 each name one or more `B-` IDs from stage 1.
- The PM accepts: each R- ID traces to the brief, and no requirement is invented.
