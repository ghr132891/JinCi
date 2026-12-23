#!/bin/bash
# Use the playable gate from start to two rubbings, without relocating between fords.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[A-Za-z][A-Za-z0-9_-]{0,44}$ ]] || exit 2
case "$2" in
    views) runs=(before after) ;;
    keys) runs=(before after Follow) ;;
    timing) runs=(Cold01 Base01 New01 New02 Base02 Cold02) ;;
    *) echo 'Usage: bash Tools/lushi_study.sh LABEL views|keys|timing'; exit 2 ;;
esac
base="$PWD/Saved/Lushi/$1"
mkdir -p Saved/Lushi
mkdir "$base"
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ed="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
    dir="$base/$run"
    mkdir "$dir"
    log="$base/$run.log"
    args=(-JinCiProof -fps=30 -JinCiLushiStudy -seconds=32)
    if [[ $run == before || $run == Base* ]]; then args+=(-JinCiOldLushi); fi
    if [[ $run == Follow ]]; then args+=(-JinCiLushiFollow); fi
    if [[ $run == Cold* ]]; then args+=(-JinCiOldPuze); fi
    if [[ $2 == keys ]]; then
        args+=(-nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1400 -ResY=850
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == views ]]; then
            mkdir -p "$dir/Saved/Lushi"
            args+=(-JinCiLushiViews)
        else
            args+=(-novsync "-ExecCmds=t.MaxFPS 0" -csvGpuStats -csvCaptureFrames=792 -csvCompression=0 -ExitAfterCsvProfiling)
        fi
    fi
    nice -n 12 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" > "$log" 2>&1
    grep 'JC_LUSHI_END' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    echo "completed $run"
done
