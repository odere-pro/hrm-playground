"""The FastAPI page that shows one check result (R-S1). It calls no model and holds no check logic."""

from __future__ import annotations

from collections.abc import Callable
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

from refcheck.contracts import CheckError, CheckResult
from refcheck.web.render import render_result, render_sent

ResultSource = Callable[[], CheckResult | CheckError]


def create_app(source: ResultSource) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/", response_class=HTMLResponse)
    def show(dismissed: Annotated[list[str] | None, Query()] = None) -> str:
        return render_result(source(), frozenset(dismissed or ()))

    @app.post("/send-anyway", response_class=HTMLResponse)
    def send_anyway() -> str:
        return render_sent()

    return app
