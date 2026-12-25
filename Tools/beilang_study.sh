#!/bin/bash
# Isolated detail-map traversals. Neither run reuses a player's saves.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ${1:-} =~ ^[A-Za-z0-9_-]+$ && $# == 1 ]] || { echo "Usage: bash Tools/beilang_study.sh NEW_LABEL"; exit 2; }
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
editor="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="$PWD/Saved/Beilang/$1"
mkdir -p Saved/Beilang
mkdir "$base"
source Tools/standalone.sh
for route in run sneak; do
    if pgrep -x UnrealEditor >/dev/null || pgrep -f '[U]nrealBuildTool.dll' >/dev/null; then
        echo "Another editor or build is active"; exit 1
    fi
    args=(-JinCiTest -JinCiBeilang)
    if [[ $route == sneak ]]; then args+=(-JinCiSneak); fi
    "$editor" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        "-UserDir=$base/$route" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8601 -nullrhi "${args[@]}" \
        -benchmark -fps=60 -seconds=650 >"$base/$route.txt" 2>&1
    grep -E 'JC_(FAIL|BEILANG|PASS full court)' "$base/$route.txt"
done
python3 -B Tools/level_routes.py "$base" --north
