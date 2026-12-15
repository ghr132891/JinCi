#!/bin/bash
# Paired game cameras followed by a fixed-step camera study.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base=Saved/Quandeng
mkdir -p "$base"/{before,after,reel}
if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
for side in after before reel; do
    args=(-JinCiQuandengStudy -JinCiVerifyBeds -JinCiOldXianjing)
    if [[ $side == before ]]; then args+=(-JinCiOldQuandeng); fi
    if [[ $side == reel ]]; then args+=(-JinCiQuandengReel); fi
    log="$base/$side.log"
    touch "$base/$side/started"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
        -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8612 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
        -JinCiPortraits "${args[@]}" -benchmark -fps=30 -seconds=29 >"$log" 2>&1
    grep 'JC_QUANDENG_PROOF' "$log"
    if grep -Eq 'JC_FAIL|Fatal error:|: Error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
python3 -B Tools/quandeng_check.py
node Tools/quandeng_light.mjs
take=$(mktemp -d "$base/movie-XXXXXX")
xcrun swiftc -O Tools/mire_reel.swift -o "$base/encode"
"$base/encode" "$base/reel" "$take/movie.mp4" Quandeng 270
mv "$take/movie.mp4" "$base/Quandeng.mp4"
rmdir "$take"
