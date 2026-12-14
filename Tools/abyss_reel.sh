#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
if [ -e "${1:-Saved/ArtReview/JinCi-Abyss-1.21.mp4}" ]; then
    echo "Movie already exists. Specify a different output path as the first argument."
    exit 2
fi
mkdir -p Saved/Abyss/reel
touch Saved/Abyss/reel/started
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiAbyssReel -benchmark -fps=30 -seconds=24 \
    >Saved/Abyss/reel.log 2>&1
grep -q 'JC_MIRE mesh=SK_Abyss bones=25 limbs=4 collision=0' Saved/Abyss/reel.log
grep 'JC_ABYSS_REEL frames=360 fps=30' Saved/Abyss/reel.log
grep -q 'LogExit: Exiting.' Saved/Abyss/reel.log
if grep -E 'JC_FAIL|: Error:|Failed to compile Material' Saved/Abyss/reel.log; then exit 1; fi
test "$(find Saved/Abyss/reel -name 'Abyss_*.png' -newer Saved/Abyss/reel/started |wc -l | tr -d ' ')" = 360
mkdir -p Saved/ArtReview
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Abyss/encode
Saved/Abyss/encode Saved/Abyss/reel "${1:-Saved/ArtReview/JinCi-Abyss-1.21.mp4}" Abyss
