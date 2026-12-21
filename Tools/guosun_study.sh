#!/bin/bash
# South gallery running jump, close pass and missed jump recovery.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys) ]] ||
    { echo 'Usage: bash Tools/guosun_study.sh NEW_LABEL views|timing|keys'; exit 2; }
base="Saved/Guosun/$1"
mkdir -p Saved/Guosun
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof -JinCiGuosunStudy "-UserDir=$base/$run")
    if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldGuosun); fi
    if [[ $2 == keys ]]; then
        args+=(-JinCiGuosunTiming -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-JinCiGuosunTiming -novsync "-ExecCmds=t.MaxFPS 0"
                  -csvCaptureFrames=550 -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Guosun"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds=28 > "$log" 2>&1
    grep -E 'JC_GUOSUN material=|JC_GUOSUN_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q 'JC_GUOSUN_RUN shot=1 step=149 ' "$log"
    else grep -q 'JC_GUOSUN_END steps=780' "$log"; fi
done
