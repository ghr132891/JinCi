#!/bin/bash
# Capture the actual B2 puzzle, with and without the physical fill material.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 1 || ( $# == 2 && $2 == --play-only ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || {
    echo "Usage: bash Tools/liuzhan_study.sh NEW_LABEL [--play-only]"; exit 2;
}
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Liuzhan/$1"
mkdir -p Saved/Liuzhan
mkdir "$base"
for side in play after before; do
    args=(-JinCiProof -JinCiLiuzhanStudy)
    count=2
    if [[ $side == play ]]; then args+=(-JinCiLiuzhanHUD); fi
    if [[ $side == before ]]; then args+=(-JinCiOldLiuzhan); count=0; fi
    log="$base/$side.log"
    folder="$base/$side/Saved/Liuzhan"
    mkdir -p "$folder"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$side" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 "${args[@]}" \
        -benchmark -fps=30 -seconds=24 > "$log" 2>&1
    grep "JC_LIUZHAN bowls=$count" "$log"
    grep 'JC_LIUZHAN_END frames=210 solved=1' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    for ((frame=0;frame<210;frame++)); do
        printf -v image 'Pool_%03d.png' "$frame"
        test -s "$folder/$image"
    done
    if [[ ${2:-} == --play-only ]]; then break; fi
done
