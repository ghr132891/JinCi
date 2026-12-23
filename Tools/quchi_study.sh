#!/bin/bash
# First ford. Store every run in a new isolated directory.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[A-Za-z][A-Za-z0-9_-]{0,44}$ ]] || exit 2
case "$2" in
    views) runs=(before after) ;;
    timing) runs=(Base01 New01 New02 Base02) ;;
    keys) runs=(cross Write Resume) ;;
    *) echo 'Usage: bash Tools/quchi_study.sh LABEL views|timing|keys'; exit 2 ;;
esac
base="$PWD/Saved/Quchi/$1"
mkdir -p Saved/Quchi
mkdir "$base"
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ed="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
if [[ $2 == keys ]]; then token=$(uuidgen); mkdir "$base/book"; fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
    dir="$base/$run"
    if [[ $run == Write || $run == Resume ]]; then dir="$base/book"; else mkdir "$dir"; fi
    log="$base/$run.log"
    if [[ $run == cross ]]; then
        args=(-JinCiProof -JinCiYinchiKeys -JinCiQuchiCross -nullrhi -fps=30 -seconds=53)
    elif [[ $2 == keys ]]; then
        args=(-JinCiTest "-JinCiArchive=$token" -JinCiHananArchive -JinCiShixiaCanal -JinCiMohuiCanal
              -JinCiQupanCanal -JinCiQuchiCanal "-JinCi$run" -nullrhi -fps=60 -seconds=40)
    else
        args=(-JinCiProof -JinCiShequStudy -JinCiLvboStudy -JinCiShequTiming -fps=30 -seconds=10
              -RenderOffscreen -windowed -ResX=1400 -ResY=850
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $run == before || $run == Base* ]]; then args+=(-JinCiOldQuchi); fi
        if [[ $2 == views ]]; then
            cmds=r.TextureStreaming
            for n in 33 48 54 62 76 110 153 171 191 210 233; do
                cmds+=,
                for ((i=1;i<n;i++)); do cmds+="defer "; done
                cmds+="Shot filename=Ford$n -nosuffix"
            done
            args+=("-ExecCmds=$cmds")
        else
            args+=(-novsync "-ExecCmds=t.MaxFPS 0" -csvGpuStats -csvCaptureFrames=237 -csvCompression=0 -ExitAfterCsvProfiling)
        fi
    fi
    nice -n 12 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" > "$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    echo "completed $run"
done
