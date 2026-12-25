#!/bin/bash
# Reverse the two optional branches, travel twice before collecting the reward.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ${1:-} =~ ^[A-Za-z0-9_-]+$ && $# == 1 ]] || { echo "Usage: bash Tools/huitai_study.sh NEW_LABEL"; exit 2; }
if pgrep -x UnrealEditor >/dev/null || pgrep -f '[U]nrealBuildTool.dll' >/dev/null; then
    echo "Another editor or build is active"; exit 1
fi
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
editor="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="$PWD/Saved/Huitai/$1"
mkdir -p Saved/Huitai
mkdir "$base"
source Tools/standalone.sh
"$editor" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
    "-UserDir=$base/profile" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
    -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8601 -nullrhi -JinCiTest \
    -JinCiSneak -JinCiLoftFirst -benchmark -fps=60 -seconds=650 >"$base/route.txt" 2>&1
grep -E 'JC_(FAIL|HUITAI|PASS full court|REWARD|PALACE_COMPLETE|RAFTERS_COMPLETE|FLUSH)' "$base/route.txt"
python3 -B Tools/huitai_check.py "$base/route.txt"
