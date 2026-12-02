# Code tour: 30 minutes before the deep-dive

**Bottom line:** read these 14 stops in this order. The first five hold the questions a panel asks most: the model door, personal data, the audit and the evals. Each stop names one likely question, a short answer and the line that proves it.

Paths that start with `regkit-claude-marketplace/` are in the plugin repo beside this one. The quiz in [`quiz.md`](quiz.md) tests the same ground. The cut list in [`cuts.md`](cuts.md) names code you may prefer to remove before the interview.

| # | Stop | Minutes |
|---:|---|---:|
| 1 | Gateway client | 4 |
| 2 | Gateway config, factory and tracing | 3 |
| 3 | Privacy re-export and `regkit_privacy` | 3 |
| 4 | Audit | 2 |
| 5 | Eval runner and metrics | 3 |
| 6 | Eval report, cost and labels | 2 |
| 7 | referral-check: contracts, wiring, testkit, cli | 3 |
| 8 | ticket-radar: contracts, wiring, testkit, cli | 2 |
| 9 | pii-guard hooks and policy | 2 |
| 10 | reg-check rules, checks and `built_by` | 2 |
| 11 | Local hooks and harness tests | 1 |
| 12 | work-log store, report and trace | 1 |
| 13 | house-rules session hook and lints | 1 |
| 14 | Scripts: doctor, export, check_docs | 1 |

## 1. Gateway client (4 min)

`Gateway.run` is the only way an app calls a model. It refuses text that still holds personal data, asks for one structured output, and stops the call at a hard timeout. Any model failure becomes a degraded result, and the app then takes its rules-only path.

**The question they may ask:** "What happens when the model is down, slow or returns bad JSON?"

The gateway catches the timeout and every other exception and returns `degraded=True` with an error code. It never raises to the app, so the app always has a rules-only answer.

- Proof: `shared/src/caseshared/gateway/client.py:87` (timeout) and `shared/src/caseshared/gateway/client.py:89` (any other failure).
- Refusal of unmasked text: `shared/src/caseshared/gateway/client.py:71`.

## 2. Gateway config, factory and tracing (3 min)

`load_config` reads `models.yaml` and fails closed. A host off the allowlist, an OpenRouter route without zero data retention, or a model without data-heritage fields stops the load. `factory.py` is the only file that names a provider, and `tracing.py` writes spans without prompt text.

**The question they may ask:** "How do you stop a call to an endpoint nobody approved?"

The `Route` model checks each `base_url` host against `ALLOWED_HOSTS` when the file loads. The reg-check rule GDPR-10 also fails when any other file imports a provider.

- Proof: `shared/src/caseshared/gateway/config.py:43`.
- OpenRouter policy: `shared/src/caseshared/gateway/config.py:94`.
- Content-free spans: `shared/src/caseshared/gateway/tracing.py:45`.

## 3. Privacy re-export and `regkit_privacy` (3 min)

`caseshared.privacy` holds no logic. It re-exports `regkit_privacy` from the pii-guard plugin, so the hooks, the repo scan and the gateway use one masker. The masker turns each value into a stable token such as `[PNR-1]` and reports kinds and counts only.

**The question they may ask:** "Why is the app privacy module only a re-export?"

Two maskers drift apart, and a fix in one leaves a hole in the other. The re-export test proves that the app uses the same function objects as the plugin.

- Proof: `shared/src/caseshared/privacy/__init__.py:6`.
- The masker: `regkit-claude-marketplace/plugins/pii-guard/src/regkit_privacy/mask.py:82`.
- Order matters (emails and ids before phones): `regkit-claude-marketplace/plugins/pii-guard/src/regkit_privacy/mask.py:72`.

## 4. Audit (2 min)

An `AuditEvent` holds ids, codes, counts, hashes, versions and timings. Every text field must match a pattern without spaces, so a sentence cannot pass. Unknown fields fail, and a record reference goes in as a keyed hash.

**The question they may ask:** "How do you prove a log line holds no patient text?"

The `Code` type allows at most 96 characters from a set without spaces, and `extra="forbid"` refuses new fields. Pydantic rejects the line before the writer opens the file.

- Proof: `shared/src/caseshared/audit/audit.py:19` and `shared/src/caseshared/audit/audit.py:35`.
- Keyed hash: `shared/src/caseshared/audit/audit.py:24`. Be ready to say that the dev key at line 31 is for synthetic data only.

## 5. Eval runner and metrics (3 min)

The runner gives each case to an injected async task `runs` times, in id order, one call at a time. It refuses to start when the held-out cases changed since the freeze. A run where all cases are samples writes `RESULTS.sample.md`, so it never looks like a result.

**The question they may ask:** "Why pass^k and not the pass rate of one run?"

A model at temperature 0 can still change its answer between runs. The pass^k metric counts only cases that pass in every run, so one lucky run cannot hide a flaky case.

- Proof: `shared/src/caseshared/evals/runner.py:162` and `shared/src/caseshared/evals/metrics.py:17`.
- Freeze check: `shared/src/caseshared/evals/runner.py:237`.
- Sample or real: `shared/src/caseshared/evals/runner.py:215`.

## 6. Eval report, cost and labels (2 min)

The report prints each count with a 95% Wilson interval, every miss, and Cohen's kappa when a second label set exists. `cost.py` reads the call file and prices from `models.yaml`. `labels.py` checks labels and freezes the test split.

**The question they may ask:** "Why a Wilson interval on 3 cases?"

With 3 of 3 the normal interval has zero width and claims certainty. Wilson gives about 0.44 to 1.00, which tells the panel that 3 cases prove nothing.

- Proof: `shared/src/caseshared/evals/report.py:23` and `shared/src/caseshared/evals/metrics.py:44`.
- Kappa: `shared/src/caseshared/evals/labels.py:74`.
- No price, no guess: `shared/src/caseshared/evals/cost.py:89`.

## 7. referral-check: contracts, wiring, testkit, cli (3 min)

`contracts.py` fixes the output shape, and each finding carries `source: rule, ehr or ai`. `wiring.py` is the one composition root, and today it returns `not_built`. The CLI and the outcome tests call the same `check_bundle` with a `Deps` object.

**The question they may ask:** "How does an outcome test run the real entry point without a real model?"

`Deps` carries the gateway, the clock, the reader and the audit path. The test kit builds `Deps` with a fake model, a fixed clock and an audit file in a temp folder.

- Proof: `referral-check/src/refcheck/wiring.py:53` and `referral-check/src/refcheck/testkit.py:136`.
- CLI seam: `referral-check/src/refcheck/cli.py:24`.
- AI label in the output: `referral-check/src/refcheck/contracts.py:10`.

## 8. ticket-radar: contracts, wiring, testkit, cli (2 min)

`Signature` is three closed enums and a hint of at most 40 characters. The model may return only those values. `Alert` holds counts and times that code computes, and the test kit builds synthetic streams minute by minute.

**The question they may ask:** "Where does the count in an alert come from?"

Code counts the tickets in a group and computes the baseline. The model only labels one ticket at a time with enum values, and an out-of-list value makes the call degraded.

- Proof: `ticket-radar/src/radar/contracts.py:66` and `ticket-radar/src/radar/contracts.py:43`.
- Stream builder: `ticket-radar/src/radar/testkit.py:138`.
- CLI: `ticket-radar/src/radar/cli.py:24`.

## 9. pii-guard hooks and policy (2 min)

Four hooks guard the prompt, writes, reads and tool output. Gate hooks fail closed: an internal error denies the action. The output hook cannot take output back, so it warns the user and tells Claude not to use the values.

**The question they may ask:** "What happens when the hook itself crashes?"

`main` catches every exception and prints a deny with the exception type only. The write never happens.

- Proof: `regkit-claude-marketplace/plugins/pii-guard/scripts/pii_guard.py:41`.
- Kinds the hooks count (no names, too noisy): `regkit-claude-marketplace/plugins/pii-guard/src/regkit_privacy/policy.py:16`.
- Output alert: `regkit-claude-marketplace/plugins/pii-guard/scripts/output_pii_alert.py:32`.

## 10. reg-check rules, checks and `built_by` (2 min)

Each regulation has rules with a stable id, a source and a check. A rule without a check is review-only, and a person writes the answer. The CLI prints PASS, FAIL, REVIEW, ANSWERED or SKIP, and it never says "compliant".

**The question they may ask:** "What is `built_by` for?"

It ties a code rule to the Must that builds the code. The rule SKIPs until a test carries that requirement id, then it must PASS, so the gate is not red from the first Must.

- Proof: `regkit-claude-marketplace/plugins/reg-check/src/regkit_regcheck/checks.py:209`.
- The map: `referral-check/spec/regulations.yaml:10`.
- No compliance claim: `regkit-claude-marketplace/plugins/reg-check/src/regkit_regcheck/__main__.py:54`.

## 11. Local hooks and harness tests (1 min)

`post_edit_format.py` formats each edited Python file and never blocks. `stop_gate.py` runs ruff, the PII scan and regcheck when the tree changed, and blocks the stop once. `harness_test.py` proves the wiring: hooks, plugins, deny rules and the `make check` gate.

**The question they may ask:** "What does the stop gate run, and can it trap Claude?"

It runs three fast gates and blocks with the failing lines. It lets go when `stop_hook_active` is set, so it never blocks twice in a row.

- Proof: `.claude/hooks/stop_gate.py:15` and `.claude/hooks/stop_gate.py:34`.
- Gate contents test: `.claude/hooks/harness_test.py:237`.

## 12. work-log store, report and trace (1 min)

A Stop hook writes one content-free activity line per turn. The report turns timestamps into active minutes and leaves out gaps over 20 minutes. `trace` maps each requirement to its tests and eval thresholds.

**The question they may ask:** "How are your hours measured?"

Code measures them from timestamps: build time starts at `make worklog-start`, and prep comes from session-log timestamps. Nobody types a number.

- Proof: `regkit-claude-marketplace/plugins/work-log/src/regkit_worklog/report.py:51`.
- Trace status: `regkit-claude-marketplace/plugins/work-log/src/regkit_worklog/trace.py:91`.
- Activity line: `regkit-claude-marketplace/plugins/work-log/scripts/activity.py:37`.

## 13. house-rules session hook and lints (1 min)

A plugin cannot ship `.claude/rules`, so a SessionStart hook prints the rule files as context. It fails loudly above 10,000 characters. The lints check test determinism, code comments, writing style and skill layout.

**The question they may ask:** "How do you enforce test determinism, not only ask for it?"

`lint_tests` parses each test file and flags `time.sleep` and `asyncio.sleep`, unseeded randomness, network calls, tests without an assert and tests without a requirement id.

- Proof: `regkit-claude-marketplace/plugins/house-rules/src/regkit_lints/lint_tests.py:3`.
- Session hook: `regkit-claude-marketplace/plugins/house-rules/scripts/session_rules.py:17`.

## 14. Scripts: doctor, export, check_docs (1 min)

`doctor.py` checks tools, the local model and the router key, and prints names only. `export.sh` zips one app with the plugins in a vendor folder, rebuilds the lock file and scans the copy for PII. `check_docs.py` checks Markdown links and code fences.

**The question they may ask:** "Does the submission zip run on a machine without your other repo?"

Yes. `export_rewrite.py` drops the other app and points the plugins at `vendor/regkit-claude-marketplace`, and `uv lock` runs inside the copy.

- Proof: `scripts/export_rewrite.py:33` and `scripts/export.sh:23`.
- Names, never values: `scripts/doctor.py:63`.
