# AGENTS.md: gateway

The only door to a model. Decision: `docs/adr/0003`.

Public names: `Gateway`, `GatewayResult`, `PiiRefusedError`, `load_config`, `ConfigError`, `ModelsConfig`, `build_model`, `model_settings`, `select_model`, `Selection`, `SelectionError`, `results_slug`, `tracing`, `JsonlSpanExporter`.

## Rules

- **One provider import:** only `factory.py` imports a provider. Apps call `Gateway.run`.
- **Fail closed at load:** `load_config` stops on a host off the allowlist or a model without heritage fields. It also stops on OpenRouter without `zdr` and `data_collection: deny`, and on a cloud name on the local route.
- **Refuse PII before a call:** `Gateway.run` raises `PiiRefusedError` with kinds only.
- **Failure is a result:** a model error or timeout returns `degraded=True` and an `error_code`. The app shows its rules-only result.
- **Traces:** only through `tracing()`, which sets `include_content=False`.
- **One chosen model:** `select_model` turns a requested model into a `Selection`. No request gives the role's primary. A model whose route key is not set gives the primary with `fell_back=True`. A model that is not in `models.yaml` raises `SelectionError`.
- **Only the chosen model runs:** `Gateway(model_ref=...)` builds only that model. The role's `fallback` list applies only when the chosen model is the primary. A failed call is degraded; the gateway does not try the local model in the same call.
- **One model per gateway:** `model_ref` applies to every role that the gateway serves. Give each role its own gateway when the roles need different models.
- **Own settings per model:** each model object carries its own settings, OpenRouter `zdr` included. A model without a native JSON-schema mode gets the schema in its instructions. It never gets tools.
- **Chains:** `select_chain` reads `roles.<role>.chains`: models in order and a switch time for each but the last. A model whose key is not set is left out, with `fell_back=True`. `Gateway(fallback=..., switch_after_s=...)` runs them; only the last step retries.
- **Provider pin:** an OpenRouter model may set `provider` (for example `order` and `allow_fallbacks`). It may not set `zdr` or `data_collection`.

## Files

- `config.py` + `test_config.py`: load and police `models.yaml`.
- `factory.py` + `test_factory.py`: PydanticAI models and settings per route.
- `client.py` + `test_client.py`: `Gateway.run`.
- `select.py` + `test_select.py`: the model choice and the results slug.
- `test_request.py`: each OpenRouter model sends one request with `zdr`, through a fake network layer.
- `tracing.py`: content-free spans to JSONL (tested in `test_client.py`).

## Check

`make test-fast ARGS="-k gateway"`; real model: `make test-model`.
