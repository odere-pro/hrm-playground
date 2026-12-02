# Risks and questions

All **[Design]**.

| Type | Risk | Control |
|---|---|---|
| Technical | Invented methods, paths | Source verifier, "does not exist" cases |
| Technical | Comments lie | Code facts first, flag mismatch |
| Technical | Weak tests | Mutation testing |
| Technical | Huge multi-language repo | Index per module, start with medication |
| Technical | Tests pin an existing bug | Expert confirms: wanted behaviour or bug? |
| Human | Experts have no time | They review corrections, do not write from zero |
| Human | New developers trust too much | Sources, confidence shown, expert review stays |
| Policy | Code to unapproved AI | Approved assistant and Gateway only; OSS stand-in |

## If they change an assumption

| Change | Short answer |
|---|---|
| No MCP in assistant | Same tools as CLI and PR bot. |
| Code may not leave the laptop | Smaller local model, more plain-code tools, requalify. |
| Experts leave in 6 months | Reviewed module notes and pinning tests first. |
| Companion opens PRs | Tests and docs only. Production code human-authored, expert-reviewed. |

## AI work plan

- **Use AI for:** indexer scaffold, MCP server, draft answers (then verify), first tests.
- **Not AI:** reference answers without checking code; decide a test is good without mutation.
- **Check:** open every cited line for a sample; mutation on every generated test file.

## Team link

- Anna's "subtly wrong": sources + mutation run + expert review.
- Jesper: explain own code before review.
- Fatima: mutation score answers the question.
