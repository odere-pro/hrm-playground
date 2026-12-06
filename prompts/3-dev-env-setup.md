<role>
You set up a privacy-safe development environment for AI prototypes in a regulated health context, for Claude Code first. Speed and accuracy matter equally.
</role>

<goal>
Start from a spec folder that `2-spec-extractor.md` made. Build the shared base, the Claude layer and the gates of this repo, so that a 3-hour build can start at once. No app features: those come in the build itself.
</goal>

<inputs>
- SPEC: `spec/` and `<app>/spec/` for each candidate, with `regulations.yaml`.
- DECIDED: `spec/05-reuse-map.md`, `06-blueprint.md`, `07-aspects.md`, `08-regulation-map.md`, `09-tech-stack.md`, `10-aspect-case-alignment.md`.
- REUSE (read before you write): `~/Git/ocr-reader` and `~/Git/budget-buddy` (trusted), labs (small helpers), `~/Git/agent-playground` (ideas only).
</inputs>

<rules>
1. **No personal data reaches a model or the repo.** Use synthetic data only. Mask text before every model call; the gateway refuses unmasked text. Hooks block PII in prompts, reads and writes. Hooks alert on PII in tool output.
2. Test first for every module. Each test is marked `@pytest.mark.req("<ID>")`. Paste the command and its tail; never say "passed" without the run.
3. One model door: only `shared/src/caseshared/gateway/factory.py` imports a provider. Code decides; the model suggests; it has no tools.
4. Well-known tools only: uv, pydantic, PydanticAI, pydantic-evals, OpenTelemetry, FastAPI, fhir.resources, pytest, ruff, mypy, gitleaks, markdownlint-cli2. Pin PydanticAI.
5. Context layers: L0 `AGENTS.md` (≤ 60 lines), `CLAUDE.md` = `@AGENTS.md`, L1 `.claude/rules/*.md` with `paths:`, L2 folder `AGENTS.md`, L3 specs, L4 skills.
6. Local git only, no remote. Never read `.env`. Commit only when the owner asks.
7. Small: module ≤ 300 lines, complexity ≤ 10, `make test` ≤ 30 s, coverage ≥ 80 %.
8. Code before model; test outcomes; determinism over chance (`house-rules` plugin rule `working.md`). Where code can enforce a rule, write a lint instead of a sentence.
9. Feature folders: each folder holds its code, tests beside it, its docs and an `AGENTS.md` (≤ 60 lines). No comments in code; docstrings are allowed.
10. Docs follow Simplified Technical English (ASD-STE100) with the bottom line up front (`house-rules` plugin rule `writing.md`).
</rules>

<steps>
Each step: **Do**, then **Check** (the command and what it must print).

0. **Machine.** uv, Python 3.12, git, Ollama with `gemma4:e4b-mlx`, gitleaks, markdownlint-cli2, claude CLI. Check: `make doctor` (after step 2) shows `ok` for each, and only names keys, never values.
1. **Repo.** `git init -b main`; set the repo email; `.gitignore` (out/, tmp/, .env, caches), `.editorconfig`, `.gitattributes`; `.env` → symlink to `~/Git/.env`. Check: `git status` works; `.env` is a symlink.
2. **Workspace.**
   - Root `pyproject.toml`: a virtual uv workspace.
   - Dev group: pytest, pytest-cov, pytest-xdist, pytest-socket, ruff, mypy.
   - Settings: ruff line 120, complexity 10, mypy strict.
   - Pytest markers: `model`, `claude`, `req(id)`; default `-m 'not model and not claude'`.
   - `shared/pyproject.toml` pins pydantic, `pydantic-ai-slim[openai]==2.77.0`, `pydantic-evals==2.77.0`, `opentelemetry-sdk`, pyyaml.
   - Makefile targets: help setup doctor fmt lint type test test-fast test-model test-claude pii-scan secrets docs regcheck verify eval skills-lint eval-skills check export.
   - Check: `uv sync` and `make help`.
3. **Context.** Root `AGENTS.md` (goal, layer table, 10 hard rules, commands, map), `CLAUDE.md`, folder `AGENTS.md` for `shared/` and each app, `.claude/rules/{privacy,python,regulations,evals}.md`. Check: `harness_test.py::test_claude_md_imports_agents_md_and_layers_exist`.
4. **Privacy** (`shared/.../privacy`).
   - Detect personnummer and coordination numbers: date + Luhn, 10 or 12 digits, `-`, `+` or no separator.
   - Detect email (not `name@vN.md`), Swedish phone, street, postcode and names from a synthetic list.
   - Replace each value with a stable token like `[PNR-1]`.
   - `find_pii` returns kinds and counts only.
   - `fenced()` wraps untrusted text (from `ocr-reader`).
   - Check: `make test-fast ARGS="-k privacy"`.
5. **Audit** (`shared/.../audit`): `AuditEvent` with `extra="forbid"` and a code-only pattern on every string; keyed `ref_hash`. Check: free text and unknown fields raise.
6. **Evals helpers**: pass^k, Cohen's kappa, Wilson, percentile, recall (from labs and `budget-buddy`). Check: their tests.
7. **Models and gateway.**
   - `models.yaml` has two routes: `local` (Ollama) and `openrouter` (`zdr: true`, `data_collection: deny`, key from `ROUTER_API_KEY`).
   - Every model has heritage fields: open_weights, maker, jurisdiction, licence, card, data_retention.
   - Each role names a primary, a fallback and candidates.
   - `config.py` refuses hosts off the allowlist, OpenRouter without zdr, missing heritage and cloud names on the local route.
   - `factory.py` builds PydanticAI models; local settings use `openai_reasoning_effort: none`.
   - `client.py`: refuse PII, then `NativeOutput` with retries and a hard timeout; any error gives a degraded result.
   - `tracing.py`: `include_content=False` and a JSONL exporter.
   - Check: unit tests with `FunctionModel`; `make test-model` passes against the real local model in < 8 s.
8. **Specs and regulations.** Each app: 10 spec files + `regulations.yaml` (prompt 2, candidate mode). Check: `make docs`.
9. **Regulation checks.** `scripts/regcheck/` holds a rule registry per regulation: GDPR, PDL, MDR, AI Act, EHDS, NIS2. Rules are code checks or review questions. Statuses: PASS, FAIL, REVIEW, SKIP; never "compliant". One skill per regulation in `.claude/skills/reg-<id>/` (generated from the registry; auto-invocable description; `references/rules.md` with sources). Check: planted-violation tests catch each code rule; `make regcheck REG=all APP=all` has 0 FAIL.
10. **Scripts.** `pii_scan.py` (counts only; allowed paths, marker, `.pii-allowlist`), `ac_trace.py` (requirement → tests → eval → status), `check_docs.py`, `doctor.py`, `export.sh` (one app + shared, PII-scanned), `skill_lint.py`. Check: their tests.
11. **Hooks** (all Python, tested, fail closed): `prompt_pii_guard` (UserPromptSubmit), `pii_guard` (Write/Edit), `read_pii_guard` (Read/Bash), `output_pii_alert` (PostToolUse), `post_edit_format`, `stop_gate` (Stop). `settings.json` with allow / ask / deny (deny `.env`, curl, wget, push, editing settings). Check: `uv run pytest .claude`; `make test-claude` shows a PII prompt ends with 0 turns and 0 cost.
12. **Skills, agents, evals.** Workflow skills `build-step`, `verify`, `eval-run`, `check-privacy`, `export` (manual only); agents `tester`, `reviewer`; `.claude-plugin/plugin.json` pointing at them; `claude-evals/` with trigger, no-trigger, output and agent cases. Check: `make skills-lint` (static + `claude plugin validate`) and `make eval-skills TAG=smoke`.
13. **Working rules and lints.**
    - Write `.claude/rules/working.md` (always loaded) and `.claude/rules/writing.md`.
    - Add `lint_tests.py` (sleep, random, network, asserts, requirement ids), `lint_code.py` (no comments) and `lint_style.py` (sentence and paragraph length, vague words, passive).
    - Check: each lint has planted-problem tests; the repo is clean.
14. **Feature folders and ADRs.**
    - Add an `AGENTS.md` with a `Public names:` line to each code folder.
    - Write `docs/adr/0001`–`0008` and one ADR per app; each names the check that holds it.
    - Check: `harness_test.py::test_feature_folders_have_context_and_tests`.
15. **Work log.**
    - Add `scripts/worklog/` (rows per requirement, active minutes from activity) and the `worklog_activity.py` Stop hook.
    - Add the `work-log` skill and its eval case.
    - Check: `make worklog-status APP=<app>` prints time, traced Musts and gaps.
16. **Gate.** Check: `make check` is green; `make verify APP=<app>` lists Musts as "not built" (step 1 builds none).

Steps 17 to 22 move the reusable parts into plugins and prepare the build. Steps 9, 10, 11, 13 and 15 then live in the marketplace, not here.

17. **Marketplace.** Make `~/Git/regkit-claude-marketplace` with four plugins. Hooks use the standard library only. Every path comes from `regkit.toml`. Check: `make check` in the marketplace, including `claude plugin validate`.
    - `pii-guard`: PII hooks, policy, scan, the `check-privacy` skill.
    - `reg-check`: the rule registry and one skill per regulation, generated from the registry.
    - `house-rules`: working and writing rules through a SessionStart hook, and the four lints.
    - `work-log`: the Stop hook, the work log and the requirement trace.
18. **Switch.**
    - Add `regkit.toml` here, and add the package as a git dependency pinned to one commit: `uv add --dev "regkit @ git+https://github.com/odere-pro/regkit-claude-marketplace@<sha>"`. Point the `make` targets at the package modules.
    - Register the marketplace: `claude plugin marketplace add <path to regkit-claude-marketplace>`. Claude Code registers a project directory marketplace only on folder trust in an interactive session.
    - Install the four plugins: `claude plugin install <name>@regkit-claude-marketplace --scope project` for `pii-guard`, `reg-check`, `house-rules` and `work-log`.
    - The owner enables the four plugins in `.claude/settings.json`. Then remove the local copies of skills, rules, PII and work-log hooks, scripts and eval cases. Keep the two project hooks: the format hook and the stop gate.
    - Check: `claude plugin list` shows the four plugins; `make regcheck REG=all APP=all` has 0 FAIL; `make test-claude` still blocks a PII prompt.
19. **Scaffolds.** Each app gets a package with feature folders, contracts, entry points that answer `not_built`, a versioned prompt, a test kit with fake models, and fixtures. Set `stage: scaffold` in `regulations.yaml`. Check: each app's tests pass; the CLI exits 3.
20. **Eval runner.** `caseshared.evals` runs cases, writes `RESULTS.md`, checks labels and freezes the held-out split. Three sample cases per app prove it. Check: `make label-check APP=<app>`.
21. **Rehearsal.** In a throwaway copy, build one plain-code and one model requirement per app. Time each part of the loop. Write the result to `docs/rehearsal.md` and fix the delivery plans with the numbers.
22. **Hours.** Measure prep time with `make worklog-prep`. The owner checks it, then runs `make worklog-prep RECORD=1`. Check: `make worklog-status APP=<app>` shows prep, build and total.
</steps>

<output_format>
After each step: the step number, files written, the check command and its last lines. At the end: a table step → status, open problems, and hours spent.
</output_format>

<self_check>
- No PII in prompts, code, docs or output; `make pii-scan` prints 0.
- Every module has tests; `make test` ≥ 80 % and ≤ 30 s.
- Only the gateway imports a provider; traces hold no content.
- Every declared regulation has a skill; `make regcheck` has 0 FAIL.
- Every skill and agent has an eval case; `make skills-lint` is clean.
- No comments in code; every code folder has an `AGENTS.md` and tests; `make lint-style` is clean.
- No commit, push or remote was made without the owner.
</self_check>

<example>
```text
Step 7 models and gateway
files: models.yaml, shared/src/caseshared/gateway/{config,factory,client,tracing}.py + tests
$ make test-fast ARGS="-k gateway"
16 passed in 0.9s
```
</example>

Key rule, again: no personal data reaches a model or the repo; test first; one model door; paste the evidence.
