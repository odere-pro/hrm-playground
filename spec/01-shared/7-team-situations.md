# 7. Team situations (Part 5)

The situations are **[Brief]**. The answers are **[Design]**. Work with the team leader: they lead people, you lead technology.

## Jesper: large PRs he cannot fully explain

- **Do:** private talk first, no public blame. Pair on splitting the next feature. "Explain your PR" for **everyone**. Teach using AI to explain and test code before review.
- **Worked if:** PR size near the team median, fewer review rounds, he can walk through his PRs.

## Fatima: "Who tests the tests?"

- **Do:** Fatima owns acceptance criteria and eval sets. Mutation testing on critical modules. Tests trace to a requirement or risk.
- **Worked if:** mutation score up, fewer defects reach QA/RA, every AI feature has an eval.

## Oskar: prototypes shown to customers

- **Do:** check the **two** live ones now: what data, what was promised? Pause any that use real data. Keep the speed. Light gate before customers: synthetic data, no implied product promise, security look, intended purpose. Pair with a developer when one wins, so the product team rebuilds it properly.
- **Worked if:** all customer prototypes are labelled and listed, zero real data, handover path used.

## Li: tool that calls a public AI service

- **Do:**
  - treat as an **incident, not a scandal**.
  - Stop the calls.
  - Check what was sent.
  - Inform information security.
  - If personal data may be included, involve the data protection officer (GDPR breach deadlines can be short).
  - Rotate keys.
  - Thank Li for building something useful and help move it to the Gateway.
  - Ask why the Gateway was not used, then fix that friction (access, speed).
- **Worked if:** tool runs through the Gateway, scans find no unapproved endpoints, Gateway onboarding is faster.

## Anna: "Looks fine and is subtly wrong"

Not in the brief's list of four, but important. Scepticism is an **asset**.

- **Do:** reviewer of record for EHR integration. Invite Anna to write the "subtly wrong" checklist used in review. Share the knowledge through pairing, so Anna is not the bottleneck.
- **Worked if:** checklist is used, and a second person can review EHR code.

## Tool, command and number for each person

The numbers come from the files in `out/` and from `referral-check/docs/mutation.md`. The owner answered O-4 on 2026-12-07.

| Person | Tool | Command | Number |
|---|---|---|---|
| Jesper | Slice budget | `make slice-check` | budget 300 production lines, 1 requirement id; measured 2462 lines, 5 ids (`regkit.toml`, `out/slice-check.log`) |
| Fatima | Mutation test | `make mutate APP=referral-check` | 89.0 percent (`referral-check/docs/mutation.md`) |
| Oskar | UX data pack of fake results | `make ux-pack APP=referral-check` | 15 files (`out/ux-pack.log`) |
| Li | AI inventory and gateway check | `make ai-inventory` | 1 gateway call site, 0 problems (`out/ai-inventory.log`) |
| Anna | Subtly wrong checklist for the `reviewer` agent | `reviewer` agent, rule `.claude/rules/subtly-wrong.md` | 10 checks (`out/subtly-wrong-count.log`) |
