#!/bin/bash
# High water, two stairways. The ordinary court runs with an isolated -UserDir.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 2 || ( $# == 3 && ( $3 == Fenshui || $3 == Zhaojie ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys) ]] ||
    { echo 'Usage: bash Tools/feimo_study.sh NEW_LABEL views|timing|keys [Fenshui|Zhaojie]'; exit 2; }
study=${3:-Feimo}
base="Saved/$study/$1"
frames=270
if [[ $study == Fenshui ]]; then frames=480; fi
if [[ $study == Zhaojie ]]; then frames=720; fi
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
    args=(-JinCiProof -JinCiFeimoStudy "-UserDir=$base/$run")
    case "$study" in
        Zhaojie) args+=(-JinCiFenshuiStudy -JinCiZhaojieStudy -JinCiOldYinpu) ;;
        Fenshui) args+=(-JinCiFenshuiStudy -JinCiOldZhaojie) ;;
        Feimo) args+=(-JinCiOldFenshui) ;;
    esac
    if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$study"); fi
    if [[ $2 == keys ]]; then
        args+=(-JinCiFeimoTiming -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-JinCiFeimoTiming -novsync "-ExecCmds=t.MaxFPS 0"
                  -csvCaptureFrames=236 -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Feimo"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds=40 > "$log" 2>&1
    grep -E 'JC_FEIMO material=|JC_FEIMO_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q 'JC_FEIMO_RUN shot=1 step=110 ' "$log"
    else grep -q "JC_FEIMO_END frames=$frames timeout=1 rescue=1" "$log"; fi
done
