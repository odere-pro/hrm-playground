"""OpenTelemetry for model calls, content-free, written to a local JSONL file.

The spike showed default PydanticAI spans hold prompt text; `include_content=False` removes it.
No hosted backend: spans stay on this machine.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path

from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult
from pydantic_ai.models.instrumented import InstrumentationSettings


class JsonlSpanExporter(SpanExporter):
    """One JSON line per finished span: name, timings and attributes."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            for s in spans:
                row = {
                    "name": s.name,
                    "start": s.start_time,
                    "end": s.end_time,
                    "attributes": {k: str(v) for k, v in (s.attributes or {}).items()},
                }
                f.write(json.dumps(row) + "\n")
        return SpanExportResult.SUCCESS


@contextmanager
def tracing(exporter: SpanExporter) -> Iterator[InstrumentationSettings]:
    """Yield instrumentation settings that never include prompt or completion content."""
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    try:
        yield InstrumentationSettings(tracer_provider=provider, include_content=False)
    finally:
        provider.shutdown()
