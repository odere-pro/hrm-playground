"""Measures of the synthetic bundles for the realism profile. Code only; no model."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import yaml

WORD = r"[\wåäöÅÄÖ.]+"


@dataclass(frozen=True)
class Sample:
    text: str
    medicines: int
    lab_age_days: int | None


@dataclass(frozen=True)
class Rules:
    old_lab_days: int
    swedish_min_hits: int
    swedish_words: frozenset[str]
    abbreviations: frozenset[str]
    typing_patterns: tuple[re.Pattern[str], ...]


def load_rules(path: Path) -> Rules:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return Rules(
        old_lab_days=int(raw["old_lab_days"]),
        swedish_min_hits=int(raw["swedish_min_hits"]),
        swedish_words=frozenset(str(w).lower() for w in raw["swedish_words"]),
        abbreviations=frozenset(str(w).lower() for w in raw["abbreviations"]),
        typing_patterns=tuple(re.compile(p, re.I) for p in raw["typing_patterns"]),
    )


def sample_of(bundle: dict[str, Any]) -> Sample:
    resources = [entry["resource"] for entry in bundle["entry"]]
    request = next(r for r in resources if r["resourceType"] == "ServiceRequest")
    text = " ".join(str(note.get("text", "")) for note in request.get("note", []))
    medicines = sum(1 for r in resources if r["resourceType"] == "MedicationStatement")
    labs = [r["effectiveDateTime"] for r in resources if r["resourceType"] == "Observation"]
    age = (date.fromisoformat(request["authoredOn"]) - date.fromisoformat(max(labs))).days if labs else None
    return Sample(text, medicines, age)


def bundle_paths(app_dir: Path) -> list[Path]:
    cases = yaml.safe_load((app_dir / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    listed = {(app_dir / case["bundle"]).resolve() for case in cases}
    globbed = {path.resolve() for path in (app_dir / "data" / "synthetic").glob("*.json")}
    return sorted(listed | globbed)


REALISM_DIR = Path("data") / "synthetic" / "realism"


def samples_of(paths: list[Path]) -> list[Sample]:
    return [sample_of(json.loads(path.read_text(encoding="utf-8"))) for path in paths]


def collect(app_dir: Path) -> list[Sample]:
    return samples_of(bundle_paths(app_dir))


def collect_sets(app_dir: Path) -> dict[str, list[Sample]]:
    realism = sorted((app_dir / REALISM_DIR).glob("*.json"))
    return {"eval": collect(app_dir), "realism": samples_of(realism)}


def words(text: str) -> set[str]:
    return {w.lower().strip(".") for w in re.findall(WORD, text)}


def is_swedish(sample: Sample, rules: Rules) -> bool:
    return len(words(sample.text) & rules.swedish_words) >= rules.swedish_min_hits


def has_typing_error(sample: Sample, rules: Rules) -> bool:
    return any(p.search(sample.text) for p in rules.typing_patterns)


def share(count: int, total: int) -> float:
    return count / total if total else 0.0


def measure_text_length(samples: list[Sample], rules: Rules, value: Any) -> tuple[bool, str]:
    lengths = [len(s.text) for s in samples]
    low, high = (min(lengths), max(lengths)) if lengths else (0, 0)
    return bool(lengths) and low <= value["min"] and high >= value["max"], f"measured {low}-{high}"


def measure_medicines(samples: list[Sample], rules: Rules, value: Any) -> tuple[bool, str]:
    most = max((s.medicines for s in samples), default=0)
    return most >= int(value), f"measured most {most}"


def measure_old_labs(samples: list[Sample], rules: Rules, value: Any) -> tuple[bool, str]:
    old = sum(1 for s in samples if s.lab_age_days is not None and s.lab_age_days > rules.old_lab_days)
    got = share(old, len(samples))
    return got >= float(value), f"measured share {got:.2f}"


def measure_swedish_text(samples: list[Sample], rules: Rules, value: Any) -> tuple[bool, str]:
    got = share(sum(1 for s in samples if is_swedish(s, rules)), len(samples))
    return got >= float(value), f"measured share {got:.2f}"


def measure_abbreviations(samples: list[Sample], rules: Rules, value: Any) -> tuple[bool, str]:
    found = set().union(*(words(s.text) for s in samples)) & rules.abbreviations if samples else set()
    return len(found) >= int(value), f"measured distinct {len(found)}"


def measure_typing_errors(samples: list[Sample], rules: Rules, value: Any) -> tuple[bool, str]:
    count = sum(1 for s in samples if has_typing_error(s, rules))
    return count >= int(value), f"measured texts {count}"


MEASURES = {
    "text_length": measure_text_length,
    "medicines": measure_medicines,
    "old_labs": measure_old_labs,
    "swedish_text": measure_swedish_text,
    "abbreviations": measure_abbreviations,
    "typing_errors": measure_typing_errors,
}
