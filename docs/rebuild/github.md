# GitHub: repo, CI, PRs and merge

**Bottom line:** the new repo is public at `odere-pro/referral-gap-check`. Every change from stage 5 on is a small PR. An agent squash-merges a PR only after green CI, a reviewer approval and a compliance check with no FAIL.

The owner named GitHub for this repo. It is an exception to the GitLab rule and the `lab-` prefix rule of `~/Git/CLAUDE.md`.

## Repo setup (card S4-protect)

```bash
gh repo create odere-pro/referral-gap-check --public --source . --remote origin \
  --description "Lists what a GP referral misses, with evidence. Synthetic data only."
git push -u origin main
```

Turn on squash merge only, and delete the branch after a merge:

```bash
gh api -X PATCH repos/odere-pro/referral-gap-check \
  -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -F delete_branch_on_merge=true
```

## Branch rule on `main`

| Setting | Value | Why |
|---|---|---|
| Pull request required | Yes, 0 human approvals | The agents merge. The reviewer agent gives the verdict |
| Status checks required | `check`, `privacy` | CI must be green |
| Branches up to date before merge | No | Code puts no 2 cards with a common file in one wave. The squash merges do not collide |
| Linear history | Yes | `git log --oneline` reads as the build story |
| Signed commits | Yes | Commits are signed with 1Password |
| Force push, delete | Blocked | |

```bash
gh api -X PUT repos/odere-pro/referral-gap-check/branches/main/protection --input - <<'JSON'
{
  "required_status_checks": { "strict": false, "contexts": ["check", "privacy"] },
  "enforce_admins": false,
  "required_pull_request_reviews": { "required_approving_review_count": 0 },
  "restrictions": null,
  "required_linear_history": true,
  "required_signatures": true,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON
```

## CI (card S4-ci)

`.github/workflows/ci.yml` runs on each PR and on `main`. Ubuntu, Python 3.12, uv.

| Job | Steps |
|---|---|
| `check` | Check out, install uv, `uv sync --frozen`, `make check` with the fake model only |
| `privacy` | `make pii-scan`, `gitleaks detect --no-banner`, and a check that `git ls-files` lists no `.docx` and no `.env` |

- No secret in CI. No model call. No network in tests (`pytest-socket`).
- CI never runs `make eval`. The eval runs on the laptop, and its result files go into the PR.
- Pin each action to a full commit SHA.

## PR size

- 300 changed lines or less, and 1 requirement ID or 1 doc. The `house-rules` slice check enforces it in CI: `make slice-check BASE=origin/main`.
- A card that is too big goes back to the orchestrator as 2 or more cards.

## PR body (template `.github/pull_request_template.md`)

Write it in STE. Three sections, nothing else:

```markdown
## What

<The change in 1 to 3 sentences.>

## Intent

<The requirement ID, and why the change is needed.>

## How to check

1. `<command>`: <expected result>.
2. `<command>`: <expected result>.
```

No AI attribution line in a PR body or a commit.

## Commit and story

- Each squash commit: `<type>: <what>`, 72 characters or less, types `feat`, `fix`, `docs`, `test`, `chore`, `ci`, `refactor`, `perf`.
- The body names the requirement ID and the card ID.
- `git log --oneline` reads as the build story, one line per card.

## Merge rule

An agent runs `gh pr merge <n> --squash --delete-branch` only when all 3 hold:

1. `gh pr checks <n>` shows `check` and `privacy` green.
2. The `house-rules:reviewer` verdict is `approve`.
3. The `reg-check:compliance-officer` check shows no FAIL.

A third failure of a card moves it to `BLOCKED.md`. The PR stays open as a draft. The owner reads the full history after stage 10.

## Public-repo checks before each push

Each command must pass. A failure stops the run.

```bash
make pii-scan
gitleaks detect --no-banner
git ls-files | grep -ciE '\.docx$|(^|/)\.env$'
```

The last line must print 0. Brief quotes stay short: 15 words or less each. The README says that all data is synthetic.
