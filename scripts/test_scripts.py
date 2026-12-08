"""Tests for check_docs, doctor and export_rewrite."""

from __future__ import annotations

import hashlib
import tomllib
import zipfile
from pathlib import Path

import pytest

from scripts import brief_check, check_docs, doctor, export_rewrite

pytestmark = pytest.mark.req("SH-SCRIPTS")


def test_check_docs_finds_broken_link_and_fence(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("[ok](b.md) [bad](missing.md) [web](https://x.y)\n```\n[skip](nope.md)\n```\n")
    (tmp_path / "b.md").write_text("```\nopen\n")
    problems = [p for f in check_docs.md_files(tmp_path) for p in check_docs.check_file(f, tmp_path)]
    assert any("broken link missing.md" in p for p in problems)
    assert any("unclosed code fence" in p for p in problems)
    assert not any("nope.md" in p for p in problems)
    assert check_docs.main(["--root", str(tmp_path)]) == 1


def test_check_docs_skips_links_into_an_app_the_export_leaves_out(tmp_path: Path) -> None:
    (tmp_path / "devkit.toml").write_text('[project]\napps = ["referral-check"]\n')
    (tmp_path / "referral-check").mkdir()
    (tmp_path / "a.md").write_text("[gone](ticket-radar/AGENTS.md) [here](referral-check/missing.md)\n")
    problems = check_docs.check_file(tmp_path / "a.md", tmp_path)
    assert problems == ["a.md:1: broken link referral-check/missing.md"]


def test_doctor_reports_names_not_values() -> None:
    out, ok = doctor.lines({"ROUTER_API_KEY": "secret-value"}, {"gemma4:e4b-mlx"}, lambda t: "/bin/" + t)
    text = "\n".join(out)
    assert ok and "secret-value" not in text and "ROUTER_API_KEY set" in text
    out, ok = doctor.lines({}, None, lambda t: None)
    assert not ok and any("not reachable" in line for line in out)
    assert "no  ROUTER_API_KEY missing (OpenRouter route off; the local route still works)" in out


def test_doctor_reports_the_audit_key_without_its_value() -> None:
    which = lambda t: "/bin/" + t  # noqa: E731
    out, ok = doctor.lines({"AUDIT_HMAC_KEY": "audit-secret"}, {"gemma4:e4b-mlx"}, which)
    text = "\n".join(out)
    assert ok and "audit-secret" not in text
    assert any(line.startswith("ok ") and "AUDIT_HMAC_KEY set" in line for line in out)
    out, ok = doctor.lines({}, {"gemma4:e4b-mlx"}, which)
    missing = next(line for line in out if "AUDIT_HMAC_KEY" in line)
    assert ok and missing.startswith("no ") and "openssl rand -hex 32" in missing


def test_doctor_reads_needed_models_and_handles_no_server() -> None:
    assert "gemma4:e4b-mlx" in doctor.needed_local_models()
    assert doctor.local_models(lambda url: b'{"models": [{"name": "m"}]}') == {"m"}

    def down(url: str) -> bytes:
        raise OSError("refused")

    assert doctor.local_models(down) is None


def test_doctor_calls_a_tool_that_does_not_run_missing() -> None:
    assert doctor.usable("git") is not None
    assert doctor.usable("no-such-tool-xyz") is None
    assert doctor.usable("false") is None


def test_doctor_accepts_a_version_line_with_any_exit_and_rejects_a_missing_interpreter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ok, broken = tmp_path / "ok-tool", tmp_path / "broken-tool"
    ok.write_text("#!/bin/sh\necho 'ok-tool v1.2.3'\nexit 1\n")
    broken.write_text("#!/no/such/interpreter\necho v1\n")
    for f in (ok, broken):
        f.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    assert doctor.usable("ok-tool") == str(ok)
    assert doctor.usable("broken-tool") is None


def test_export_rewrite_keeps_one_app_and_vendors_the_kit(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in ("pyproject.toml", "shared/pyproject.toml", "devkit.toml", "Makefile"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text((root / rel).read_text())
    assert export_rewrite.main(["--dest", str(tmp_path), "--app", "referral-check"]) == 0
    top = tomllib.loads((tmp_path / "pyproject.toml").read_text())
    assert top["tool"]["uv"]["workspace"]["members"] == ["shared", "referral-check"]
    assert top["project"]["dependencies"] == ["caseshared", "refcheck"]
    assert top["tool"]["uv"]["sources"]["agentic-dev-kit"]["path"] == "vendor/agentic-dev-kit"
    assert "radar" not in top["tool"]["uv"]["sources"]
    assert not any("ticket-radar" in p for p in top["tool"]["mypy"]["files"])
    shared = tomllib.loads((tmp_path / "shared/pyproject.toml").read_text())
    assert shared["tool"]["uv"]["sources"]["agentic-dev-kit"]["path"] == "../vendor/agentic-dev-kit"
    kit = tomllib.loads((tmp_path / "devkit.toml").read_text())
    assert kit["project"]["apps"] == ["referral-check"] and "vendor" in kit["lints"]["skip"]
    make = (tmp_path / "Makefile").read_text()
    assert "label-check APP=ticket-radar" not in make and "\nexport:" in make


def test_the_kit_installs_from_the_pushed_v0_3_0_tag() -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in ("pyproject.toml", "shared/pyproject.toml"):
        source = tomllib.loads((root / rel).read_text())["tool"]["uv"]["sources"]["agentic-dev-kit"]
        assert source == {"git": "https://github.com/odere-pro/agentic-dev-kit", "tag": "v0.3.0"}


EXTERNAL_RELS = '<Relationship TargetMode="External"/>' * 2
BODY_TEXT = "visible body words"
BODY_XML = (
    '<w:document xmlns:w="w"><w:body><w:p><w:r>{props}<w:t>' + BODY_TEXT + "</w:t></w:r></w:p></w:body></w:document>"
)


def _docx(tmp_path: Path, run_props: str = "", extra: dict[str, str] | None = None) -> Path:
    path = tmp_path / "brief.docx"
    with zipfile.ZipFile(path, "w") as package:
        package.writestr("word/document.xml", BODY_XML.format(props=run_props))
        for name, content in (extra or {}).items():
            package.writestr(name, content)
    return path


def _source_check(tmp_path: Path, digest: str) -> Path:
    path = tmp_path / "source-check.md"
    path.write_text(f"| Item | Value |\n|---|---|\n| SHA-256 | `{digest}` |\n")
    return path


def _run(docx: Path, source: Path) -> int:
    return brief_check.main([str(docx), "--source-check", str(source)])


def _digest(docx: Path) -> str:
    return hashlib.sha256(docx.read_bytes()).hexdigest()


def test_brief_check_reports_a_planted_marker_with_its_count(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    docx = _docx(tmp_path, run_props="<w:rPr><w:vanish/></w:rPr>")
    code = _run(docx, _source_check(tmp_path, _digest(docx)))
    assert code == 1
    assert "marker w:vanish: 1" in capsys.readouterr().out
    assert brief_check.scan(docx) == {"w:vanish": 1}


def test_brief_check_clean_docx_exits_zero_with_no_markers(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    docx = _docx(tmp_path, run_props='<w:rPr><w:vanish w:val="0"/></w:rPr>')
    assert brief_check.scan(docx) == {}
    assert _run(docx, _source_check(tmp_path, _digest(docx))) == 0
    out = capsys.readouterr().out
    assert "markers: 0" in out and "hash: match" in out


def test_brief_check_hash_mismatch_exits_non_zero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    docx = _docx(tmp_path)
    assert _run(docx, _source_check(tmp_path, "0" * 64)) == 1
    assert "hash: MISMATCH" in capsys.readouterr().out


def test_brief_check_output_holds_no_body_text(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    docx = _docx(tmp_path, run_props="<w:rPr><w:webHidden/></w:rPr>")
    _run(docx, _source_check(tmp_path, _digest(docx)))
    out = capsys.readouterr().out
    assert BODY_TEXT not in out
    assert all(line.split(":")[0] in {"sha256", "hash", "markers", "marker webHidden"} for line in out.splitlines())


MARKER_CASES = {
    "w:vanish": ("<w:rPr><w:vanish/></w:rPr>", {}),
    "webHidden": ("<w:rPr><w:webHidden/></w:rPr>", {}),
    "comments": ("", {"word/comments.xml": "<w:comments/>"}),
    "w:ins": ('<w:ins w:id="1"/>', {}),
    "vbaProject": ("", {"word/vbaProject.bin": "x"}),
    "TargetMode=External": ("", {"word/_rels/document.xml.rels": '<Relationship TargetMode="External"/>'}),
}


@pytest.mark.parametrize("name", list(MARKER_CASES))
def test_brief_check_reports_each_marker_kind_with_count_one(
    name: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    props, extra = MARKER_CASES[name]
    docx = _docx(tmp_path, run_props=props, extra=extra)
    code = _run(docx, _source_check(tmp_path, _digest(docx)))
    assert code == brief_check.EXIT_FINDING
    assert f"marker {name}: 1" in capsys.readouterr().out
    assert brief_check.scan(docx) == {name: 1}


def test_brief_check_unreadable_input_gives_error_code_line_and_no_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    not_a_zip = tmp_path / "bad.docx"
    not_a_zip.write_text("plain")
    assert _run(not_a_zip, _source_check(tmp_path, "0" * 64)) == brief_check.EXIT_UNREADABLE
    captured = capsys.readouterr()
    assert "error 2" in captured.out and "Traceback" not in captured.out + captured.err
    assert captured.err == ""
    assert _run(tmp_path / "missing.docx", _source_check(tmp_path, "0" * 64)) == brief_check.EXIT_UNREADABLE


def test_brief_check_missing_stored_hash_is_a_finding(tmp_path: Path) -> None:
    docx = _docx(tmp_path)
    source = tmp_path / "none.md"
    source.write_text("no hash row here\n")
    assert brief_check.stored_hash(source) is None
    assert _run(docx, source) == 1


MOVED_TO_THE_KIT = ("changed_files", "import_rules")


@pytest.mark.parametrize("name", MOVED_TO_THE_KIT)
def test_a_script_the_kit_now_gives_is_gone_from_scripts(name: str) -> None:
    assert not (Path(__file__).resolve().parent / f"{name}.py").exists()


def test_changed_files_comes_from_the_kit() -> None:
    from devkit_lints import changed_files

    assert callable(changed_files.changed_files)
