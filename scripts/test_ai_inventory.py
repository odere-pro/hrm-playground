"""Tests for the AI inventory check."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from caseshared.gateway.config import load_config
from scripts import ai_inventory
from scripts.import_rules import load_import_rules

pytestmark = pytest.mark.req("R-M8")

REPO = Path(__file__).resolve().parents[1]
GATEWAY_USE = (
    'ROLE = "extract"\n\n\nasync def {name}(gateway):\n'
    '    return await gateway.run(ROLE, instructions="", user_text="", output_type=dict)\n'
)


def make_repo(tmp_path: Path, owner: str | None = "tech lead", extra: dict[str, str] | None = None) -> Path:
    shutil.copy(REPO / "regkit.toml", tmp_path / "regkit.toml")
    raw = yaml.safe_load((REPO / "models.yaml").read_text(encoding="utf-8"))
    for role in raw["roles"].values():
        role.pop("owner", None)
        if owner:
            role["owner"] = owner
    (tmp_path / "models.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    for rel, text in {"referral-check/src/pkg/use.py": GATEWAY_USE.format(name="one"), **(extra or {})}.items():
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    (tmp_path / "docs").mkdir(exist_ok=True)
    return tmp_path


def site_rows(page: str) -> int:
    return sum(1 for line in page.splitlines() if line.startswith("| `"))


def refresh(root: Path) -> int:
    return ai_inventory.main(["--root", str(root), "--write"])


def test_every_role_in_models_yaml_has_an_owner() -> None:
    cfg = load_config(REPO / "models.yaml")
    assert set(cfg.roles) == {"extract", "classify", "reason", "safety_screen", "second_labeller"}
    assert all(role.owner for role in cfg.roles.values())


def test_every_owner_in_the_page_has_the_assumption_mark() -> None:
    cfg = load_config(REPO / "models.yaml")
    rows = [
        line
        for line in (REPO / "docs/ai-inventory.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("| ")
    ]
    for name, role in cfg.roles.items():
        row = next(r for r in rows if r.startswith(f"| {name} |"))
        assert f"{role.owner} {ai_inventory.ASSUMPTION}" in row
        assert len([c for c in row.strip("|").split("|")]) == 5


def test_repo_page_is_current_and_clean() -> None:
    assert ai_inventory.main(["--root", str(REPO)]) == 0


def test_role_without_owner_exits_1(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = make_repo(tmp_path, owner=None)
    assert refresh(root) == 1
    assert "no owner" in capsys.readouterr().out


def test_extra_call_site_adds_one_row(tmp_path: Path) -> None:
    root = make_repo(tmp_path)
    cfg = load_config(root / "models.yaml")
    rules = load_import_rules(root)
    base, _ = ai_inventory.scan_code(root, rules)
    (root / "ticket-radar/src/pkg").mkdir(parents=True)
    (root / "ticket-radar/src/pkg/more.py").write_text(GATEWAY_USE.format(name="two"), encoding="utf-8")
    more, bypasses = ai_inventory.scan_code(root, rules)
    assert len(more) == len(base) + 1 and not bypasses
    assert site_rows(ai_inventory.render(cfg, more)) == site_rows(ai_inventory.render(cfg, base)) + 1


def test_direct_provider_call_outside_gateway_exits_1(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = make_repo(tmp_path, extra={"shared/src/pkg/bad.py": "import openai\n"})
    assert refresh(root) == 1
    assert "outside the gateway" in capsys.readouterr().out


def test_stale_page_exits_1(tmp_path: Path) -> None:
    root = make_repo(tmp_path)
    assert refresh(root) == 0
    assert ai_inventory.main(["--root", str(root)]) == 0
    (root / "docs/ai-inventory.md").write_text("old\n", encoding="utf-8")
    assert ai_inventory.main(["--root", str(root)]) == 1


def test_unknown_role_in_call_site_exits_1(tmp_path: Path) -> None:
    root = make_repo(
        tmp_path, extra={"shared/src/pkg/odd.py": GATEWAY_USE.replace("extract", "nope").format(name="odd")}
    )
    assert refresh(root) == 1


@pytest.mark.parametrize(
    ("text", "exit_code"),
    [
        ("from pydantic_ai.models import Model\n", 0),
        ("from pydantic_ai.models.openai import OpenAIModel\n", 1),
        ("from pydantic_ai.providers.openai import OpenAIProvider\n", 1),
        ("from pydantic_ai.models.brandnew import Thing\n", 1),
        ("from langchain_community import x\n", 1),
    ],
)
def test_shared_import_rule_outside_the_factory(tmp_path: Path, text: str, exit_code: int) -> None:
    root = make_repo(tmp_path, extra={"shared/src/pkg/imp.py": text})
    assert refresh(root) == exit_code


GATEWAY_FILE = "shared/src/caseshared/gateway/other.py"


@pytest.mark.parametrize(
    ("rel", "text", "exit_code"),
    [
        (GATEWAY_FILE, "import openai\n", 1),
        ("shared/src/caseshared/gateway/factory.py", "import openai\n", 0),
        (GATEWAY_FILE, "import httpx\n", 0),
        ("shared/src/pkg/net.py", "import httpx\n", 1),
        ("shared/src/pkg/net.py", "x = requests.get(u)\n", 1),
    ],
)
def test_provider_rule_is_factory_only_and_http_rule_is_gateway_dir(
    tmp_path: Path, rel: str, text: str, exit_code: int
) -> None:
    root = make_repo(tmp_path, extra={rel: text})
    assert refresh(root) == exit_code


def test_missing_http_keys_fail_closed(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = make_repo(tmp_path)
    lines = (root / "regkit.toml").read_text().splitlines()
    (root / "regkit.toml").write_text("\n".join(x for x in lines if not x.startswith("http_client_pattern")))
    assert refresh(root) == 1
    assert "http_client_pattern" in capsys.readouterr().out


def test_the_http_rule_lives_only_in_regkit_toml() -> None:
    for rel in ("scripts/ai_inventory.py", ".claude/hooks/gateway_guard.py"):
        text = (REPO / rel).read_text()
        assert "httpx" not in text and "urllib" not in text and "aiohttp" not in text


def test_testkit_with_the_function_model_exits_0(tmp_path: Path) -> None:
    root = make_repo(tmp_path, extra={"shared/src/pkg/testkit.py": "from pydantic_ai.models.function import X\n"})
    assert refresh(root) == 0


@pytest.mark.parametrize(
    "toml",
    [
        "[project]\n",
        '[imports]\nmodels_allowlist = ["Model"]\n',
        '[imports]\nprovider_pattern = "("\nmodels_allowlist = ["x"]\n',
    ],
)
def test_missing_or_invalid_import_section_fails_closed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], toml: str
) -> None:
    root = make_repo(tmp_path)
    base = (root / "regkit.toml").read_text().split("[imports]")[0]
    (root / "regkit.toml").write_text(base + toml.replace("[project]\n", ""))
    assert refresh(root) == 1
    out = capsys.readouterr().out
    assert "regkit.toml [imports]" in out and "Traceback" not in out


def test_the_provider_rule_lives_only_in_regkit_toml() -> None:
    text = (REPO / "scripts/ai_inventory.py").read_text()
    assert "langchain_" not in text and "anthropic|" not in text and "providers" not in text
