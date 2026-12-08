# Role cards

**Bottom line:** each role is a kit plugin agent with a fixed model, one job and one JSON answer. Code in `cleanroom.js` decides from the answers. No role decides the wave, the merge or the time.

| Role | Kit agent | Model | Job | Input | Output JSON |
|---|---|---|---|---|---|
| orchestrator | `team-build:orchestrator` | Sonnet | Splits a stage into cards. Gives the next action. Writes a hand-over note at 40 % | `PROGRESS.md`, `TASKS.md`, the stage spec, its own notes | `{cards: [card]}`, `{next}`, `{note}` |
| product-manager | `team-build:product-manager` | Opus | Checks cards against the requirement IDs and the brief. Accepts or rejects a stage | Cards, stage spec | `{accept, issues}` |
| engineering-manager | `team-build:engineering-manager` | Opus | Checks design, file split and test list. Checks drift after a stage | Cards, system design | `{accept, issues}` |
| developer | `team-build:developer` | Sonnet | Builds one code card, test first, in its own worktree and branch. Opens the PR | One card | `{done, pr, signing_failed, summary}` |
| document-author | `team-build:document-author` | Sonnet | Writes one doc card. Opens the PR | One card | `{done, pr, signing_failed, summary}` |
| qa | `team-build:qa` | Haiku | Tool calls only: runs the gate, the acceptance commands, CI watch, merge, time stamps. No judgement | One card or one command | `{exits: [{cmd, exit, tail}], changed_files}` or `{exit, tail, timestamp, clock_minutes}` |
| compliance-officer | `reg-check:compliance-officer` | Sonnet | Runs the regulation checks on the PR diff | PR number | `{verdict, findings, fail}` |
| reviewer | `house-rules:reviewer` | Sonnet | Reads one PR diff and returns one verdict | PR number | `{verdict, findings}` |
| scribe | none (workflow agent) | Haiku | Reads or writes one file exactly. The text comes from code | A path, a text | `{exists, text}` or none |

## What code decides, not a role

- **Waves.** Code packs cards into waves. Two cards with a common file never share a wave. A card waits for its deps.
- **Pass or fail.** Code reads exit codes and the changed files. A file outside the card's list is a failure.
- **Fix rounds.** At most 2 fix rounds. The third failure blocks the card, and the wave goes on.
- **Merge.** Code merges only after green CI, reviewer `approve` and compliance with 0 FAIL.
- **Handover.** Code counts the characters of each orchestrator prompt and answer. At 40 % of 200 000 tokens (320 000 characters at 4 a token), it asks for the hand-over note and starts a fresh generation.
- **Time.** The time logger writes each stage and card time. Code reads `clock_minutes` and applies the cut order at a missed stop point.
- **Usage.** Code stops at 96 % of the run budget and writes the next action in `PROGRESS.md`.

## The card

```json
{ "id": "S7-fhir", "kind": "code", "title": "read a bundle", "req": "R-M1",
  "files": ["src/refgap/fhir/__init__.py", "tests/test_fhir.py"], "deps": [],
  "ac": ["make test-fast ARGS='-k fhir'"], "test_cmd": "make test-fast ARGS='-k fhir'", "cut": "" }
```

## Notes

- Workflow agents keep no memory between calls. The orchestrator "context" is the sum of what the script sends it in one generation: `PROGRESS.md`, its notes and each task. Code counts that sum.
- If a kit agent type does not load, the script uses `general-purpose` with the role card and logs it.
- `cleanroom.js` is one file of about 350 lines. A Workflow script cannot import a module, so the 300-line module rule does not fit it. Its tests are in `cleanroom.test.mjs`.
