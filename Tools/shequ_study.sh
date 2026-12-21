#!/bin/bash
# Approach, wade, jump, pause in the third channel, return. The ordinary court runs with an isolated -UserDir.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 2 || ( $# == 3 && ( $3 == Lvbo || $3 == Yushi ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys) ]] ||
    { echo 'Usage: bash Tools/shequ_study.sh NEW_LABEL views|timing|keys [Lvbo|Yushi]'; exit 2; }
study=${3:-Shequ}
base="Saved/$study/$1"
frames=660
if [[ $study != Shequ ]]; then frames=750; fi
mkdir -p "Saved/$study"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof -JinCiOldXinglu -JinCiShequStudy "-UserDir=$base/$run")
    if [[ $study != Shequ ]]; then args+=(-JinCiLvboStudy); else args+=(-JinCiOldLvbo); fi
    if [[ $study == Yushi ]]; then args+=(-JinCiYushiStudy); else args+=(-JinCiOldYushi); fi
    if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$study"); fi
    if [[ $2 == keys ]]; then
        args+=(-JinCiShequTiming -nullrhi)
    else
        if [[ $study != Shequ && $2 == views ]]; then args+=(-ResX=960 -ResY=600)
        else args+=(-ResX=1280 -ResY=800); fi
        args+=(-RenderOffscreen -windowed
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-JinCiShequTiming -novsync "-ExecCmds=t.MaxFPS 0"
                  -csvCaptureFrames=236 -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Shequ"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8614 "${args[@]}" -benchmark -fps=30 -seconds=39 > "$log" 2>&1
    grep -E 'JC_SHEQU_STEP|JC_LVBO_STEP|JC_SHEQU_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q 'JC_SHEQU_RUN shot=1 step=110 ' "$log"
    else grep -q "JC_SHEQU_END frames=$frames pages=0 closed=1" "$log"; fi
done
