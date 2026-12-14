#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
if [ -e "${1:-Saved/ArtReview/JinCi-Yun-1.20.mp4}" ]; then
    echo "Movie already exists. Specify a different output path as the first argument."
    exit 2
fi
mkdir -p Saved/Yun/reel
touch Saved/Yun/reel/started
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiYunReel -benchmark -fps=30 -seconds=24 \
    >Saved/Yun/reel.log 2>&1
grep 'JC_YUN_REEL' Saved/Yun/reel.log
grep -q 'JC_PILGRIM mesh=SK_ShenTingYun collision=0' Saved/Yun/reel.log
grep -q 'JC_HERON morphs=2 bones=21 collision=0' Saved/Yun/reel.log
test "$(grep -c 'JC_MOTION ' Saved/Yun/reel.log)" = 2
grep -q 'LogExit: Exiting.' Saved/Yun/reel.log
if grep -E 'JC_FAIL|: Error:|Failed to compile Material' Saved/Yun/reel.log; then exit 1; fi
test "$(find Saved/Yun/reel -name 'Yun_*.png' -newer Saved/Yun/reel/started |wc -l | tr -d ' ')" = 360
mkdir -p Saved/ArtReview
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Yun/encode
Saved/Yun/encode Saved/Yun/reel "${1:-Saved/ArtReview/JinCi-Yun-1.20.mp4}" Yun
