#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
if [ -e "${1:-Saved/ArtReview/JinCi-Jade-1.17.mp4}" ]; then
    echo "Movie already exists. Specify a different output path as the first argument."
    exit 2
fi
mkdir -p Saved/Jade/reel
touch Saved/Jade/reel/started
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiJadeReel -benchmark -fps=30 -seconds=24 \
    >Saved/Jade/reel.log 2>&1
grep 'JC_JADE_REEL' Saved/Jade/reel.log
grep -q 'JC_PILGRIM mesh=SK_ShenTingJade collision=0' Saved/Jade/reel.log
grep -q 'JC_HERON morphs=2 bones=21 collision=0' Saved/Jade/reel.log
test "$(grep -c 'JC_MOTION ' Saved/Jade/reel.log)" = 2
grep -q 'LogExit: Exiting.' Saved/Jade/reel.log
if grep -E 'JC_FAIL|: Error:|Failed to compile Material' Saved/Jade/reel.log; then exit 1; fi
test "$(find Saved/Jade/reel -name 'Jade_*.png' -newer Saved/Jade/reel/started |wc -l | tr -d ' ')" = 360
mkdir -p Saved/ArtReview
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Jade/encode
Saved/Jade/encode Saved/Jade/reel "${1:-Saved/ArtReview/JinCi-Jade-1.17.mp4}" Jade
