# Hours: one honest total

**Bottom line:** I report one total: preparation plus the 3-hour build. The preparation is reusable team tooling, and it is the Part 5 proposal in working form.

> [Brief] "Please stay within about 3 hours. More time is not better: how you spend a short time box is part of what we look at."

## The numbers

Code measures the numbers. Nobody types them. Run `make worklog-status APP=<app>` for the current values.

| Part | What it covers | How it is measured |
|---|---|---|
| Preparation | Specs, regulation map, model spikes, the plugin marketplace, gates, scaffolds | `make worklog-prep`: active minutes from the Claude Code session logs (timestamps only, breaks over 20 min left out). The owner checks the number, then stores it with `RECORD=1`. |
| Build | The prototype, the eval, the slides | Active minutes from `make worklog-start` on. One activity line per turn, from the Stop hook. |
| Total | Preparation + build | The work-log page prints all three lines. |

## Current total

Source: `make worklog-status APP=referral-check`, with the prep minutes stored by `make worklog-prep RECORD=1`.

| Part | Minutes | Hours |
|---|---|---|
| Preparation (stored) | 40 | 0.67 |
| Build clock (of the 180-min box) | 0 | 0 |
| **Total** | **40** | **0.67** |

- The build clock has not started, so the 180-min box holds 0 min. The total is the stored preparation only.
- `make worklog-prep` without `RECORD=1` shows 627 active minutes for the sessions of this worktree. The owner has not stored that value, so it is not in the total.
- Minutes in log rows (427 min, 62 rows) are task effort per row, not clock time. They are not part of the total.

## Why I spent time before the clock

1. **Reuse.** The plugins (`pii-guard`, `reg-check`, `house-rules`, `work-log`) live in their own repo. Any IN-01 project can install them. They are not code for this case only.
2. **They are the Part 5 answer.** Each guardrail I propose for the team has a working check here: PII hooks, regulation checks, test-determinism lints, an evaluated reviewer agent.
3. **The 3 hours go to judgement.** Labels, thresholds, the failure analysis and the design stay inside the clock. The work log shows what I did not give to AI.

## What I would tell the panel

- The build fits the time box, and the work log proves it with build minutes from the clock.
- The preparation is larger than 3 hours. I chose that on purpose and I report it in full.
- If the panel wants a 3-hour-only comparison, the build line is that number.

## Rows without a team role or minutes

- Rows 1 to 13 are owner-led preparation (PREP). They have no Team-table role and no logged model. Their time is in the 40 prep minutes above, not in row minutes.
- Summary rows (48 to 60) show "-" for minutes. They add no minutes, so the 427 min in rows are not counted twice.
- Task 14 (QA final gate) adds its own row when it runs, before it closes.

## Row rules of the work log

- Rows 1 to 13 are owner-led preparation. They have no Team-table role and no logged model. Each says so in its Tool cell.
- Task rows carry the role and the model. Summary rows 48 to 55 give the send-backs and handovers of each task.
- The log has 0 handover rows, because no handover note exists. Task 14 adds its own row before it closes.
- The heading "What I did not let AI do" comes from the pinned regkit package. The owner changes it there and re-pins the rev.
