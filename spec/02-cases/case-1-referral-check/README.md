# Case 1. Referral completeness check

**Bottom line:** this case is done. It lives in its own repo, `acme-reference-check`, and is not built here.

## Problem [Brief]

GPs send referrals to specialist clinics. About **one in five** is sent back because information is missing: for example current medication, relevant test results, or the actual question for the specialist. The return delays care by **weeks**.

**Idea:** check a referral **before it is sent** and point out what is missing.

**Example (synthetic):**
> "Referral to cardiology. 67-year-old man with chest pain on exertion for 3 months. Please assess."

For this example, the spec treats medication, ECG, lipids/troponin and a specific question as missing. **[Design]** The real list comes from the clinic.

## What you build, in one line [Design]

A command reads a draft referral and the record data. It returns a short list of what is present, missing, unclear or in conflict, **with the source for each**.

## Why this idea

Clear measure (return rate), strong FHIR link, and the most objective evaluation of the four.

## Core technical problem

"Complete" depends on the specialty and the question. The check joins three sources: clinic **rules**, **free text**, and **record data**.

## Riskiest assumption

AI can tell these apart in short text full of abbreviations:

| Text | Meaning |
|---|---|
| (nothing) | Missing |
| "no regular medication" | Stated as absent |
| "on his usual statin" | Implied |

It must find most gaps **and** raise few false alarms, or GPs will ignore it. The prototype tests this with labels per element, including negation, implied and contradiction cases.

## Intended purpose (draft)

"Checks a draft referral against the receiving unit's documented referral requirements and lists missing elements. It does not suggest diagnoses, tests or treatment."

This stays administrative and is **likely outside MDR**. Suggesting tests is decision support: likely MDR class IIa and AI Act high-risk.

## Files

[Users](1-users.md) · [Build](2-build.md) · [Eval](3-eval.md) · [Product](4-product.md) · [Risks](5-risks-and-questions.md)
