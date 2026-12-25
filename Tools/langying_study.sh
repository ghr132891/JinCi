#!/bin/bash
# Shoot the new and old rooms in different directories, from the same lens.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
P="$PWD/JinCi.uproject"
dir="${1:-Saved/Langying/views}"
opts=()
marker='JC_LANGYING original=0 ready=1 long=2 short=2 edges=28 posts=22 solid=40 camera=42'
case "${2:-new}" in
    new) opts=() ;;
    old) opts=(-JinCiOldLangying); marker='JC_LANGYING original=1 solid=40 camera=42' ;;
    *) echo "Use bash Tools/langying_study.sh NEW_DIRECTORY [old|new]" >&2; exit 2;;
esac
mkdir -p "$(dirname "$dir")"
mkdir "$dir"
touch "$dir/stamp"
"$ED" "$P" /Game/Maps/L_JinCi_Detail -game -nosound -unattended -NoSplash \
    -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8608 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1600 -ResY=1000 -JinCiPortraits -JinCiOldXisuo -JinCiLangyingStudy \
    ${opts[@]+"${opts[@]}"} -benchmark -fps=30 -seconds=30 >"$dir/study.log" 2>&1
log="$dir/study.log"
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F "$marker" "$log"
grep -F 'JC_LANGYING_STUDY frames=4 fps=30' "$log"
grep -Fq 'JC_XIANYIN body=SM_XianyinBody mask=SM_XianyinMask link=SM_XianyinLink votive=SM_XianyinVotive' "$log"
grep -Fq 'JC_LINGGUANG original=0 ready=1 bays=22 bents=22 rails=2 friezes=22 solid=40 camera=42' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
test "$(grep -c 'JC_ART_CAMERA eye=' "$log")" = 4
for key in Boards Edge LotusFoot Walkway; do
    image="JinCi_$key.png"
    time=-1.000
    grep -F "JC_LANGYING_SHOT name=$key time=$time ready=1" "$log"
    grep -Fq "Tracing Screenshot \"JinCi_$key\" taken with size: 1600 x 1000" "$log"
    test "Saved/$image" -nt "$dir/stamp"
    cp -p "Saved/$image" "$dir/"
done
