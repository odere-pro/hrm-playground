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

## Why I spent time before the clock

1. **Reuse.** The plugins (`pii-guard`, `reg-check`, `house-rules`, `work-log`) live in their own repo. Any IN-01 project can install them. They are not code for this case only.
2. **They are the Part 5 answer.** Each guardrail I propose for the team has a working check here: PII hooks, regulation checks, test-determinism lints, an evaluated reviewer agent.
3. **The 3 hours go to judgement.** Labels, thresholds, the failure analysis and the design stay inside the clock. The work log shows what I did not give to AI.

## What I would tell the panel

- The build fits the time box, and the work log proves it with build minutes from the clock.
- The preparation is larger than 3 hours. I chose that on purpose and I report it in full.
- If the panel wants a 3-hour-only comparison, the build line is that number.
