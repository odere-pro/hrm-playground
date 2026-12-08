"""Load and check `models.yaml`: routes, models with data-heritage fields, and roles.

Fails closed: a host off the allowlist, an OpenRouter route without zero data retention, a model
without heritage fields, or a cloud model name on the local route stops the load.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from caseshared.errors import Detailed, DetailedValueError

ALLOWED_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "openrouter.ai", "eu.openrouter.ai"})
HERITAGE_FIELDS = ("open_weights", "maker", "jurisdiction", "licence", "card", "data_retention")


POLICY_KEYS = frozenset({"zdr", "data_collection"})


class ConfigError(Detailed, ValueError):
    """models.yaml is missing, malformed or breaks a policy."""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Defaults(_Strict):
    temperature: float = 0.0
    timeout_s: float = 8.0
    retries: int = 2


class Route(_Strict):
    kind: Literal["ollama", "openrouter", "openai_compatible"]
    base_url: str
    key_env: str | None = None
    provider: dict[str, object] = {}

    @field_validator("base_url")
    @classmethod
    def _allowed(cls, url: str) -> str:
        if urlparse(url).hostname not in ALLOWED_HOSTS:
            raise DetailedValueError("host is not on the allowlist", url=url)
        return url


class Price(_Strict):
    """List price per 1M tokens in USD, with where the number comes from."""

    input_usd_per_mtok: float = Field(ge=0)
    output_usd_per_mtok: float = Field(ge=0)
    source: str


class ModelEntry(_Strict):
    route: str
    id: str
    heritage: dict[str, object]
    settings: dict[str, object] = {}
    provider: dict[str, object] = {}
    price: Price | None = None

    @field_validator("heritage")
    @classmethod
    def _heritage(cls, h: dict[str, object]) -> dict[str, object]:
        missing = [f for f in HERITAGE_FIELDS if f not in h]
        if missing:
            raise DetailedValueError("heritage fields missing", missing=missing)
        return h


class Chain(_Strict):
    models: list[str]
    switch_after_s: list[float]


class Role(_Strict):
    primary: str
    owner: str | None = None
    fallback: list[str] = []
    candidates: list[str] = []
    chains: dict[str, Chain] = {}


class ModelsConfig(_Strict):
    schema_: Literal["models"]
    version: int
    defaults: Defaults = Defaults()
    routes: dict[str, Route]
    models: dict[str, ModelEntry]
    roles: dict[str, Role]

    def role(self, name: str) -> Role:
        if name not in self.roles:
            raise ConfigError("unknown role", role=name)
        return self.roles[name]


def _check_provider(key: str, m: ModelEntry, route: Route) -> None:
    if not m.provider:
        return
    if route.kind != "openrouter":
        raise ConfigError("a provider pin needs an OpenRouter route", model=key)
    if POLICY_KEYS & set(m.provider):
        raise ConfigError("provider may not change the route policy", model=key, keys=sorted(POLICY_KEYS))


def _check_chains(rname: str, role: Role) -> None:
    for cname, chain in role.chains.items():
        if len(chain.models) < 2 or len(chain.switch_after_s) != len(chain.models) - 1:
            raise ConfigError("a chain needs 2 models or more and one switch time less", role=rname, chain=cname)


def _check_policy(cfg: ModelsConfig) -> None:
    for name, route in cfg.routes.items():
        if route.kind == "openrouter" and (
            route.provider.get("zdr") is not True or route.provider.get("data_collection") != "deny"
        ):
            raise ConfigError("OpenRouter needs zdr: true and data_collection: deny", route=name)
    for key, m in cfg.models.items():
        if m.route not in cfg.routes:
            raise ConfigError("unknown route", model=key, route=m.route)
        if cfg.routes[m.route].kind == "ollama" and "cloud" in m.id:
            raise ConfigError("cloud model names are refused on a local route", model=key)
        _check_provider(key, m, cfg.routes[m.route])
    for rname, role in cfg.roles.items():
        _check_chains(rname, role)
        chained = [m for chain in role.chains.values() for m in chain.models]
        for ref in [role.primary, *role.fallback, *role.candidates, *chained]:
            if ref not in cfg.models:
                raise ConfigError("unknown model", role=rname, model=ref)


def load_config(path: Path) -> ModelsConfig:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        raw["schema_"] = raw.pop("schema", None)
        cfg = ModelsConfig.model_validate(raw)
    except (OSError, AttributeError, yaml.YAMLError) as exc:
        raise ConfigError("cannot read the models file", file=path.name, kind=type(exc).__name__) from exc
    except ValidationError as exc:
        first = exc.errors()[0]
        loc = ".".join(str(p) for p in first["loc"])
        raise ConfigError(
            "models file breaks the heritage or allowlist policy", field=loc, problem=first["msg"]
        ) from exc
    _check_policy(cfg)
    return cfg
