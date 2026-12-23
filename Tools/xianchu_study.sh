#!/bin/bash
# Compare both window recesses and the route back into the offering hall.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Xianchu
if [[ ${1:-} == --xianhuan ]]; then
    edition=Xianhuan
    shift
fi
[[ $# == 2 && $1 =~ ^[A-Za-z][A-Za-z0-9_-]{0,44}$ ]] || exit 2
case "$2" in
    keys) runs=(before after reverse) ;;
    views) runs=(before after) ;;
    timing) runs=(Base01 New01 New02 Base02) ;;
    *) echo "Usage: bash Tools/xianchu_study.sh [--xianhuan] LABEL keys|views|timing"; exit 2 ;;
esac
base="$PWD/Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ed="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
    dir="$base/$run"
    mkdir "$dir"
    log="$base/$run.log"
    args=(-JinCiPortraits -JinCiLiangquanStudy -JinCiGuihuanStudy -JinCiXianchuStudy -fps=30 -seconds=18)
    if [[ $edition == Xianhuan ]]; then args+=(-JinCiXianhuanStudy); fi
    if [[ $run == before || $run == Base* ]]; then args+=("-JinCiOld$edition"); fi
    if [[ $run == reverse ]]; then args+=(-JinCiXianchuReverse); fi
    if [[ $2 == keys ]]; then
        args+=(-nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1400 -ResY=850
               '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == views ]]; then
            mkdir -p "$dir/Saved/Xianchu"
            args+=(-JinCiXianchuViews)
        else
            args+=(-novsync "-ExecCmds=t.MaxFPS 0" -csvGpuStats -csvCaptureFrames=375 -csvCompression=0 -ExitAfterCsvProfiling)
        fi
    fi
    nice -n 12 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" > "$log" 2>&1
    grep 'JC_XIANCHU_END entered=1' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    echo "completed $run"
done
