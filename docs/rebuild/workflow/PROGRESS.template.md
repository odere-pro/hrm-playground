# PROGRESS

Code writes this file. Do not edit it by hand. A new orchestrator reads it and TASKS.md only.

- Stage: 1. Waves run: 0. Stages done: none.
- Done: none.
- Open: none. Blocked: none. Cut: none.
- Time per stage (min): none.
- Next action: start stage 1.
- Handovers: 0.

## State

```json
{"version":1,"stage":1,"waves_run":0,"cards":{},"done":{},"blocked":{},"cut":[],"cut_level":0,"stages_done":[],"timings":{},"wave_log":[],"handovers":[],"next":"start stage 1"}
```

## How to read it

- The summary lines are for people. The `State` block is for code. `cleanroom.js` renders both from one state object.
- `cards` holds every planned card with its stage, files and deps. `TASKS.md` shows the same cards as a table.
- `done` maps a card ID to its PR number. `blocked` maps a card ID to its reason.
- `cut_level` counts the missed stop points. Cards with a `cut` tag in the first `cut_level` items of the cut order are cut.
- `handovers` lists each orchestrator generation that ended: the count at the handover, the threshold and the note.
- `next` is the next action. After a stop it names the command that fixes the cause.

## Resume

1. Fix the cause that `next` names. Example: unlock 1Password.
2. Start the same Workflow script again from the repo folder.
3. The script reads this file. It skips done stages and done cards. It does not plan a stage again when its cards exist.
4. A file without a valid `State` block stops the run at once. Fix or remove the file.
