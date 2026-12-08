"""Build PydanticAI models from `models.yaml` entries. The only place that names a provider."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.providers.openrouter import OpenRouterProvider
from pydantic_ai.settings import ModelSettings

from caseshared.gateway.config import ConfigError, ModelsConfig


def _key(env: Mapping[str, str], name: str | None) -> str:
    if not name or not env.get(name):
        raise ConfigError("missing API key in environment variable", variable=name)
    return env[name]


def build_model(
    cfg: ModelsConfig,
    ref: str,
    env: Mapping[str, str],
    settings: Mapping[str, Any] | None = None,
    retries: int | None = None,
) -> Model:
    """Build one model. `retries` overrides the client's own retries, for every step of a chain but the last."""
    entry = cfg.models[ref]
    route = cfg.routes[entry.route]
    own = cast(ModelSettings, dict(settings)) if settings is not None else None
    if route.kind == "ollama":
        local = OllamaProvider(base_url=route.base_url)
        if retries is not None:
            local = OllamaProvider(openai_client=local.client.with_options(max_retries=retries))
        return OpenAIChatModel(entry.id, provider=local, settings=own)
    if route.kind == "openrouter":
        provider = OpenRouterProvider(api_key=_key(env, route.key_env))
        if retries is not None:
            provider = OpenRouterProvider(openai_client=provider.client.with_options(max_retries=retries))
        return OpenRouterModel(entry.id, provider=provider, settings=own)
    provider_oa = OpenAIProvider(base_url=route.base_url, api_key=_key(env, route.key_env))
    return OpenAIChatModel(entry.id, provider=provider_oa, settings=own)


def model_settings(cfg: ModelsConfig, ref: str) -> dict[str, Any]:
    """Defaults, the OpenRouter policy and the model's provider pin, then the model's own settings."""
    entry = cfg.models[ref]
    route = cfg.routes[entry.route]
    settings: dict[str, Any] = {"temperature": cfg.defaults.temperature}
    if route.kind == "openrouter":
        settings["openrouter_provider"] = {**route.provider, **entry.provider}
    settings.update(entry.settings)
    return settings
