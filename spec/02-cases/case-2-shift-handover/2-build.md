# What to build

All **[Design]**. Run: `python -m handover draft --patient P1 --shift 2026-11-30T14:00/22:00`
(the full version takes `--ward W4`).

## Must

| ID | Requirement |
|---|---|
| C2-M1 | Read synthetic notes and Observation (vitals). Encounter, DocumentReference / Composition, MedicationAdministration, Condition are **[Assumption]**. |
| C2-M2 | Only entries in the shift window. Solve corrections first; drop `entered-in-error`. |
| C2-M3 | **Plain code** makes facts: vitals min/max, out-of-range flags from configured ranges, medicines (drug, dose, time), fluid totals. |
| C2-M4 | Replace names, identity numbers, relatives' names with tokens. Before AI. |
| C2-M5 | AI step 1: notes → events `{time, category, text, source_id}`. Categories: symptom, intervention, medication, vitals, mobility/fall, intake/output, psychosocial, pending task. |
| C2-M6 | AI step 2: short draft in fixed order (ISBAR or ward template), only from events and facts. Each sentence ends with sources. |
| C2-M7 | Validator: schema; sources exist; numbers and doses match exactly. If not → remove or highlight. |
| C2-M8 | Output status `preliminary` + **not-covered list**, including source notes that gave no event. |
| C2-M9 | Audit line: request id, user, patient hash, note ids, model and prompt version, hashes, latency. |
| C2-M10 | AI down → plain-code view. |
| C2-M11 | One command runs the eval. |

Out-of-range flags only show the configured limit. They may still affect classification: ask QA/RA.

**Important:** a source that exists does not prove the sentence is true. Text such as "no pain" can cite a real note and still be wrong. The eval must grade meaning too.

## Should

C2-S1 structured MedicationAdministration · C2-S2 whole ward · C2-S3 simple screen

## Not now

Risk scores, ranking, advice, saving to the record, voice.

## Output

```json
{"patient": "P1", "status": "preliminary",
 "draft": [{"text": "BP 98/60, dizzy when standing.", "sources": ["15:30"]},
           {"text": "Drank 200 ml, no vomiting.", "sources": ["17:45"]}],
 "not_covered": [{"time": "17:45", "text": "Relatives called, will visit tomorrow."}],
 "removed": [], "degraded": false}
```

## Done when

- The example gives a draft with all sources valid.
- A hand-made draft with a wrong dose is caught.
- AI off still gives a useful view.

## 180 min

Frame 10 · data + eval 40 · prototype 45 · run + fix 20 · architecture 20 · Part 5 10 · slides + backup 25 · log 5 · buffer 5

**Cut first:** UI, ward batch (one patient only), MedicationAdministration (notes only).
