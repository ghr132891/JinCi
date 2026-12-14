#!/bin/bash
# Keep the Chengyi figure while changing only the indoor setting.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
dir=Saved/ArtReview/1.46
opts=(-JinCiPortraits -JinCiQiguangStudy)
case "${1:-new}" in
    new) marker='JC_QIGUANG steps=80 landings=20 bases=18 dado=18 collision=0' ;;
    old) dir="$dir/before"
         opts+=(-JinCiOldQiguang)
         marker='JC_ALTAR original=0 niche=1 corbels=32 grilles=16' ;;
    *) echo "Usage: bash Tools/qiguang_study.sh [old|new]" >&2; exit 2 ;;
esac
mkdir -p Saved/Qiguang "$dir"
take=$(mktemp -d Saved/Qiguang/study-XXXXXX)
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
if [[ ${1:-new} == new ]]; then grep -F 'JC_ALTAR_POST lacquer=18' "$log"; fi
grep -F 'JC_ZHAOYING beams=28 lamps=14 collision=0' "$log"
grep -F 'JC_SANCTUM_HALL pieces=' "$log"
grep -F 'JC_REGALIA ready=1 meshes=8 radius=205 source=/Game/Chengyi/' "$log"
if [[ ${1:-new} == old ]] && grep -Fq JC_QIGUANG "$log"; then exit 1; fi
grep -F 'JC_ALTAR_END shots=4 phase=2 tide=60.0 side=110.0' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
test "$(grep -c 'JC_ART_CAMERA eye=' "$log")" = 4
for key in AltarSteps Plinth ScreenLight SillWave; do
    name="JinCi_$key"
    grep -Fq "Tracing Screenshot \"$name\" taken with size: 1600 x 1000" "$log"
    if [[ ! -s "Saved/$name.png" || ! "Saved/$name.png" -nt "$take/started" ]]; then
        echo "Missing or stale screenshot: $name" >&2
        exit 1
    fi
done
cp -p Saved/JinCi_{AltarSteps,Plinth,ScreenLight,SillWave}.png "$log" "$dir/"
