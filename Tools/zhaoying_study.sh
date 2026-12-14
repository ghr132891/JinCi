#!/bin/bash
# Keep the Xuanbo figure while changing only the indoor setting.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
dir=Saved/ArtReview/1.37
opts=(-JinCiPortraits -JinCiOldXuanbo -JinCiOldQiguang -JinCiAltarStudy)
case "${1:-new}" in
    new) marker='JC_ZHAOYING beams=28 lamps=14 collision=0' ;;
    old) dir="$dir/before"
         opts+=(-JinCiOldZhaoying)
         marker='JC_ALTAR original=0 niche=1 corbels=32 grilles=16' ;;
    *) echo "Usage: bash Tools/zhaoying_study.sh [old|new]" >&2; exit 2 ;;
esac
mkdir -p Saved/Zhaoying "$dir"
take=$(mktemp -d Saved/Zhaoying/study-XXXXXX)
log="$take/altar.txt"
echo "Study log: $log"
touch "$take/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8608 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1600 -ResY=1000 \
    "${opts[@]}" -benchmark -fps=30 -seconds=30 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F "$marker" "$log"
grep -F 'JC_REGALIA ready=1 meshes=8 radius=205 source=/Game/Xuanbo/' "$log"
if [[ ${1:-new} == old ]] && grep -Fq JC_ZHAOYING "$log"; then exit 1; fi
grep -F 'JC_ALTAR_END shots=4 phase=2 tide=60.0 side=110.0' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
test "$(grep -c 'JC_ART_CAMERA eye=' "$log")" = 4
for key in Niche Corbels Shutters Spill; do
    name="JinCi_$key"
    grep -Fq "Tracing Screenshot \"$name\" taken with size: 1600 x 1000" "$log"
    if [[ ! -s "Saved/$name.png" || ! "Saved/$name.png" -nt "$take/started" ]]; then
        echo "Missing or stale screenshot: $name" >&2
        exit 1
    fi
done
cp -p Saved/JinCi_{Niche,Corbels,Shutters,Spill}.png "$log" "$dir/"
