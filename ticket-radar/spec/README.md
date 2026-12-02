# Ticket radar: spec

## Problem [Brief]

After each release, support gets **hundreds of tickets**. It takes **days** before anyone sees that **twenty** describe the same new bug.

> Synthetic: "Since this morning the lab results list is empty for some patients" · "Printing prescriptions gives an error" · "Lab values not showing on ward 4"

## The app in one line

Replay tickets, give each a **signature** (object, action, symptom), group, and raise **one alert** per new problem with numbers and examples. A person confirms.

## Intended purpose [Design]

> Internal tool for support and engineering that groups tickets and flags emerging problems for human triage. Not a medical device. A confirmed cluster about missing or wrong clinical data feeds the vigilance and incident processes; it does not replace them.

## Regulations applied

| Regulation | Level | Skill |
|---|---|---|
| GDPR (patient data pasted into tickets) | direct | `reg-check:gdpr` |
| NIS2 / Cybersäkerhetslagen 2025:1506 (incident signal) | direct | `reg-check:nis2` |
| MDR vigilance (Art 87) if the EHR is a device | indirect | `reg-check:mdr` |
| EU AI Act (Art 4 literacy) | indirect | `reg-check:ai-act` |

Not applied: PDL (no care access), EHDS (not an EHR feature). Machine-readable: [regulations.yaml](regulations.yaml).

## Key finding behind the design (measured)

Embeddings **could not** separate "same bug" from "same module, different bug" (best 5 of 9 pairs). A signature from closed lists got **7 of 9**. So code groups by signature; embeddings only hint. See [8-evidence](8-evidence.md).

## Real or simulated

| Real | Simulated |
|---|---|
| Scrubber, signature call, grouping, burst test, alerts, fallback, eval | Ticket system (JSONL), release log, paging (printed), AI Gateway |

## Files

[1 Users](1-users.md) · [2 Requirements](2-requirements.md) · [3 Design](3-design.md) · [4 Data and eval](4-data-and-eval.md) · [5 Delivery plan](5-delivery-plan.md) · [6 Product](6-product.md) · [7 Presentation](7-presentation.md) · [8 Evidence](8-evidence.md) · [9 Brief check](9-brief-check.md) · [9 Decide before build](10-decide-before-build.md)
