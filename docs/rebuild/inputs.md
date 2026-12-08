# The sealed input pack

**Bottom line:** `make-input-pack.sh` copies data and docs, never code, from this repo into `~/Git/cleanroom-inputs/referral-gap-check/`. It prints a SHA-256 manifest. The run reads only this pack, the brief and the kit. Thus no stage stops for an owner value.

## Build it

```bash
docs/rebuild/make-input-pack.sh
```

- Set `BRIEF=<path>` if the brief DOCX is not at `~/Git/cgm-case-study/spec/Case Tech Lead.docx`.
- The script deletes the old pack first. Then it copies, checks and writes `MANIFEST.sha256`.
- It exits 1 if a code file (`.py`, `.js`, `.mjs`, `.sh`) or an `.env` file is in the pack.
- It exits 3 if the brief is missing or its hash differs from `172d762c570199f1562f7017ce998f95f47328d347a72ca9c8a66e5c78346711`.
- The folder is outside every repo. The script refuses a target inside a git work tree.

## What the pack holds

| Folder | Item | Source in this repo |
|---|---|---|
| `brief/` | The brief DOCX. It never goes into the new repo | `spec/Case Tech Lead.docx` (local only) |
| `decisions/` | The 17 decided values S2 to S22 | `referral-check/spec/10-decide-before-build.md` |
| `decisions/` | Requirements and thresholds of the first build, for cross-checks | `referral-check/spec/2-requirements.md` |
| `use-case/` | The use-case scores and the choice | `spec/03-recommendation.md` |
| `regulations/` | The regulation map, the declared regulations with the intended purpose, the profile, the red lines | `spec/08-regulation-map.md`, `referral-check/spec/{regulations,regulation-profile,red-lines}.yaml` |
| `models/` | Models, routes, heritage, prices; the ranked comparison of 21 rows | `models.yaml`, `docs/model-comparison.md`, `referral-check/eval/COMPARE.md` |
| `eval/` | Thresholds, labelled cases, the hash of the frozen test split | `referral-check/eval/{thresholds.yaml,cases.yaml,test.sha256}` |
| `data/synthetic/` | 20 synthetic FHIR bundles | `referral-check/data/synthetic/bundle-*.json` |
| `checklist/` | The cardiology checklist | `referral-check/rules/cardiology.yaml` |
| `stages/` | The stage specs 01 to 10, the stage prompts and the pack docs | `docs/rebuild/*.md`, `docs/rebuild/workflow/*.md` |

The pack leaves out the generator (`generate.py`), all source code, all tests, `cleanroom.js` and the stage 11 spec. Stage 11 reads this repo, so the clean room must not see it.

## Owner values that the pack answers

| First build: owner step | Now in the pack |
|---|---|
| Fill 17 decisions | `decisions/10-decide-before-build.md` |
| Write the intended purpose | `regulations/regulations.yaml` |
| Approve the thresholds | `eval/thresholds.yaml` |
| Check each label | `eval/cases.yaml`, all labels final |
| Freeze the test split | `eval/test.sha256` |
| Choose the use case | `use-case/03-recommendation.md` |
| Choose the default model | `models/model-comparison.md` |

## Use it in the run

- Agents read the pack by its path. The new repo copies the data files in stage 6 and changes no byte.
- The preflight of `cleanroom.js` runs `shasum -a 256 -c MANIFEST.sha256` in the pack. A changed file stops the run.
- Personal-data-shaped strings in the bundles are synthetic. In the new repo they live only in `data/synthetic/` and `tests/fixtures/`.
