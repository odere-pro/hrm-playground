# Rebuild pack: outline

**Bottom line:** the pack has 10 specs. Run them in order in a new repo. Each spec takes the output file of the spec before it. After spec 10, the new repo holds the product of `referral-check` in this repo. It has a working check, an eval, an architecture, slides and a work log.

The pack starts from the brief (a Word file, DOCX) and ends with a zip for submission. It tells one story: brief, requirements, frame, data, core, eval, architecture, guardrails, slides, log.

## The story in one table

| Spec | Name | Takes | Gives | Time box (expected) |
|---|---|---|---|---|
| 01 | Repo and kit | A repo name | New repo, kit plugins, gate that exits 0 | 20 min, prep |
| 02 | Brief to requirements | The DOCX path, `AGENTS.md` | `02-requirements.md` with IDs, `02-source-check.md` | 25 min, prep |
| 03 | Frame | `02-requirements.md` | `03-frame.md`, `03-decisions.md`, regulations, thresholds draft | 10 min on the clock; decisions 15 min, prep |
| 04 | Data and labels | `03-frame.md` | 20 synthetic cases, labels, frozen test split | 35 min |
| 05 | Core | `04-data-and-labels.md` | The check, test first: R-M1 to R-M10 | 40 min |
| 06 | Eval and fix | `05-core-trace.md` | `RESULTS.md` before and after, one analysed failure | 25 min |
| 07 | Architecture | `06-evidence.md` | Architecture, one ADR, NFRs, regulation result | 20 min |
| 08 | Guardrails and team | `07-architecture.md` | Part 5 answers with measured baselines | 10 min |
| 09 | Slides and backup | `08-guardrails.md` | 12 slides, demo script, demo check | 20 min |
| 10 | Log and export | `09-slides.md` | Work log, one honest hours total, zip, commit script | 10 min |

The 8 timed specs (03 to 10) add up to 170 min. The box is 180 min. The last 10 min are a buffer. The buffer replaces the page block of the first plan, which is first in the cut order (source: `referral-check/spec/5-delivery-plan.md`).

All time boxes are **expected**, not measured. The first run of the pack gives the measured values. Spec 10 records them.

## Why this order

1. **Requirements before design.** Spec 02 turns the brief into IDs. Each later spec points to an ID.
2. **Decisions before the clock.** Spec 03 holds the values that only the owner decides. In the first build, each undecided value cost a pause and a guess (source: `referral-check/spec/10-decide-before-build.md`).
3. **Data before code.** The eval set exists before the core. The code then meets its test at once.
4. **Eval before polish.** Spec 06 runs the eval once, reads the misses and fixes one. The brief asks for at least one failure (source: `spec/00-brief/5-five-parts.md`).
5. **Design after proof.** Spec 07 uses the measured numbers of spec 06. No number on a slide is a guess.
6. **Log last, and at each step.** Each spec adds one work-log row. Spec 10 renders the log and the hours.

## Stop points

Source: `referral-check/spec/5-delivery-plan.md`.

| At minute | Check | If not met |
|---:|---|---|
| 45 | Cases are labelled (end of spec 04) | Cut to 15 cases |
| 85 | The core runs (end of spec 05) | Drop the page and the model ladder |
| 110 | The eval ran (end of spec 06) | Stop building. Run the eval |

Cut order: page, model ladder, second specialty, HL7. **Never cut:** eval, one failure, fallback, work log.

## What the pack does not do

- It does not hold the kit. The kit installs as plugins from `agentic-dev-kit` (source: `/Users/aleksandrderechei/Git/agentic-dev-kit/README.md`).
- It does not push. The new repo stays local. The owner decides on a remote.
- It does not decide for the owner. Labels, thresholds, the intended purpose and the decision values stay with the owner.

## Files

[README](README.md) · [01](01-repo-and-kit.md) · [02](02-brief-to-requirements.md) · [03](03-frame.md) · [04](04-data-and-labels.md) · [05](05-core.md) · [06](06-eval-and-fix.md) · [07](07-architecture.md) · [08](08-guardrails-and-team.md) · [09](09-slides-and-backup.md) · [10](10-log-and-export.md) · [Retrospective](retrospective.md)
