"""The names of the results file and the calls file of one eval run.

The default model writes `RESULTS.md` and `calls.jsonl`. Another model adds its slug, for example
`RESULTS.openrouter-mistral-small-2603.md`, so one model never overwrites the results of another.
A sample-only run adds `sample`. The summary for `compare` is `metrics.json`, named the same way.
"""

from __future__ import annotations


def _name(stem: str, ext: str, sample: bool, slug: str) -> str:
    return ".".join([stem, *(["sample"] if sample else []), *([slug] if slug else []), ext])


def summary_name(sample: bool, slug: str = "") -> str:
    return _name("metrics", "json", sample, slug)


def output_names(sample: bool, slug: str = "") -> tuple[str, str]:
    return _name("RESULTS", "md", sample, slug), _name("calls", "jsonl", sample, slug)
