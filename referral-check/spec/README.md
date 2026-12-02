# Referral check: spec

## Problem [Brief]

About **1 in 5** GP referrals to specialist clinics comes back because information is missing: current medication, test results, or the actual question. The return delays care by **weeks**.

> Synthetic example: "Referral to cardiology. 67-year-old man with chest pain on exertion for 3 months. Please assess."

## The app in one line

Before a referral is sent, list what is **missing, unclear or in conflict**, each with the quote or record entry that shows it. The GP fixes it or sends anyway.

## Intended purpose [Design]

> Checks a draft referral against the receiving unit's documented referral requirements and lists missing elements. It does not suggest diagnoses, tests, urgency or treatment.

This keeps it administrative and **likely outside MDR**. QA/RA must confirm.

## Regulations applied

| Regulation | Level | Skill |
|---|---|---|
| GDPR | direct | `reg-check:gdpr` |
| Swedish patient data (PDL, HSLF-FS 2016:40, OSL) | direct | `reg-check:pdl` |
| EU AI Act (Art 4, 50; high-risk only if scope grows) | direct | `reg-check:ai-act` |
| MDR + IEC 62304 / ISO 14971 / IEC 62366-1 | scope-guard | `reg-check:mdr` |
| EHDS 2025/327 | indirect | `reg-check:ehds` |
| NIS2 / Cybersäkerhetslagen | indirect | `reg-check:nis2` |

Machine-readable: [regulations.yaml](regulations.yaml). Details: [../../spec/08-regulation-map.md](../../spec/08-regulation-map.md).

## Real or simulated in the prototype

| Real | Simulated (said openly) |
|---|---|
| Rules, masking, model call, quote check, merge, fallback, audit, eval | EHR (FHIR files), AI Gateway (local or OpenRouter), login, CDS card (web page) |

## Files

[1 Users](1-users.md) · [2 Requirements](2-requirements.md) · [3 Design](3-design.md) · [4 Data and eval](4-data-and-eval.md) · [5 Delivery plan](5-delivery-plan.md) · [6 Product](6-product.md) · [7 Presentation](7-presentation.md) · [8 Evidence](8-evidence.md) · [9 Brief check](9-brief-check.md) · [9 Decide before build](10-decide-before-build.md)
