# PROGRESS

The runner writes this file. Do not edit it by hand.

- Stages done: none.
- Fix rounds per stage: none.
- Cut from now on: nothing.
- Clock minutes at stage end: none.
- Next action: start stage 1.

## State

```json
{"version":2,"stages_done":[],"cut_level":0,"timings":{},"rounds":{},"log":[],"next":"start stage 1"}
```

## How to read it

- The summary lines are for people. The `State` block is for code. `cleanroom.js` renders both from one state object.
- The file is at `~/Git/cleanroom-runs/referral-gap-check/PROGRESS.md`, outside the product repo. The runner state is not product code.
- `stages_done` lists each stage whose acceptance commands all exited 0.
- `rounds` gives the fix rounds per stage: 0, 1 or 2.
- `cut_level` counts the missed stop points. The first `cut_level` items of the cut order are cut.
- `next` is the next action. After a stop it names the cause and the fix.

## Resume

1. Fix the cause that `next` names. Example: unlock 1Password.
2. Start the same Workflow script again.
3. The script reads this file and skips each done stage.
4. A file without a valid `State` block stops the run at once. Fix or remove the file.
