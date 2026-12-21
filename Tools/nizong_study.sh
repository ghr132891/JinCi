#!/bin/bash
# Capture a quiet crossing and the return to the bridge on foot.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 1 || ( $# == 2 && ( $2 == --after-only || $2 == --timing ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || {
    echo "Usage: bash Tools/nizong_study.sh NEW_LABEL [--after-only|--timing]"; exit 2;
}
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Nizong/$1"
mkdir -p Saved/Nizong
mkdir "$base"
idle_editor() {
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
}
runs=(after before)
if [[ ${2:-} == --timing ]]; then runs=(Base01 New02 New03 Base04); fi
for side in "${runs[@]}"; do
    idle_editor
    args=(-JinCiProof -JinCiNizongStudy)
    if [[ $side == before || $side == Base* ]]; then args+=(-JinCiOldNizong); fi
    log="$base/$side.log"
    folder="$base/$side/Saved/Nizong"
    if [[ ${2:-} == --timing ]]; then
        # Match the foot contacts at 30 simulation steps/s, but time the GPU
        # without writing PNGs. Exclude stairs where the two paths separate.
        args+=(-JinCiNizongTiming -novsync "-ExecCmds=t.MaxFPS 0"
            -csvCaptureFrames=236 -csvCompression=0 -ExitAfterCsvProfiling)
    else
        mkdir -p "$folder"
    fi
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$side" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 "${args[@]}" \
        -benchmark -fps=30 -seconds=24 > "$log" 2>&1
    grep "JC_ZEMAI bed=" "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ ${2:-} == --timing ]]; then
        grep -q 'JC_NIZONG_RUN shot=1 step=110 ' "$log"
        continue
    fi
    grep 'JC_NIZONG_END frames=300 exposed=1 wet=0.00 high=0 page=1' "$log"
    for ((frame=0;frame<300;frame++)); do
        printf -v image 'Nizong_%04d.png' "$frame"
        test -s "$folder/$image"
    done
    if [[ ${2:-} == --after-only ]]; then break; fi
done
