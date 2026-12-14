#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
if [ -e "${1:-Saved/ArtReview/JinCi-Portico-1.15.mp4}" ]; then
    echo "Movie already exists. Specify a different output path as the first argument."
    exit 2
fi
mkdir -p Saved/Portico/reel
touch Saved/Portico/reel/started
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiPorticoReel -benchmark -fps=30 -seconds=24 \
    >Saved/Portico/reel.log 2>&1
grep 'JC_PORTICO_REEL' Saved/Portico/reel.log
grep -q 'JC_PORTICO meshes=6 lotus_proxy=0 blocker=1 lamp=1' Saved/Portico/reel.log
grep -q 'LogExit: Exiting.' Saved/Portico/reel.log
if grep -E 'JC_FAIL|: Error:|Failed to compile Material' Saved/Portico/reel.log; then exit 1; fi
test "$(find Saved/Portico/reel -name 'Portico_*.png' -newer Saved/Portico/reel/started |wc -l | tr -d ' ')" = 360
mkdir -p Saved/ArtReview
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Portico/encode
Saved/Portico/encode Saved/Portico/reel "${1:-Saved/ArtReview/JinCi-Portico-1.15.mp4}" Portico
