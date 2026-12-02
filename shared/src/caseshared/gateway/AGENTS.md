# AGENTS.md: gateway

The only door to a model. Decision: `docs/adr/0003`.

Public names: `Gateway`, `GatewayResult`, `PiiRefusedError`, `load_config`, `ConfigError`, `ModelsConfig`, `build_model`, `model_settings`, `tracing`, `JsonlSpanExporter`.

## Rules

- **One provider import:** only `factory.py` imports a provider. Apps call `Gateway.run`.
- **Fail closed at load:** `load_config` stops on a host off the allowlist or a model without heritage fields. It also stops on OpenRouter without `zdr` and `data_collection: deny`, and on a cloud name on the local route.
- **Refuse PII before a call:** `Gateway.run` raises `PiiRefusedError` with kinds only.
- **Failure is a result:** a model error or timeout returns `degraded=True` and an `error_code`. The app shows its rules-only result.
- **Traces:** only through `tracing()`, which sets `include_content=False`.

## Files

- `config.py` + `test_config.py`: load and police `models.yaml`.
- `factory.py` + `test_factory.py`: PydanticAI models and settings per route.
- `client.py` + `test_client.py`: `Gateway.run`.
- `tracing.py`: content-free spans to JSONL (tested in `test_client.py`).

## Check

`make test-fast ARGS="-k gateway"`; real model: `make test-model`.
