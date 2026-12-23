#!/bin/bash
# Sample the axial camera, a jump, wading and both banks of the second or third ford.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Yingqu
case "${1:-}" in
    --third) edition=Huiguang; shift ;;
    --pool) edition=Puting; shift ;;
    --west) edition=Puze; shift ;;
esac
[[ $# == 2 && $1 =~ ^[A-Za-z][A-Za-z0-9_-]{0,44}$ ]] || exit 2
case "$2" in
    views|keys) runs=(before after) ;;
    practice) [[ $edition == Puting ]] || exit 2; runs=(practice) ;;
    start) [[ $edition == Puting || $edition == Puze ]] || exit 2; runs=(Walk Delay Idle) ;;
    hud) [[ $edition == Puze ]] || exit 2; runs=(Plain Hidden) ;;
    timing) runs=(Base01 New01 New02 Base02) ;;
    visibility) runs=(Async01 Render01 Render02 Async02) ;;
    *) echo 'Usage: bash Tools/yingqu_study.sh [--third|--pool|--west] LABEL views|keys|timing|visibility|practice|start|hud'; exit 2 ;;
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
    args=(-JinCiProof -fps=30)
    if [[ $run == before || $run == Base* ]]; then args+=("-JinCiOld$edition"); fi
    if [[ $2 == practice ]]; then
        # Reuse the return from the second rubbing, with all current scene assets.
        args=(-JinCiPortraits -JinCiLiangquanStudy -JinCiBaiyiStudy -JinCiShiluStudy
              -JinCiChiwenStudy -JinCiBaiwanStudy -JinCiLianquStudy -JinCiShuguangReturn
              -JinCiLianquPrint -nullrhi -fps=30 -seconds=62)
    elif [[ $2 == keys ]]; then
        seconds=58
        route=$edition
        if [[ $edition == Puze ]]; then route=Puting; fi
        if [[ $route == Puting ]]; then seconds=132; fi
        args+=("-JinCi${route}Keys" -nullrhi "-seconds=$seconds")
    else
        if [[ $edition == Puting || $edition == Puze ]]; then
            args+=(-JinCiPutingStudy)
            if [[ $run == Hidden ]]; then args+=(-JinCiHidePoolHUD); fi
            if [[ $run == Delay ]]; then args+=(-JinCiDelayPool); fi
            if [[ $run == Idle ]]; then args+=(-JinCiIdlePool); fi
        else
            if [[ $edition == Huiguang ]]; then args+=(-JinCiHuiguangStudy); fi
            args+=(-JinCiShequStudy -JinCiLvboStudy -JinCiShequTiming)
        fi
        args+=(-seconds=24
              -RenderOffscreen -windowed -ResX=1400 -ResY=850
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == views ]]; then
            mkdir -p "$dir/Saved/$edition"
            if [[ $edition == Puze ]]; then
                mkdir -p "$dir/Saved/Puting"
            elif [[ $edition != Puting ]]; then
                args+=(-JinCiYingquViews)
            fi
        else
            cmds="t.MaxFPS 0"
            if [[ $2 == visibility ]]; then
                schedule=1
                if [[ $run == Render* ]]; then schedule=0; fi
                cmds+=",r.Visibility.TaskSchedule $schedule,r.Visibility.TaskSchedule"
            fi
            args+=(-novsync "-ExecCmds=$cmds" -csvGpuStats -csvCaptureFrames=477 -csvCompression=0 -ExitAfterCsvProfiling)
        fi
    fi
    nice -n 12 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" > "$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    echo "completed $run"
done
