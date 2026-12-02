# Users

Needs are **[Assumption]** from the brief. Rules are **[Design]**.

| Who | Wants | Worries |
|---|---|---|
| **New and mid-level developers (main users)** | Learn faster, safe first change | Wrong answers |
| The two module experts | Their time back, good explanations | Being replaced |
| Tester / QA | Tests that check requirements | Tests that only copy the code |
| QA/RA | Traceable impact (IEC 62304) | Unreviewed changes |
| Security | Code only in approved tools | IP leak |
| Customers, patients | Fewer medication bugs | – |

The brief does not name the two experts. Do not assume Anna is one.

## User stories

- **U1** As a new developer, I ask "what happens when a drug order is discontinued?" and can open each source line.
- **U2** As a developer, I see callers and tests before I change a method.
- **U3** As a developer, I get "not found" instead of an invention.
- **U4** As an expert, I correct an answer once and it is reused.
- **U5** As a tester, I see if generated tests catch planted bugs.

## Happy path

1. Developer asks. Answer has `path:line` sources.
2. Developer runs `impact`. Sees callers and tests.
3. Pins behaviour with tests. Makes a small PR. Expert approves.

## Failure path

Model is down → search, call graph and impact list still work. Claim without a source → flagged.

## UX rules

- Use in the editor and tools they already have.
- Show "fact from code" apart from "AI explanation".
- If comment and code disagree, say so.
- Expert review stays mandatory for the medication module.

## Success

| Prototype can show | Pilot must show |
|---|---|
| ≥ 80% correct, 100% sources exist | Shorter time to first merged PR |
| ≥ 60% mutants killed on chosen method(s) | Fewer expert hours, fewer regressions |
