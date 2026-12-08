#!/usr/bin/env bash
# Build the sealed input pack for the clean-room run: data and docs only, no code.
# Usage: docs/rebuild/make-input-pack.sh [OUT]   (BRIEF=<docx> to name the brief)
set -euo pipefail

SRC="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${1:-$HOME/Git/cleanroom-inputs/referral-gap-check}"
BRIEF="${BRIEF:-$HOME/Git/cgm-case-study/spec/Case Tech Lead.docx}"
BRIEF_SHA="172d762c570199f1562f7017ce998f95f47328d347a72ca9c8a66e5c78346711"

case "$OUT" in
  */cleanroom-inputs/*) ;;
  *) echo "make-input-pack: OUT must be under a cleanroom-inputs folder: $OUT" >&2; exit 2 ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
if git -C "$OUT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "make-input-pack: OUT must be outside every repo: $OUT" >&2; exit 2
fi
mkdir -p "$OUT"/{brief,decisions,use-case,regulations,models,eval,data/synthetic,checklist,stages}

put() { cp "$SRC/$1" "$OUT/$2/"; }

put referral-check/spec/10-decide-before-build.md decisions
put referral-check/spec/2-requirements.md decisions
put spec/03-recommendation.md use-case
put spec/08-regulation-map.md regulations
put referral-check/spec/regulations.yaml regulations
put referral-check/spec/regulation-profile.yaml regulations
put referral-check/spec/red-lines.yaml regulations
put models.yaml models
put docs/model-comparison.md models
put referral-check/eval/COMPARE.md models
put referral-check/eval/thresholds.yaml eval
put referral-check/eval/cases.yaml eval
put referral-check/eval/test.sha256 eval
put referral-check/rules/cardiology.yaml checklist
cp "$SRC"/referral-check/data/synthetic/bundle-*.json "$OUT/data/synthetic/"

for f in README.md 00-outline.md prompts.md inputs.md github.md 0[1-9]-*.md 10-*.md retrospective.md workflow/roles.md workflow/PROGRESS.template.md; do
  for g in "$SRC"/docs/rebuild/$f; do cp "$g" "$OUT/stages/"; done
done

brief_state="missing"
if [ -f "$BRIEF" ]; then
  cp "$BRIEF" "$OUT/brief/"
  got="$(shasum -a 256 "$BRIEF" | cut -d' ' -f1)"
  if [ "$got" = "$BRIEF_SHA" ]; then brief_state="ok"; else brief_state="hash differs"; fi
fi

bad="$(find "$OUT" -type f \( -name '*.py' -o -name '*.js' -o -name '*.mjs' -o -name '*.sh' -o -name '.env*' -o -name '*.pyc' \) | wc -l | tr -d ' ')"
if [ "$bad" != "0" ]; then echo "make-input-pack: $bad code or env files in the pack" >&2; exit 1; fi

(cd "$OUT" && find . -type f ! -name MANIFEST.sha256 | LC_ALL=C sort | sed 's|^\./||' | while IFS= read -r f; do shasum -a 256 "$f"; done > MANIFEST.sha256)

cat "$OUT/MANIFEST.sha256"
echo "files: $(wc -l < "$OUT/MANIFEST.sha256" | tr -d ' ')  py files: 0  code files: 0"
echo "pack: $OUT"
echo "brief: $brief_state"
if [ "$brief_state" != "ok" ]; then
  echo "make-input-pack: the brief is $brief_state. Run again with BRIEF=<path to Case Tech Lead.docx>" >&2
  exit 3
fi
