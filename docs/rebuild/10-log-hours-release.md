# Stage 10: Log, hours, release

**Bottom line:** one pod renders the AI work log from the rows that each pod added. It writes one honest hours total and the measured timetable. It checks the public repo once more, tags `v1.0.0` and merges the last PR.

| Field | Value |
|---|---|
| Goal | The delivery of the brief: presentation, work log, repo with eval set and results, hours |
| Input | `docs/slides.md`, all work-log rows, `docs/timetable.md`, `PROGRESS.md` |
| Output | `docs/ai-work-log.md`, `docs/hours.md`, the measured `docs/timetable.md`, tag `v1.0.0` |
| Pods | 1 |
| Box | 15 min (expected) |
| Next stage reads | Stage 11, by the owner |

## Cards

| Card | Kind | Files |
|---|---|---|
| S10-log | doc | `docs/ai-work-log.md`, `docs/hours.md`, `docs/timetable.md` |
| S10-release | doc | `CHANGELOG.md` (deps: S10-log) |

## The hours: one honest total

| Part | How it is measured |
|---|---|
| Preparation | Stages 1 to 5, from the time logger rows in `docs/timetable.md` |
| Build | Active minutes from `make worklog-start` (start of stage 6) on |
| Total | Preparation plus build |

- Code measures the numbers. Nobody types them.
- Minutes in the work-log rows are card effort. Parallel pods overlap, so the sum of rows is more than the clock. The total uses the clock.
- State the box: 180 min. If the build line is above 180 min, say so on slide 10.
- In the first build the build clock showed 0 min, because `make worklog-start` never ran. The workflow runs it in code at the start of stage 6.

## What the cards do

1. **S10-log.** Run `make worklog-status`. If the build clock shows 0 min, report it in the card summary and go on. Do not invent minutes.
   - Run `make worklog`. `ai-work-log.md` holds one row per card at least.
   - It has the sections "Where AI was wrong", "What I did not let AI do", "Reflection" and "Hours".
   - The reflection text comes from the rows that hold `AI_WRONG`. Mark it `[AI draft]` for the owner to read.
2. **S10-log.** Fill the Measured column of `docs/timetable.md` from the logger. Add the table "Expected against measured" in `docs/hours.md`.
3. **S10-release.** Run the public-repo checks of [github.md](github.md). Write `CHANGELOG.md` for `v1.0.0`: one line per stage with its PR numbers. After the merge, tag `v1.0.0` (signed) and push the tag.

## Acceptance commands

```bash
make worklog-status
make check
make pii-scan
make secrets
git ls-files | grep -ciE '\.docx$|(^|/)\.env$|id_rsa|\.pem$'
gh pr list --state merged --limit 200 --json number | grep -c number
```

## Done when

- Each command exits 0. The `git ls-files` count prints 0.
- `docs/hours.md` shows preparation, build and total, each from a command.
- `docs/timetable.md` has a measured value for each stage 1 to 10.
- `git tag -v v1.0.0` shows a good signature.
- `PROGRESS.md` shows no open card. Each blocked card is listed in `BLOCKED.md` with its reason.
