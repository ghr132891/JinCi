#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
out="${1:-Saved/ArtReview/JinCi-Langying-1.43.mp4}"
if [ -e "$out" ] || [ -L "$out" ]; then
    echo "Movie already exists. Specify a different output path as the first argument." >&2
    exit 2
fi
frames=Saved/Langying/reel
log=Saved/Langying/reel.log
mkdir -p "$frames" "$(dirname "$out")"
touch "$frames/started"
"$ED" "$P" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiOldXisuo -JinCiLangyingReel -benchmark -fps=30 -seconds=24 \
    >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F 'JC_LANGYING_REEL frames=360 fps=30' "$log"
grep -Fq 'JC_LANGYING original=0 ready=1 long=2 short=2 edges=28 posts=22 solid=40 camera=42' "$log"
grep -Fq 'JC_RAFTERS ready=1' "$log"
grep -Fq 'JC_XIANYIN body=SM_XianyinBody mask=SM_XianyinMask link=SM_XianyinLink votive=SM_XianyinVotive' "$log"
grep -Fq 'JC_LINGGUANG original=0 ready=1 bays=22 bents=22 rails=2 friezes=22 solid=40 camera=42' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
# Reject both stale frames from a previous take and gaps masked by stray files.
for ((i=0; i<360; ++i)); do
    printf -v frame '%s/Langying_%04d.png' "$frames" "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt "$frames/started" ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
test "$(find "$frames" -name 'Langying_*.png' -newer "$frames/started" |wc -l | tr -d ' ')" = 360
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Langying/encode
Saved/Langying/encode "$frames" "$out" Langying
