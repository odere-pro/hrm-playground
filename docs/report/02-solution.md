# 2. The solution and its parts

**Bottom line:** referral-check reads a synthetic FHIR bundle and lists missing, unclear and conflicting elements. Code decides each finding. The model only returns a status and a quote per element.

Source: `referral-check/docs/architecture.md`, `referral-check/spec/3-design.md`.

FHIR R4 is a standard format for health data. The EHR (electronic health record) holds the patient records. A bundle is one file of FHIR data.

## The flow

1. **Read:** the FHIR reader loads one bundle into one `Referral` (R-M1).
2. **Rules:** code loads the cardiology checklist and checks the record: active medicines and lab age (R-M2, R-M3).
3. **Mask:** code hides name, personal number, phone and address before any model call (R-M4).
4. **Gateway:** every model call goes through one door, `shared/src/caseshared/gateway/`. It refuses unmasked text and hosts off the allowlist.
5. **Extract:** the model returns `present`, `stated_absent`, `missing` or `unclear`, with an exact quote, per element (R-M5).
6. **Validate:** code checks that each quote exists in the sent text. A bad quote becomes `unclear` (R-M6).
7. **Merge:** the record wins for facts. Text against record gives `conflict` (R-M7).
8. **Output and audit:** the result holds element, status, evidence, source, versions and `degraded` (R-M8). One audit line per check holds no free text (R-M10).
9. **Fallback:** if the model fails or takes more than 10 s, the result is rules-only with `degraded: true` (R-M9).

## Parts and folders

| Part | Folder under `referral-check/src/refcheck/` |
|---|---|
| FHIR reader | `fhir/` |
| Checklist and record check | `rules/` |
| Model call | `extract/` |
| Quote and question checks | `validate/` |
| Merge | `merge/` |
| Command line and wiring | `cli.py`, `wiring.py` |

## Target product

The EHR calls the service when the GP signs. The service reads FHIR as that GP and returns one card per finding. The AI Gateway sits in a Swedish data centre. The prototype does not build the CDS Hooks call; it is an **[Assumption]** (`referral-check/spec/6-product.md`).
