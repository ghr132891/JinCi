#!/bin/bash
# Use the playable gate from start to the avenue past both rubbings, without relocating between fords.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[A-Za-z][A-Za-z0-9_-]{0,44}$ ]] || exit 2
case "$2" in
    keys) runs=(North South ReverseNorth ReverseSouth Missed) ;;
    views|ring-keys|ring-views) runs=(before after) ;;
    timing) runs=(Base01 New01 New02 Base02) ;;
    *) echo 'Usage: bash Tools/tingjing_study.sh LABEL views|keys|timing|ring-keys|ring-views'; exit 2 ;;
esac
base="$PWD/Saved/Tingjing/$1"
mkdir -p Saved/Tingjing
mkdir "$base"
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ed="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
    dir="$base/$run"
    mkdir "$dir"
    log="$base/$run.log"
    args=(-JinCiProof -fps=30 -JinCiLushiStudy -JinCiTaiyinStudy -JinCiTingjingStudy -seconds=85)
    if [[ $2 == ring-* ]]; then
        args=(-JinCiPortraits -JinCiLiangquanStudy -JinCiGuihuanStudy -JinCiXianfangEdge -JinCiHuanwenStudy -fps=30 -seconds=16)
        if [[ $run == before ]]; then args+=(-JinCiOldHuanwen); fi
    elif [[ $run == before || $run == Base* ]]; then
        args+=(-JinCiOldTingjing)
    fi
    if [[ $run == *North ]]; then args+=(-JinCiTingjingNorth); fi
    if [[ $run == *South ]]; then args+=(-JinCiTingjingSouth); fi
    if [[ $run == Reverse* ]]; then args+=(-JinCiTingjingReverse); fi
    if [[ $run == Missed ]]; then args+=(-JinCiTingjingMissed); fi
    if [[ $2 == keys || $2 == ring-keys ]]; then
        args+=(-nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1400 -ResY=850
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == ring-views ]]; then
            mkdir -p "$dir/Saved/Guihuan"
        elif [[ $2 == views ]]; then
            mkdir -p "$dir/Saved/Tingjing"
            args+=(-JinCiTingjingViews)
        else
            args+=(-novsync "-ExecCmds=t.MaxFPS 0" -csvGpuStats -csvCaptureFrames=1515 -csvCompression=0 -ExitAfterCsvProfiling)
        fi
    fi
    nice -n 12 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" > "$log" 2>&1
    if [[ $2 == ring-* ]]; then
        grep 'JC_XIANFANG_END frames=270 entered=1 clue=0' "$log"
    else
        grep 'JC_TINGJING_END' "$log"
    fi
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    echo "completed $run"
done
