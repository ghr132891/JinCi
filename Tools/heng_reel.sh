#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
out="${1:-Saved/ArtReview/JinCi-Heng-1.26.mp4}"
if [[ -e "$out" || -L "$out" ]]; then
    echo "Movie already exists. Specify a different output path as the first argument."
    exit 2
fi
mkdir -p Saved/Heng/reel
touch Saved/Heng/reel/started
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiHengReel -benchmark -fps=30 -seconds=24 \
    >Saved/Heng/reel.log 2>&1
grep -F 'JC_HENG_REEL frames=360 fps=30' Saved/Heng/reel.log
grep -q 'JC_PILGRIM mesh=SK_ShenTingHeng collision=0' Saved/Heng/reel.log
grep -q 'JC_HERON morphs=2 bones=21 collision=0' Saved/Heng/reel.log
test "$(grep -c 'JC_MOTION ' Saved/Heng/reel.log)" = 2
grep -q 'LogExit: Exiting.' Saved/Heng/reel.log
if grep -E 'JC_FAIL|: Error:|Failed to compile Material' Saved/Heng/reel.log; then exit 1; fi
test "$(find Saved/Heng/reel -name 'Heng_*.png' -newer Saved/Heng/reel/started |wc -l | tr -d ' ')" = 360
for ((i=0;i<360;i++)); do
    printf -v frame 'Saved/Heng/reel/Heng_%04d.png' "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt Saved/Heng/reel/started ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
mkdir -p "$(dirname "$out")"
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Heng/encode
Saved/Heng/encode Saved/Heng/reel "$out" Heng
