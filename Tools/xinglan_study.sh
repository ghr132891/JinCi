#!/bin/bash
# Capture B2 normal and quiet footsteps, then walk down from the dry bank.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 1 || ( $# == 2 && $2 == --after-only ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || {
    echo "Usage: bash Tools/xinglan_study.sh NEW_LABEL [--after-only]"; exit 2;
}
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Xinglan/$1"
mkdir -p Saved/Xinglan
mkdir "$base"
for side in after before; do
    args=(-JinCiProof -JinCiXinglanStudy -JinCiOldJingyi)
    water=M_XinglanWater
    if [[ $side == before ]]; then args+=(-JinCiOldXinglan); water=M_YinquWater; fi
    log="$base/$side.log"
    folder="$base/$side/Saved/Xinglan"
    mkdir -p "$folder"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$side" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 "${args[@]}" \
        -benchmark -fps=30 -seconds=24 > "$log" 2>&1
    grep "JC_YINQU water=$water collision=0" "$log"
    grep 'JC_XINGLAN_END frames=270' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    for ((frame=0;frame<270;frame++)); do
        printf -v image 'Xinglan_%04d.png' "$frame"
        test -s "$folder/$image"
    done
    if [[ ${2:-} == --after-only ]]; then break; fi
done
