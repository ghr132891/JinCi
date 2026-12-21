#!/bin/bash
# Capture the south exhibit, cypress crown and the two trunk approaches with WASD.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 1 || ( $# == 2 && ( $2 == --after-only || $2 == --timing ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || {
    echo "Usage: bash Tools/quanbai_study.sh NEW_LABEL [--after-only|--timing]"; exit 2;
}
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Quanbai/$1"
mkdir -p Saved/Quanbai
mkdir "$base"
idle_editor() {
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
}
if [[ ${2:-} == --timing ]]; then
    # Same table and running water, no screenshot capture or fixed timestep.
    for sample in Base01 New02 New03 Base04; do
        idle_editor
        args=(-JinCiOldMenbai -JinCiCourt -JinCiBench -JinCiQuantingBench -JinCiLiangquanBench)
        if [[ $sample == Base* ]]; then args+=(-JinCiOldQuanbai); fi
        log="$base/$sample.log"
        "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
            "-UserDir=$base/$sample" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
            -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
            -RenderOffscreen -windowed -ResX=1920 -ResY=1080 "${args[@]}" \
            -novsync "-ExecCmds=t.MaxFPS 0" -csvCaptureFrames=220 -csvCompression=0 \
            -ExitAfterCsvProfiling > "$log" 2>&1
        grep 'JC_GARDEN_ZONE zone=walk' "$log"
        grep -q 'JC_BENCH point=springs input=0 save=0' "$log"
        grep -q 'LogExit: Exiting.' "$log"
        if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    done
    exit 0
fi
for side in after before; do
    idle_editor
    args=(-JinCiOldMenbai -JinCiProof -JinCiQuanbaiStudy)
    args+=(-JinCiVerifyBeds)
    if [[ $side == before ]]; then args+=(-JinCiOldQuanbai); fi
    log="$base/$side.log"
    folder="$base/$side/Saved/Quanbai"
    mkdir -p "$folder"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$side" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 "${args[@]}" \
        -benchmark -fps=30 -seconds=24 > "$log" 2>&1
    grep "JC_QUANBAI_SWEEP" "$log"
    grep 'JC_QUANBAI_END frames=360 clue=1 poured=1' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    for ((frame=0;frame<360;frame++)); do
        printf -v image 'Quanbai_%04d.png' "$frame"
        test -s "$folder/$image"
    done
    if [[ ${2:-} == --after-only ]]; then break; fi
done
