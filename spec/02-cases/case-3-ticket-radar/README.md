# Case 3. Support ticket radar

## Problem [Brief]

After each release, Acme support receives **hundreds of tickets**. It takes **days** before anyone sees that **twenty** tickets describe the same new bug.

**Idea:** group incoming tickets, spot emerging problems early, alert the right development team.

**Example (synthetic):**
> "Since this morning the lab results list is empty for some patients" · "Printing prescriptions gives an error" · "Lab values not showing on ward 4"

**[Design]** The first and third are treated as the same incident. The second is different.

## What you build, in one line [Design]

A replay command that reads a stream of tickets and prints alerts: what, how many, since when, which team, with examples.

## Why this idea

Helps Acme's own operations. The tool itself needs no clinical classification. Faster detection of bugs that can harm patients (missing lab results).

## Core technical problem

Group short, noisy, mixed-language tickets **as they arrive**. Separate a real incident from normal noise with few tickets. Route to the right owner.

## Riskiest assumption

Text similarity and a burst test can separate "same bug" from "same module, different bug" after **3–5 tickets**. They do it earlier than humans and with few false alerts.

Test: replay a synthetic **72-hour** stream with noise and **3 injected incidents** after a release. Measure time-to-detect, precision and cluster purity.

## Intended purpose

Internal tool for support and engineering. **Not a medical device.** But the EHR may be one. A confirmed cluster about missing or wrong clinical data can start MDR vigilance (serious incident, field safety reporting) and NIS2 incident handling. The radar **feeds** that process. It does not replace it.

## Files

[Users](1-users.md) · [Build](2-build.md) · [Eval](3-eval.md) · [Product](4-product.md) · [Risks](5-risks-and-questions.md)
