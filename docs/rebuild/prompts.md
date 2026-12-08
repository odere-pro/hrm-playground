# Stage prompts

**Bottom line:** one prompt for each stage, in run order. A developer can type each prompt into Claude Code by hand. `workflow/cleanroom.js` sends the same text in the same order, then runs the acceptance commands of the stage. Thus the manual run and the automated run do the same work.

`<PACK>` is the input pack folder, `~/Git/cleanroom-inputs/referral-gap-check`. The runner puts the path in. The stage specs are in `<PACK>/stages/`.

## Rules for every prompt

Send these lines before each stage prompt.

> Work in `~/Git/referral-gap-check`. Read only this repo, the input pack `<PACK>` and the kit plugins. Do not read `cgm-case-study`. Do not read `.env`. Do not ask me a question: if the pack has no value, write `[Assumption]`, use the default of the stage spec and go on. Follow the stage spec: its cards, its acceptance commands and its "Done when" list. Use the `team-build` role agents for the cards. Cards that share no file can run at the same time. Build code cards test first. One card is one branch and one commit (one PR from stage 5). Write docs in STE. Add no AI attribution line. At the end, give the exit code of each acceptance command.

## Stage 1

> Do stage 1. Read `<PACK>/stages/01-brief-to-requirements.md` and the brief in `<PACK>/brief/`. Build the cards S1-lint, S1-text and S1-req. Write each demand of the brief as one requirement with an ID, a short quote and a check.

## Stage 2

> Do stage 2. Read `<PACK>/stages/02-compiled-spec.md`, `spec/01-requirements.md` and `<PACK>/decisions/`. Write the compiled spec with the 17 decisions, the Musts R-M1 to R-M12 and the extras with their cut tags.

## Stage 3

> Do stage 3. Read `<PACK>/stages/03-regulations-models-timetable.md`, `<PACK>/regulations/` and `<PACK>/models/`. Write the 3 doc cards: regulations, models and the timetable.

## Stage 4

> Do stage 4. Read `<PACK>/stages/04-repo-harness-ci.md` and `<PACK>/stages/github.md`. Build S4-repo first, then S4-time and S4-ci, then S4-protect. Keep `.claude/settings.json` from stage 0.

## Stage 5

> Do stage 5. Read `<PACK>/stages/05-team-design-test-plan.md`. Write the team setup, the plan with the cards of stages 6 to 10, the system design and the test plan. From now on every card is a PR.

## Stage 6

> Do stage 6. Read `<PACK>/stages/06-data-and-foundations.md`. Copy the data of `<PACK>/data/synthetic/` and `<PACK>/eval/` without a byte change. Build the foundation cards: config, gateway, audit and masking.

## Stage 7

> Do stage 7. Read `<PACK>/stages/07-core-checks.md` and `docs/plan.md`. Build R-M1 to R-M10 as one card each, test first, in the order of the plan.

## Stage 8

> Do stage 8. Read `<PACK>/stages/08-eval-and-fix.md`. Run the eval 2 times only: once before and once after one fix in code. Never edit the thresholds, the labels or the test hash.

## Stage 9

> Do stage 9. Read `<PACK>/stages/09-architecture-slides-demo.md`. Write the architecture, the guardrails, the 12 slides and the demo script from the measured results.

## Stage 10

> Do stage 10. Read `<PACK>/stages/10-log-hours-release.md`. Write the AI work log, the hours from the time logger and the measured timetable. Tag `v1.0.0`.

## Fix prompt

The runner sends this prompt when an acceptance command fails. It sends it 2 times at most. A developer who works by hand uses the same text.

> Stage N is not done. These acceptance commands failed: `<command: exit code: last lines>`. Find the cause and fix it. Do not change the thresholds, the labels or the test hash. Run the acceptance commands again and give each exit code.
