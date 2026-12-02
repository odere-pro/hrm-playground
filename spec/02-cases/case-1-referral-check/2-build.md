# What to build

All **[Design]**. Run: `python -m refcheck check data/synthetic/ref_007.json`

## Must

| ID | Requirement |
|---|---|
| C1-M1 | Read a synthetic FHIR Bundle: draft ServiceRequest, Patient, Observation, plus MedicationStatement and Condition **[Assumption]**. Map to one Referral model. |
| C1-M2 | Load the checklist `rules/cardiology.yaml`: id, text, required, max age for labs, accepted LOINC/ATC codes, `absent_ok`. |
| C1-M3 | Plain code checks what record data already covers (active medicines, labs young enough). |
| C1-M4 | Remove name, identity number, address. Use tokens. Keep age band and sex. Before AI. |
| C1-M5 | AI returns per element `present`, `stated_absent`, `missing` or `unclear`, **plus the exact quote**. |
| C1-M6 | Validate JSON. The quote must be in the text sent to AI. If not → `unclear`. |
| C1-M7 | Merge. Record wins for facts. Text against record = a **conflict** finding. |
| C1-M8 | Output element, status, evidence, source (`rule`, `ehr`, `ai`), hint. |
| C1-M9 | AI fails or times out → rules + record only, `degraded: true`, clear label. |
| C1-M10 | Audit line: request id, user, patient hash, rules / model / prompt version, in/out hash, latency. **No free text.** |
| C1-M11 | One command runs the eval. |

`absent_ok`: "no medication" can complete the medication item. "ECG not done" is shown as stated, but a required ECG is still not there. The GP decides. See [open questions](../../04-open-questions.md).

## Should

C1-S1 gastroenterology and orthopaedics checklists · C1-S2 second model · C1-S3 simple screen

## Not now

Real EHR, CDS Hooks, HL7 parsing, automatic add, any advice on tests or diagnosis.

## Output

```json
{"referral_id": "sr-007", "specialty": "cardiology", "complete": false,
 "findings": [
  {"element": "current_medication", "status": "missing", "source": "ai",
   "evidence": null, "ehr_hint": "3 active MedicationStatement"},
  {"element": "clinical_question", "status": "unclear", "source": "ai",
   "evidence": "Please assess."}],
 "model": "local-llm@v1", "prompt": "extract-v3", "rules": "cardiology-v1", "degraded": false}
```

## Done when

- The brief's example gives the expected findings.
- Pulling the AI plug still gives a labelled result.
- Eval prints all metrics and lists every miss.

## 180 min

Frame 10 · data + eval 35 · prototype 45 · run + fix 20 · architecture 20 · Part 5 10 · slides + backup 25 · log 5 · buffer 10

**Cut first:** UI, HL7 lab parsing, third specialty (then second).
