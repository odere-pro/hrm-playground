# Cut candidates for the owner to approve

**Bottom line:** the table has 22 rows. 9 propose a cut, and the rest propose keep or a small change. Nothing is deleted yet. Mark each row "cut" or "keep", then give the list to one agent to apply and run `make check`.

The evidence comes from `grep -rn` over the repo on 2026-12-02, without `.venv`. "Own tests only" means that the name appears only in its definition and in the test file beside it.

## Dependencies

Each dependency in the four `pyproject.toml` files was checked against `import` lines.

| Item | Evidence | Proposal |
|---|---|---|
| `pydantic-evals==2.77.0` in `shared/pyproject.toml` | No `import pydantic_evals` anywhere. The runner in `caseshared.evals` is our own code. `spec/09-tech-stack.md:21`, ADR 0003 and `referral-check/spec/3-design.md:54` still name it. The mypy override for `pydantic_evals.*` in `pyproject.toml` has no target. | Cut the dependency and the override. Update the spec line and ADR 0003 to say "our own runner". Otherwise a panel asks why the stack lists a tool the code does not use. |
| `fastapi>=0.115`, `uvicorn>=0.30` in `referral-check/pyproject.toml` | No import. `refcheck/web/` holds only `__init__.py` and `AGENTS.md`. Only R-S1, a Should, plans a page. | Cut now, add back when R-S1 starts. Keep only if you plan to build R-S1 in the 3 hours. |
| `fhir.resources==8.4.0` in `referral-check/pyproject.toml` | No import yet. R-M1 and rule EHDS-01 (`needs_code(..., "fhir.resources", ...)`) need it. | Keep because R-M1 imports it at the first Must. |
| `opentelemetry-sdk`, `pyyaml`, `pytest-cov`, `pytest-xdist`, `pytest-socket`, `types-PyYAML` | Imported in `gateway/tracing.py` and four `yaml` users, or used as `--cov`, `-n auto`, `--disable-socket` in the Makefile. | Keep: each has a user. |

## Model roles and models

Role names were checked against code, tests and specs.

| Item | Evidence | Proposal |
|---|---|---|
| Role `reason` and model `openrouter/gpt-oss-120b` | No code or test names the role. `referral-check/spec/2-requirements.md:33` (R-S2) and `referral-check/spec/6-product.md:43` name the model as a ladder step and a price. | Keep the model for R-S2 as a `candidates` entry of `extract`. Cut the `reason` role. |
| Role `safety_screen` and model `openrouter/gpt-oss-safeguard-20b` | Only `models.yaml` names them. No requirement asks for an injection screen. | Cut both. Code already fences text and decides every action. |
| Role `second_labeller` and model `openrouter/mistral-large-4` | Only `models.yaml` names them. The kappa code reads a `second:` label set from `cases.yaml` and calls no model. The model licence is still `verify`. | Cut both, or keep with one spec line on who runs the second labeller and how. |

## Dead public helpers

| Item | Evidence | Proposal |
|---|---|---|
| `audit_key()`, `ENV_KEY`, `SYNTHETIC_ONLY_DEV_KEY` in `shared/src/caseshared/audit/audit.py:20-31` | No caller, not even a test. | Keep for R-M10, but add a test now. A fallback key without a test is a hard line to defend. |
| `recall()` in `shared/src/caseshared/evals/metrics.py:62` | Own tests only. The runner reports rates through `Count`. | Cut the function and its test. |
| `Release` in `ticket-radar/src/radar/contracts.py:35` | No user, not even a test. | Keep if T-M6 reads the release log this week; otherwise cut. |
| Re-exports `is_valid_pnr`, `luhn_ok`, `with_check_digit` in `shared/src/caseshared/privacy/__init__.py:8` | No file imports them through `caseshared.privacy`, and no file in this repo uses them at all. | Cut from the re-export. |
| `bundle_with`, `replace_deps` in `referral-check/src/refcheck/testkit.py` | Own tests only. The rehearsal added them for Must tests. | Keep: the build needs them. Say so if asked. |
| `routing_model`, `write_stream`, `write_pii_fixture` in `ticket-radar/src/radar/testkit.py` | Own tests only. The rehearsal added them for Must tests. | Keep: the build needs them. Say so if asked. |

## Make targets that no document names

The check counted `make <target>` in every Markdown, JSON, Python and shell file.

| Item | Evidence | Proposal |
|---|---|---|
| `worklog-add` | 0 documents. The `work-log` skill calls `uv run regkit-worklog add` directly. | Cut, or name it once in `docs/hours.md`. |
| `worklog-reflect` | 0 documents. The skill calls `uv run regkit-worklog reflect`. | Cut, or name it once in `docs/hours.md`. |
| `eval-freeze` | Only `docs/score.md:11` names it. The freeze is the reason the held-out split is honest. | Keep. The `eval-run` skill names the CLI form `labels freeze`; name `make eval-freeze` there too. |
| `docs` help text "line limits" | `scripts/check_docs.py` checks links and fences only. | Done 2026-12-02: the help text now says "links, code fences, markdownlint". |

## Duplicated helpers between the two test kits

| Item | Evidence | Proposal |
|---|---|---|
| `fake_model`, `raw_model`, `failing_model`, `hanging_model`, `capturing_model`, `Capture` | The same bodies sit in `referral-check/src/refcheck/testkit.py` and `ticket-radar/src/radar/testkit.py`. | Move them to one `caseshared` test module. The export keeps `shared/`, so both apps still have them. |
| `gateway()`, `FixedClock` | Same shape in both kits. Only the default time and the `instrument` argument differ. | Move with the fakes. Keep the default time per app as an argument. |
| `Clock`, `SystemClock` | The same classes in `refcheck/wiring.py` and `radar/wiring.py`. | Move to `caseshared`, or keep and say that each app owns its composition root. |
| `planted_pii` | Same name, different input: a list in refcheck, a kind-to-value map in radar. | Keep both, but rename one. The same name with two meanings is a likely question. |

## One more line to defend

| Item | Evidence | Proposal |
|---|---|---|
| `_slow()` in `shared/src/caseshared/gateway/test_client.py` used `await asyncio.sleep(1)` | The house rule says no sleep in tests; `lint_tests` flagged only `time.sleep`. | Done 2026-12-02: the fake waits on an event that never fires, and TL-01 now also flags `asyncio.sleep` (test first). |
