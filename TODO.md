# TODO

**Bottom line:** every item here waits on you. Each command block runs alone from any folder. Claude adds an item when a step is blocked on you, and removes it when the step is done.

## Run these yourself

### 1. Check the public marketplace install

Why: this proves that another person can install the plugins from GitHub. It uses an empty config folder, so your own setup does not change.

```bash
d=$(mktemp -d) && cd "$d" && CLAUDE_CONFIG_DIR="$d" claude plugin marketplace add odere-pro/regkit-claude-marketplace && CLAUDE_CONFIG_DIR="$d" claude plugin install pii-guard@regkit-claude-marketplace
```

### 2. Confirm the prep minutes

Why: only you can confirm the hours. Do this before `make worklog-start`. Run the first command and check the minutes it prints.

```bash
cd ~/Git/cgm-case-study && make worklog-prep
```

If the minutes are correct, store them:

```bash
cd ~/Git/cgm-case-study && make worklog-prep RECORD=1
```

### 3. The 15-minute drill

Why: your own minutes for one Must make the time-box numbers true. Follow `docs/drill.md`. Start it with this command:

```bash
cd ~/Git/cgm-case-study && git status --short && git switch -c drill/timing && make time-mark NOTE="drill start"
```

When the drill is done, delete the branch, then tell Claude your minutes:

```bash
cd ~/Git/cgm-case-study && git switch main && git branch -D drill/timing
```

### 4. Behaviour evals (postponed phase 5)

Why: the evals check that each skill and agent starts when it should. They use tokens, with a cap of 5 USD per run. Then ask Claude to fix each failing case, write `docs/harness-evals.md` and rescore.

```bash
claude auth status
```

```bash
cd ~/Git/cgm-case-study && make eval-skills TAG=smoke
```

```bash
cd ~/Git/regkit-claude-marketplace && for p in pii-guard reg-check house-rules work-log; do make eval-plugin PLUGIN=$p || break; done
```

### 5. Publish new work to hrm-playground

Why: Claude cannot push. After Claude rebuilds the `publish` branch (one commit, no `.docx`), run this command. It sends `publish` only, never your local `main`.

```bash
cd ~/Git/cgm-case-study && git push
```

## Decide yourself

- [ ] Fill the Decision column in `referral-check/spec/10-decide-before-build.md`.
- [ ] Take the quiz in `docs/quiz.md`. Approve or reject each item in `docs/cuts.md`.
- [ ] Add the interview date in `spec/04-open-questions.md`.
