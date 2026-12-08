# Rebuild pack: outline

**Bottom line:** the run has 10 stages after a 5-min preflight. Stages 1 to 5 prepare. Stages 6 to 10 are the timed build of 180 min. Pods run in parallel where their files differ. Stage 11 compares the new build with this repo.

## The stages and the parallel map

| # | Stage | Parallel work | Output in the new repo | Box (expected) |
|---|---|---|---|---|
| 0 | Preflight | Owner | 1Password unlocked, `gh` signed in, Ollama up, input pack built, run started | 5 min |
| 1 | Brief to requirements | 1 pod | `spec/01-requirements.md`, `spec/01-source-check.md`, `scripts/spec_lint.py` | prep 15 |
| 2 | Compiled spec | 1 pod, PM check | `spec/02-compiled-spec.md`: both use cases scored, the referral check chosen | prep 10 |
| 3 | Regulations, models, timetable | 3 pods | `spec/03-regulations.md`, `spec/04-models.md`, `docs/timetable.md` | prep 15 |
| 4 | Repo, harness, CI | 1 pod, then 2 pods | GitHub repo, uv with the kit, Makefile gate, 7 plugins at project scope, time logger, CI, PR template, branch rule | prep 20 |
| 5 | Team DX, design, test plan | 3 pods, PM and EM check | `CONTRIBUTING.md`, `AGENTS.md`, `docs/plan.md`, `docs/system-design.md` and ADRs, `docs/test-plan.md` | prep 20 |
| 6 | Data and foundations | up to 4 pods | Data and labels from the pack, gateway, masking, audit, config. The clock starts | 35 |
| 7 | Core checks | up to 4 pods | Rules, extraction, quote check, merge, fallback, CLI: R-M1 to R-M10 | 45 |
| 8 | Eval and one fix | 1 eval pod, 1 doc pod | `eval/RESULTS.before.md`, `eval/RESULTS.md`, one analysed failure | 30 |
| 9 | Architecture, guardrails, slides, demo | 3 doc pods | Architecture and NFRs, Part 5 answers, 12 slides, demo script, `make demo-check` | 30 |
| 10 | Log, hours, release | 1 pod | Work log, one honest hours total, measured timetable, tag `v1.0.0` | 15 |
| 11 | Compare | Owner | `docs/compare.md` in this repo: function, quality and time of both builds | 30, after |

## The time table

| Part | Stages | Minutes (expected) |
|---|---|---:|
| Preflight | 0 | 5 |
| Preparation | 1 to 5 | 80 |
| Timed build | 6 to 10 | 155 |
| Buffer | | 25 |
| **Box** | 6 to 10 plus buffer | **180** |

All minutes are expected, not measured. Without parallel pods, stages 6 to 10 take about 300 min (expected). The time logger measures each stage. Stage 10 writes the measured values next to the expected ones.

## Why this order

1. **Requirements before design.** Stage 1 turns the brief into IDs. Each later card points to an ID.
2. **Values before the run.** The input pack holds every owner value. The first build lost time on 17 undecided values.
3. **Rules and models before code.** Stage 3 fixes the regulations and the model chain. Stage 4 then wires them into the gate.
4. **Harness before product.** The gate, CI and the time logger exist before the first product PR.
5. **Plan and tests before code.** Stage 5 writes the system design and one outcome test per Must.
6. **Data before code.** The eval set comes from the pack in stage 6. Each core card meets its test at once.
7. **Eval before polish.** Stage 8 runs the eval, reads the misses and fixes one.
8. **Log at each card and at the end.** Each pod adds one work-log row. Stage 10 renders the log.

## Stop points

The workflow checks them in code from the time logger. The clock starts at stage 6.

| At minute | Check | If not met |
|---:|---|---|
| 45 | Data and foundations merged (end of stage 6) | Cut the next item of the cut order |
| 85 | The CLI runs on one bundle (end of stage 7) | Cut the next item of the cut order |
| 120 | The eval ran (end of stage 8) | Cut the next item of the cut order |

Cut order: page, model ladder, second specialty, HL7. **Never cut:** eval, one failure, fallback, work log. A card that can be cut carries a `cut` tag.

## Scale

- Each stage is one prompt of [prompts.md](prompts.md). A developer types it, or `workflow/cleanroom.js` sends it. The text is the same.
- A pod is 1 builder (`developer` or `document-author`) and 1 `qa` from `team-build`. The stage session runs cards that share no file at the same time.
- A stage is done only when each of its acceptance commands exits 0. The runner sends the fix prompt 2 times at most, then stops.
- Each stage starts in a fresh session. The state lives in `PROGRESS.md`, outside the product repo.

## Files

[README](README.md) · [01](01-brief-to-requirements.md) · [02](02-compiled-spec.md) · [03](03-regulations-models-timetable.md) · [04](04-repo-harness-ci.md) · [05](05-team-design-test-plan.md) · [06](06-data-and-foundations.md) · [07](07-core-checks.md) · [08](08-eval-and-fix.md) · [09](09-architecture-slides-demo.md) · [10](10-log-hours-release.md) · [11](11-compare.md) · [Prompts](prompts.md) · [Inputs](inputs.md) · [GitHub](github.md) · [Roles](workflow/roles.md) · [Retrospective](retrospective.md)
