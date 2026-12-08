# Spec 09: Slides and backup

**Bottom line:** the agent writes 12 slides and a demo script. Each slide names the file that holds its numbers. A script runs the demo commands and checks that each one exits 0. The owner records the backup video.

| Field | Value |
|---|---|
| Number | 09 |
| Goal | The presentation (30 min) and the demo, ready for the interview |
| Input | `referral-check/docs/08-guardrails.md` (output of spec 08). The slides also read `06-evidence.md`, `07-architecture.md` and `RESULTS.md` for their numbers |
| Output | `referral-check/docs/09-slides.md`, `referral-check/docs/09-demo.md`, `scripts/demo_check.sh` with `make demo-check`, the owner's backup recording |
| Time box | 20 min (expected). Source of the block size: `referral-check/spec/5-delivery-plan.md` |
| Next spec reads | `referral-check/docs/09-slides.md` |

## The 12 slides

Source of the structure: `referral-check/spec/7-presentation.md`. The brief sets the 5 parts and their times: 3, 10, 7, 4 and 6 min, 30 min in all (source: `spec/00-brief/5-five-parts.md`).

| Slide | Part | Min | Topic | Numbers come from |
|---:|---|---:|---|---|
| 1 | 1 Framing | 3 | Intended purpose, riskiest assumption | `03-frame.md` |
| 2 | 2 Prototype and eval | 10 | Prototype and demo | `09-demo.md` |
| 3 | 2 | | Results: model against the rules-only baseline | `RESULTS.md` |
| 4 | 2 | | One failure: case, cause step, before and after | `06-evidence.md` |
| 5 | 2 | | Degraded fallback | `09-demo.md` |
| 6 | 2 | | All data is synthetic | `04-data-and-labels.md` |
| 7 | 3 Architecture | 7 | Architecture and ADR 0001 | `07-architecture.md` |
| 8 | 3 | | NFRs and changed assumptions | `07-architecture.md` |
| 9 | 3 | | Regulations from `make regcheck` | `07-regulations.md` |
| 10 | 4 How I built it | 4 | Work log, what I did not delegate, cuts | `docs/ai-work-log.md` (spec 10 renders it; use the rows so far) |
| 11 | 5 Practices | 6 | Guardrails with baselines | `08-guardrails.md` |
| 12 | 5 | | Team: Jesper, Fatima, Oskar, Li | `08-guardrails.md` |

The failure slide stands next to the results slide. The brief asks to show at least one failure.

## The demo

Source: `referral-check/spec/7-presentation.md`, "Demo script". It runs inside the 10 min of Part 2.

| Step | Min | Case type | What it shows |
|---:|---:|---|---|
| 1 | 2 | Brief's example | Missing medication and an unclear question, each with evidence |
| 2 | 2 | "Usual statin" or a conflict | The limit of the tool |
| 3 | 1 | Injection | The gaps are still listed |
| 4 | 1 | AI off | A labelled rules-only result. Sending is never blocked |
| 5 | 4 | Results, failure, fix | The numbers of slides 3 and 4 |

Warm the local model before the talk. A cold call can pass the time limit and give a degraded result (source: `referral-check/docs/adr/0003-model-time-limit-10s.md`).

## Prompt to paste

```text
Read AGENTS.md, referral-check/docs/08-guardrails.md,
referral-check/spec/06-evidence.md, referral-check/docs/07-architecture.md
and eval/RESULTS.md. Never read any .env file.

1. Extend scripts/spec_lint.py test first: mode --slides checks that each
   "## Slide N" section holds a line "Source:" with paths that exist or
   the word expected, and that the file holds 12 slides. Red, then green.
2. Write referral-check/docs/09-demo.md: the 5 steps, each with the exact
   command, the expected exit code and the case id. Pick the case ids
   from eval/cases.yaml. State the warm-call command.
3. Write scripts/demo_check.sh test first (a test that runs it on a fake
   model) and make demo-check. It runs the demo commands that need a model
   and checks: exit 0 and degraded false. It never prints a key.
4. Write referral-check/docs/09-slides.md: 12 slides in the table of the
   spec 09 file. Each slide: title, 3 bullets at most, one line "Source:",
   speaker notes of 4 sentences at most. Each sentence is 25 words or
   less. Slide 4 shows the failure from spec/06-evidence.md with before
   and after. Show each failed number. Do not round a fail into a pass.
5. Run the gate. Paste the tails. Add one work-log row. Do not commit.
```

## Owner steps

1. Warm the model. Run the demo steps once by hand.
2. Record the demo (steps 1 to 5). Save it outside git, for example in `~/Movies`. Keep screenshots of each result as a second backup.
3. Make the file for the interview: ask Claude to convert `09-slides.md` with the `pptx` skill, or export a PDF. The brief accepts PowerPoint, PDF or a link.

## Gate

```bash
uv run python scripts/spec_lint.py --slides referral-check/docs/09-slides.md; echo "exit $?"
grep -c '^## Slide' referral-check/docs/09-slides.md
make demo-check; echo "exit $?"
make check; echo "exit $?"
```

## Done when

- Each command exits 0. The `grep` prints 12.
- The speaker notes of Parts 1 to 5 add up to 30 min: 3, 10, 7, 4 and 6.
- Each slide has a `Source:` line. A number that no file holds is marked `expected`.
- Slide 3 shows the baseline and the model side by side. Slide 4 shows at least one failure.
- The owner has the recording and the screenshots on the laptop.

## Log step

```bash
make worklog-add APP=referral-check REF=S09 TASK="Slides and demo" \
  TOOL="Claude Code (Sonnet), pptx skill" ASKED="12 slides, demo script, demo check" \
  GOT="09-slides.md, 09-demo.md, demo-check" DECISION="kept|changed: <note>" \
  WHY="<reason>" MIN=<measured minutes> NOT_DELEGATED="recording, what to say aloud"
```
