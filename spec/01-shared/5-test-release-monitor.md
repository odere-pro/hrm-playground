# 5. Test, release and monitor AI output

The brief asks for this in Part 3. The answer is **[Design]**.

## Test

- Plain-code parts: normal unit tests. Same input, same output.
- AI parts: eval set with thresholds. Run **each case several times** (5 runs by default).
- Report the **spread and every serious miss**, not only an average.
- Report output **before and after** the validator.
- Run on every change of prompt, model or rules. Store results per version.
- Keep about 25% of cases **held out**. Do not tune on them.
- Compare with a simple **rules-only baseline**. Does AI add value?
- LLM-as-judge only after it agrees with your own grading on at least 10 cases.

15–30 cases give a **signal, not proof**. Always show counts ("17 of 19"), not only percent.

## Test the safety net

Make wrong outputs by hand (wrong dose, invented source). The validator must catch them.

## Release in steps

1. **Offline eval**: synthetic, in CI
2. **Shadow**: runs, nobody sees the result. With real data this needs DPIA and all approvals first.
3. **Small pilot**: few users, opt-in
4. **Wider**

QA/RA signs off each step. Pin model and prompt versions. Keep a one-step rollback. **Stop early** if targets fail.

## Monitor

| Watch | Why |
|---|---|
| Accept / dismiss / edit rate | Is it useful? |
| Validator failures, degraded (AI down) rate, latency, cost | Is it healthy? |
| The user outcome | Does it help? |
| Drift after model or text change | Re-run eval |

No patient text in telemetry. No scoring of individual staff.
