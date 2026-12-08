#!/usr/bin/env bash
# Zip one app with shared code, root config and the vendored kit for submission. The zip runs alone:
# the other app is dropped from the config, the kit points at vendor/agentic-dev-kit and uv.lock is
# rebuilt. Leaves out .env, outputs and caches, then scans the copy for PII. Usage: scripts/export.sh referral-check
set -euo pipefail
app="${1:?usage: export.sh <referral-check|ticket-radar>}"
case "$app" in referral-check|ticket-radar) ;; *) echo "unknown app: $app" >&2; exit 2;; esac
root="$(cd "$(dirname "$0")/.." && pwd)"
kit="${KIT_DIR:-$root/../agentic-dev-kit}"
[ -f "$kit/pyproject.toml" ] || { echo "export: agentic-dev-kit not found at $kit" >&2; exit 1; }
stage="$(mktemp -d)"; trap 'rm -rf "$stage"' EXIT
dest="$stage/$app-submission"
mkdir -p "$dest/vendor"
skip=(--exclude '__pycache__' --exclude '.venv' --exclude 'out' --exclude 'settings.local.json' --exclude '.env'
      --exclude '.mypy_cache' --exclude '.ruff_cache' --exclude '.pytest_cache' --exclude '.coverage')
for p in "$app" shared scripts prompts spec docs claude-evals models.yaml devkit.toml pyproject.toml uv.lock Makefile \
         AGENTS.md CLAUDE.md README.md .claude .claude-plugin .pii-allowlist .gitignore .gitattributes .editorconfig \
         .gitleaks.toml .markdownlint-cli2.jsonc; do
  [ -e "$root/$p" ] && rsync -a "${skip[@]}" "$root/$p" "$dest/"
done
rsync -a "${skip[@]}" --exclude '.git' --exclude 'mutants' "$kit/" "$dest/vendor/agentic-dev-kit/"
rm -f "$dest/.env"
(cd "$root" && uv run python scripts/export_rewrite.py --dest "$dest" --app "$app")
(cd "$dest" && uv lock -q) || { echo "export: uv lock failed in the copy" >&2; exit 1; }
(cd "$root" && uv run python -m devkit_privacy.scan --root "$dest") >/dev/null || { echo "export: PII found in the copy, stopped" >&2; exit 1; }
mkdir -p "$root/out"
rm -f "$root/out/$app-submission.zip"
(cd "$stage" && zip -qr "$root/out/$app-submission.zip" "$app-submission")
echo "export: out/$app-submission.zip"
