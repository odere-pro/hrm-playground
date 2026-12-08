from pathlib import Path

import pytest
import yaml

from caseshared.gateway.config import ConfigError, load_config

pytestmark = pytest.mark.req("SH-GATEWAY")

HERITAGE = {
    "open_weights": True,
    "maker": "Mistral AI",
    "jurisdiction": "FR",
    "licence": "Apache-2.0",
    "card": "https://huggingface.co/mistralai",
    "data_retention": "zdr",
}
BASE = {
    "schema": "models",
    "version": 1,
    "defaults": {"temperature": 0, "timeout_s": 8, "retries": 2},
    "routes": {
        "local": {"kind": "ollama", "base_url": "http://localhost:11434/v1"},
        "openrouter": {
            "kind": "openrouter",
            "base_url": "https://openrouter.ai/api/v1",
            "key_env": "ROUTER_API_KEY",
            "provider": {"data_collection": "deny", "zdr": True},
        },
    },
    "models": {
        "local/gemma4:e4b-mlx": {
            "route": "local",
            "id": "gemma4:e4b-mlx",
            "heritage": {**HERITAGE, "maker": "Google", "data_retention": "local"},
        },
        "openrouter/mistral-small": {"route": "openrouter", "id": "mistralai/mistral-small-2603", "heritage": HERITAGE},
    },
    "roles": {"extract": {"primary": "local/gemma4:e4b-mlx", "candidates": ["openrouter/mistral-small"]}},
}


def _write(tmp_path: Path, data: dict[str, object]) -> Path:
    p = tmp_path / "models.yaml"
    p.write_text(yaml.safe_dump(data))
    return p


def test_valid_config_loads(tmp_path: Path) -> None:
    cfg = load_config(_write(tmp_path, BASE))
    assert cfg.role("extract").primary == "local/gemma4:e4b-mlx"


def test_host_off_the_allowlist_is_refused(tmp_path: Path) -> None:
    bad = {**BASE, "routes": {**BASE["routes"], "local": {"kind": "ollama", "base_url": "http://10.0.0.5:11434/v1"}}}  # type: ignore[dict-item]
    with pytest.raises(ConfigError, match="allowlist"):
        load_config(_write(tmp_path, bad))


def test_openrouter_without_zdr_is_refused(tmp_path: Path) -> None:
    routes = dict(BASE["routes"])  # type: ignore[call-overload]
    routes["openrouter"] = {**routes["openrouter"], "provider": {"data_collection": "allow", "zdr": False}}
    with pytest.raises(ConfigError, match="zdr"):
        load_config(_write(tmp_path, {**BASE, "routes": routes}))


def test_model_without_heritage_is_refused(tmp_path: Path) -> None:
    models = dict(BASE["models"])  # type: ignore[call-overload]
    models["openrouter/mistral-small"] = {"route": "openrouter", "id": "x/y", "heritage": {}}
    with pytest.raises(ConfigError, match="heritage"):
        load_config(_write(tmp_path, {**BASE, "models": models}))


def test_cloud_model_on_local_route_is_refused(tmp_path: Path) -> None:
    models = {
        "local/x": {
            "route": "local",
            "id": "gpt-oss:120b-cloud",
            "heritage": dict(HERITAGE),
        }
    }
    with pytest.raises(ConfigError, match="cloud"):
        load_config(_write(tmp_path, {**BASE, "models": models, "roles": {}}))


def test_unknown_role_raises(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="role"):
        load_config(_write(tmp_path, BASE)).role("nope")


def test_repo_models_yaml_is_valid() -> None:
    root = Path(__file__).resolve().parents[4]
    cfg = load_config(root / "models.yaml")
    assert cfg.roles


def test_a_negative_or_unsourced_price_is_refused(tmp_path: Path) -> None:
    models = dict(BASE["models"])  # type: ignore[call-overload]
    key = next(iter(models))
    for price in (
        {"input_usd_per_mtok": -1, "output_usd_per_mtok": 0, "source": "x"},
        {"input_usd_per_mtok": 0.05, "output_usd_per_mtok": 0.2},
    ):
        models[key] = {**models[key], "price": price}
        with pytest.raises(ConfigError):
            load_config(_write(tmp_path, {**BASE, "models": models}))


def test_repo_prices_name_their_source() -> None:
    root = Path(__file__).resolve().parents[4]
    priced = {k: m.price for k, m in load_config(root / "models.yaml").models.items() if m.price}
    assert priced
    assert all(p.source for p in priced.values())


def _with_router_model(provider: dict[str, object], route: str = "openrouter") -> dict[str, object]:
    entry = {"route": route, "id": "google/gemma-4-26b-a4b-it", "heritage": HERITAGE, "provider": provider}
    return {**BASE, "models": {**BASE["models"], "openrouter/pinned": entry}}  # type: ignore[dict-item]


def test_a_model_can_pin_one_provider(tmp_path: Path) -> None:
    pin = {"order": ["google-vertex"], "allow_fallbacks": False}
    cfg = load_config(_write(tmp_path, _with_router_model(pin)))
    assert cfg.models["openrouter/pinned"].provider == pin


@pytest.mark.parametrize("loose", [{"zdr": False}, {"data_collection": "allow"}])
def test_a_model_cannot_loosen_the_route_policy(tmp_path: Path, loose: dict[str, object]) -> None:
    with pytest.raises(ConfigError, match="route policy"):
        load_config(_write(tmp_path, _with_router_model(loose)))


def test_a_provider_pin_on_a_local_route_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="OpenRouter"):
        load_config(_write(tmp_path, _with_router_model({"order": ["x"]}, route="local")))


def test_role_owner_is_optional_and_loaded(tmp_path: Path) -> None:
    roles = {"extract": {**BASE["roles"]["extract"], "owner": "tech lead"}}  # type: ignore[index]
    assert load_config(_write(tmp_path, {**BASE, "roles": roles})).role("extract").owner == "tech lead"
    assert load_config(_write(tmp_path, BASE)).role("extract").owner is None
