# Runner and roles

**Bottom line:** `cleanroom.js` is a thin runner. It sends the stage prompts of [prompts.md](../prompts.md) in order and checks each stage by code. The `team-build` role agents do the work inside a stage, as they do when a developer types the prompts by hand.

## What the runner does

1. It reads `PROGRESS.md` and skips each done stage.
2. It runs the preflight checks: `gh`, Ollama, the pack manifest and a signed commit.
3. For each stage, it stamps the start time. From stage 6 on, the time logger gives `clock_minutes`.
4. It starts a fresh session with the stage prompt. The session reads the prompt from the pack.
5. A tool agent runs the acceptance commands of the stage spec and returns the exit codes.
6. If a command fails, the runner sends the fix prompt with the failures. It does this 2 times at most.
7. If the stage still fails, the runner writes the cause in `PROGRESS.md` and stops.
8. It stamps the end time. A missed stop point adds the next cut to the later prompts.

## What code decides, not a model

- **Pass or fail.** A stage passes only when each acceptance command exits 0.
- **Fix rounds.** 2 at most. Then the run stops.
- **Order.** The stages run in the order of the outline. A stage never starts before the one before it passed.
- **Cuts.** The time logger gives the minutes. The runner applies the cut order at a missed stop point.
- **Usage.** The runner stops at 96 % of the run budget.

## Roles inside a stage

| Role | Kit agent | Job |
|---|---|---|
| developer | `team-build:developer` | Builds one code card, test first, on its own branch |
| document-author | `team-build:document-author` | Writes one doc card in STE |
| qa | `team-build:qa` | Runs the gate and the acceptance commands of one card |
| product-manager | `team-build:product-manager` | Checks the cards against the requirement IDs and the brief |
| engineering-manager | `team-build:engineering-manager` | Checks the design and the file split |
| compliance-officer | `reg-check:compliance-officer` | Runs the regulation checks on a PR diff |
| reviewer | `house-rules:reviewer` | Reads one PR diff and gives one verdict |

The stage session chooses which role agents to use. The stage spec names the cards and their files.

## State

- `PROGRESS.md` is at `~/Git/cleanroom-runs/referral-gap-check/PROGRESS.md`, outside the product repo. The runner state is not product code.
- [PROGRESS.template.md](PROGRESS.template.md) shows the format. The runner writes the file through a tool agent, because a Workflow script has no file access.
- The tests are in `cleanroom.test.mjs`. `dryrun.mjs` runs the real script with a fake agent and stub stages.
