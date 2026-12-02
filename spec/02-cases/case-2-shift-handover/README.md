# Case 2. Shift handover summary

## Problem [Brief]

Nurses on a ward spend **20–30 minutes per shift** reading the last shift's notes to prepare handover. Important details **still get lost**.

**Idea:** a draft handover summary **per patient**, from the last shift's notes.

**Example (synthetic):**
> "14:10 Pat. complains of nausea, given 10 mg metoclopramide. 15:30 BP 98/60, pat. dizzy when standing. 17:45 Drank 200 ml, no vomiting. Relatives called, will visit tomorrow."

**[Design]** A good draft keeps: BP 98/60 with dizziness when standing, medicine given and the later "no vomiting", 200 ml intake, visit. Note: calling it "fall risk" or "poor intake" is an **assessment** not written in the note. Keep it out of the draft.

## What you build, in one line [Design]

A command turns one patient's shift notes into a short draft. **Every sentence points to its source.** A second list shows what was left out.

## Why this idea

High, measurable time cost on every ward and shift. Direct patient-safety value. The hardest and most interesting evaluation.

## Core technical problem

Faithful summary under safety limits. Two dangers: **omission** (event left out) and **fabrication** (dose, value or event that never happened). Fluent is easy. Faithful is the product.

## Riskiest assumption

AI can shorten abbreviated, time-stamped notes with **zero invented facts**. It keeps nearly all critical items: abnormal vitals, medicines, falls and documented fall risk, intake/output, pending tasks.

Test: gold list of critical items per case, source times on every sentence, repeated runs; measure recall and unsupported claims.

## Intended purpose (draft)

"Produces a draft summary of documented events from the previous shift, with references to source notes, for a nurse to review and edit before handover. It does not assess, prioritise or recommend care."

Risk ranking or deterioration flags (for example the NEWS2 score) is decision support: likely MDR and AI Act high-risk. Keep scores out, or deterministic and separately classified.

## Files

[Users](1-users.md) · [Build](2-build.md) · [Eval](3-eval.md) · [Product](4-product.md) · [Risks](5-risks-and-questions.md)
