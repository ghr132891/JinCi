#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
frames=Saved/Altar/reel
log=Saved/Altar/reel.log
out=Saved/ArtReview/JinCi-Altar-1.28.mp4
poster=Saved/ArtReview/1.28/Altar.png
mkdir -p "$frames" "$(dirname "$poster")"
touch "$frames/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiOldLotus -JinCiOldZhaoying -JinCiAltarReel -benchmark -fps=30 -seconds=24 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F 'JC_ALTAR original=0 niche=1 corbels=32 grilles=16' "$log"
grep -F 'JC_ALTAR_END shots=360 phase=2 tide=60.0 side=110.0' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
test "$(grep -c 'JC_ART_CAMERA eye=' "$log")" = 4
for ((i=0; i<360; ++i)); do
    printf -v frame '%s/Altar_%04d.png' "$frames" "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt "$frames/started" ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
test "$(find "$frames" -name 'Altar_*.png' -newer "$frames/started" | wc -l | tr -d ' ')" = 360
# Encode to a fresh path. The Swift verifier decodes the four midpoint frames.
take=$(mktemp -d Saved/Altar/movie-XXXXXX)
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Altar/encode
Saved/Altar/encode "$frames" "$take/movie.mp4" Altar
test -s "$frames/decoded-45.png"
test "$frames/decoded-45.png" -nt "$frames/started"
cp -p "$frames/decoded-45.png" "$poster"
mv "$take/movie.mp4" "$out"
rmdir "$take"
