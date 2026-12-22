#!/bin/bash
# Walk to the measuring cups, watch two pours and leave the overhead view.
set -euo pipefail
cd "$(dirname "$0")/.."
study=Quanan
folder=Guanquan
capture=520
limit=22
if [[ ${1:-} == --chixi ]]; then
    study=Chixi
    folder=Chixi
    capture=800
    limit=30
    shift
fi
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || exit 2
case "$2" in
    keys) if [[ $study == Chixi ]]; then runs=(after before skip)
          else runs=(after before mirror tap turn); fi ;;
    views) runs=(after before) ;;
    timing) runs=(Base01 New02 New03 Base04) ;;
    *) echo 'Usage: bash Tools/quanan_study.sh [--chixi] NEW_LABEL keys|views|timing'; exit 2 ;;
esac
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/$study/$1"
mkdir -p "Saved/$study"
mkdir "$base"
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiPortraits -JinCiLiangquanStudy "-JinCi${study}Study")
    if [[ $study == Chixi ]]; then
        if [[ $run == skip ]]; then args+=(-JinCiChixiSkip); fi
    else
        args+=(-JinCiOldChixi)
        if [[ $run == tap ]]; then args+=(-JinCiYardGuide)
        else args+=(-JinCiGuanquanStudy); fi
        if [[ $run == turn ]]; then args+=(-JinCiQuananTurn); fi
        if [[ $run == mirror ]]; then args+=(-JinCiQuananMirror); fi
    fi
    if [[ $run == before || $run == Base* ]]; then args+=("-JinCiOld$study"); fi
    log="$base/$run.log"
    if [[ $2 == keys ]]; then
        args+=(-nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800)
        if [[ $2 == timing ]]; then
            args+=(-csvGpuStats "-csvCaptureFrames=$capture" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/$folder"
        fi
    fi
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$run" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        "${args[@]}" -benchmark -fps=30 "-seconds=$limit" > "$log" 2>&1
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    grep -E 'JC_QUANAN |JC_CHIXI |JC_LIANGQUAN_STOP |JC_LIANGQUAN_PROOF|JC_CHIXI_END' "$log"
    if [[ $study == Chixi ]]; then grep -q 'JC_CHIXI_END frames=740 clue=1' "$log"
    else grep -q 'JC_LIANGQUAN_PROOF old=0 clue=1' "$log"; fi
    grep -q 'LogExit: Exiting.' "$log"
done
