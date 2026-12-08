"""The eval task and the rules-only baseline: both run the real check on a case bundle (R-M11).

The model task goes through `wiring.check_bundle` and the gateway. A recording gateway keeps each call's usage
and answer. Time is pinned to the generator base date, so lab ages match the labels. Traces hold no content.
The model timeout is 60 s, not the 10 s of production, so a slow model is scored on its answers; the 10 s
fallback is tested in `src/refcheck/test_degraded.py` (R-M9). `model_selection` tells the eval runner which model
runs, from `CASE_MODEL`, like the CLI.
"""

from __future__ import annotations

import asyncio
import os
import secrets
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic_ai.models.instrumented import InstrumentationSettings

from caseshared.audit.audit import ENV_KEY
from caseshared.evals.calls import Traced, traced
from caseshared.evals.cases import Case
from caseshared.gateway.client import Gateway, GatewayResult
from caseshared.gateway.select import Selection
from caseshared.privacy.mask import mask
from evaltask.output import NO_QUOTES, CheckOutput, QuoteCount
from refcheck.contracts import CheckResult
from refcheck.extract.call import PROMPT_VERSION as PROMPT_VERSION
from refcheck.extract.schema import ExtractResult
from refcheck.fhir.bundle import load_referral
from refcheck.merge.findings import merge_findings
from refcheck.rules.assemble import assemble
from refcheck.rules.checklist import CHECKLIST_PATH, load_checklist
from refcheck.rules.record import record_findings
from refcheck.wiring import Deps, check_bundle, default_deps, model_choice, read_bundle

APP_ROOT = Path(__file__).resolve().parents[2]
EVAL_NOW = datetime(2026, 11, 28, 9, 0, tzinfo=UTC)
EVAL_AUDIT_PATH = APP_ROOT / "out" / "eval-audit.jsonl"
EVAL_USER = "eval"
KEY_BYTES = 16
EVAL_TIMEOUT_S = 60.0


@dataclass(frozen=True)
class PinnedClock:
    at: datetime = EVAL_NOW

    def now(self) -> datetime:
        return self.at


class RecordingGateway(Gateway):
    """A gateway that keeps every result it returns, so the task can report usage and score quotes."""

    def __init__(self, base: Gateway) -> None:
        super().__init__(
            base.config,
            model_override=base.override,
            model_ref=base.ref,
            timeout_s=base.timeout_s,
            fallback=base.fallback,
            switch_after_s=base.switch_after_s,
            instrument=base.instrument,
            env=base.env,
        )
        self.results: list[GatewayResult[Any]] = []

    async def run(self, role: str, **kwargs: Any) -> GatewayResult[Any]:
        result: GatewayResult[Any] = await super().run(role, **kwargs)
        self.results.append(result)
        return result


def model_selection() -> Selection:
    """The model this eval runs, read by `caseshared.evals.run` for the report and the results file name."""
    return model_choice()


def eval_deps() -> Deps:
    """Production dependencies with traces that hold no content, a pinned clock and a private audit file."""
    os.environ.setdefault(ENV_KEY, secrets.token_hex(KEY_BYTES))
    base = default_deps()
    gateway = Gateway(
        base.gateway.config,
        model_ref=base.gateway.ref,
        timeout_s=EVAL_TIMEOUT_S,
        fallback=base.gateway.fallback,
        switch_after_s=base.gateway.switch_after_s,
        instrument=InstrumentationSettings(include_content=False),
    )
    return replace(base, gateway=gateway, clock=PinnedClock(), audit_path=EVAL_AUDIT_PATH, user=EVAL_USER)


def _normal(text: str) -> str:
    return " ".join(text.split())


def _quote_counts(
    results: list[GatewayResult[Any]], result: CheckResult, masked_text: str
) -> tuple[QuoteCount, QuoteCount]:
    text = _normal(masked_text)
    asked = [a for r in results if isinstance(r.output, ExtractResult) for a in r.output.elements if a.quote]
    before = sum(_normal(a.quote or "") in text for a in asked)
    kept = [f.evidence for f in result.findings if f.source == "ai" and f.evidence]
    after = sum(_normal(q) in text for q in kept)
    return (before, len(asked)), (after, len(kept))


def build_task(deps_factory: Callable[[], Deps]) -> Callable[[Case], Any]:
    """An eval task that checks the case bundle with deps from ``deps_factory``; the real one uses `eval_deps`."""

    async def run_check(case: Case) -> Traced:
        path = APP_ROOT / str(case.bundle)
        deps = deps_factory()
        gateway = RecordingGateway(deps.gateway)
        result = await asyncio.to_thread(check_bundle, path, replace(deps, gateway=gateway))
        if not isinstance(result, CheckResult):
            return traced(CheckOutput(result), *gateway.results)
        masked = mask(load_referral(deps.read_bundle(path)).text).text
        before, after = _quote_counts(gateway.results, result, masked)
        return traced(CheckOutput(result, before, after), *gateway.results)

    return run_check


async def run_rules_only(case: Case) -> Traced:
    """The baseline: record rules and the checklist, no model. The same findings as a degraded check."""
    checklist = load_checklist(CHECKLIST_PATH)
    referral = load_referral(read_bundle(APP_ROOT / str(case.bundle)))
    findings = merge_findings(checklist, record_findings(referral, checklist, EVAL_NOW), None)
    result = assemble(referral, checklist, findings, degraded=True)
    return traced(CheckOutput(result, NO_QUOTES, NO_QUOTES))


run_check = build_task(eval_deps)
