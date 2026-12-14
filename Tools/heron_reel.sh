#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
if [ -e "${1:-Saved/ArtReview/JinCi-Heron-1.14.mp4}" ]; then
    echo "Movie already exists. Specify a different output path as the first argument."
    exit 2
fi
mkdir -p Saved/Heron/reel
touch Saved/Heron/reel/started
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiHeronReel -benchmark -fps=30 -seconds=24 \
    >Saved/Heron/reel.log 2>&1
grep 'JC_HERON_REEL' Saved/Heron/reel.log
grep -q 'JC_HERON morphs=2 bones=21 collision=0' Saved/Heron/reel.log
test "$(grep -c 'JC_MOTION ' Saved/Heron/reel.log)" = 2
grep -q 'LogExit: Exiting.' Saved/Heron/reel.log
if grep -E 'JC_FAIL|: Error:|Failed to compile Material' Saved/Heron/reel.log; then exit 1; fi
test "$(find Saved/Heron/reel -name 'Heron_*.png' -newer Saved/Heron/reel/started |wc -l | tr -d ' ')" = 360
mkdir -p Saved/ArtReview
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Heron/encode
Saved/Heron/encode Saved/Heron/reel "${1:-Saved/ArtReview/JinCi-Heron-1.14.mp4}" Heron
