#!/bin/bash
# Capture the south court cups. Tap, hold twice, and leave during the pour.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 1 || ( $# == 2 && $2 == --after-only ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || {
    echo "Usage: bash Tools/guanquan_study.sh NEW_LABEL [--after-only]"; exit 2;
}
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Guanquan/$1"
mkdir -p Saved/Guanquan
mkdir "$base"
for side in after before tap; do
    args=(-JinCiPortraits -JinCiLiangquanStudy)
    shot=Guanquan
    if [[ $side == tap ]]; then
        args+=(-JinCiYardGuide)
        shot=YardGuide
    else
        args+=(-JinCiGuanquanStudy)
    fi
    if [[ $side == before ]]; then args+=(-JinCiOldGuanquan); fi
    log="$base/$side.log"
    folder="$base/$side/Saved/$shot"
    mkdir -p "$folder"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$side" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 "${args[@]}" \
        -benchmark -fps=30 -seconds=24 > "$log" 2>&1
    grep 'JC_LIANGQUAN_PROOF old=0 clue=1' "$log"
    grep 'JC_LIANGQUAN_STOP large=2 small=3' "$log"
    grep 'JC_LIANGQUAN_STOP large=0 small=2' "$log"
    test "$(grep -c JC_LIANGQUAN_START "$log")" -eq 2
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    for ((frame=0;frame<270;frame++)); do
        printf -v image 'Flow_%04d.png' "$frame"
        test -s "$folder/$image"
    done
    if [[ ${2:-} == --after-only ]]; then break; fi
done
