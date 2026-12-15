#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base=Saved/Tabo
mkdir -p "$base"/{before,pond,after}
if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
for side in after pond before; do
    args=(-JinCiTaboStudy -JinCiOldQianjie)
    if [[ $side == pond ]]; then args+=(-JinCiOldJinjie); fi
    if [[ $side == before ]]; then args+=(-JinCiOldTabo); fi
    log="$base/$side.log"
    touch "$base/$side/started"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
        -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
        -JinCiPortraits "${args[@]}" -benchmark -fps=30 -seconds=18 >"$log" 2>&1
    grep 'JC_TABO_END' "$log"
    if grep -Eq 'JC_FAIL|Fatal error:|: Error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
python3 -B Tools/tabo_check.py
node Tools/tabo_motion.mjs
take=$(mktemp -d "$base/movie-XXXXXX")
xcrun swiftc -O Tools/mire_reel.swift -o "$base/encode"
"$base/encode" "$base/after" "$take/movie.mp4" Tabo 270
mv "$take/movie.mp4" "$base/Tabo.mp4"
rmdir "$take"
