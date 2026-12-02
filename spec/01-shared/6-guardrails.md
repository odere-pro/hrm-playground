# 6. Guardrails for AI-assisted development (Part 5)

**[Design]** Principle: **AI is a fast junior pair. The human who opens the pull request owns every line.** Make the safe path the easy path, and measure it.

| Area | Rule | Why | Evidence in this repo |
|---|---|---|---|
| Ownership | Author can explain every line. A reviewer may ask "walk me through this". | AI code is still your code | [`reviewer` agent](../../.claude/agents/reviewer.md) gives a second read; the human still owns the merge |
| PR size | Soft limit ~400 changed production lines. Split or agree first. | Reviewable | [AGENTS.md](../../AGENTS.md) rule 8: module ≤ 300 lines, complexity ≤ 10. No PRs here: local git only |
| PR text | What AI did, what is hand-written, what was checked and how | Visible AI use | AI work log [`docs/work-log.jsonl`](../../docs/work-log.jsonl), written by `regkit-claude-marketplace/plugins/work-log/` |
| Tests first | A human writes or reviews acceptance criteria and key cases **from the requirement**, before code | Tests check intent | [`tester` agent](../../.claude/agents/tester.md); `make verify` traces requirement → test (`regkit-claude-marketplace/plugins/work-log/src/regkit_worklog/trace.py`) |
| Test quality | Mutation testing on critical modules: plant bugs, tests must catch them | "Who tests the tests?" | `make lint-tests`: no sleep, network or unseeded randomness (`regkit-claude-marketplace/plugins/house-rules/src/regkit_lints/lint_tests.py`). Mutation testing: `make mutate` in `regkit-claude-marketplace` kills 315 of 334 mutants in `regkit_privacy` (94.3%, was 70.3%); the 19 survivors are listed in `regkit-claude-marketplace/docs/mutation.md` |
| AI evals | Every AI feature has an eval set in CI with thresholds. Version prompts and models. | Regression gate | [`eval-run` skill](../../.claude/skills/eval-run/SKILL.md), [`caseshared/evals`](../../shared/src/caseshared/evals/metrics.py); regcheck AIA-03 fails until `eval/thresholds.yaml` exists |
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

| Signal | Source | Good direction | Baseline on these repos (2026-12-02) |
|---|---|---|---|
| Median PR size, review time | Git | Stable or down | Changed lines per commit: median 3,597 (case repo, 5 commits), 13 (marketplace, 3 commits). Setup commits are large on purpose; not a team number. Review time: needs the team |
| Change failure rate, rework | CI/CD, incidents | Down | Needs the team: no CI and no incidents here |
| Mutation score, critical modules | CI | Up | 94.3% for `regkit_privacy` (`make mutate` in the marketplace) |
| AI features with eval in CI | Repo scan | 100% | 2 of 2 apps have `eval/thresholds.yaml`; regcheck AIA-03 fails without it |
| Unapproved AI endpoints | Network and code scan | Zero | 0: regcheck GDPR-06 and GDPR-10 PASS for both apps |
| Prototypes with real data or no label | Inventory | Zero | 0: `make pii-scan` finds 0 PII-shaped strings outside synthetic data; MDR-01 checks the label |
| "I understand the code I merge", "AI rules help me" | Quarterly team survey | Up | Needs the team |

Measure the **baseline first**. Use team numbers, not personal scores.
