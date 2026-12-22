#!/bin/bash
# Camera-relative guidance, real keyboard flight and the west stair planting.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Yinpu
if [[ ${1:-} == --wanting ]]; then edition=Wanting; shift; fi
if [[ ${1:-} == --xiyin ]]; then edition=Xiyin; shift; fi
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys || ( $edition == Xiyin && $2 == leap )) ]] ||
    { echo 'Usage: bash Tools/yinpu_study.sh [--xiyin|--wanting] NEW_LABEL views|timing|keys|leap'; exit 2; }
base="Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views|leap) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    folder="$base/$run"
    study=$edition
    capture=412
    if [[ $edition == Yinpu ]]; then
        args=(-JinCiProof -JinCiOldGuosun -JinCiYinpuStudy)
    elif [[ $2 == leap ]]; then
        args=(-JinCiProof -JinCiGuilianStudy -JinCiDiaojieReview -JinCiDiaojieLeap)
        folder="$folder/leap"
        study=Guilian
    else
        args=(-JinCiProof -JinCiXiyinStudy)
        capture=450
    fi
    if [[ $edition == Wanting ]]; then
        study=Xiyin
        args+=(-JinCiWantingStudy)
    elif [[ $edition == Xiyin ]]; then
        args+=(-JinCiOldWanting)
    fi
    args+=("-UserDir=$folder")
    if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$edition"); fi
    if [[ $2 == keys ]]; then
        args+=("-JinCi${study}Timing" -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=("-JinCi${study}Timing" -novsync "-ExecCmds=t.MaxFPS 0"
                  "-csvCaptureFrames=$capture" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$folder/Saved/$study"
        fi
    fi
    log="$folder.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds=28 > "$log" 2>&1
    grep -E 'JC_YINPU material=|JC_YINPU_END|JC_WANTING |JC_XIYIN |JC_XIYIN_END|JC_DIAOJIE_LEAP_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == leap ]]; then grep -q 'JC_DIAOJIE_LEAP_END frames=450' "$log"
    elif [[ $study == Xiyin && $2 == timing ]]; then grep -q 'JC_XIYIN_RUN i=388 ' "$log"
    elif [[ $study == Xiyin ]]; then grep -q 'JC_XIYIN_END frames=630' "$log"
    elif [[ $2 == timing ]]; then grep -q 'JC_YINPU_RUN shot=2 step=102 ' "$log"
    else grep -q 'JC_YINPU_END frames=300 flights=2' "$log"; fi
done
