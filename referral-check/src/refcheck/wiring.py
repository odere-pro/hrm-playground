"""The only composition root. Builds the check from fhir, rules, extract, validate and merge.

Built: bundle reader (R-M1), checklist (R-M2), record check (R-M3), the model step (R-M4 to R-M6), the merge of record
and text (R-M7), the output contract (R-M8), the 10 s model timeout with a rules-only fallback (R-M9), one audit line
per check (R-M10) and the injection rules (R-M12). Dependencies come in through `Deps`, so outcome tests call the same
entry point as production with a fake gateway, a fixed clock and a fixture reader.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import time
import uuid
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from caseshared.audit.audit import AuditWriter
from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from caseshared.gateway.select import Selection, SelectionError, select_chain, select_model
from refcheck.audit_line import CHECK_FAILED, MISSING_KEY, Call, Outcome, audit_event, env_audit_key
from refcheck.contracts import CheckError, CheckResult
from refcheck.extract.call import PROMPT_VERSION, ROLE, extract
from refcheck.extract.schema import ElementStatus
from refcheck.fhir.bundle import BAD_BUNDLE, BundleError, load_referral
from refcheck.merge.findings import merge_findings
from refcheck.rules.assemble import assemble
from refcheck.rules.checklist import BAD_CHECKLIST, CHECKLIST_PATH, ChecklistError, load_checklist
from refcheck.rules.record import record_findings
from refcheck.validate.question import check_question
from refcheck.validate.quotes import check_quotes

APP_ROOT = Path(__file__).resolve().parents[2]
MODELS_PATH = APP_ROOT.parent / "models.yaml"
AUDIT_PATH = APP_ROOT / "out" / "audit.jsonl"
DEFAULT_USER = "cli"
MODEL_TIMEOUT_S = 10.0
MODEL_ENV = "CASE_MODEL"
CHAIN_ENV = "CASE_CHAIN"


class Clock(Protocol):
    """Anything that tells the time."""

    def now(self) -> datetime: ...


class SystemClock:
    """The wall clock, in UTC."""

    def now(self) -> datetime:
        return datetime.now(UTC)


def read_bundle(path: Path) -> dict[str, Any]:
    """Read one FHIR bundle file as a plain dict."""
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def new_request_id() -> str:
    """A fresh random request id for one check."""
    return uuid.uuid4().hex


@dataclass(frozen=True)
class Deps:
    """What the check needs from outside: the model door, the time, a bundle reader, the audit file and ids."""

    gateway: Gateway
    clock: Clock
    read_bundle: Callable[[Path], dict[str, Any]]
    checklist_path: Path = CHECKLIST_PATH
    audit_path: Path = AUDIT_PATH
    user: str = DEFAULT_USER
    new_request_id: Callable[[], str] = field(default=new_request_id)


def model_choice(env: Mapping[str, str] | None = None) -> Selection:
    """The extract model that `CASE_MODEL` asks for, or the chain that `CASE_CHAIN` names; else the primary."""
    source = os.environ if env is None else env
    model, chain = source.get(MODEL_ENV), source.get(CHAIN_ENV)
    if model and chain:
        raise SelectionError("set MODEL or CHAIN, not both")
    if chain:
        return select_chain(load_config(MODELS_PATH), ROLE, chain, source)
    return select_model(load_config(MODELS_PATH), ROLE, model, source)


def local_model_id(env: Mapping[str, str] | None = None) -> str:
    """The Ollama id of the first local model in the choice, a chain's last resort included; else empty."""
    cfg, choice = load_config(MODELS_PATH), model_choice(env)
    local = [cfg.models[m].id for m in (choice.ref, *choice.fallback) if cfg.models[m].route == "local"]
    return local[0] if local else ""


def default_deps() -> Deps:
    """Production dependencies: the gateway on the chosen model, the wall clock and the file reader."""
    choice = model_choice()
    if choice.fell_back:
        print(choice.notice(), file=sys.stderr)
    return Deps(
        gateway=Gateway(
            load_config(MODELS_PATH),
            model_ref=choice.ref,
            timeout_s=MODEL_TIMEOUT_S,
            fallback=choice.fallback if choice.chain else None,
            switch_after_s=choice.switch_after_s,
        ),
        clock=SystemClock(),
        read_bundle=read_bundle,
    )


def check_bundle(bundle_path: Path, deps: Deps | None = None) -> CheckResult | CheckError:
    """Check one FHIR bundle file, write one audit line, and return the findings or an error code."""
    deps = deps or default_deps()
    start = time.perf_counter()
    key = env_audit_key()
    outcome = Outcome(CheckError(error_code=CHECK_FAILED))
    try:
        outcome = _check(bundle_path, deps) if key is not None else Outcome(CheckError(error_code=MISSING_KEY))
    finally:
        call = Call(
            user=deps.user,
            request_id=deps.new_request_id(),
            at=deps.clock.now(),
            latency_ms=int((time.perf_counter() - start) * 1000),
        )
        AuditWriter(deps.audit_path).write(audit_event(outcome, call, key))
    return outcome.result


def _validated(elements: Sequence[ElementStatus], masked_text: str) -> tuple[ElementStatus, ...]:
    return check_question(check_quotes(elements, masked_text))


def _check(bundle_path: Path, deps: Deps) -> Outcome:
    try:
        checklist = load_checklist(deps.checklist_path)
    except ChecklistError:
        return Outcome(CheckError(error_code=BAD_CHECKLIST))
    try:
        referral = load_referral(deps.read_bundle(bundle_path))
    except (BundleError, ValueError, OSError):
        return Outcome(CheckError(error_code=BAD_BUNDLE), rules=checklist.version)
    extraction = asyncio.run(extract(deps.gateway, referral.text, checklist.names()))
    answers = None if extraction.result is None else _validated(extraction.result.elements, extraction.masked_text)
    findings = merge_findings(checklist, record_findings(referral, checklist, deps.clock.now()), answers)
    result = assemble(
        referral,
        checklist,
        findings,
        degraded=extraction.degraded,
        prompt=PROMPT_VERSION,
        model=extraction.model,
    )
    return Outcome(result, referral.patient_ref, checklist.version, extraction)
