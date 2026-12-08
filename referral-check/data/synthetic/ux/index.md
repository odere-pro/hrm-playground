# UX data pack

Each file is one UI state. All data is synthetic.

| File | Group | The page shows |
|---|---|---|
| `ok-complete.json` | ok | No finding to act on |
| `ok-mixed.json` | ok | Four findings with four statuses |
| `status-missing.json` | status | One missing element |
| `status-unclear.json` | status | One unclear element |
| `status-conflict.json` | status | Text and record disagree |
| `status-outdated.json` | status | The record is too old |
| `status-present.json` | status | One element found |
| `status-stated-absent.json` | status | The text says it is absent |
| `degraded-model-down.json` | degraded | Rules-only result, model down |
| `degraded-model-slow.json` | degraded | Rules-only result, model over 10 s |
| `degraded-pii-refused.json` | degraded | Rules-only result, gateway refused PII |
| `error-bad-bundle.json` | error | The bundle file is not valid |
| `error-bad-checklist.json` | error | The checklist file is not valid |
| `error-audit-key-missing.json` | error | The audit key is not set |
