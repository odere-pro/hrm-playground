# Stage 3: Regulations, models, timetable

**Bottom line:** 3 doc pods run at the same time. One writes the regulation map with a reason and a source per row. One writes the model choice: the default local model, the chains with fallback, and how each model meets the acceptance criteria and the rules. One writes the timetable with the planned minutes per stage.

| Field | Value |
|---|---|
| Goal | The rules, the models and the time plan exist before the harness wires them in |
| Input | `spec/02-compiled-spec.md`; from the pack: `regulations/*`, `models/*`, `eval/thresholds.yaml` |
| Output | `spec/03-regulations.md`, `spec/regulation-profile.yaml`, `spec/regulations.yaml`, `spec/04-models.md`, `models.yaml`, `docs/timetable.md` |
| Pods | 3 document authors |
| Box | 15 min (expected), preparation |
| PRs | No. Local signed commits |
| Next stage reads | `spec/regulations.yaml`, `models.yaml`, `docs/timetable.md` |

## Cards

The 3 cards share no file. Thus they can run at the same time.

| Card | Kind | Files |
|---|---|---|
| S3-reg | doc | `spec/03-regulations.md`, `spec/regulation-profile.yaml`, `spec/regulations.yaml` |
| S3-models | doc | `spec/04-models.md`, `models.yaml` |
| S3-time | doc | `docs/timetable.md` |

## S3-reg: the regulation map

- Copy `regulation-profile.yaml`, `regulations.yaml` and `red-lines.yaml` values from the pack. Each profile field keeps a value and its evidence. Without evidence, write `unknown`.
- `03-regulations.md` holds one row per regulation. Columns: status, applies, why, design answer, prototype proof, and the source row of `08-regulation-map.md`.
- Expected router result: `gdpr`, `pdl` and `ai-act` apply. `mdr` is a scope guard. `ehds` and `nis2` are limited or indirect. Stage 4 runs the kit router and checks this.
- Regulation text says "no violations found by these N checks". Never write "compliant". Add "Confirm with QA/RA".

## S3-models: models with fallback

- Default model: `local/gemma4:e4b-mlx`. It passed every threshold, costs 0 per call, and keeps data on the machine (source: `models/model-comparison.md` in the pack).
- Copy `models.yaml` from the pack: routes, models, heritage and prices. The code names no model. It reads `models.yaml`.
- Write the chains with fallback from the pack: primary, backup, rules-only last. Each chain says when it falls back: error, time-out of 10 s, bad schema.
- A table per model: route, data residence, licence, price, and each threshold of `eval/thresholds.yaml` with the measured value and its source file. Mark a value that the pack does not hold as `expected`.
- Fixed model settings: `temperature: 0`, `openai_reasoning_effort: none`, closed output schema, no tools, `include_content=False` in traces. The spike measured 1.5 s with this setting and 10 to 21 s without it.
- Cloud routes are for synthetic data only. CI never calls a model.

## S3-time: the timetable

`docs/timetable.md` has one row per stage 0 to 10 and the columns Stage, Planned (min), Start, End, Measured (min). The planned values come from [00-outline.md](00-outline.md). Start, End and Measured stay empty. The time logger of stage 4 fills them. Stages 1 to 3 start before the logger exists. The workflow keeps their timestamps in `PROGRESS.md`, and the logger card copies them in.

## Acceptance commands

```bash
uv run python scripts/spec_lint.py --ids spec/03-regulations.md
uv run python -c "import yaml,sys; [yaml.safe_load(open(f)) for f in sys.argv[1:]]" spec/regulation-profile.yaml spec/regulations.yaml models.yaml
grep -ci compliant spec/03-regulations.md
```

## Done when

- The first 2 commands exit 0. The `grep` prints 0.
- Each regulation row has a reason and a source.
- `spec/04-models.md` names the default model and at least one chain with fallback. Each threshold value has a source file or `expected`.
- `docs/timetable.md` has 11 rows and a planned value in each.
