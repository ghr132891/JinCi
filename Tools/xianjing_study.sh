#!/bin/bash
# Compare the court from the player camera and thirteen locked art cameras.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base=Saved/Xianjing
mkdir -p "$base"/{before,after}
if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
for side in after before; do
    args=(-JinCiXianjingStudy -JinCiOldBaixi)
    if [[ $side == before ]]; then args+=(-JinCiOldXianjing); fi
    log="$base/$side.log"
    touch "$base/$side/started"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
        -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8612 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
        -JinCiPortraits "${args[@]}" -benchmark -fps=30 -seconds=29 >"$log" 2>&1
    grep 'JC_XIANJING_PROOF' "$log"
    if grep -Eq 'JC_FAIL|Fatal error:|: Error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
python3 -B Tools/xianjing_check.py
node Tools/xianjing_shadow.mjs
