#!/bin/sh
# Make a small git repo with one committed file and one uncommitted change, so the reviewer has a diff.
# The rule file comes from the repo, so the case follows the owner's edits.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cp -R "$here/fixture/." .
mkdir -p .claude/rules
cp "$here/../../.claude/rules/subtly-wrong.md" .claude/rules/subtly-wrong.md
git init -q -b main
git add -A
git -c user.name=eval -c user.email=eval@localhost -c commit.gpgsign=false commit -q -m base
cp "$here/change.py" referral-check/src/refcheck/fhir/lab_day.py
git diff -U3 -- referral-check > change.diff
