#!/bin/bash
# Shoot the new and old rooms in different directories, from the same lens.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
dir="${1:-Saved/Well/study}"
opts=()
marker='JC_WELL original=0 ready=1 bents=14 lamps=14 water=-860'
case "${2:-new}" in
    new) ;;
    old) opts=(-JinCiOldWell); marker='JC_WELL original=1' ;;
    *) echo "Use bash Tools/well_study.sh NEW_DIRECTORY [old|new]" >&2; exit 2;;
esac
mkdir -p "$(dirname "$dir")"
mkdir "$dir"
touch "$dir/stamp"
"$ED" "$P" /Game/Maps/L_JinCi_Detail -game -nosound -unattended -NoSplash \
    -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8608 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1600 -ResY=1000 -JinCiPortraits -JinCiWellStudy \
    ${opts[@]+"${opts[@]}"} -benchmark -fps=30 -seconds=30 >"$dir/well.txt" 2>&1
log="$dir/well.txt"
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F "$marker" "$log"
grep -F 'JC_WELL_STUDY frames=4 fps=30' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
test "$(grep -c 'JC_ART_CAMERA eye=' "$log")" = 4
for key in WellHall WellBent WellPool WellFall; do
    image="JinCi_$key.png"
    time=-1.000
    if [ "$key" = WellFall ]; then time=1.100; fi
    grep -F "JC_WELL_SHOT name=$key time=$time ready=1" "$log"
    grep -Fq "Tracing Screenshot \"JinCi_$key\" taken with size: 1600 x 1000" "$log"
    test "Saved/$image" -nt "$dir/stamp"
    cp -p "Saved/$image" "$dir/"
done
