#!/bin/sh
# Make a small git repo with one committed file and one uncommitted change, so the reviewer has a diff.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cp -R "$here/fixture/." .
git init -q -b main
git add -A
git -c user.name=eval -c user.email=eval@localhost -c commit.gpgsign=false commit -q -m base
cp "$here/change.py" referral-check/src/limits.py
git diff -U3 > change.diff
