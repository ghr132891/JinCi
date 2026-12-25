#!/bin/bash
# Test interrupted pumps, retreat, fall and retry on the B3 route.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ${1:-} =~ ^[A-Za-z0-9_-]+$ && $# == 1 ]] || { echo "Usage: bash Tools/gantai_study.sh NEW_LABEL"; exit 2; }
if pgrep -x UnrealEditor >/dev/null || pgrep -f '[U]nrealBuildTool.dll' >/dev/null; then
    echo "Another editor or build is active"; exit 1
fi
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
editor="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="$PWD/Saved/Gantai/$1"
mkdir -p Saved/Gantai
mkdir "$base"
source Tools/standalone.sh
"$editor" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
    "-UserDir=$base/profile" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
    -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8601 -nullrhi -JinCiTest \
    -JinCiSneak -JinCiGantai -benchmark -fps=60 -seconds=650 >"$base/route.txt" 2>&1
grep -E 'JC_(FAIL|GANTAI|PUMP|POOL level|PASS full court|REWARD|PALACE_COMPLETE|RAFTERS_COMPLETE|FLUSH)' "$base/route.txt"
python3 -B Tools/gantai_check.py "$base/route.txt"
