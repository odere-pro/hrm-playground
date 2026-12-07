# AGENTS.md: evaltask

The eval task, the rules-only baseline and the scorer for `make eval` (R-M11). Tests beside the code.

| Public names |
|---|
| `run_check`, `run_rules_only`, `build_task`, `eval_deps`, `score`, `CheckOutput`, `app_notes` |

## Rules

- **Real path:** the task runs `wiring.check_bundle` on `case.bundle`. Model calls go through the gateway only.
- **Pinned time:** the clock is the generator base date (2026-11-28), so lab ages match the labels.
- **Eval timeout is 60 s,** not the 4 s of production. A slow local model is then scored on its answers. The 4 s fallback is tested in `src/refcheck/test_degraded.py`.
- **S13:** false alarms are a share: complete referrals (all labels `present`) with any non-`present` finding.
- **S14:** `unclear` counts as found for a `missing` label (recall). Other labels need an exact status.
- **Quotes:** `quote_validity_before` counts model quotes found in the masked text; `_after` counts the final evidence.
- **No content:** misses hold element names and statuses. Traces use `include_content=False`.
- **Run notes:** `notes.app_notes` makes the S13, S14, R-M12 and miss lines from run data for `make eval` (`NOTES=`). Ids, counts and split names only. No hand edit of RESULTS.md.
- **Prompt version:** `task.py` re-exports `PROMPT_VERSION` from `refcheck.extract.call`. The eval report reads it from there. Do not type `PROMPT=`; a label that differs from the code stops the eval.
- **Baseline:** record rules and checklist, no model; the same findings as a degraded check.

## Check

`make test-fast ARGS="referral-check/eval/evaltask"`. Run: `make eval APP=referral-check TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5`. The task module selects the model (`model_selection`). Add `MODEL=openrouter/<id>` to run another model.
