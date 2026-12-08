.DEFAULT_GOAL := help
SHELL := /bin/bash
APP ?= referral-check
REG ?= all
COV_MIN ?= 80
TEST_BUDGET ?= 30
UV := uv run
ENV_SOURCE ?= $(HOME)/Git/.env
UV_KEYS := uv run $(shell [ -f .env ] && echo --env-file .env)
BUNDLE ?= 05
WARM_ID := from refcheck.wiring import local_model_id; print(local_model_id())

ifeq ($(APP),referral-check)
TASK := $(or $(TASK),evaltask.task:run_check)
BASELINE := $(or $(BASELINE),evaltask.task:run_rules_only)
SCORER := $(or $(SCORER),evaltask.scorer:score)
NOTES := $(or $(NOTES),evaltask.notes:app_notes)
endif

.PHONY: help setup doctor run fmt lint type test test-fast test-model pii-scan secrets docs \
        regcheck verify eval eval-compare eval-benchmark cost label-check eval-freeze skills-lint eval-skills test-claude lint-tests lint-code lint-style worklog worklog-add worklog-status worklog-start worklog-prep worklog-reflect check export gates time-mark brief

help: ## List targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

setup: ## Install deps (uv), link .env to ~/Git/.env when missing, check the machine
	uv sync
	@[ -e .env ] || [ -L .env ] || [ ! -f "$(ENV_SOURCE)" ] \
	  || { ln -s "$(ENV_SOURCE)" .env && echo "setup: linked .env to $(ENV_SOURCE)"; }
	@$(MAKE) -s doctor

doctor: ## Tools, local model, router key and audit key present? Prints names, never values
	$(UV_KEYS) python scripts/doctor.py

run: ## Check one synthetic referral: make run BUNDLE=05 [MODEL=openrouter/<id> | CHAIN=1]. Local model by default, warmed first
	@warm=$$(CASE_MODEL="$(MODEL)" CASE_CHAIN="$(CHAIN)" $(UV) python -c "$(WARM_ID)" 2>/dev/null); \
	  [ -z "$$warm" ] || curl -sf -m 60 http://127.0.0.1:11434/api/generate \
	  -d "{\"model\":\"$$warm\",\"prompt\":\"ok\",\"stream\":false,\"keep_alive\":\"60m\"}" > /dev/null \
	  || echo "run: local model did not answer; the result is rules-only (degraded: true)" >&2
	@AUDIT_HMAC_KEY="$${AUDIT_HMAC_KEY:-$$(openssl rand -hex 32)}" PYDANTIC_AI_NO_BANNER=1 CASE_MODEL="$(MODEL)" CASE_CHAIN="$(CHAIN)" \
	  $(UV_KEYS) python -m refcheck check referral-check/data/synthetic/bundle-$(BUNDLE).json

fmt: ## Format and safe lint fixes
	$(UV) ruff format .
	$(UV) ruff check --fix .

lint: ## ruff check + format check
	$(UV) ruff check .
	$(UV) ruff format --check .

type: ## mypy strict
	$(UV) mypy

test: ## Offline tests with coverage gate; no sockets, no keys
	@start=$$(date +%s); \
	env -u ROUTER_API_KEY -u ANTHROPIC_API_KEY -u OPENROUTER_API_KEY \
	  $(UV) pytest -p no:xdist --disable-socket --allow-unix-socket \
	  --cov --cov-report=term --cov-fail-under=$(COV_MIN) -q; rc=$$?; \
	el=$$(( $$(date +%s) - start )); echo "make test: $${el}s (budget $(TEST_BUDGET)s)"; \
	[ $$rc -eq 0 ] || exit $$rc; [ $$el -le $(TEST_BUDGET) ] || { echo "FAIL: over budget"; exit 1; }

test-fast: ## Offline tests, no coverage, stop at first failure
	$(UV) pytest -n auto -x --disable-socket --allow-unix-socket -q $(ARGS)

test-model: ## Opt-in: tests that call a real model (local Ollama)
	$(UV_KEYS) pytest -m model -q $(ARGS)

test-claude: ## Opt-in: the real claude CLI blocks a PII prompt before the model (costs nothing)
	$(UV) pytest -m claude -q -p no:xdist $(ARGS)

lint-style: ## Simplified Technical English checks on Markdown (sentence length, paragraphs, vague words, passive)
	$(UV) python -m regkit_lints.lint_style

lint-code: ## No comments in Python code (names, types, tests and AGENTS.md explain it)
	$(UV) python -m regkit_lints.lint_code

lint-tests: ## Test determinism and outcome rules (sleep, random, network, asserts, requirement ids)
	$(UV) python -m regkit_lints.lint_tests

pii-scan: ## PII-shaped strings outside synthetic data and fixtures (counts only)
	$(UV) python -m regkit_privacy.scan

secrets: ## gitleaks over the working tree
	@command -v gitleaks >/dev/null || { echo "secrets: gitleaks not installed, skipped"; exit 0; }; \
	gitleaks dir . --no-banner --redact -c .gitleaks.toml

brief: ## Check the brief docx: make brief BRIEF=<docx>; SHA-256 against the stored hash, hidden-content markers
	@[ -n "$(BRIEF)" ] || { echo "brief: set BRIEF=<path to the docx>"; exit 2; }
	$(UV) python -m scripts.brief_check "$(BRIEF)"

docs: ## Markdown links, code fences, markdownlint
	$(UV) python scripts/check_docs.py
	@if $(UV) python -c "from scripts.doctor import usable; raise SystemExit(usable('markdownlint-cli2') is None)"; then markdownlint-cli2; \
	else echo "docs: markdownlint-cli2 not usable here, skipped (links and fences still checked)"; fi

regcheck: ## Regulation checks: make regcheck REG=gdpr APP=referral-check (REG=all, APP=all)
	$(UV) python -m regkit_regcheck --reg $(REG) --app $(APP)

eval: ## Eval APP: make eval APP=referral-check [TASK=mod:fn BASELINE=mod:fn SCORER=mod:fn NOTES=mod:fn RUNS=5 MODEL=openrouter/<id> | CHAIN=1 PROMPT=]
	@[ -n "$(TASK)" ] || { echo "eval: set TASK=module:function (the app's eval task)"; exit 2; }
	PYTHONPATH="$(APP)/eval$${PYTHONPATH:+:$$PYTHONPATH}" CASE_MODEL="$(MODEL)" CASE_CHAIN="$(CHAIN)" $(UV_KEYS) python -m caseshared.evals.run --app $(APP) --runs $${RUNS:-5} --task $(TASK) \
	  $(if $(BASELINE),--baseline $(BASELINE),) $(if $(SCORER),--scorer $(SCORER),) $(if $(NOTES),--notes $(NOTES),) --warm-up \
	  --prompt-version "$${PROMPT:-not set}" \
	  --command "make eval APP=$(APP) TASK=$(TASK) BASELINE=$(BASELINE) SCORER=$(SCORER) NOTES=$(NOTES) RUNS=$${RUNS:-5}$(if $(MODEL), MODEL=$(MODEL),)$(if $(CHAIN), CHAIN=$(CHAIN),) PROMPT=$${PROMPT:-not set}"

eval-compare: ## One table of all models that make eval ran for APP: writes APP/eval/COMPARE.md
	@[ -n "$(APP)" ] || { echo "eval-compare: set APP=<app>, for example APP=referral-check"; exit 2; }
	$(UV) python -m caseshared.evals.compare --app $(APP)

eval-benchmark: ## Ranked scoreboard of all models that make eval ran for APP: docs/model-comparison.md and docs/model-benchmark.csv
	$(UV) python -m caseshared.evals.benchmark --app $(APP) --doc docs/model-comparison.md --csv docs/model-benchmark.csv

cost: ## Tokens, cost and latency per model call from APP/eval/calls.jsonl (SAMPLE=1 reads calls.sample.jsonl)
	$(UV) python -m caseshared.evals.cost --app $(APP) $(if $(SAMPLE),--sample,)

label-check: ## Labels, tag mix and test split size for APP
	$(UV) python -m caseshared.evals.labels check --app $(APP)

eval-freeze: ## Owner only: freeze the held-out test split of APP
	$(UV) python -m caseshared.evals.labels freeze --app $(APP)

skills-lint: ## Skills, agents and their eval cases are consistent (free, static)
	$(UV) python -m regkit_lints.skill_lint
	@command -v claude >/dev/null || { echo "skills-lint: claude CLI missing, validate skipped"; exit 0; }; \
	claude plugin validate . >/dev/null && echo "skills-lint: claude plugin validate passed"

eval-skills: ## Opt-in, uses tokens: do skills and agents fire as expected? TAG=smoke RUNS=1
	mkdir -p out/claude-evals
	claude plugin eval . --eval-dir claude-evals --tag $${TAG:-smoke} --runs $${RUNS:-1} \
	  --ablation none --concurrency 4 --max-cost-usd $${MAX_USD:-5} --no-publish \
	  --output-dir out/claude-evals --json out/claude-evals/result.json

worklog-start: ## Start the 3-hour build clock (time before it counts as prep)
	$(UV) regkit-worklog start

worklog-status: ## Progress for APP: active time, traced Musts, work-log gaps
	$(UV) regkit-worklog status --app $(APP)

worklog-add: ## Add one AI work log row: APP REF TASK TOOL ASKED GOT DECISION WHY MIN [AI_WRONG NOT_DELEGATED]
	$(UV) regkit-worklog add --app $(APP) --ref "$(REF)" --task "$(TASK)" --tool "$(TOOL)" \
	  --asked "$(ASKED)" --got "$(GOT)" --decision "$(DECISION)" --why "$(WHY)" $(if $(MIN),--minutes "$(MIN)",) \
	  --ai-wrong "$(AI_WRONG)" --not-delegated "$(NOT_DELEGATED)"

worklog-prep: ## Measure prep minutes from the Claude session logs (timestamps only); RECORD=1 stores them
	$(UV) regkit-worklog sessions $(if $(RECORD),--record,)

worklog-reflect: ## The brief's reflection: HELPED MISLED NEXT
	$(UV) regkit-worklog reflect --helped "$(HELPED)" --misled "$(MISLED)" --next "$(NEXT)"

worklog: ## Write APP/docs/ai-work-log.md in the brief's template, with reflection and hours
	$(UV) regkit-worklog render --app $(APP)

verify: ## Acceptance criteria trace for APP: requirement -> test/eval -> status
	$(UV) regkit-worklog trace --app $(APP)

gates: ## Fast gates for APP: fmt first, regcheck early, then the rest; one line per gate, all run
	@mkdir -p out; failed=0; \
	for g in fmt "regcheck REG=all APP=$(APP)" lint lint-code lint-tests type test-fast pii-scan; do \
	  name=$${g%% *}; start=$$(date +%s); \
	  if $(MAKE) -s $$g >out/gate-$$name.log 2>&1; then res=ok; else res=FAIL; failed=1; fi; \
	  echo "gate $$name: $$res ($$(( $$(date +%s) - start ))s)"; \
	  [ $$res = ok ] || tail -n 15 out/gate-$$name.log; \
	done; \
	exit $$failed

time-mark: ## Append a timestamp line to out/time-marks.txt: make time-mark NOTE="regcheck green"
	@mkdir -p out; line="$$(date '+%Y-%m-%dT%H:%M:%S%z') $(NOTE)"; echo "$$line" >> out/time-marks.txt; echo "$$line"

check: lint lint-code lint-tests lint-style type test pii-scan secrets docs skills-lint ## The gate before every commit
	@$(MAKE) -s regcheck REG=all APP=all
	@$(MAKE) -s label-check APP=referral-check
	@$(MAKE) -s label-check APP=ticket-radar

export: ## Zip one app + shared + root config for submission: make export APP=ticket-radar
	bash scripts/export.sh $(APP)
