#!/bin/sh
# Copy the case fixture into the run folder so the skill finds regkit.toml and referral-check.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cp -R "$here/fixture/." .
