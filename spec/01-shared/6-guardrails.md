# 6. Guardrails for AI-assisted development (Part 5)

**[Design]** Principle: **AI is a fast junior pair. The human who opens the pull request owns every line.** Make the safe path the easy path, and measure it.

| Area | Rule | Why | Evidence in this repo |
|---|---|---|---|
| Ownership | Author can explain every line. A reviewer may ask "walk me through this". | AI code is still your code | [`reviewer` agent](../../.claude/agents/reviewer.md) gives a second read; the human still owns the merge |
| PR size | Keep each PR small enough to review. Split it or agree first. The team sets the number. | Reviewable | The slice budget in the table below, measured by `make slice-check` (`out/slice-check.log`). No PRs here: local git only |
| PR text | What AI did, what is hand-written, what was checked and how | Visible AI use | AI work log [`docs/work-log.jsonl`](../../docs/work-log.jsonl), written by `regkit-claude-marketplace/plugins/work-log/` |
| Tests first | A human writes or reviews acceptance criteria and key cases **from the requirement**, before code | Tests check intent | [`tester` agent](../../.claude/agents/tester.md); `make verify` traces requirement → test (`regkit-claude-marketplace/plugins/work-log/src/regkit_worklog/trace.py`) |
| Test quality | Mutation testing on critical modules: plant bugs, tests must catch them | "Who tests the tests?" | `make lint-tests`: no sleep, network or unseeded randomness (`regkit-claude-marketplace/plugins/house-rules/src/regkit_lints/lint_tests.py`). Mutation testing: `make mutate APP=referral-check` kills 243 of 273 mutants (89.0 percent); the 30 survivors are listed in `referral-check/docs/mutation.md` |
| AI evals | Every AI feature has an eval set in CI with thresholds. Version prompts and models. | Regression gate | [`eval-run` skill](../../.claude/skills/eval-run/SKILL.md), [`caseshared/evals`](../../shared/src/caseshared/evals/metrics.py); regcheck AIA-03 fails until `eval/thresholds.yaml` exists (`out/gate-regcheck.log`) |
| Approved tools | Company code: approved assistant only. Patient data: Gateway only. Other tools: public or synthetic. | Policy [Brief] | [`models.yaml`](../../models.yaml) routes + allowlist in [`gateway/config.py`](../../shared/src/caseshared/gateway/config.py); regcheck GDPR-06, GDPR-10 (`regkit-claude-marketplace/plugins/reg-check/`) |
| Secrets and data | No real patient data in prompts, fixtures or demos. Secret scan in CI. | GDPR, PDL | PII hooks (`regkit-claude-marketplace/plugins/pii-guard/scripts/`), `make pii-scan`, `make secrets` (gitleaks) |
| Prototypes | Label "prototype - synthetic data only". Short check before customers (data, security, claims, intended purpose). Real data or users: product team + QA/RA. | No accidental products | Intended purpose in each `regulations.yaml`, for example [referral-check](../../referral-check/spec/regulations.yaml); regcheck MDR-01 |
| AI inventory | List each tool that calls a model: owner, data class, route, model | Visibility | [`models.yaml`](../../models.yaml): role, route, model and data heritage per model |
| Learning | Every two weeks: "where AI was wrong". Turn it into checklists. | No blame | AI work log entries "where AI was wrong" (`regkit-claude-marketplace/plugins/work-log/`) |

The hooks, skills, lints, regcheck and work log move to the plugin marketplace `regkit-claude-marketplace` (plugins `pii-guard`, `reg-check`, `house-rules`, `work-log`). The paths above name the marketplace location.

Review stays at **at least one reviewer** [Brief]. Automation does not replace that.

## Start small

Three rules first: **PR ownership and size, approved tools, evals in CI**. Review with the team after one month. Then add more. Rules the team helps write are the ones that stick.

## How we know it works

| Signal | Source | Good direction | Baseline on this repo |
|---|---|---|---|
| Median PR size, review time | Git | Stable or down | Needs the team: no pull requests here. `make slice-check` reports 2462 changed lines in the open work (`out/slice-check.log`). Review time: needs the team |
| Change failure rate, rework | CI/CD, incidents | Down | Needs the team: no CI and no incidents here |
| Mutation score, critical modules | CI | Up | 90.5 percent for `referral-check` (`referral-check/docs/mutation.md`) |
| AI features with eval in CI | Repo scan | 100% | Regcheck AIA-03 PASS: eval set and thresholds exist (`out/gate-regcheck.log`) |
| Unapproved AI endpoints | Network and code scan | Zero | 0 problems at 1 gateway call site (`out/ai-inventory.log`); regcheck GDPR-06 and GDPR-10 (`out/gate-regcheck.log`) |
| Prototypes with real data or no label | Inventory | Zero | 0 PII-shaped strings outside synthetic data (`out/gate-pii-scan.log`); MDR-01 checks the label |
| "I understand the code I merge", "AI rules help me" | Quarterly team survey | Up | Needs the team |

Measure the **baseline first**. Use team numbers, not personal scores.

## New numbers from the harness work

The owner answered O-4 on 2026-12-07 (work-log row 'O-4: owner confirms harness numbers'). Each number comes from the file in its row. The realism profile stays an [Assumption].

| Item | Command | Number | Source |
|---|---|---|---|
| Slice budget | `make slice-check` | Budget: 300 production lines, 1 requirement id. Measured: 2462 lines, 5 ids (report only) | `out/slice-check.log` |
| Mutation score, referral-check | `make mutate APP=referral-check` | 90.5 percent; threshold 80, target 90 (met) | `referral-check/docs/mutation.md` |
| Realism profile | `make profile-check APP=referral-check` | coverage 6 of 6 fields (realism set); the eval set reaches 0 of 6 | `out/profile-check.log` |
| AI inventory | `make ai-inventory` | 5 roles, 1 gateway call site, 0 problems; owner of each role: tech lead | `out/ai-inventory.log`, `docs/ai-inventory.md` |
| Acceptance approval | `make verify APP=referral-check` | 12 Musts; 7 wait for a person to approve | `out/verify.log` |
| Subtly wrong checklist | the `reviewer` agent with `.claude/rules/subtly-wrong.md` | 10 checks | `out/subtly-wrong-count.log` |

The build-step stop is the `approval_guard` hook. It blocks an agent edit of `approved_by` and `approved_on` in `acceptance.yaml`. Only a person runs `make approve`.
