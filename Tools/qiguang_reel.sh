#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
frames=Saved/Qiguang/reel
log=Saved/Qiguang/reel.log
out="${1:-Saved/ArtReview/JinCi-Qiguang-1.46.mp4}"
poster="${out%.mp4}.png"
if [[ $out == Saved/ArtReview/JinCi-Qiguang-1.46.mp4 ]]; then poster=Saved/ArtReview/1.46/Qiguang.png; fi
if [[ $out != *.mp4 || -e "$out" || -L "$out" || -e "$poster" || -L "$poster" ]]; then
    echo "Select a new .mp4 path with room for its .png preview." >&2
    exit 2
fi
mkdir -p "$frames" "$(dirname "$poster")" "$(dirname "$out")"
touch "$frames/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiQiguangReel -benchmark -fps=30 -seconds=24 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F 'JC_QIGUANG steps=80 landings=20 bases=18 dado=18 collision=0' "$log"
grep -F 'JC_ALTAR_POST lacquer=18' "$log"
grep -F 'JC_ZHAOYING beams=28 lamps=14 collision=0' "$log"
grep -F 'JC_REGALIA ready=1 meshes=8 radius=205 source=/Game/Chengyi/' "$log"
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
take=$(mktemp -d Saved/Qiguang/movie-XXXXXX)
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Qiguang/encode
Saved/Qiguang/encode "$frames" "$take/movie.mp4" Altar
test -s "$frames/decoded-45.png"
test "$frames/decoded-45.png" -nt "$frames/started"
cp -p "$frames/decoded-45.png" "$poster"
mv "$take/movie.mp4" "$out"
rmdir "$take"
