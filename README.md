# CGM case study: referral check and ticket radar

Prep for a 3-hour tech-lead case study. Synthetic data only.

## Start

```bash
make setup     # uv sync + doctor
make check     # lint, types, tests, privacy, secrets, docs, regulations
make run       # check one synthetic referral (BUNDLE=05)
```

## Where things are

| Path | What |
|---|---|
| [spec/README.md](spec/README.md) | Brief, shared design, decided context (start here) |
| [referral-check/spec/](referral-check/spec/README.md) | Candidate 1 spec and regulations |
| [ticket-radar/spec/](ticket-radar/spec/README.md) | Candidate 2 spec and regulations |
| [prompts/](prompts/README.md) | Prompts that rebuild this setup and its specs |
| [AGENTS.md](AGENTS.md) | Rules for any coding agent |
| [docs/onboarding.md](docs/onboarding.md) | First 30 minutes for a new developer |
| [docs/build-report.md](docs/build-report.md) | The agent-team build: AC check, time line and problems |
| [FUTURE-PLANS.md](FUTURE-PLANS.md) | Open work after the build |
