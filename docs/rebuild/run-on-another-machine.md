# Run the clean-room build on another machine

**Bottom line:** build the input pack on this machine, copy 2 items to the test machine, do stage 0 there and start the Workflow. The test machine never needs `cgm-case-study`. That is the clean-room test: the run sees only the pack, the brief and the kit.

| Item to copy | Path on this machine | Path on the test machine |
|---|---|---|
| The input pack | `~/Git/cleanroom-inputs/referral-gap-check/` | `~/Git/cleanroom-inputs/referral-gap-check/` |
| The Workflow script | `~/Git/cgm-case-study/docs/rebuild/workflow/cleanroom.js` | `~/Git/cleanroom-runner/cleanroom.js` |

The script stays outside the pack and outside the new repo. Thus no agent of the run can read it.

## Part 1: on this machine

1. Commit the rebuild pack and merge it into `main`, so the script path below exists.
2. Build the pack with the brief. Use the real path of the DOCX:

   ```bash
   BRIEF="<path to Case Tech Lead.docx>" ~/Git/cgm-case-study/docs/rebuild/make-input-pack.sh
   ```

3. Make sure that the script ends with `brief: ok` and exit 0. If it ends with exit 3, the brief is missing or its hash differs. Do not go on.
4. Make one archive with the pack and the script:

   ```bash
   cd ~/Git && tar -czf ~/cleanroom-transfer.tgz cleanroom-inputs/referral-gap-check -C ~/Git/cgm-case-study/docs/rebuild/workflow cleanroom.js
   ```

5. Write the hash of the archive: `shasum -a 256 ~/cleanroom-transfer.tgz`. Keep the line for step 3 of part 2.
6. Copy `~/cleanroom-transfer.tgz` to the test machine. Use AirDrop, a USB drive or `scp`. Do not put it in a public place: it holds the brief.

## Part 2: on the test machine

### Install the tools

1. Install Claude Code with the Workflow tool. Sign in.
2. Install `gh`, `uv`, Python 3.12, `gitleaks`, Node.js 20 or later and Ollama.
3. Run `ollama pull gemma4:e4b-mlx`. The `mlx` build needs an Apple silicon Mac.
4. Run `gh auth login` and sign in as `odere-pro`.
5. Set up 1Password with the SSH signing key. Set `git config --global gpg.format ssh`, `user.signingkey` and `commit.gpgsign true`.

### Unpack and check

1. Run `mkdir -p ~/Git/cleanroom-runner`.
2. Unpack the archive:

   ```bash
   cd ~/Git && tar -xzf ~/cleanroom-transfer.tgz && mv ~/Git/cleanroom.js ~/Git/cleanroom-runner/cleanroom.js
   ```

3. Run `shasum -a 256 ~/cleanroom-transfer.tgz`. The hash must be equal to the line from step 5 of part 1.
4. Check the pack. It must print no line:

   ```bash
   cd ~/Git/cleanroom-inputs/referral-gap-check && shasum -a 256 -c MANIFEST.sha256 --quiet
   ```

5. Make sure that the pack holds no code. It must print 0:

   ```bash
   find ~/Git/cleanroom-inputs/referral-gap-check -name '*.py' -o -name '*.js' -o -name '*.sh' | wc -l
   ```

### Stage 0: preflight

Do the steps of "Stage 0" in `stages/README.md` of the pack, with 2 changes:

- Skip step 4. The pack exists already.
- In step 9, use the script path `~/Git/cleanroom-runner/cleanroom.js`.

The short form of stage 0:

1. Unlock 1Password. Run `gh auth status` and `ollama list`.
2. Store the hash of the user settings:

   ```bash
   shasum -a 256 ~/.claude/settings.json > ~/Git/cleanroom-inputs/user-scope.sha256
   ```

3. Make the empty repo:

   ```bash
   mkdir ~/Git/referral-gap-check && git -C ~/Git/referral-gap-check init -b main
   ```

4. Copy the JSON block of `stages/README.md` into `~/Git/referral-gap-check/.claude/settings.json`. It adds the 7 kit plugins at project scope and the deny rules.
5. Open Claude Code in `~/Git/referral-gap-check`. Run `claude plugin list`. It must show the 7 plugins: `pii-guard`, `reg-check`, `house-rules`, `eval-kit`, `work-log`, `gateway-guard`, `team-build`.

### Start the run

1. In the Claude Code session in `~/Git/referral-gap-check`, give this prompt:

   > Run the Workflow with scriptPath `~/Git/cleanroom-runner/cleanroom.js`.

2. Do not answer questions from agents. The run asks none. Each owner value is in the pack.
3. If the run stops, read `~/Git/cleanroom-runs/referral-gap-check/PROGRESS.md`. It names the cause and the next action.
4. Fix the cause. Then give the same prompt again. The script reads `PROGRESS.md` and goes on from the last done card.

The run stops only for 4 causes:

- a failed preflight check;
- a failed commit signature;
- usage at 96 %;
- a stage that still fails after 2 fix prompts.

To run by hand instead, open `~/Git/cleanroom-inputs/referral-gap-check/stages/prompts.md`. Type the rules and the prompt of each stage in order. Run the acceptance commands of the stage before you go on. The runner does the same steps.

## Part 3: after the run

1. Make sure that the test machine shows the tag `v1.0.0` on `odere-pro/referral-gap-check`.
2. On this machine, clone the new repo to `~/Git/referral-gap-check`.
3. Do stage 11 on this machine: [11-compare.md](11-compare.md). Stage 11 reads `cgm-case-study`, so it never runs in the clean room.
4. Copy `docs/hours.md` and `docs/timetable.md` of the new repo into the compare page as the measured values.

## If a step fails

| Problem | Cause | Fix |
|---|---|---|
| `shasum -c` prints `FAILED` | A file in the pack changed in transfer | Build the pack again in part 1. Copy the new archive |
| `preflight failed: ... -S ...` | 1Password is locked or the signing key is not set | Unlock 1Password. Do step 5 of "Install the tools" |
| `claude plugin list` shows fewer than 7 plugins | No network to GitHub, or the tag `v0.3.0` is not found | Check the network. Open Claude Code in the repo again |
| `ollama list` has no `gemma4:e4b-mlx` | The model is not pulled | Run `ollama pull gemma4:e4b-mlx` |
| An agent tries to read `cgm-case-study` | A deny rule blocks it | No fix. The deny rule does its job. The repo is not on the test machine |
