# Rebuild pack: how to run it

**Bottom line:** the owner does stage 0 (preflight). Then the 10 prompts of [prompts.md](prompts.md) run in order: typed by hand, or sent by the Workflow `cleanroom.js`. Each stage is done when its acceptance commands exit 0. It builds `referral-check` again as the public GitHub repo `odere-pro/referral-gap-check`, through small PRs. After the run, the owner runs stage 11 and compares the two builds.

The pack holds no product code. The sealed input pack holds every value that the first build left to the owner. Thus no stage stops for a decision.

Read [00-outline.md](00-outline.md) first. It shows the 11 stages, the parallel map and the time table.

## The no-stop rule

1. Every owner value comes from the input pack ([inputs.md](inputs.md)): the 17 decisions, the intended purpose, the labels, the frozen test split and the thresholds.
2. An agent never asks the owner during the run. If a value is not in the pack, the agent writes `[Assumption]`, uses the default of the stage spec and goes on.
3. The runner stops only for 4 causes. Each cause writes the next action in `PROGRESS.md`.
   - A preflight check fails (stage 0).
   - A commit signature fails. The fix is to unlock 1Password.
   - The usage window reaches 96 %.
   - A stage still fails its acceptance commands after 2 fix prompts. Fix it by hand, then start the runner again.
4. Inside a stage, a card that fails 3 times goes to `BLOCKED.md`. The stage goes on without it.

## What you need

| Item | Use |
|---|---|
| Claude Code with the Workflow tool | Runs `workflow/cleanroom.js` |
| `gh`, signed in as `odere-pro` | Repo, PRs, CI, merge |
| 1Password, unlocked, with the SSH signing key | Signed commits |
| `uv`, Python 3.12, `gitleaks` | Setup and gate |
| Ollama with `gemma4:e4b-mlx` | The model calls of stages 7 to 9 |
| The brief DOCX | Copied into the input pack. It never goes into the new repo |
| The kit `agentic-dev-kit`, tag `v0.3.0` | Every harness part, at project scope |

Do not read `.env` or `~/Git/.env`. The run uses only the fake model in CI. The local model needs no key.

## Stage 0: preflight (the only owner step)

1. Unlock 1Password. Check that a signed commit works in any repo: `git commit --allow-empty --dry-run -S -m test`.
2. Run `gh auth status`. It must show `odere-pro`.
3. Run `ollama list`. It must show `gemma4:e4b-mlx`.
4. Build the input pack: `docs/rebuild/make-input-pack.sh`. It must end with `brief: ok`.
5. Store the hash of the user settings: `shasum -a 256 ~/.claude/settings.json > ~/Git/cleanroom-inputs/user-scope.sha256`.
6. Make the empty repo: `mkdir ~/Git/referral-gap-check && git -C ~/Git/referral-gap-check init -b main`.
7. Write `~/Git/referral-gap-check/.claude/settings.json` with the block below. It adds the kit and its 7 plugins at project scope, and the clean-room deny rules.
8. Open Claude Code in `~/Git/referral-gap-check`. Run `claude plugin list`. It must show the 7 plugins.
9. Start the run: give the Workflow tool the `scriptPath` `~/Git/cgm-case-study/docs/rebuild/workflow/cleanroom.js`. To run by hand, type the prompts of `prompts.md` one by one instead.
10. If the run stops, fix the cause that `PROGRESS.md` names. Then start the same script again. It reads `PROGRESS.md` and goes on.

```json
{
  "extraKnownMarketplaces": {
    "agentic-dev-kit": { "source": { "source": "github", "repo": "odere-pro/agentic-dev-kit", "ref": "v0.3.0" } }
  },
  "enabledPlugins": {
    "pii-guard@agentic-dev-kit": true,
    "reg-check@agentic-dev-kit": true,
    "house-rules@agentic-dev-kit": true,
    "eval-kit@agentic-dev-kit": true,
    "work-log@agentic-dev-kit": true,
    "gateway-guard@agentic-dev-kit": true,
    "team-build@agentic-dev-kit": true
  },
  "permissions": {
    "deny": [
      "Read(~/Git/cgm-case-study/**)",
      "Edit(~/Git/cgm-case-study/**)",
      "Bash(*cgm-case-study*)",
      "Read(./.env)",
      "Read(~/Git/.env)"
    ]
  }
}
```

The role agents come from `team-build`. Thus the plugins must be active before stage 1, not only from stage 4. The `Read` deny rules also cover `Grep` and `Glob`. The run itself starts from the script path in this repo. No agent reads that path.

## Run order

| Stage | File | Pods | Box (expected) |
|---|---|---|---|
| 0 | This README, "Stage 0" | Owner | 5 min |
| 1 | [01-brief-to-requirements.md](01-brief-to-requirements.md) | 1 | 15 min, prep |
| 2 | [02-compiled-spec.md](02-compiled-spec.md) | 1 | 10 min, prep |
| 3 | [03-regulations-models-timetable.md](03-regulations-models-timetable.md) | 3 | 15 min, prep |
| 4 | [04-repo-harness-ci.md](04-repo-harness-ci.md) | 1, then 2 | 20 min, prep |
| 5 | [05-team-design-test-plan.md](05-team-design-test-plan.md) | 3 | 20 min, prep |
| 6 | [06-data-and-foundations.md](06-data-and-foundations.md) | up to 4 | 35 min |
| 7 | [07-core-checks.md](07-core-checks.md) | up to 4 | 45 min |
| 8 | [08-eval-and-fix.md](08-eval-and-fix.md) | 2 | 30 min |
| 9 | [09-architecture-slides-demo.md](09-architecture-slides-demo.md) | 3 | 30 min |
| 10 | [10-log-hours-release.md](10-log-hours-release.md) | 1 | 15 min |
| 11 | [11-compare.md](11-compare.md) | Owner | 30 min, after the run |

## Files of the pack

| File | Holds |
|---|---|
| [run-on-another-machine.md](run-on-another-machine.md) | How to copy the pack and the script to a test machine and run there |
| [inputs.md](inputs.md), `make-input-pack.sh` | The sealed input pack and the script that builds it |
| [github.md](github.md) | Repo setup, CI, branch rule, PR template, merge rules |
| [workflow/roles.md](workflow/roles.md) | The role cards: model, job, input, output |
| [workflow/PROGRESS.template.md](workflow/PROGRESS.template.md) | The state file that a new orchestrator reads |
| [prompts.md](prompts.md) | The 10 stage prompts and the fix prompt |
| `workflow/cleanroom.js` | The Workflow script: it sends the prompts in order and checks each stage |
| `workflow/dryrun.mjs`, `workflow/cleanroom.test.mjs` | The dry run with stub stages and its tests (`make test-workflows`) |
| [retrospective.md](retrospective.md) | Why the first build took 711 work min, and what the pack changes |

## Rules that hold in every stage

- Synthetic or public data only. Personal-data-shaped text lives only in `data/synthetic/` and `tests/fixtures/`.
- Every model call goes through the gateway. Code decides. The model only reads language.
- No content in logs, traces or audit lines.
- Write every doc and PR body in Simplified Technical English (STE). Give exact numbers with a source file. Mark a number that no tool measured as `expected`.
- Brief quotes stay short: 15 words or less each. The DOCX never goes into the repo.
- No AI attribution line in a commit or a PR body.

## Word list

| Term | Meaning |
|---|---|
| ADR | Architecture decision record: context, options, decision, consequences |
| Card | One task: 1 requirement ID or 1 doc, 300 changed lines at most, its files listed |
| Pod | 1 builder plus 1 QA agent on one card, one branch, one PR |
| Runner | `workflow/cleanroom.js`: it sends the stage prompts in order and checks each stage |
| Gate | The command that must exit 0 before work goes on |
| GP | General practitioner: the doctor who writes the referral |
| NFR | Non-functional requirement: speed, security, cost, availability |
| PDL | Patientdatalagen: the Swedish patient data act |
| `degraded` | The check ran without the model. The result says so |
