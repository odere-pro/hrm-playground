# Report: referral-check

**Bottom line:** referral-check lists what a GP referral misses, with evidence, and the GP decides. The last eval run passes every threshold (19 of 20 stable cases, 0 of 40 false alarms). The first build took 988 clock min against a plan of 180 min. A rebuild with the kit fits 150 min (expected).

## Files

| File | Content |
|---|---|
| [report.md](report.md) | The full report in one file |
| [slides.md](slides.md) | The presentation: 16 slides with speaker notes |
| [model-choice.md](model-choice.md) | The final model decision, with a table of 21 models |
| [01-case.md](01-case.md) | The case and the 5 brief parts |
| [02-solution.md](02-solution.md) | The solution and its parts |
| [03-model-choice.md](03-model-choice.md) | Model choice, short |
| [04-why-it-works.md](04-why-it-works.md) | Why it works |
| [05-how-to-use.md](05-how-to-use.md) | How to use it |
| [06-who-it-helps.md](06-who-it-helps.md) | Who it helps |
| [07-regulations.md](07-regulations.md) | The 6 regulations |
| [08-evidence.md](08-evidence.md) | Gate output, eval runs, the shown failure |
| [09-open-items.md](09-open-items.md) | What stays open |

Related: [../rebuild/00-outline.md](../rebuild/00-outline.md) (the clean-room rebuild plan: 10 stages and a compare stage).

## Rules of this report

- Each number names its source file. A number that is not measured says "expected".
- All data is synthetic.
