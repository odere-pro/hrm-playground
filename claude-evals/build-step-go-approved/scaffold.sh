#!/bin/sh
# Copy the case fixture into the run folder so the skill finds the spec and the acceptance file.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cp -R "$here/fixture/." .
