# Spec 08: Guardrails and team

**Bottom line:** the agent writes Part 5 of the presentation: guardrails for AI-assisted development and the answers to the four team situations. Each guardrail names a check in this repo and a measured baseline. A signal that needs the team says so.

| Field | Value |
|---|---|
| Number | 08 |
| Goal | Part 5 of the presentation (about 6 min, 2 slides), with numbers from the new repo |
| Input | `referral-check/docs/07-architecture.md` (output of spec 07), the mutation result that spec 07 started |
| Output | `referral-check/docs/08-guardrails.md`, `out/gate-*.log` (one log per check) |
| Time box | 10 min (expected). Source of the block size: `referral-check/spec/5-delivery-plan.md` |
| Next spec reads | `referral-check/docs/08-guardrails.md` |

## What the brief asks for

Source: `spec/00-brief/5-five-parts.md`, Part 5.

- Guardrails for AI-assisted development. Examples: code review, size of a pull request (PR), testing, approved tools, ownership of generated code.
- How to handle four situations: Jesper's large PRs, Fatima's concern, Oskar's prototypes that reach customers, Li's bypass of the Gateway.
- How you would know that the practices work.

## The guardrails and their checks

Source of the rules and the team answers: `spec/01-shared/6-guardrails.md` and `spec/01-shared/7-team-situations.md` (read as a reference; write new text).

| Guardrail | Check in the new repo | Command |
|---|---|---|
| The author owns each line | A second read by the `reviewer` agent. A person owns the merge | `reviewer` agent verdict |
| Small slices | 300 production lines and 1 requirement ID per slice | `make slice-check BASE=HEAD REPORT=1` |
| Tests first, traced to a requirement | Each Must has a test or an eval threshold | `make verify APP=referral-check` |
| Test quality | Mutation score. Gate 80%, target 90% | `make mutation APP=referral-check` |
| Test determinism | No sleep, network or unseeded random in tests | `make lint-tests` |
| AI evals in the gate | Eval set and thresholds exist. Prompt and model versions pinned | `make regcheck REG=ai-act APP=referral-check` |
| One model door | A model call outside the gateway fails the check | `make ai-inventory`, `gateway-guard` hook |
| No personal data in prompts, fixtures or logs | Hooks and a scan | `make pii-scan`, `make secrets` |
| Prototype label | The intended purpose and "synthetic data only" are in the README | `make regcheck REG=mdr APP=referral-check` |
| AI inventory | Each role has an owner, a data class, a route and a model | `make ai-inventory` |

The mutation gate fails below 80 %, with a 90 % target. Source: the kit plan, Part A. The first build measured 90.5% (source: `referral-check/docs/mutation.md` in this repo).

## The four situations

Write each as: do, and "worked if". Source: `spec/01-shared/7-team-situations.md`.

| Person | Core answer |
|---|---|
| Jesper | A private talk first. Pair on the next split. "Explain your PR" for everyone. Measure PR size and review rounds |
| Fatima | She owns acceptance criteria and eval sets. Mutation testing on critical modules. Each test traces to a requirement |
| Oskar | List the live prototypes. Pause any that use real data. A light gate before customers: synthetic data, no product promise, intended purpose. A handover path to the product team |
| Li | Treat it as an incident. Stop the calls. Check what was sent. Inform information security. Move the tool to the Gateway. Fix the friction that caused the bypass |

## How you know it works

The first build marked each signal that no tool measured as "needs the team" (source: `spec/01-shared/6-guardrails.md`). Do the same. Never invent a team number.

| Signal | Baseline | Source |
|---|---|---|
| Mutation score | Measured by `make mutation` | `referral-check/docs/mutation.md` |
| AI features with an eval in the gate | Measured by `make regcheck` | `out/gate-regcheck.log` |
| Unapproved AI endpoints | Measured by `make ai-inventory` | `out/gate-ai-inventory.log` |
| Personal data outside synthetic folders | Measured by `make pii-scan` | `out/gate-pii-scan.log` |
| Slice size | Measured by `make slice-check REPORT=1` | `out/gate-slice-check.log` |
| PR size and review time, change failure rate | Needs the team: no PRs and no CI here | expected |
| "I understand the code I merge" (survey) | Needs the team | expected |

## Prompt to paste

```text
Read AGENTS.md, referral-check/docs/07-architecture.md and
referral-check/docs/mutation.md. Never read any .env file.
Read-only reference: /Users/aleksandrderechei/Git/cgm-case-study/spec/01-shared/6-guardrails.md
and 7-team-situations.md. Use the ideas, not the sentences.

1. Run each command of the table "The guardrails and their checks" and
   save the output: make <target> ... 2>&1 | tee out/gate-<name>.log.
   If make mutation did not finish, run it now and wait. If a command
   fails, keep the log and report the failure. Do not hide it.
2. Write referral-check/docs/08-guardrails.md: the guardrail table with a
   measured number from each log; the four situations; the signals table
   with a Source column; how the kit plugins serve as a team tool
   (the marketplace agentic-dev-kit, installed with --scope project).
   Write in Simplified Technical English.
3. Run the gate. Paste the tails. Add one work-log row. Do not commit.
```

## Gate

```bash
ls out/gate-*.log
uv run python scripts/spec_lint.py --sources referral-check/docs/08-guardrails.md; echo "exit $?"
make check; echo "exit $?"
```

## Done when

- Each command exits 0.
- Each baseline number in `08-guardrails.md` appears in a log file under `out/`. A number from the first build is not allowed here.
- Each team signal that no tool can measure says "needs the team".
- The four situations each have a "worked if" line.
- A failed check (for example a mutation score under 80%) appears in the file as a failure, with its number.

## Log step

```bash
make worklog-add APP=referral-check REF=S08 TASK="Guardrails and team" \
  TOOL="Claude Code (Sonnet)" ASKED="Part 5 with measured baselines" \
  GOT="08-guardrails.md, out/gate logs" DECISION="kept|changed: <note>" \
  WHY="<reason>" MIN=<measured minutes> NOT_DELEGATED="the team advice"
```
