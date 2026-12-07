"""Choose the model of a role from a requested model reference and the keys in the environment.

No request gives the role's primary. A model on a route whose key is not set gives the primary, marked as a
fallback with the reason. A model that is not in `models.yaml` stops the choice.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass

from caseshared.gateway.config import ConfigError, ModelsConfig


class SelectionError(ConfigError):
    """The requested model is not in `models.yaml`."""


@dataclass(frozen=True)
class Selection:
    ref: str
    route: str
    fell_back: bool = False
    reason: str = ""
    default: bool = True

    def notice(self) -> str:
        return f"model: {self.reason}; using {self.ref}"


def select_model(config: ModelsConfig, role: str, requested: str | None, env: Mapping[str, str]) -> Selection:
    primary = config.role(role).primary
    if not requested:
        return Selection(primary, config.models[primary].route)
    if requested not in config.models:
        raise SelectionError(f"unknown model {requested}")
    entry = config.models[requested]
    key_env = config.routes[entry.route].key_env
    if key_env and not env.get(key_env):
        return Selection(primary, config.models[primary].route, True, f"{key_env} not set")
    return Selection(requested, entry.route, default=requested == primary)


def results_slug(ref: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", ref)
