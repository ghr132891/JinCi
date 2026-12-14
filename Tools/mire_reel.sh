#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
if [ -e "${1:-Saved/ArtReview/JinCi-Mire-1.13.mp4}" ]; then
    echo "Movie already exists. Specify a different output path as the first argument."
    exit 2
fi
mkdir -p Saved/Mire/reel
touch Saved/Mire/reel/started
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiSwimReel -JinCiOldMire -benchmark -fps=30 -seconds=24 \
    >Saved/Mire/reel.log 2>&1
grep 'JC_MIRE_REEL' Saved/Mire/reel.log
grep -q 'LogExit: Exiting.' Saved/Mire/reel.log
if grep -E 'JC_FAIL|: Error:|Failed to compile Material' Saved/Mire/reel.log; then exit 1; fi
test "$(find Saved/Mire/reel -name 'Mire_*.png' -newer Saved/Mire/reel/started |wc -l | tr -d ' ')" = 360
mkdir -p Saved/ArtReview
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Mire/encode
Saved/Mire/encode Saved/Mire/reel "${1:-Saved/ArtReview/JinCi-Mire-1.13.mp4}"
