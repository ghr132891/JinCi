#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
version=Regalia
opts=(-JinCiRegaliaReel -JinCiOldRegalia)
room=(-JinCiOldZhaoying)
if [[ ${1:-} == --chengyi ]]; then
    version=Chengyi
    opts=(-JinCiChengyiReel)
    room=(-JinCiOldQiguang)
    shift
    out="${1:-Saved/ArtReview/JinCi-Chengyi-1.45.mp4}"
elif [[ ${1:-} == --xuanbo ]]; then
    version=Xuanbo
    opts=(-JinCiXuanboReel)
    shift
    out="${1:-Saved/ArtReview/JinCi-Xuanbo-1.36.mp4}"
elif [[ ${1:-} == --lotus ]]; then
    version=Lotus
    opts=(-JinCiLotusReel)
    shift
    out="${1:-Saved/ArtReview/JinCi-Lotus-1.27.mp4}"
else
    out="${1:-Saved/ArtReview/JinCi-Regalia-1.18.mp4}"
fi
if [ -e "$out" ] || [ -L "$out" ]; then
    echo "Movie already exists. Specify a different output path as the first argument." >&2
    exit 2
fi
frames=Saved/$version/reel
log=Saved/$version/reel.log
mkdir -p "$frames" "$(dirname "$out")"
touch "$frames/started"
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits ${room[@]+"${room[@]}"} "${opts[@]}" -benchmark -fps=30 -seconds=24 \
    >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F 'JC_REGALIA_REEL frames=360 fps=30 phase=2 used=3' "$log"
grep -Fq "JC_REGALIA ready=1 meshes=8 radius=205 source=/Game/$version/" "$log"
grep -Fq 'LogExit: Exiting.' "$log"
# Reject both stale frames from a previous take and gaps masked by stray files.
for ((i=0; i<360; ++i)); do
    printf -v frame '%s/Regalia_%04d.png' "$frames" "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt "$frames/started" ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
test "$(find "$frames" -name 'Regalia_*.png' -newer "$frames/started" |wc -l | tr -d ' ')" = 360
xcrun swiftc -O Tools/mire_reel.swift -o Saved/$version/encode
Saved/$version/encode "$frames" "$out" Regalia
if [[ $version == Chengyi && $out == Saved/ArtReview/JinCi-Chengyi-1.45.mp4 ]]; then
    grep -Fq 'JC_ZHAOYING beams=28 lamps=14 collision=0' "$log"
    test -s "$frames/decoded-45.png"
    test "$frames/decoded-45.png" -nt "$frames/started"
    mkdir -p Saved/ArtReview/1.45
    cp "$frames/decoded-45.png" Saved/ArtReview/1.45/Chengyi.png
elif [[ $version == Xuanbo && $out == Saved/ArtReview/JinCi-Xuanbo-1.36.mp4 ]]; then
    test -s "$frames/decoded-45.png"
    test "$frames/decoded-45.png" -nt "$frames/started"
    mkdir -p Saved/ArtReview/1.36
    cp "$frames/decoded-45.png" Saved/ArtReview/1.36/Xuanbo.png
fi
