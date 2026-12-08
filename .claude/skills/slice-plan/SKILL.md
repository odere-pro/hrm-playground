---
name: slice-plan
description: "Split one requirement or one feature into small slices before any code. Writes out/slice-plan.md only. Use when asked to plan, split or slice a feature, or when a requirement ID such as R-M3 or T-M6 looks too big for one change."
allowed-tools: Read, Glob, Grep, Write(out/slice-plan.md), Bash(make slice-check*)
---

# slice-plan

Input: one requirement ID or one feature text. Output: `out/slice-plan.md`. This skill changes no other file. It writes no code, no test and no doc.

## Steps

1. Read the budget from `regkit.toml`, section `[slice]`. Key `lines` is the maximum of production lines for one slice. Key `ids` is the maximum of requirement IDs for one slice. Never write the budget numbers from memory.
2. For an ID, find it in `<app>/spec/*.md` and read its text. For a feature text, read the text only.
3. Find the files that the work touches with Glob and Grep. Read the folder `AGENTS.md` of each app folder you plan to touch. Read at most 10 files in all. A plan needs paths and behaviors, not a full read of the code.
4. Cut the work into slices. Each slice delivers one behavior that a test can show. Order the slices so that each one builds on the slices before it.
5. Estimate the production lines of each slice. Tests, docs, lock files and data files do not count. If a slice is over the `lines` budget, split it again.
6. If the work is small and fits the budget, write 1 slice. Do not split a small fix to look thorough.
7. Write `out/slice-plan.md` once, in the shape below, with the Write tool. Check the text before you write it. Never use Edit and never write a second time.
8. Stop. Reply with the number of slices, the path and the full plan text, the same text as in the file. Do not start slice 1.

## Output shape

Start with one line: the budget that you read, and its source `regkit.toml [slice]`. Then one section per slice, numbered from 1. Each section has these 5 fields, in this order, with these exact labels:

```text
## Slice 1: <short name>

- Goal: <one sentence>
- Files: <paths, one or more>
- First test: <the test to write first, with the behavior it shows>
- Line estimate: <number> production lines
- Explain: <what the author must be able to explain: why this approach, what breaks if one line changes, which test fails for which fault>
```

## Rules

- Each slice holds one requirement ID at most (`ids` in `[slice]`).
- Each line estimate is a number under the `lines` budget.
- A slice with a field missing is not a slice. Fill all 5 fields or merge the slice.
- If one slice must pass the budget, write the line `slice-override: <reason>` and name the slice. Use this only when the owner agrees.
- Use paths, IDs and counts. Never write a data value or fixture value.
- Run `make slice-check` only after code exists. This skill runs before code, so it needs no run of it.
