---
name: export
description: "Build the submission zip for one app with shared code and root config, after a green make check. Manual only."
disable-model-invocation: true
argument-hint: "<referral-check|ticket-radar>"
allowed-tools: Bash(make check), Bash(make export*), Bash(make verify*)
---

# export

1. `make check` must be green.
2. `make verify APP=<app>`: list any Must not built in the answer.
3. `make export APP=<app>`: writes `out/<app>-submission.zip`; it fails if the copy holds PII.
4. Report the zip path and size. Do not send it anywhere.
