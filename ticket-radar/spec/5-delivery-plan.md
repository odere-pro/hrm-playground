# 5. Delivery plan

**Bottom line:** build the radar with no model first (C1 to C10). Then add the model (C11 to C13), measure (D1 to D5) and prepare the talk (P1 to P3). Each slice is one requirement, at most 300 changed lines and one review by the owner. Most code comes from the rehearsal backup, with its known faults fixed.

## Why this order

1. **No model first.** The keyword path is the fallback and the eval baseline. Built first, it gives a demo at C10, and each later fault has a safe result.
2. **Contract and audit early.** Each later slice then writes to a fixed output and a fixed trace.
3. **Labels before the model run.** The owner cannot adapt a label to an answer that nobody has seen.

## Milestones

| Milestone | After | Proof |
|---|---|---|
| A: works with no model | C10 | `RADAR_MODEL_OFF=1` replay raises, confirms and audits an alert |
| B: works with the model | C13 | The brief example gives 2 groups. Each row of "Failure paths" has a test |
| C: measured | D5 | `eval/RESULTS.md` with the model, the baseline and one failure with its fix |
| D: ready to talk | P3 | `make demo-check` passes offline. The deck and a recorded demo exist |

## Code lane

"Port" names the file in `~/Git/cgm-rehearsal-backup/radar/ticket-radar/src/radar/`. "Fix" is what that file does wrong or does not do. Each outcome test runs `python -m radar replay` and uses only what exists after that slice.

| Slice | Req | Port | Fix or add | Outcome test |
|---|---|---|---|---|
| C1 Contract | T-M9 | – | Times with an offset (S23). Remove `component_hint`. Add `total` and `raised_at` (S7). Update the fixtures | A time with no offset is refused |
| C2 Input | T-M1 | `ingest/loaders.py` | Skip and count a repeated ticket ID. Sort by time. Exit 2. Remove `not_built` | Bad, repeated and unsorted lines give the same tickets and the right counts |
| C3 Audit | T-M10 | `alert/audit.py` | Write before the output. A failed write gives exit 4 (S21). Set `stage: build` in `regulations.yaml` | An audit path that is a folder gives exit 4 and no result |
| C4 Scrub | T-M2 | `scrub/scrub.py` | Clean step before the mask (S18) | Each planted value, in each form, is masked. No value is in the output or the audit file |
| C5 Normalise | T-M3 | `normalise/normalise.py` | Unicode forms move to C4 | Greeting, case and sign-off do not change the text |
| C6 Keyword key | T-M11 | `detect/keywords.py` | A key for each ticket, always. `RADAR_MODEL_OFF` | With the model off, each ticket has a `kw:` key and the fake model gets no call |
| C7 Group | T-M5 | `group/grouping.py` | Count the tickets under `none` (S3) | A ticket after 72 h is counted and not grouped |
| C8 Burst | T-M6 | `detect/burst.py` | Alpha 0.001. Baseline over the covered hours, also for 0 hours. S22 | At 0.25 per hour, 5 incident tickets give a burst and 4 do not. A table test holds the Poisson values |
| C9 Alert | T-M9 | `alert/build.py`, `alert/view.py` | Fields of the 2 h window (S7) | 14 tickets of one incident give 1 alert with `count` 5 and `total` 14 |
| C10 Confirm | T-M8 | `alert/confirm.py` | `--user`, exit 2, an audit line per decision (S10). Add `test_architecture.py` | No confirm, no page. The audit file names the user ID |
| C11 Signature | T-M4 | `signature/classify.py` | `signature@v2` (S24). Cache key and content (S20). Prompt digest test | The 3 brief tickets give 2 groups. No planted value is in the text that the fake model gets |
| C12 Model faults | T-M11 | – | S17, S19, refusal and empty text. New fakes: every second call fails, and a call counter | Each second call fails, and the incident still alerts. 40 tickets with a dead model make 3 calls |
| C13 Injection | T-M7 | `signature/test_injection.py` | A fake model that obeys the injected text | Only the signature of that ticket changes |

## Data and eval lane

D1 and D2 can start after C1. They edit `data/` and `eval/` only, so they can run beside the code lane.

| Slice | Req | Who | Build | Done when |
|---|---|---|---|---|
| D1 Streams | T-M12 | Agent, owner reads the incidents | Seeded generator, 20 streams, `incidents.yaml` | The same seed gives the same bytes. `make pii-scan` passes |
| D2 Labels | T-M12 | **Owner** | 25 cases, then `make eval-freeze` | `make label-check` passes. No model has run on them |
| D3 Eval task | T-M12 | Agent | Port `eval_task.py`: task, baseline, scorer, stream cases. Defaults in the `Makefile` | `make eval APP=ticket-radar` runs with no other argument. A fake model that finds nothing gives FAIL |
| D4 First run | T-M12 | Agent runs, owner reads the misses | Real local model, warm-up | `RESULTS.md` is committed as it is |
| D5 One fix | T-M12 | Owner picks the miss | One fix, one more run, `make mutate` on `detect/` and `group/` | Both runs are in the results. Mutation score ≥ 80%. `[tool.mutmut]` in `ticket-radar/pyproject.toml` names the 2 folders |

D3 needs C11 and the owner's new thresholds (S16).

## Talk lane

| Slice | Build | Done when |
|---|---|---|
| P1 Numbers | Update architecture, NFRs, evidence and the regulation answers with the numbers of D5 | `make regcheck REG=all APP=ticket-radar` has 0 FAIL |
| P2 Slides | 10 slides from [7-presentation](7-presentation.md) | Each number has a file as its source |
| P3 Demo | `make demo` and `make demo-check` (the same commands with a fake model). Record a backup | The demo runs in 10 min or less, two times in a row |

## Steps for each slice

1. Read the slice row, its requirement and its decisions (S…).
2. Copy or write the outcome test. Run it and see it fail.
3. Port the file and fix the faults of its row. Use the skill `port-step`, or `build-step` when "Port" is empty.
4. Run `make gates APP=ticket-radar`.
5. Break the code one time and see the test fail. Restore the code.
6. Run `make slice-check BASE=<commit before the slice>`.
7. Stop. The owner reads the diff and asks for the commit.

If a gate fails 3 times, stop. Write the blocker in `TODO.md` and take the next slice that does not need it.

## Build rules

1. Put PII-shaped test strings only in `tests/fixtures/` and `data/synthetic/`.
2. Do not add a package. The shared base has all parts.
3. Do not copy results, labels or `out/` files from the rehearsal.
4. Do not upgrade `agentic-dev-kit` during the build. Version 0.4.0 has no `devkit_worklog`, and `make verify` and `make approve` need it.
5. Run C1 to C13 one after the other, in one session. Each one needs the slice before it. Only D1 and D2 run in parallel.

## Cut order

If a block does not work, cut in this order: HL7 signal → model ladder → slow-burn → embeddings hints. All four are Should items, and no slice above needs them. **Never cut:** eval, one failure, fallback, scrubber.
