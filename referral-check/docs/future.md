# Future plans: referral-check

**Bottom line:** the plan has 10 items. Each item has one next step and one owner role, with no date. The prototype builds R-S1 only. The cut order cuts R-S2 and R-S3.

The cut order is in [5-delivery-plan.md](../spec/5-delivery-plan.md): page, model ladder, second specialty, HL7. Stop points: 45 min (cases not labelled), 85 min (core not running: drop the page and the ladder), 110 min (eval not run). No stop point cut R-S3 or HL7; only the cut order did. The requirements are in [2-requirements.md](../spec/2-requirements.md).

## Should items

| Item | Status | Source | Next step | Owner role |
|---|---|---|---|---|
| R-S1 Web page | Built. Task 15 is done and `web/test_app.py` carries the R-S1 marker. The 85-minute stop point did not apply. | [R-S1](../spec/2-requirements.md) | Run the page in a usability session with GPs, then record the findings. | Product manager |
| R-S2 Model ladder | Not built. Cut-order step 2 (model ladder) cut it. | [R-S2](../spec/2-requirements.md) | Run `make eval APP=referral-check` once per ladder model and compare the counts with the local model. | Developer |
| R-S3 Second specialty | Not built. Cut-order step 3 (second specialty) cut it. | [R-S3](../spec/2-requirements.md) | Write a second checklist file beside `rules/cardiology.yaml`, with the receiving unit's referral requirements. | Product manager |

## Integration and release items

| Item | Source | Next step | Owner role |
|---|---|---|---|
| CDS Hooks call at sign | [Not now](../spec/2-requirements.md), [architecture](architecture.md) (an assumption) | Ask the EHR team if the EHR sends CDS Hooks with a SMART on FHIR user token. | Tech lead |
| HL7 v2 lab parsing | [Not now](../spec/2-requirements.md), [architecture](architecture.md); cut-order step 4 | Map ORU^R01 OBX fields to FHIR Observation in the EHR interface, and test the mapping with synthetic messages. | EHR integration team |
| DPIA | [reg-review.md](reg-review.md) (GDPR-09), [regulations.yaml](../spec/regulations.yaml) (`gdpr`) | Start the DPIA draft. It is a release gate before any real data. | Data protection officer |
| Async check at draft save | [architecture](architecture.md) (risk table) | Measure the gateway p95 against the time between draft save and sign. | Developer |
| Ticket-radar build | [ticket-radar spec](../../ticket-radar/spec/README.md) | Run the same team and steps on ticket-radar in a later run. | Engineering manager |

## Not now items

| Item | Source | Next step | Owner role |
|---|---|---|---|
| Real EHR | [Not now](../spec/2-requirements.md) | Agree the read scope and the test environment with the EHR team. | Tech lead |
| Login | [Not now](../spec/2-requirements.md) | Choose SMART on FHIR user sign-in with the EHR team. | Tech lead |
| "Add from record" action | [Not now](../spec/2-requirements.md) | Write a requirement with a GP decision step, then add it to the Should list. | Product manager |

## Out of scope

The "any advice on tests or diagnosis" item of [Not now](../spec/2-requirements.md) is not a plan. The product does not give advice on tests or diagnosis. The intended purpose in [regulations.yaml](../spec/regulations.yaml) excludes it. Such advice can make the product a medical device (`reg-check:mdr`).
