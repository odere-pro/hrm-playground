# Spec 01: Repo and kit

**Bottom line:** make a new local repo. Install the kit plugins. Write the rules and the gate. When `make check` exits 0 on the empty skeleton, go to spec 02.

| Field | Value |
|---|---|
| Number | 01 |
| Goal | A new repo where each later spec runs with one gate |
| Input | A repo name from the owner. Default: `lab-referral-check` (the `lab-` prefix comes from `~/Git/CLAUDE.md`) |
| Output | The repo with `AGENTS.md`, `devkit.toml`, `Makefile`, `pyproject.toml`, the app skeleton and 4 to 6 installed plugins |
| Time box | 20 min (expected). This is preparation. It is outside the 180-min clock |
| Next spec reads | `AGENTS.md` and `devkit.toml` of this repo |

## Owner steps (before the prompt)

The owner runs these commands. They change settings and create files, so the agent does not run them.

```bash
~/Git/_workspace/new-project.sh lab-referral-check
cd ~/Git/lab-referral-check
claude plugin marketplace add /Users/aleksandrderechei/Git/agentic-dev-kit
for p in pii-guard reg-check house-rules eval-kit work-log gateway-guard; do
  claude plugin install "$p@agentic-dev-kit" --scope project
done
```

- The script copies the template, links `.env` to `~/Git/.env`, sets the repo email and runs `git init -b main`. It adds no remote.
- Use the local folder as the marketplace source first. Use `odere-pro/agentic-dev-kit` on GitHub after the owner publishes it.
- `reg-check` needs `pii-guard` (source: kit `README.md`). Install `pii-guard` first.
- If the marketplace does not list `work-log` or `gateway-guard`, skip it. Spec 10 has a fallback for the log. `gateway-guard` blocks a model call outside the gateway at write time. It backs rule 2 of `AGENTS.md`.
- The kit also holds `team-build`. This pack does not use it. Solo mode is the default (source: plan Part A, item 6).
- Do not open `.env`. Do not print it.

## Prompt to paste

```text
You work in the new repo ~/Git/lab-referral-check. Read the kit README at
/Users/aleksandrderechei/Git/agentic-dev-kit/README.md and its Makefile.
The case-study repo REF=/Users/aleksandrderechei/Git/cgm-case-study is a
read-only reference. Never read any .env file. Never print a key.

Task: write the project skeleton. Do not write product code.

1. Write AGENTS.md with these hard rules, in Simplified Technical English
   (sentences of 25 words or less):
   - Synthetic or public data only. Personal-data-shaped text lives only in
     referral-check/data/synthetic/ and referral-check/tests/fixtures/.
   - One model door: every model call goes through
     referral-check/src/refcheck/gateway/. It refuses unmasked personal data
     and hosts that are not on the allowlist.
   - Code before model. Code computes and checks. The model reads language,
     returns a closed schema, has no tools. Code verifies each answer.
   - No content in logs or traces. Audit lines hold ids, codes, counts,
     hashes, versions and timings.
   - Regulations are declared in referral-check/spec/regulations.yaml.
   - Each Must requirement has an ID, and a test marked with the ID or an
     eval threshold.
   - Tests are deterministic: fake model, no network, no sleep, no unseeded
     random. Paste the command and its tail. Never write "passed" without a run.
   - Small: module 300 lines or less, function complexity 10 or less.
   - Git: no remote, no push. Commit only when the owner asks, after
     make check is green. No AI attribution lines.
   - Secrets: never read .env. Keys reach code only through environment
     variables.
2. Write devkit.toml. Set [project] apps = ["referral-check"] and
   [lints] ste_level = 1. Read the kit README table "Settings" for the keys.
3. Write pyproject.toml for Python 3.12 and uv. Pin: pydantic-ai-slim[openai]==2.77.0,
   pydantic-evals==2.77.0, fhir.resources==8.4.0, fastapi==0.165.0,
   opentelemetry-sdk==1.45.3. Add ruff, mypy (strict), pytest, pytest-cov,
   pytest-socket as dev tools. Add the kit as a dependency from its local path.
4. Write the Makefile. Targets: setup, fmt, lint, type, test, test-fast,
   lint-code, lint-tests, lint-style, pii-scan, secrets, route, regcheck,
   eval, verify, label-check, slice-check, mutation, ai-inventory,
   worklog-start, worklog-add, worklog-status, worklog, export, check.
   Copy the target bodies from the kit Makefile. For regcheck, eval,
   label-check, worklog-* and export, read the same targets in REF/Makefile
   and change the module names from regkit_* to devkit_*. Do not invent
   flags. When a flag is unknown, run the module with --help and read it.
   The check target runs lint, lint-code, lint-tests, lint-style, type,
   test, pii-scan and secrets.
5. Make the skeleton: referral-check/{src/refcheck,spec,docs,eval,
   data/synthetic,tests/fixtures}, scripts/, out/.
   One placeholder test must pass so that make test exits 0.
6. Write .gitignore: .env, inputs/, out/, *.docx, .venv, caches.
   Check that .env is a link (test -L .env). Do not read it.
7. Run make setup, then make check. Fix until it exits 0. Paste the last
   20 lines of the output.
8. Add one work-log row (see "Log step" in the spec). Do not commit.
```

## Gate

```bash
make check; echo "exit $?"
claude plugin list
git remote -v
test -L .env && echo "env link ok"
```

## Done when

- `make check` prints `exit 0`.
- `claude plugin list` shows `pii-guard`, `reg-check`, `house-rules` and `eval-kit`. It shows `work-log` and `gateway-guard` when the marketplace lists them.
- `git remote -v` prints nothing.
- `AGENTS.md` holds the 10 rules of the prompt. Each rule is 25 words or less per sentence.
- The skeleton holds no product code and no `.docx` file.

## Log step

```bash
make worklog-add APP=referral-check REF=S01 TASK="Repo and kit" \
  TOOL="Claude Code (Sonnet)" ASKED="skeleton, rules, gate" \
  GOT="AGENTS.md, Makefile, gate green" DECISION="kept: <owner note>" \
  WHY="<one reason>" MIN=<measured minutes>
```

The owner fills the angle-bracket values. Add `AI_WRONG="<what the agent got wrong>"` when it got something wrong. Row IDs start with `S` and the spec number, so the log shows the pack step.
