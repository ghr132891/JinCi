#!/bin/bash
# Use the playable gate from start to the avenue past both rubbings, without relocating between fords.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 2 || ( $# == 3 && $3 == shuyuan && $2 != keys ) ) && $1 =~ ^[A-Za-z][A-Za-z0-9_-]{0,44}$ ]] || exit 2
stage=Taiyin
[[ $# == 2 ]] || stage=Shuyuan
case "$2" in
    views) runs=(before after) ;;
    keys) runs=(SlantOld Slant SouthOld South) ;;
    timing) runs=(Base01 New01 New02 Base02) ;;
    *) echo 'Usage: bash Tools/taiyin_study.sh LABEL views|keys|timing [shuyuan]'; exit 2 ;;
esac
base="$PWD/Saved/$stage/$1"
mkdir -p "Saved/$stage"
mkdir "$base"
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ed="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
    dir="$base/$run"
    mkdir "$dir"
    log="$base/$run.log"
    args=(-JinCiProof -fps=30 -JinCiLushiStudy -JinCiTaiyinStudy -seconds=48)
    if [[ $run == before || $run == Base* || $run == *Old ]]; then args+=("-JinCiOld$stage"); fi
    if [[ $run == Slant* ]]; then args+=(-JinCiTaiyinSlant); fi
    if [[ $run == South* ]]; then args+=(-JinCiTaiyinSouth); fi
    if [[ $2 == keys ]]; then
        args+=(-nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1400 -ResY=850
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == views ]]; then
            mkdir -p "$dir/Saved/Taiyin"
            args+=(-JinCiTaiyinViews)
        else
            args+=(-novsync "-ExecCmds=t.MaxFPS 0" -csvGpuStats -csvCaptureFrames=1060 -csvCompression=0 -ExitAfterCsvProfiling)
        fi
    fi
    nice -n 12 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" > "$log" 2>&1
    grep 'JC_TAIYIN_END' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    echo "completed $run"
done
