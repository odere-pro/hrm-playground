---
name: port-step
description: "Port one requirement from the rehearsal backup into the app, test first: copy the test, see it fail, copy and reconcile the module, run the gates, trace it and log it as ported. Use when asked to port, copy or bring in rehearsal code for a requirement such as R-M4 or T-M3."
argument-hint: "<requirement id, e.g. R-M4>"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(make gates*), Bash(make test-fast*), Bash(make verify*), Bash(make worklog-add*), Bash(uv run pytest*), Bash(cp *), Bash(diff *)
---

# port-step

One requirement per run. The rehearsal backup is in `~/Git/cgm-rehearsal-backup/<referral|radar>/`. The port map is `out/team/port-map.md`.

## Steps

| Step | Do | Done when |
|---|---|---|
| 1 Find | Read the port-map rows for the ID: copy, merge or skip for each file | You can name each file and its test |
| 2 Red | Copy the test file first. Run `make test-fast ARGS="-k <name>"` | The test fails because the module is missing |
| 3 Copy | Copy the module. For a `merge` row, keep the current `HEAD` code and add only the rehearsal part for this ID | The file is in place |
| 4 Reconcile | Fit the module to the current `testkit.py`, `contracts.py`, `wiring.py` and `devkit_privacy` | `make test-fast ARGS="-k <name>"` passes |
| 5 Gates | `make gates APP=<app>`. Break the code once, see the test fail, then restore it | Each gate is `ok` |
| 6 Trace | `make verify APP=<app>` | The ID shows `traced` |
| 7 Log | `make worklog-add APP=<app> REF=<ID> TASK="port <ID>" TOOL="claude-code developer" ASKED="port from rehearsal" GOT=... DECISION=changed WHY="ported from rehearsal; <what changed>" MIN=<n>` | One row in `docs/work-log.jsonl` |

## Rules

- Never copy a rehearsal file over a newer `HEAD` file without a merge.
- Never copy `eval/RESULTS.md`, `out/` files or eval labels from the rehearsal. Make them again.
- Never edit `eval/thresholds.yaml`.
- Paste the tail of each command. No "done" without the run.
- If the work needs a second ID, stop and say so.
