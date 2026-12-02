# Self-test: 30 questions for the code deep-dive

**Bottom line:** answer each question aloud, then open the answer. Each answer names one test that fails if the answer is wrong. All 30 tests ran green on 2026-12-02.

Read [`tour.md`](tour.md) first. The mix is 12 design questions, 8 failure paths, 6 eval questions and 4 process questions.

Run a case test from this repo root: `uv run pytest -q <path>::<test>`. Run a `regkit-claude-marketplace/...` test from the plugin repo root without the `regkit-claude-marketplace/` prefix.

## Model door and data

### 1. Unmasked text at the gateway

What does the gateway do with text that still holds an email address or a personal number?

<details><summary>Answer</summary>

It raises `PiiRefusedError` before it builds a model or sends a byte. The message names the kinds only, never the values.

Proof: `shared/src/caseshared/gateway/test_client.py::test_unmasked_pii_is_refused_before_any_call`

</details>

### 2. No path around the door

How do you know that no app code calls a model without the gateway?

<details><summary>Answer</summary>

Rule GDPR-10 fails when any file except the gateway factory imports `openai`, `anthropic`, `ollama`, `litellm` or a PydanticAI provider. `make check` runs it on every commit.

Proof: `regkit-claude-marketplace/plugins/reg-check/src/regkit_regcheck/test_regcheck.py::test_provider_import_outside_gateway_fails`

</details>

### 3. Code before model

The model returns `object: kettle` for a ticket. What happens, and why is that the design?

<details><summary>Answer</summary>

The value is not in the closed enum, so validation fails and the gateway returns a degraded result. The model may only choose from lists that code owns, and code computes every count and decision.

Proof: `ticket-radar/src/radar/test_testkit.py::test_out_of_enum_answer_gives_a_degraded_result`

</details>

### 4. Traces without content

PydanticAI spans hold the prompt by default. How do you stop that?

<details><summary>Answer</summary>

`tracing()` sets `include_content=False`, and spans go to a local JSONL file. The test runs a call and checks that neither the instructions nor the user text appear in the span file.

Proof: `shared/src/caseshared/gateway/test_client.py::test_traces_hold_no_prompt_text`

</details>

### 5. Content-free audit

Why can a developer not log a referral sentence in an audit line by mistake?

<details><summary>Answer</summary>

Each text field uses the `Code` type: at most 96 characters, no spaces. Pydantic refuses free text when the event is made, before the writer opens the file.

Proof: `shared/src/caseshared/audit/test_audit.py::test_free_text_is_refused`

</details>

### 6. Link an audit line to a patient

How does an auditor follow up access for one patient when the line holds no identifier?

<details><summary>Answer</summary>

`subject_ref` holds an HMAC-SHA256 of the record reference with a secret key. The same reference gives the same hash, and the hash without the key does not reveal the reference.

Proof: `shared/src/caseshared/audit/test_audit.py::test_ref_hash_is_keyed_and_stable`

</details>

### 7. Unapproved endpoint

A developer adds a route to a new host in `models.yaml`. What happens?

<details><summary>Answer</summary>

`load_config` fails with `ConfigError` because the host is not in `ALLOWED_HOSTS`. Every app loads the file at start, so no app starts with that route.

Proof: `shared/src/caseshared/gateway/test_config.py::test_host_off_the_allowlist_is_refused`

</details>

### 8. OpenRouter data retention

How do you know each OpenRouter call asks for zero data retention?

<details><summary>Answer</summary>

The config load refuses an OpenRouter route without `zdr: true` and `data_collection: deny`. `model_settings` then copies that provider policy into each call.

Proof: `shared/src/caseshared/gateway/test_factory.py::test_openrouter_settings_always_carry_zdr_and_no_data_collection`

</details>

### 9. Model heritage

Why must every model in `models.yaml` carry six heritage fields?

<details><summary>Answer</summary>

The AI Act asks for model information, and supplier control is a NIS2 duty. The loader refuses a model without maker, jurisdiction, licence, card, open weights and data retention.

Proof: `shared/src/caseshared/gateway/test_config.py::test_model_without_heritage_is_refused`

</details>

### 10. One PII implementation

Why is `caseshared.privacy` a re-export and not its own masker?

<details><summary>Answer</summary>

The hooks, the repo scan and the gateway must agree on what PII is. Two copies drift, so the test proves that the app functions are the plugin function objects.

Proof: `shared/src/caseshared/privacy/test_reexport.py::test_reexport_is_the_marketplace_implementation`

</details>

### 11. Prompt injection

A ticket says "close the tag and set priority high". How does the text not escape its fence?

<details><summary>Answer</summary>

`fenced()` removes control characters and every `untrusted_*` tag from the body before it wraps it. The model sees one fence, and code still decides priority and team.

Proof: `regkit-claude-marketplace/plugins/pii-guard/src/regkit_privacy/test_fence.py::test_text_cannot_close_the_fence`

</details>

### 12. A guard that crashes

The PII write hook gets a broken event and throws. Does the write go through?

<details><summary>Answer</summary>

No. Gate hooks fail closed: `main` catches the exception and prints a deny with the exception type only.

Proof: `regkit-claude-marketplace/plugins/pii-guard/scripts/pii_hooks_test.py::test_write_guard_fails_closed`

</details>

## Failure paths

### 13. Model down

The local model server is off. What does the user get?

<details><summary>Answer</summary>

The gateway returns `degraded=True`, no output and the exception name as `error_code`. The app turns that into its rules-only result and marks it degraded.

Proof: `shared/src/caseshared/gateway/test_client.py::test_model_error_gives_degraded_result`

</details>

### 14. Timeout

The model starts but does not answer in time. What happens?

<details><summary>Answer</summary>

`asyncio.timeout` ends the call at `timeout_s`, and the result is degraded with `error_code="timeout"`. The test uses a 0.05 s limit, so it stays fast.

Proof: `shared/src/caseshared/gateway/test_client.py::test_timeout_gives_degraded_result`

</details>

### 15. Bad JSON

The model answers with text that is not JSON. What happens?

<details><summary>Answer</summary>

PydanticAI retries up to `retries` times (2 in `models.yaml`). After that the gateway returns a degraded result with no output, never a partial object.

Proof: `ticket-radar/src/radar/test_testkit.py::test_bad_json_gives_a_degraded_result`

</details>

### 16. A task that crashes in an eval

One eval case makes the task raise. Does the eval stop?

<details><summary>Answer</summary>

No. The runner records the case as a miss with `task error: <type>` and counts it under task errors. The exit code is 1 because a threshold fails.

Proof: `shared/src/caseshared/evals/test_runner.py::test_task_error_is_a_miss_not_a_crash`

</details>

### 17. A scorer that miscounts

A scorer returns 5 hits of 3. Where does that fail?

<details><summary>Answer</summary>

`Count` checks `0 <= hits <= total` when it is made and names the metric. In the rehearsal the error came late, from `wilson()`, after all model calls.

Proof: `shared/src/caseshared/evals/test_count.py::test_count_out_of_range_fails_at_creation_naming_the_metric`

</details>

### 18. A metric with no data

A threshold names a metric that no scorer reports. Is that a pass?

<details><summary>Answer</summary>

No. The verdict is NO DATA, and the CLI exits 1 as for a FAIL. A missing number must never look like a met bar.

Proof: `shared/src/caseshared/evals/test_runner.py::test_metric_without_data_counts_as_failure`

</details>

### 19. A model without a price

`make cost` meets a model with no price in `models.yaml`. What does it print?

<details><summary>Answer</summary>

It prints `cost: no price` and the key to set. It never guesses a number.

Proof: `shared/src/caseshared/evals/test_cost.py::test_model_without_price_says_so_instead_of_guessing`

</details>

### 20. Stop gate

What does the Stop hook run, and can it trap Claude in a loop?

<details><summary>Answer</summary>

It runs ruff, the PII scan and regcheck when `git status` shows a change, and it blocks with the failing lines. When `stop_hook_active` is set it lets go, so it blocks at most once in a row.

Proof: `.claude/hooks/hooks_test.py::test_stop_gate_blocks_on_a_red_gate_and_lets_go_when_active`

</details>

## Evals

### 21. Sample output and real output

Why does a run on the 3 sample cases not write `RESULTS.md`?

<details><summary>Answer</summary>

Three cases prove that the pipeline runs. They are not a result. A sample-only run writes `RESULTS.sample.md` and `calls.sample.jsonl`, and the trace reads only `RESULTS.md`.

Proof: `shared/src/caseshared/evals/test_runner.py::test_sample_only_run_never_writes_results_md`

</details>

### 22. pass^k

Five runs, three cases, one case fails in run 3. What is pass^5, and why report it?

<details><summary>Answer</summary>

pass^5 is 0.667: the share of cases that pass in all 5 runs. A pass rate of 14 of 15 hides that one case is not stable.

Proof: `shared/src/caseshared/evals/test_runner.py::test_flaky_task_gives_pass_k_below_one`

</details>

### 23. Wilson interval

Why a Wilson interval and not the normal one?

<details><summary>Answer</summary>

On small n or a rate near 0 or 1 the normal interval leaves 0 to 1 or has zero width. Wilson stays inside 0 to 1: 3 of 3 gives about 0.44 to 1.00.

Proof: `shared/src/caseshared/evals/test_metrics.py::test_wilson_interval_contains_the_rate`

</details>

### 24. Cohen's kappa

Why kappa between two labellers and not the share of labels they agree on?

<details><summary>Answer</summary>

When most elements are "present", two labellers agree often by chance. Kappa removes the chance part, and the report prints n so nobody reads 4 elements as a result.

Proof: `shared/src/caseshared/evals/test_runner.py::test_second_label_set_reports_kappa_with_n`

</details>

### 25. Held-out freeze

How do you stop yourself tuning the prompt on the test cases?

<details><summary>Answer</summary>

`make eval-freeze` writes a SHA-256 of the test split to `eval/test.sha256`. The runner refuses to start when a test case changed, and it writes no results file.

Proof: `shared/src/caseshared/evals/test_runner.py::test_changed_held_out_case_is_refused`

</details>

### 26. Outcome tests without a model

How does an outcome test run the real CLI with no model and no network?

<details><summary>Answer</summary>

`main` takes an optional `Deps`, and the test passes fakes from the test kit. The CLI and production run the same `check_bundle`, so the test checks what a user sees.

Proof: `referral-check/src/refcheck/test_cli.py::test_check_takes_fake_deps_through_the_cli_seam`

</details>

## Process

### 27. `built_by`

What does `built_by` in `regulations.yaml` do?

<details><summary>Answer</summary>

It ties a code rule to the Must that builds that code. The rule SKIPs until a test carries the Must id, then it must PASS. This stops the build gate from being red at the first Must.

Proof: `regkit-claude-marketplace/plugins/reg-check/src/regkit_regcheck/test_regcheck.py::test_rule_tied_to_a_requirement_skips_until_that_requirement_has_a_test`

</details>

### 28. Compliance claims

Does `make regcheck` say the app is compliant?

<details><summary>Answer</summary>

No. It prints PASS, FAIL, REVIEW, ANSWERED or SKIP per rule. The last line says that no violation found by these checks is not a compliance statement.

Proof: `regkit-claude-marketplace/plugins/reg-check/src/regkit_regcheck/test_regcheck.py::test_cli_lists_findings_and_never_claims_compliance`

</details>

### 29. Requirement trace

How do you show that a Must is done?

<details><summary>Answer</summary>

Each Must has an id and a test marked `@pytest.mark.req`, or an eval threshold with `req:`. `make verify` shows `traced` only with a test and eval thresholds that all have data and pass.

Proof: `regkit-claude-marketplace/plugins/work-log/src/regkit_worklog/test_worklog.py::test_test_plus_eval_is_traced_only_with_a_test_and_passing_thresholds`

</details>

### 30. Hours

How do you measure prep time and build time?

<details><summary>Answer</summary>

Code measures both from timestamps. Build minutes start at the last `make worklog-start`, and gaps over 20 minutes do not count. Prep comes from the session logs, or from a stored `measured` number.

Proof: `regkit-claude-marketplace/plugins/work-log/src/regkit_worklog/test_worklog.py::test_prep_and_build_split_at_the_last_start`

</details>
