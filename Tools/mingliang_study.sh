#!/bin/bash
# South switch, full crossing, edge recovery, bell detail, draining and retraction.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys) ]] ||
    { echo 'Usage: bash Tools/mingliang_study.sh NEW_LABEL views|timing|keys'; exit 2; }
base="Saved/Mingliang/$1"
mkdir -p Saved/Mingliang
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof -JinCiOldZhusheng -JinCiMingliangStudy "-UserDir=$base/$run")
    if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldMingliang); fi
    if [[ $2 == keys ]]; then
        args+=(-JinCiMingliangTiming -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
               '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-JinCiMingliangTiming -novsync "-ExecCmds=t.MaxFPS 0"
                   -csvCaptureFrames=450 -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Mingliang"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds=40 > "$log" 2>&1
    grep -E 'JC_MINGLIANG boards=|JC_MINGLIANG_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q 'JC_MINGLIANG_RUN shot=0 step=439 ' "$log"
    else grep -q 'JC_MINGLIANG_END steps=1070' "$log"; fi
done
