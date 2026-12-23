#!/bin/bash
# The two fords share the same input and sampling schedule.
set -euo pipefail
exec bash "$(dirname "$0")/yingqu_study.sh" --third "$@"
