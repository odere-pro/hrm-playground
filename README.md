# CGM case study: ticket radar

Prep for a tech-lead case study. Synthetic data only. The referral check is done and lives in `odere-pro/acme-reference-check` on GitHub.

## Start

```bash
make setup     # uv sync + doctor
make check     # lint, types, tests, privacy, secrets, docs, regulations
```

## Where things are

| Path | What |
|---|---|
| [spec/README.md](spec/README.md) | Brief, shared design, decided context (start here) |
| [ticket-radar/spec/](ticket-radar/spec/README.md) | App spec and regulations |
| [prompts/](prompts/README.md) | Prompts that rebuild this setup and its specs |
| [AGENTS.md](AGENTS.md) | Rules for any coding agent |
| [TODO.md](TODO.md) | Plan and open work |
