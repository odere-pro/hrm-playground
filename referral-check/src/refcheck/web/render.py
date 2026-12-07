"""Turns one check result into an HTML page. Every value from the result is escaped."""

from __future__ import annotations

from html import escape
from urllib.parse import urlencode

from refcheck.contracts import CheckError, CheckResult, Finding

GP_DECIDES_LINE = "The GP decides. This page lists findings and evidence only."
DEGRADED_LABEL = "Degraded: rules only, the model check did not run."
SEND_ANYWAY_LABEL = "Send anyway"
SENT_LINE = "Send anyway chosen. The GP decided. Nothing was changed."
ERROR_LINE = "No result for this check. Error code:"


def _page(body: str) -> str:
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        "<title>Referral check</title></head><body>"
        f"<h1>Referral check</h1><p>{escape(GP_DECIDES_LINE)}</p>{body}</body></html>"
    )


def _dismiss_href(element: str, dismissed: frozenset[str]) -> str:
    return "/?" + urlencode([("dismissed", name) for name in sorted(dismissed | {element})])


def _finding_html(finding: Finding, dismissed: frozenset[str]) -> str:
    parts = [
        f"<h3>{escape(finding.element)}</h3>",
        f"<p>status: {escape(finding.status)}</p>",
        f"<p>source: {escape(finding.source)}</p>",
    ]
    if finding.evidence is not None:
        parts.append(f"<blockquote>{escape(finding.evidence)}</blockquote>")
    if finding.ehr_hint is not None:
        parts.append(f"<p>record: {escape(finding.ehr_hint)}</p>")
    href = escape(_dismiss_href(finding.element, dismissed), quote=True)
    parts.append(f'<a href="{href}">Dismiss</a>')
    return "<li>" + "".join(parts) + "</li>"


def _send_anyway_form() -> str:
    return (
        f'<form method="post" action="/send-anyway"><button type="submit">{escape(SEND_ANYWAY_LABEL)}</button></form>'
    )


def render_result(result: CheckResult | CheckError, dismissed: frozenset[str]) -> str:
    if isinstance(result, CheckError):
        return _page(f"<p>{escape(ERROR_LINE)} {escape(result.error_code)}</p>{_send_anyway_form()}")
    shown = [f for f in result.findings if f.element not in dismissed]
    hidden = len(result.findings) - len(shown)
    parts = []
    if result.degraded:
        parts.append(f'<p role="status">{escape(DEGRADED_LABEL)}</p>')
    parts.append(f"<p>Findings shown: {len(shown)}. Dismissed from view: {hidden}.</p>")
    parts.append("<ul>" + "".join(_finding_html(f, dismissed) for f in shown) + "</ul>")
    if hidden:
        parts.append('<p><a href="/">Show all findings</a></p>')
    parts.append(_send_anyway_form())
    return _page("".join(parts))


def render_sent() -> str:
    return _page(f'<p>{escape(SENT_LINE)}</p><p><a href="/">Back to findings</a></p>')
