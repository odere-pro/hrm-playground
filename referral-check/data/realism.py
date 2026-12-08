"""Realism set: synthetic bundles that reach the limits of data/profile.yaml. Not part of the eval set.

Writes data/synthetic/realism/realism-1NN.json with a fixed seed. Reuses the builders of generate.py, so each
bundle is FHIR R4 with the same shape as the eval bundles. The frozen eval bundles do not change.
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path
from typing import Any

import generate

BUNDLE_COUNT = 20
DEFAULT_SEED = 20261208
FIRST_NO = 101
ENGLISH = frozenset({0, 1})
SHORT, LONG = 2, 3
TYPO_LINES = {4: "Hjärtklapnig ibland på natten.", 5: "Remis skickas igen efter kontakt.", 6: "Ny ekgg behövs."}
MOST_MEDICINES = 9
OLD_LAB_EVERY = 4
LONG_TEXT_CHARS = 1600
SHORT_TEXT = "Remiss. Pat har ont. Fråga: angina?"
SV_LINES = (
    "Pat har haft bröstsmärta vid ansträngning i {n} månader och blir andfådd i trappor.",
    "EKG tidigare med sinusrytm, ua.",
    "Tar {count} läkemedel, bl.a. {med} 1 tbl dagligen, se medicinering.",
    "CRP och Hb kontrollerade kl 08, ua.",
    "Fråga: stabil angina eller annan orsak till besvären?",
)
HISTORY_LINE = "Tidigare besvär med svullnad i benen och trötthet sedan {n} år, ingen förändring sedan förra besöket."
EN_LINES = ("Chest pain on exertion for {n} months.", "Question: stable angina?", "ECG done, sinus rhythm.")


def swedish_text(rng: random.Random, who: dict[str, Any], index: int, count: int, med: str) -> str:
    if index == SHORT:
        return SHORT_TEXT
    intro = " ".join(line.format(**who) for line in generate.INTROS["sv"])
    body = " ".join(line.format(n=rng.randrange(1, 12), count=count, med=med) for line in SV_LINES)
    parts = [intro, body, TYPO_LINES.get(index, "")]
    text = " ".join(part for part in parts if part)
    while index == LONG and len(text) < LONG_TEXT_CHARS:
        text = f"{text} {HISTORY_LINE.format(n=rng.randrange(1, 20))}"
    return text


def english_text(rng: random.Random, who: dict[str, Any]) -> str:
    intro = " ".join(line.format(**who) for line in generate.INTROS["en"])
    return " ".join([intro, *(line.format(n=rng.randrange(1, 12)) for line in EN_LINES)])


def medicines_for(index: int) -> list[tuple[str, str, str]]:
    count = index % MOST_MEDICINES + 1
    return [generate.MEDICATIONS[k % len(generate.MEDICATIONS)] for k in range(count)]


def make_bundle(rng: random.Random, index: int) -> dict[str, Any]:
    bundle_no = FIRST_NO + index
    who = generate.make_identity(rng)
    subject = generate.uuid_for(bundle_no, 2)
    medicines = medicines_for(index)
    if index in ENGLISH:
        text = english_text(rng, who)
    else:
        text = swedish_text(rng, who, index, len(medicines), medicines[0][2])
    resources = [
        generate.request_resource(bundle_no, subject, text),
        generate.patient_resource(bundle_no, who),
        *(
            generate.medication_resource(bundle_no, k, subject, med, "active", rng.randrange(60, 900))
            for k, med in enumerate(medicines, start=1)
        ),
        generate.observation_resource(bundle_no, subject, rng, index % OLD_LAB_EVERY == 0),
        generate.condition_resource(bundle_no, subject, rng.choice(generate.CONDITIONS)),
    ]
    return {
        "resourceType": "Bundle",
        "id": f"rl-{bundle_no:03d}",
        "meta": {"tag": [{"system": generate.SYSTEM_TAG, "code": "synthetic"}]},
        "type": "collection",
        "entry": [
            {"fullUrl": generate.uuid_for(bundle_no, number), "resource": resource}
            for number, resource in enumerate(resources, start=1)
        ],
    }


def main(seed: int, out_dir: Path) -> list[Path]:
    rng = random.Random(seed)  # noqa: S311
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for index in range(BUNDLE_COUNT):
        path = target / f"realism-{FIRST_NO + index}.json"
        path.write_text(generate.serialize(make_bundle(rng, index)), encoding="utf-8")
        paths.append(path)
    return paths


def cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the realism set of synthetic referral bundles.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).parent / "synthetic" / "realism")
    args = parser.parse_args(argv)
    paths = main(args.seed, args.out_dir)
    print(f"wrote {len(paths)} realism bundles to {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(cli())
