# Drill: time one requirement yourself (15 min)

**Bottom line:** build R-M1 of referral-check once, with a timer, on a branch you then delete. The agent numbers in [`rehearsal.md`](rehearsal.md) are a lower bound. Your minutes make the time-box story true.

R-M1 needs no undecided owner value: it loads a synthetic FHIR bundle into one `Referral` and refuses a bad one.

## Before you start

1. Close other heavy apps. Keep this page open.
2. Run `git status`. The tree must be clean.
3. Run `git switch -c drill/timing`.
4. Run `make time-mark NOTE="drill start"`.

## The loop (one action per step)

1. Read the R-M1 row in `referral-check/spec/2-requirements.md` and `referral-check/src/refcheck/fhir/AGENTS.md`. Run `make time-mark NOTE="drill read done"`.
2. Write one outcome test through `refcheck.wiring` with `refcheck.testkit.fake_deps`. Mark it `@pytest.mark.req("R-M1")`. Run `make test-fast ARGS="-k fhir"` and see it fail. Run `make time-mark NOTE="drill test red"`.
3. Write the code in `refcheck/fhir/`. Import from `fhir.resources.R4B`. Run `make time-mark NOTE="drill code done"`.
4. Run `make gates APP=referral-check`. If a gate is red, fix it and run the gates again. Run `make time-mark NOTE="drill gates green"`.
5. Run `make verify APP=referral-check`. R-M1 must show `traced`. Run `make time-mark NOTE="drill traced"`.

If 15 minutes pass, stop where you are and mark it: `make time-mark NOTE="drill stopped at <step>"`.

## After the drill

1. Run `tail -6 out/time-marks.txt` and note the minutes per step.
2. Run `git switch main`, then `git branch -D drill/timing`. The drill code is not kept: you build R-M1 again inside the 3 hours.
3. Tell Claude your minutes. Claude writes them in [`rehearsal.md`](rehearsal.md) and applies the choice rule again.

## What you learn

- Your real minutes per Must, against 74 agent seconds.
- Which gate turns red for you, and why.
- Whether you can explain each line you kept. If not, that line goes in the quiz.
