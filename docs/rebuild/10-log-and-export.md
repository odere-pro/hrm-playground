# Spec 10: Log and export

**Bottom line:** render the AI work log from the rows that each spec added. Report one honest hours total: preparation plus the timed build. Build the zip, prove that it holds no `.docx` file, no `.env` file and no personal data, and write the commit script for the owner.

| Field | Value |
|---|---|
| Number | 10 |
| Goal | The delivery package of the brief: presentation, work log, repo with eval set and results, hours |
| Input | `referral-check/docs/09-slides.md` (output of spec 09) and all work-log rows |
| Output | `referral-check/docs/ai-work-log.md`, `referral-check/docs/hours.md`, `out/<app>.zip`, `out/commit.sh` |
| Time box | 10 min (expected). This is the buffer of the 180-min box (source: `referral-check/spec/5-delivery-plan.md`, block "Log + buffer") |
| Next spec reads | None. The pack ends here. Fill in the retrospective table |

## What the brief asks for

Source: `spec/00-brief/6-deliverables.md`.

- The presentation, with the architecture sketch and the ADR.
- The AI work log, in the brief's template or your own format.
- Access to the prototype and the eval: repository or zip, with the eval set and results.
- About how many hours you spent.
- Before you send a zip: no API key and no real data in it.

## The hours: one honest total

The first build reported one total: preparation plus the timed build (source: `docs/hours.md`). Do the same.

| Part | How it is measured |
|---|---|
| Preparation | Specs 01, 02 and Part A of 03. `make worklog-prep` reads the timestamps of the Claude Code session logs and leaves out breaks over 20 min. The owner checks the number, then stores it with `RECORD=1` |
| Build | Active minutes from `make worklog-start` (spec 03) on |
| Total | Preparation plus build. The work-log page prints all three lines |

Rules:

- Code measures the numbers. Nobody types them.
- Minutes in the rows are task effort. They are not clock time, and they are not part of the total.
- State the box: 180 min. State what the build line is. If the total is above 180 min, say so on the slide.
- In the first build the build clock showed 0 min, because `make worklog-start` never ran (source: `docs/hours.md`). Check `make worklog-status` now.

## The commit script

Commits are signed. The signing agent can lock. The agent never commits. It writes `out/commit.sh`. The owner runs it.

Commit message rules (source: `~/.claude/rules/common/git-workflow.md`): a subject of 72 characters or less, in imperative form. A body of 10 lines or less. No AI attribution line. Use `<type>: <description>` with a type from feat, fix, refactor, docs, test, chore, perf, ci.

## Prompt to paste

```text
Read AGENTS.md, referral-check/docs/09-slides.md and every row of the
work log. Never read any .env file. Never print a key.

1. Run make worklog-status APP=referral-check. If the build clock shows 0
   minutes, stop and tell the owner to run make worklog-start. Do not
   invent minutes.
2. Run make worklog-reflect with HELPED, MISLED and NEXT text from the rows
   that hold AI_WRONG. Ask the owner to confirm the three texts first.
3. Run make worklog APP=referral-check. It writes
   referral-check/docs/ai-work-log.md in the brief's template. If the
   work-log plugin is not installed, write the file by hand with the
   columns: step, what I tried, tool, what I asked, what I got, what I
   kept or changed and why, time. Add the sections "Where AI was wrong",
   "What I did not let AI do", "Reflection" and "Hours".
4. Write referral-check/docs/hours.md: preparation, build, total, from the
   commands. Add the table "Expected against measured" with one row per
   spec 01 to 10: the expected minutes of the pack and the measured
   minutes of the rows.
5. Run make check, make pii-scan and make secrets. Then run
   make export APP=referral-check. List the zip content with unzip -l.
   Count the lines that match .docx or .env. The count must be 0.
6. Write out/commit.sh: git add of the tracked files, one commit with a
   subject of 72 characters or less and a body of 10 lines or less.
   No AI attribution. No push. No remote.
7. Add the S10 work-log row (see the spec), then run make worklog again.
8. Run the gate. Paste the tails.
```

## Gate

```bash
make worklog-status APP=referral-check
make check; echo "exit $?"
make pii-scan; echo "exit $?"
make secrets; echo "exit $?"
make export APP=referral-check; echo "exit $?"
unzip -l out/*.zip | grep -ciE '\.docx|\.env|id_rsa|\.pem'
git remote -v
```

The `grep` count must print 0. The `grep` command exits 1 when it counts 0, so read the number, not the exit code.

## Done when

- Each command exits 0 (the `grep` line prints 0).
- `ai-work-log.md` has one row per spec step at least, a "Where AI was wrong" section and a "What I did not let AI do" section.
- `hours.md` shows preparation, build and total, each from a command.
- `git remote -v` prints nothing.
- `out/commit.sh` exists, and the agent did not run it.
- The owner runs `out/commit.sh` after the final `make check`.
- The retrospective table "Expected against measured" in `docs/rebuild/retrospective.md` holds the measured minutes.

## Log step

```bash
make worklog-add APP=referral-check REF=S10 TASK="Log and export" \
  TOOL="Claude Code (Sonnet)" ASKED="render log, hours, export, commit script" \
  GOT="ai-work-log.md, hours.md, zip, commit.sh" DECISION="kept|changed: <note>" \
  WHY="<reason>" MIN=<measured minutes> NOT_DELEGATED="the commit, the reflection text"
```

The prompt adds this row before the last render, so that the log holds its own last row.
