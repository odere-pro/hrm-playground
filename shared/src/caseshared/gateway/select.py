"""Choose the model of a role from a requested model reference or a named chain, and the keys in the environment.

No request gives the role's primary. A model on a route whose key is not set gives the primary, marked as a
fallback with the reason. A model that is not in `models.yaml` stops the choice. A chain is an ordered list of models,
each with a switch time but the last. A model whose key is not set is left out of the chain, with the reason.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass

from caseshared.gateway.config import ConfigError, ModelsConfig


class SelectionError(ConfigError):
    """The requested model or chain is not in `models.yaml`."""


@dataclass(frozen=True)
class Selection:
    ref: str
    route: str
    fell_back: bool = False
    reason: str = ""
    default: bool = True
    fallback: tuple[str, ...] = ()
    switch_after_s: tuple[float, ...] = ()
    chain: str = ""

    @property
    def name(self) -> str:
        return f"chain-{self.chain}" if self.chain else self.ref

    def notice(self) -> str:
        return f"model: {self.reason}; using {self.ref}"


def select_model(config: ModelsConfig, role: str, requested: str | None, env: Mapping[str, str]) -> Selection:
    primary = config.role(role).primary
    if not requested:
        return Selection(primary, config.models[primary].route)
    if requested not in config.models:
        raise SelectionError("unknown model", model=requested)
    entry = config.models[requested]
    key_env = config.routes[entry.route].key_env
    if key_env and not env.get(key_env):
        return Selection(primary, config.models[primary].route, True, f"{key_env} not set")
    return Selection(requested, entry.route, default=requested == primary)


def _key_missing(config: ModelsConfig, ref: str, env: Mapping[str, str]) -> str:
    key_env = config.routes[config.models[ref].route].key_env
    return key_env if key_env and not env.get(key_env) else ""


def select_chain(config: ModelsConfig, role: str, name: str, env: Mapping[str, str]) -> Selection:
    chains = config.role(role).chains
    if name not in chains:
        raise SelectionError("unknown chain", chain=name)
    chain = chains[name]
    missing = sorted({k for m in chain.models if (k := _key_missing(config, m, env))})
    steps = [(m, s) for m, s in zip(chain.models, [*chain.switch_after_s, 0.0], strict=True)]
    kept = [(m, s) for m, s in steps if not _key_missing(config, m, env)]
    if not kept:
        raise SelectionError("no model can run; keys not set", chain=name, missing=", ".join(missing))
    refs = tuple(m for m, _ in kept)
    switches = tuple(s for _, s in kept[:-1])
    routes = dict.fromkeys(config.models[m].route for m in refs)
    reason = f"{', '.join(missing)} not set" if missing else ""
    return Selection(refs[0], "+".join(routes), bool(missing), reason, False, refs[1:], switches, name)


def results_slug(ref: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", ref)
