# Rebuild pack: how to run it

**Bottom line:** run specs 01 to 10 in order, each in a fresh Claude Code session in the new repo. Paste the prompt of the spec. Run its gate. Stop when the gate exits 0 and the "done when" list is true. Then go to the next spec.

The pack rebuilds `referral-check` from the brief (a Word file, DOCX) in a new local repo. It uses the plugins of `agentic-dev-kit`. The pack holds no code. The kit holds no copy of the pack.

Read [00-outline.md](00-outline.md) first. It shows the story in one table.

## What you need

| Item | Use |
|---|---|
| Claude Code, with the plugin command `claude plugin` | All specs |
| `uv` and Python 3.12 | Setup and tests |
| `gitleaks` | `make secrets` |
| Ollama with the model `gemma4:e4b-mlx` | The model calls of specs 05, 06 and 09 |
| The brief DOCX | Spec 02 |
| The kit at `/Users/aleksandrderechei/Git/agentic-dev-kit` | Spec 01 |
| The old repo at `/Users/aleksandrderechei/Git/cgm-case-study` (read-only reference) | Values and table shapes. The agent copies no code from it |
| `~/Git/.env` with `ROUTER_API_KEY` | Only for the optional model comparison in spec 06 |

Never open `.env`. Never print a key. The repo links to `~/Git/.env`, and the gate checks the link only.

## Variables

| Name | Value | Used in |
|---|---|---|
| `DOCX` | Full path of the brief DOCX. Keep the file outside git | Spec 02 |
| Repo name | `lab-referral-check` (default) | Spec 01 |
| App folder | `referral-check` | All specs |

## Run order

| Spec | File | Takes | Gives | Time box (expected) | Owner-only steps |
|---|---|---|---|---|---|
| 01 | [01-repo-and-kit.md](01-repo-and-kit.md) | Repo name | Repo, kit, gate | 20 min, prep | Create the repo. Install the plugins |
| 02 | [02-brief-to-requirements.md](02-brief-to-requirements.md) | `DOCX` | Requirements with IDs | 25 min, prep | Set `DOCX` |
| 03 | [03-frame.md](03-frame.md) | `02-requirements.md` | Frame, decisions, regulations | 15 min prep + 10 min | Fill 17 decisions. Approve thresholds. Start the clock |
| 04 | [04-data-and-labels.md](04-data-and-labels.md) | `03-frame.md` | 20 cases, frozen test split | 35 min | Check each label. Freeze |
| 05 | [05-core.md](05-core.md) | `04-data-and-labels.md` | The check, R-M1 to R-M10 | 40 min | Warm the model |
| 06 | [06-eval-and-fix.md](06-eval-and-fix.md) | `05-core-trace.md` | Two eval runs, one fix | 25 min | Choose to run other models (optional) |
| 07 | [07-architecture.md](07-architecture.md) | `06-evidence.md` | Architecture, ADR, regulations | 20 min | Decide the ADR. Confirm the integration assumptions |
| 08 | [08-guardrails-and-team.md](08-guardrails-and-team.md) | `07-architecture.md` | Part 5 with baselines | 10 min | Read the team advice |
| 09 | [09-slides-and-backup.md](09-slides-and-backup.md) | `08-guardrails.md` | Slides, demo script | 20 min | Record the demo. Make the PPTX or PDF |
| 10 | [10-log-and-export.md](10-log-and-export.md) | `09-slides.md` | Log, hours, zip | 10 min | Run `out/commit.sh` |

The timed part is specs 03 to 10: 170 min plus a 10-min buffer, 180 min in all. Specs 01, 02 and Part A of 03 are preparation. Report them apart, as one honest total (spec 10). All times are expected, not measured.

## How to run one spec

1. Open a new Claude Code session in the new repo. State lives in files. The session needs no memory of the earlier specs.
2. Do the owner steps that come before the prompt.
3. Copy the text of the block "Prompt to paste". Replace `$DOCX` or angle-bracket values. Paste it.
4. Read the agent output. Do not accept "passed" without the pasted command and its last lines.
5. Run the gate commands of the spec yourself. Check each line of "Done when".
6. Run the "Log step" with the real minutes. Check that the row is in the work log.
7. Go to the next spec. Commit only at the end (spec 10), or earlier when you decide it.

## When a gate fails

- Allow at most 2 fix rounds for one failure. After that, write the failure in the work log and go on. The first build lost many rounds in loops (source: [retrospective](retrospective.md)).
- Never lower a threshold to get a pass. The owner owns `eval/thresholds.yaml`.
- A failed eval threshold is an honest result. Write it in the evidence file (decision S22).
- If a stop point fails, apply the cut order of the outline.

## Rules that hold in every spec

- Synthetic or public data only. Never real patient data.
- Every model call goes through the gateway. Code decides. The model only reads language.
- No content in logs, traces or audit lines.
- Local git only. No push. No remote. No AI attribution line in a commit.
- Write documents in Simplified Technical English (STE): bottom line first, sentences of 25 words or less, active voice. Give exact numbers with a source file. Mark a number that no tool measured as `expected`.
- The gate command of each spec must exit 0 before the next spec starts.

## Models for the work

The kit plan gives each role a model (source: plan Part B). Sonnet builds and writes. Opus writes the design card and decides. Haiku only collects facts.

This pack uses Sonnet for all specs. It suggests Opus for the ADR in spec 07. The choice is the owner's.

## Word list

| Term | Meaning |
|---|---|
| ADR | Architecture decision record: context, options, decision, consequences |
| EHR | Electronic health record: the doctor's patient system |
| FHIR, HL7 | Standards to exchange health data |
| GP | General practitioner: the doctor who writes the referral |
| NFR | Non-functional requirement: speed, security, cost, availability |
| PDL | Patientdatalagen: the Swedish patient data act |
| QA/RA | Quality and regulatory affairs: the people who confirm regulation questions |
| Gate | The command that must exit 0 before work goes on |
| `degraded` | The check ran without the model. The result says so |
