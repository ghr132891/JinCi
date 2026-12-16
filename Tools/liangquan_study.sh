#!/bin/bash
# Compare both stages without loading a player save and encode UE frames.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base=Saved/Liangquan
sides=(after before)
guide=0
if [[ ${1:-} == --guide ]]; then
    guide=1
    base=Saved/YardGuide
    sides=(after)
fi
mkdir -p "$base"/{before,after}
if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
for side in "${sides[@]}"; do
    args=(-JinCiOldYeju -JinCiLiangquanStudy -JinCiVerifyBeds)
    old=0
    if [[ $side == before ]]; then args+=(-JinCiOldLiangquan); old=1; fi
    log="$base/$side.log"
    frames="$base/$side"
    if (( guide )); then
        args=(-JinCiLiangquanStudy -JinCiYardGuide -JinCiVerifyBeds)
        frames="$base"
    fi
    touch "$frames/started"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
        -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8612 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
        -JinCiPortraits "${args[@]}" -benchmark -fps=30 -seconds=24 >"$log" 2>&1
    grep 'JC_LIANGQUAN\|JC_FAIL' "$log" | tail -9
    grep -q "JC_LIANGQUAN_PROOF old=$old clue=1" "$log"
    if grep -Eq 'JC_FAIL|Fatal error:|Error: .*Liangquan' "$log"; then exit 1; fi
    for shot in Play Flow_0064 Flow_0192; do
        [[ "$frames/$shot.png" -nt "$frames/started" ]]
    done
done
if (( guide )); then
    grep 'JC_YARD_GUIDE' "$log"
    grep -q 'JC_YARD_GUIDE frame=30 goal=试一试，泉流何时停止？ prompt=E    试引泉水' "$log"
    for frame in 114 210 242; do
        grep -q "JC_YARD_GUIDE frame=$frame goal=观察两杯的水位变化 prompt=引泉中" "$log"
    done
    grep -q 'JC_YARD_GUIDE frame=178 goal=小杯已满，泉流停止 prompt=E    换个水量再试' "$log"
    grep -q 'JC_YARD_GUIDE frame=314 goal=大杯已空，泉流停止 prompt=E    换个水量再试' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    frames="$base"
else
    frames="$base/after"
fi
test "$(grep -c JC_LIANGQUAN_START "$base/after.log")" -eq 2
grep -q 'JC_LIANGQUAN_STOP large=2 small=3' "$base/after.log"
grep -q 'JC_LIANGQUAN_STOP large=0 small=2' "$base/after.log"
for ((i=0;i<270;++i)); do
    printf -v file '%s/Flow_%04d.png' "$frames" "$i"
    [[ -s $file && $file -nt "$frames/started" ]]
done
take=$(mktemp -d "$base/movie-XXXXXX")
xcrun swiftc -O Tools/mire_reel.swift -o "$base/encode"
"$base/encode" "$frames" "$take/movie.mp4" Flow 270
mv "$take/movie.mp4" "$base/Liangquan.mp4"
rmdir "$take"
