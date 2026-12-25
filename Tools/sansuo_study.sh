#!/bin/bash
# Six complete journeys, each in its own user directory.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ${1:-} =~ ^[A-Za-z0-9_-]+$ && $# == 1 ]] || { echo "Usage: bash Tools/sansuo_study.sh NEW_LABEL"; exit 2; }
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
editor="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="$PWD/Saved/Sansuo/$1"
mkdir -p Saved/Sansuo
mkdir "$base"
source Tools/standalone.sh
for trial in 1 2 3 4 5 6; do
    if pgrep -x UnrealEditor >/dev/null || pgrep -f '[U]nrealBuildTool.dll' >/dev/null; then
        echo "Another editor or build is active"; exit 1
    fi
    log="$base/route$trial.txt"
    "$editor" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        "-UserDir=$base/profile$trial" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8601 -nullrhi -JinCiTest \
        -JinCiSneak "-JinCiSansuo=$trial" -benchmark -fps=60 -seconds=750 >"$log" 2>&1
    grep -E 'JC_(FAIL|SANSUO|PASS full court|KNOT|WEIGHT_DROP|RAFTERS_COMPLETE|CONFIRM)' "$log"
    grep -q 'JC_PASS full court traversal' "$log"
done
python3 -B Tools/sansuo_check.py "$base"
