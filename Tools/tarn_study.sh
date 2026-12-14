#!/bin/bash
# Capture matched views of the pool and its exposed stonework.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
dir="${2:-Saved/ArtReview/1.31}"
opts=(-JinCiPortraits -JinCiTarnStudy)
case "${1:-new}" in
    new) opts+=(-JinCiOldDeep)
         marker='JC_TARN original=0 piers=20 screens=16 supports=51 wet=5 water=M_TarnWater' ;;
    old) dir="$dir/before"
         opts+=(-JinCiOldTarn)
         marker='JC_TARN original=1 piers=0 screens=0 supports=0 wet=0 water=M_AbyssWater' ;;
    *) echo "Usage: bash Tools/tarn_study.sh [old|new]" >&2; exit 2 ;;
esac
mkdir -p Saved/Tarn "$dir"
take=$(mktemp -d Saved/Tarn/study-XXXXXX)
log="$take/tarn.txt"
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
grep -Fq 'JC_MIRE mesh=SK_Deep bones=25 limbs=4 collision=0 faces=314108' "$log"
grep -F 'JC_TARN_END shots=5' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
test "$(grep -c 'JC_ART_CAMERA eye=' "$log")" = 5
test "$(grep 'JC_ART_CAMERA eye=' "$log" | head -3 | sed 's/^.*JC_ART_CAMERA //' | sort -u | wc -l | tr -d ' ')" = 1
if [[ ${1:-new} == new ]]; then
    actual=$(sed -n 's/.*JC_TARN_LINE level=//p' "$log" | paste -sd, -)
    test "$actual" = '240,110,-30,110,-30'
fi
for state in '0 water=240' '1 water=110' '2 water=-30' '3 water=110' '4 water=-30'; do
    grep -Fq "JC_TARN_VIEW shot=$state" "$log"
done
for key in TarnHigh TarnEbb TarnSilt TarnPier TarnStair; do
    name="JinCi_$key"
    grep -Fq "Tracing Screenshot \"$name\" taken with size: 1600 x 1000" "$log"
    if [[ ! -s "Saved/$name.png" || ! "Saved/$name.png" -nt "$take/started" ]]; then
        echo "Missing or stale screenshot: $name" >&2
        exit 1
    fi
done
cp -p Saved/JinCi_{TarnHigh,TarnEbb,TarnSilt,TarnPier,TarnStair}.png "$log" "$dir/"
