# Preparation score (2026-12-02, after step 1.6)

**Bottom line:** the preparation went from about 7.5 to about 8.6 of 10. Four areas are at 10. Most other areas now wait on the owner: the drill, the decide pages, the prep minutes, the quiz, the cuts and the behaviour evals. Presentation and delivery are not scored. Update 2026-12-06: the marketplace is public, and the brief checks and presentation plans match this state.

## Score per area

| Area | Step 1.5 | Now | Ceiling before the clock | Evidence | What is left, and who does it |
|---|---:|---:|---:|---|---|
| Framing (Part 1) | 9 | 9 | 10 | Choice rule applied with full-rehearsal numbers in `docs/rehearsal.md` | Owner: interview date in `spec/04-open-questions.md` |
| Prototype readiness (Part 2) | 6 | 8 | 9 | All 24 Musts built in throwaway copies; seams (`Deps`, `cli.main(argv, deps)`), test kits and fixtures from the rehearsal gaps; spec contradictions fixed | Owner: the Decision column in `referral-check/spec/10-decide-before-build.md` |
| Eval readiness (Part 2) | 7 | 8 | 9 | Real local-model eval ran end to end in both rehearsals; sample runs write `RESULTS.sample.md`; kappa; `Count` checks its range; `make verify` reads each threshold | Synthetic bundles for the eval cases (`data/synthetic/` is empty); the labels stay the owner's |
| Architecture, ADR, NFRs (Part 3) | 9 | **10** | 10 | Measured tokens, cost and latency in both `6-product.md`; prices with sources in `models.yaml`; `make cost`; the p95 miss (2.01 s against 2 s) is reported, not hidden | None |
| AI work log (Part 4) | 7 | 8 | 9 | 13 rows: 7 where AI was wrong, 3 not delegated; no invented minutes | Owner: confirm prep minutes (activity pings give 77, session logs 156); reflection after the build |
| Time box and hours | 7 | 9 | 10 | Seconds per Must for all 24 Musts; both delivery plans checked; `docs/drill.md` ready | Owner: the 15-minute drill |
| Part 5 practices | 9 | **10** | 10 | Baselines measured in `spec/01-shared/6-guardrails.md`; mutation 94.1%; the house process caught its own gap (`asyncio.sleep` passed the lint; now TL-01) | None |
| Shared base and gates | 9 | **10** | 10 | One copy of the PII code; export zip passes `make check` in a clean folder; markdownlint runs; regcheck reads only paths below the root | None |
| Agent harness | 7 | 8 | 10 | Plugins installed; `make test-claude` proves the plugin hook blocks a PII prompt; harness tests check the plugin wiring | Postponed: behaviour evals (`TODO.md`); the CLI is now signed in |
| Code ownership | 3 | 6 | 10 | `docs/tour.md` (14 stops, 30 min), `docs/quiz.md` (30 questions, each proven by a passing test), `docs/cuts.md` (22 rows) | Owner: take the quiz; approve or reject each cut |
| Marketplace | 8 | **10** for code, 9 overall | 10 | 4 plugins, 172 tests, 93% coverage, mutation 94.1%, tags `<plugin>--v0.1.0`, rehearsal bugs fixed test first; public on GitHub as `regkit-claude-marketplace`, with no case names | Postponed: plugin evals; public install check (`TODO.md` items 1 and 4); no plugin icon |

## What the step found and fixed

| Finding | Found by | Fix |
|---|---|---|
| Regcheck read no code under a `tmp` path, so content checks passed blind | Dress rehearsal | Relative paths in 5 places, each with a test |
| The masker missed Stockholm phone numbers | Dress rehearsal | New pattern with tests; mutation score kept |
| A comment or docstring satisfied 8 presence checks | Fix review | Checks read code tokens only |
| Regcheck was red from the first Must at `stage: build` | Dress rehearsal | `built_by` skips a rule until its Must has a test |
| `make verify` showed `traced` for an eval with NO DATA | Dress rehearsal | Status per threshold from `RESULTS.md` |
| `asyncio.sleep` in a test passed the lint | Code tour | TL-01 flags it; the test uses an event |
| `markdownlint` was reported missing, then found 6 real issues | Doctor fix | Probe by version; issues fixed |

## Next moves, by score gain

1. **Take the quiz and decide the cuts** (ownership +4). Use `docs/tour.md` first.
2. **Fill the referral-check decide page** (prototype +1).
3. **Run the drill** (time box +1).
4. **Confirm the prep minutes** before `make worklog-start` (work log +1).
5. **Run the postponed behaviour evals** (harness +2, marketplace +1). The steps are in `TODO.md`.
6. **Write synthetic bundles for the eval cases** (eval +1). This is Claude's work; it needs the decided checklist first.
