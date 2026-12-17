#!/bin/bash
# Offline extraction only. Never replace an earlier capture or a player save.
set -euo pipefail
cd "$(dirname "$0")/.."
base=Saved/Suiying
mkdir -p "$base"
if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
mkdir "$base/Export"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
source Tools/standalone.sh
log="$base/Export/log.txt"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
    "-UserDir=$base/Export" -JinCiOldSuiying -JinCiCourt -JinCiQuantingBench -JinCiJianboBench \
    -JinCiBench -JinCiVerifyBeds -JinCiSerialBeds -JinCiSuiyingBake -benchmark -fps=30 -seconds=3 \
    -windowed -ResX=800 -ResY=500 -RenderOffscreen -unattended -nosound -NoSplash -NoLiveCoding \
    -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
grep 'JC_SUIYING_EXPORT' "$log"
grep -q 'JC_QINGLU_CHECK .* invalid=0' "$log"
grep -q 'LogExit: Exiting.' "$log"
if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed' "$log"; then exit 1; fi
test -s "$base/Export/Saved/suiying_left.bin" && test -s "$base/Export/Saved/suiying_right.bin"
