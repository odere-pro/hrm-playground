# Marketplace map: harness parts by plugin

**Bottom line:** this page is the migration plan for the AI harness. It moves 15 files and their tests from this repo to `regkit-claude-marketplace`, in 4 steps. One step is a new plugin, `gateway-guard`. The owner decided the 4 open questions on 2026-12-08 (last section). Status on 2026-12-08: the team built every part here; no part has moved.

Source: `out/harness-spec.md` (tasks H-A1 to H-F1). Owner decision on 2026-12-07: "do not change the marketplace yet; map the parts first".

## Rules for the move

- A part moves when it works in any repo with no change. It reads its paths and limits from `regkit.toml`.
- A part stays here when it knows the app: its spec, its models, its data generator or its UI states.
- A part moves with its tests and its eval cases. The plugin gets a `src/regkit_<name>/` package, as `house-rules` has `src/regkit_lints/`.
- A hook in a plugin calls `${CLAUDE_PLUGIN_ROOT}/scripts/<hook>.py` from `hooks/hooks.json`. After the move, remove the hook entry from `.claude/settings.json` here, or the hook runs 2 times.
- This repo keeps its `make` targets. Each target calls the plugin module, as `make lint-style` calls `regkit_lints.lint_style` now.

## Step 1: `gateway-guard` (new plugin)

The guards stop a model call outside the gateway at write time. They are not PII checks, so they do not go into `pii-guard`.

| Task | Part | File in this repo | Lines | Imports | Target in the marketplace |
|---|---|---|---|---|---|
| H-E1 | Write-time gateway guard (PreToolUse Write, Edit, MultiEdit) | `.claude/hooks/gateway_guard.py` | 109 | `hooklib`, `scripts.import_rules` | `plugins/gateway-guard/scripts/gateway_guard.py` |
| H-E2 | Command guard (PreToolUse Bash) | `.claude/hooks/command_guard.py` | 71 | `hooklib` | `plugins/gateway-guard/scripts/command_guard.py` |
| H-E1 | Import rules loader (`[imports]` of `regkit.toml`) | `scripts/import_rules.py` | 108 | none | `plugins/gateway-guard/src/regkit_gateway/import_rules.py` |
| – | Hook helper (read the event, build the block answer) | `.claude/hooks/hooklib.py` | 72 | none | `plugins/gateway-guard/src/regkit_gateway/hooklib.py` (copy; the local stop gate keeps its own) |

Tests and config that move with them:

- `.claude/hooks/gateway_guard_test.py`, `.claude/hooks/command_guard_test.py`, `.claude/hooks/tests/fixtures/`
- The `[imports]` keys of `regkit.toml`: `provider_pattern`, `models_allowlist`, `http_client_pattern`, `http_call_pattern`, `http_client_exempt_paths`. They stay in `regkit.toml` of each repo; the plugin documents them.
- `allowed_hosts` and `gateway_factory` in `[regcheck]` stay where they are; the guards read them.

## Step 2: `house-rules` (add lints and one skill)

| Task | Part | File in this repo | Lines | Imports | Target in the marketplace |
|---|---|---|---|---|---|
| H-B1 | Diff budget gate (`make slice-check`) | `scripts/slice_check.py` | 150 | `scripts.changed_files` | `plugins/house-rules/src/regkit_lints/slice_check.py` |
| H-B1 | Changed-file reader (one definition) | `scripts/changed_files.py` | 52 | none | `plugins/house-rules/src/regkit_lints/changed_files.py` |
| H-A1 | Evidence page (`make evidence`) | `scripts/evidence.py` | 210 | `changed_files`, `slice_check` | `plugins/house-rules/src/regkit_lints/evidence.py` |
| H-C2 | Red-then-green record (pytest plugin, `RECORD=1`) | `scripts/red_green.py` | 117 | `pytest`, `pluggy` | `plugins/house-rules/src/regkit_lints/red_green.py` |
| H-C3 | Test intent report (`make test-intent`) | `scripts/test_intent.py` | 297 | `yaml` | `plugins/house-rules/src/regkit_lints/test_intent.py` |
| H-A3 | Mutation gate (`make mutate`) | `scripts/mutation.py` | 170 | `shutil` | `plugins/house-rules/src/regkit_lints/mutation.py` |
| H-B2 | Slice plan skill | `.claude/skills/slice-plan/SKILL.md` | – | – | `plugins/house-rules/skills/slice-plan/SKILL.md` |
| H-A2 | "Subtly wrong" checks, general part | `.claude/rules/subtly-wrong.md` | – | – | `plugins/house-rules/rules/subtly-wrong.md` |

Tests and evals that move with them:

- `scripts/test_slice_check.py`, `scripts/test_evidence.py`, `scripts/test_red_green.py`, `scripts/test_test_intent.py`, `scripts/test_mutation.py`
- `claude-evals/slice-plan-large-feature/`, `claude-evals/slice-plan-small-fix/` go to `plugins/house-rules/evals/`.
- Config: `[slice]` (`lines = 300`, `ids = 1`) and `[mutation]` (`threshold = 80`, `target = 90`) stay in `regkit.toml` of each repo.

Split of H-A2: the general checks move (dates and time zones, empty lists, label drift, key fallback). The EHR checks stay here in a local rule (FHIR code systems, units). `.claude/hooks/subtly_wrong_rule_test.py` splits in the same way.

## Step 3: `work-log` (add the intent approval)

The work log already owns the requirement trace (`regkit-worklog trace`). The approval of intent belongs next to it.

| Task | Part | File in this repo | Lines | Imports | Target in the marketplace |
|---|---|---|---|---|---|
| H-C1 | Verify with intent status (`make verify`, `STRICT=1`) | `scripts/verify_acceptance.py` | 94 | `yaml` | `plugins/work-log/src/regkit_worklog/acceptance.py` |
| H-C1 | Approval tool for a person (`make approve`, `ALL=1`) | `scripts/approve.py` | 139 | `yaml` | `plugins/work-log/src/regkit_worklog/approve.py` |
| H-C1 | Approval guard (PreToolUse Write, Edit, MultiEdit) | `.claude/hooks/approval_guard.py` | 103 | `hooklib` | `plugins/work-log/scripts/approval_guard.py` |
| H-C4 | Approval row format for a human stop | `.claude/workflows/stop.js` | – | – | Row format only; the workflow stays here |

Tests that move: `scripts/test_verify_acceptance.py` (the general part), `scripts/test_approve.py`, `.claude/hooks/approval_guard_test.py`. The file `referral-check/spec/acceptance.yaml` stays: it is app spec.

## Step 4: `reg-check` (add the AI inventory)

| Task | Part | File in this repo | Lines | Imports | Target in the marketplace |
|---|---|---|---|---|---|
| H-E3 | AI inventory (`make ai-inventory`) | `scripts/ai_inventory.py` | 199 | `caseshared.gateway.config`, `scripts.import_rules` | `plugins/reg-check/src/regkit_regcheck/ai_inventory.py` |

Before this move, remove the import of `caseshared.gateway.config`. The plugin must read `models.yaml` with its own schema (role, model, route, data class, owner). It also needs `import_rules` from step 1. Test: `scripts/test_ai_inventory.py`. The `ai-act` skill cites the check.

## Stays in this repo

| Task | Part | Files | Why it stays |
|---|---|---|---|
| H-B3 | `explain` questions in the reviewer verdict | `.claude/agents/reviewer.md`, `.claude/hooks/verdict_schema.py`, `claude-evals/agent-reviewer-explain/` | The `reviewer` agent is a project agent |
| H-C1 | Intent per requirement | `referral-check/spec/acceptance.yaml` | App spec |
| H-C1 | Build-step stop | `.claude/skills/build-step/SKILL.md`, `claude-evals/build-step-go-approved/`, `claude-evals/build-step-stop-unapproved/` | Project skill |
| H-C4 | Human stops in the team run | `.claude/workflows/team-build.js`, `.claude/workflows/stop.js`, `.claude/workflows/stop.test.js` | Project workflow |
| H-D1 | Result schema | `referral-check/src/refcheck/schema.py`, `referral-check/docs/result.schema.json` | It comes from the app models |
| H-D2 | UX data pack | `scripts/ux_pack.py`, `referral-check/data/synthetic/ux/` | It knows the app UI states |
| H-D4 | Realism profile | `scripts/profile_check.py`, `scripts/profile_measure.py`, `referral-check/data/profile.yaml` | Its numbers are about the app data |
| H-F1 | Docs and slides | `spec/01-shared/6-guardrails.md`, `spec/01-shared/7-team-situations.md`, `docs/onboarding.md`, `referral-check/docs/slides.md` | They are the case study |
| H-D3 | Skill `ux-data` | – | Cut by the owner on 2026-12-07 |

## Procedure for each step

1. In the marketplace, make a branch `move/<plugin>`.
2. Copy the files to their targets. Change the imports to the plugin package.
3. Copy the tests beside the code. Run the plugin tests: `make check` in the marketplace.
4. Add the hooks to `plugins/<plugin>/hooks/hooks.json`, and the skills and rules to their folders.
5. Run `claude plugin validate` and the plugin evals.
6. In this repo: change each `make` target to call the plugin module. Remove the local files and the moved hook entries from `.claude/settings.json`.
7. Update `.claude/hooks/harness_test.py`: it reads the moved hooks from the plugin folder, as it does now for `pii-guard`.
8. Run `make check` here. Update this page: set the step to "moved" with the date.

## Owner decisions (2026-12-08)

| # | Question | Decision |
|---|---|---|
| 1 | Where do the gateway guard and the command guard go? | New plugin `gateway-guard`: the guards protect the model door, not personal data |
| 2 | Where do the approval guard, `make approve` and `make verify` go? | `work-log`: it owns the requirement trace that the approval changes |
| 3 | How do plugins get `hooklib.py` (72 lines)? | Copy it into each plugin; no plugin depends on another |
| 4 | Where does the mutation gate go? | `house-rules`: one tool and one threshold key; the marketplace `make mutate` uses it too |

The plan is ready. Each step starts when the owner says "move the parts of `<plugin>`".
