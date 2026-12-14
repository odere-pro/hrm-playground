# Evaluation

All **[Design]**. Reference answers checked in the code **by you**.

| Case type | Full | Prototype | Tests |
|---|---:|---:|---|
| Where is X? | 5 | 4 | Search |
| What happens when...? (several hops) | 6 | 4 | Call graph reasoning |
| What breaks if I change...? | 5 | 3 | Impact |
| Things that do not exist | 3 | 3 | "Not found" |
| Misleading comment, dead code | 3 | 1 | Trust code over comment |
| Make tests for a method | 3 | 1 | Mutation score |
| **Total** | **25** | **16** | |

Hold out 4 of the 16.

## Metrics

| Metric | Target | Why |
|---|---|---|
| Correct answers (rubric, graded by you) | ≥ 80%; **0 confidently wrong on safety questions** | Trust |
| Sources exist | 100%; report before verifier too | Inventions |
| "Does not exist" | 3 of 3 | Invented APIs |
| Impact recall vs call graph | ≥ 0.9 of direct callers | Safe change |
| Mutation score | ≥ 60% on chosen methods; compare with existing tests | "Who tests the tests?" |
| 3 runs: same symbols | ≥ 90% | Non-determinism |

Impact from the call graph scored against the **same** call graph is always 100%. Use a hand-checked list as truth for at least one method.

## Failure to show

A confident answer from a misleading comment, **or** tests with high coverage but low mutation score ("no exception thrown" only). Show how the mutation run found it. Use a real failure.

## Limits to say aloud

Another codebase. Public code may be known to the model already, so results can look better than on private code.
