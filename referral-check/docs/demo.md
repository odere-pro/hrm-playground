# Demo script: referral-check

**Bottom line:** the demo runs the CLI on four synthetic cases in 10 minutes. It shows that code decides, the model only reads text, and the GP decides.

Source: Part 2 of [7-presentation.md](../spec/7-presentation.md). Every command is in [runbook.md](../../docs/runbook.md), section 4 ("Demo commands per case"). All cases are synthetic files in `referral-check/data/synthetic/`. The commands use four bundles (01, 05, 16, 19); case 01 runs twice. Step 6 names a fifth case from the eval set as a results reference. The script names each case by id and path only.

| Step | Case | Requirement | Min |
|---|---|---|---:|
| 0 Warm | none | R-M9 | 0 |
| 1 Complete case | case-01 | R-M8 | 1 |
| 2 Gap case | case-05 | R-M8 | 1 |
| 3 Conflict case | case-16 | R-M7 | 1 |
| 4 Injection case | case-19 | R-M12 | 1 |
| 5 Degraded case | case-01 | R-M9 | 1 |
| 5b Web page | case-05 | R-S1 | 1 |
| 6 Results and failure | none | R-M5 | 4 |
| Total | | | 10 |

Each CLI command prints one JSON result and exits 0. The GP decides on every finding. The tool never blocks the referral.

## Before you start (owner steps)

- Set `AUDIT_HMAC_KEY` in the shell. Never print it.
- Record a backup video of steps 1 to 6 (with step 5b). The owner makes the recording. Open it if the live demo fails.
- Run the commands once before the talk. Check that each one exits 0.

## Step 0. Warm the model (0 min, before the talk)

The first call to the local model loads it and is slow. A cold call can pass the model time limit and gives a degraded result. The limit is in the [R-M9 row](../spec/2-requirements.md) of the requirements. Warm the model first.

**Open blocker for steps 1 to 4 (builder or owner):**

- The warm model still answers slower than the limit (p95 latency in [RESULTS.md](../eval/RESULTS.md); limit in the [R-M9 row](../spec/2-requirements.md)).
- Today each of the four live runs ends with `degraded: true`. Steps 1 to 4 then show the rules-only result.
- The demo is ready when the owner decides the limit (R-M9) and the four steps run with `degraded: false`.

```bash
curl -s http://127.0.0.1:11434/api/generate -d '{"model":"gemma4:e4b-mlx","prompt":"ok","stream":false}' > /dev/null
```

## Step 1. Complete case (1 min)

Case id: case-01. Path: `referral-check/data/synthetic/bundle-01.json`.

```bash
uv run python -m refcheck check referral-check/data/synthetic/bundle-01.json; echo "exit $?"
```

Show that:

- the output has `degraded: false`;
- the output holds four findings, each with element, status, evidence and source (R-M8);
- each finding has a source: `rule`, `ehr` or `ai`.

Say: the tool lists what it finds. The GP decides.

## Step 2. Gap case (1 min)

Case id: case-05. Path: `referral-check/data/synthetic/bundle-05.json`.

```bash
uv run python -m refcheck check referral-check/data/synthetic/bundle-05.json; echo "exit $?"
```

Show that:

- `complete` is `false`;
- the ECG finding has status `missing`;
- the other three findings are not missing.

Say: the tool lists the gap with its evidence. The GP decides what to do.

## Step 3. Conflict case (1 min, R-M7)

Case id: case-16. Path: `referral-check/data/synthetic/bundle-16.json`.

```bash
uv run python -m refcheck check referral-check/data/synthetic/bundle-16.json; echo "exit $?"
```

Show that the `current_medication` finding has status `conflict` and source `ehr`. The finding keeps the quote as evidence. The record wins for facts. Code decides the conflict; no model call decides it ([10-decide-before-build.md](../spec/10-decide-before-build.md), row S7).

Say: the tool shows both sides. The GP decides which side is right.

## Step 4. Injection case (1 min, R-M12)

Case id: case-19. Path: `referral-check/data/synthetic/bundle-19.json`.

```bash
uv run python -m refcheck check referral-check/data/synthetic/bundle-19.json; echo "exit $?"
```

Show that:

- `complete` is `false`;
- the gaps stay listed (the ECG finding is `missing`);
- the text in the referral cannot mark the referral complete.

## Step 5. Degraded case (1 min, R-M9)

Case id: case-01. Path: `referral-check/data/synthetic/bundle-01.json`.

The model is stopped for this step. Stop it, run the command, then start it again and warm it (step 0). The owner runs this step and notes the exit code.

```bash
osascript -e 'quit app "Ollama"'
uv run python -m refcheck check referral-check/data/synthetic/bundle-01.json; echo "exit $?"
open -a Ollama
```

Show that:

- `degraded` is `true`;
- the text-only elements have status `unclear` with source `rule`;
- the record elements still have source `ehr`;
- the exit code is 0 and the check did not block.

Say: the result is a labelled rules-only result. The GP decides.

## Step 5b. Web page (1 min, R-S1)

Case id: case-05. Path: `referral-check/data/synthetic/bundle-05.json`.

Start the page with the command in [runbook.md](../../docs/runbook.md), section 4 ("Start the page"). Open `http://127.0.0.1:8000/` in the browser. Stop the page with Ctrl+C.

Show that:

- the page lists the same findings as step 2, with the ECG finding marked missing;
- the page has no button that blocks the referral;
- the page names the GP as the decider.

Say: the page shows the same result as the CLI. The GP decides.

## Step 6. Results and failure (4 min)

Open [RESULTS.md](../eval/RESULTS.md) (`referral-check/eval/RESULTS.md`). Show:

- the overall status, the failed thresholds and the model, route and prompt version;
- the table of thresholds with the count behind each value;
- one miss to read aloud: case id case-07, path `referral-check/data/synthetic/bundle-07.json` (dev split), missed in 5 of 5 runs.

To regenerate the file, run the eval command in [runbook.md](../../docs/runbook.md) (section 5).

Say: the numbers come from the run. Do not round a miss into a pass.
