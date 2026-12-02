# Risks and questions

All **[Design]**.

| Type | Risk | Control |
|---|---|---|
| Technical | Critical event omitted | Extract step, category checklist, not-covered list |
| Technical | Invented values or doses | Numbers from code, exact-match validator |
| Technical | Wrong latest state, corrections | Timestamps, corrections solved before AI |
| Technical | Swedish shorthand | Eval cases, glossary in prompt |
| Human | Nurses stop reading notes (automation bias) | Label, sources, not-covered list, training |
| Human | Handover is a professional ritual | Co-design with one ward. Nurses own the text |
| Human | Union / staff fear monitoring | Aggregate telemetry only, no personal scores |
| Regulatory | Drift to ranking or alerts | Locked purpose, classification review |

## If they change an assumption

| Change | Short answer |
|---|---|
| Ward wants deterioration flags | Medical device. Deterministic scores, clinical evaluation, AI Act high-risk duties. |
| Drafts must be stored | They become record entries, visible to patients in the national portal. Sign first, mark AI origin. |
| Voice at the bedside | Second non-deterministic step. Evaluate transcription apart, keep sources. |
| Gateway busy at shift change | Staggered batch (after access is solved). Plain view as fallback. |

## AI work plan

- **Use AI for:** realistic notes in Swedish nursing style (then plant critical items by hand), scaffold, ISBAR prompt draft.
- **Not AI:** gold lists, what is safety-critical, grading itself without calibration.
- **Check:** read all notes; confirm planted items; run the validator on hand-made false drafts.

## Team link

Fatima's "Who tests the tests?" = the validator. Write deliberately wrong drafts (wrong dose, invented event) and require it to catch all.
