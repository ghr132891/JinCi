#!/bin/bash
# North tower approach, combat, two quiet seals, bell and checkpoint.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 2 || ( $# == 3 && ( $3 == Tingzhen || $3 == Liangcai || $3 == Zhongbai || ($3 == Shushao && $2 == keys) ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys) ]] ||
    { echo 'Usage: bash Tools/zhusheng_study.sh NEW_LABEL views|timing|keys [Tingzhen|Liangcai|Zhongbai] or NEW_LABEL keys Shushao'; exit 2; }
series=${3:-Zhusheng}
base="Saved/$series/$1"
mkdir -p "Saved/$series"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof -JinCiZhushengStudy "-UserDir=$base/$run")
    steps=920
    seconds=45
    if [[ $series != Liangcai && $series != Zhongbai && $series != Shushao ]]; then args+=(-JinCiOldGuiting); fi
    if [[ $series == Zhongbai || $series == Shushao ]]; then
        if [[ $series == Zhongbai ]]; then args+=(-JinCiOldShushao); fi
        args+=(-JinCiTingzhenStudy -JinCiLiangcaiStudy -JinCiZhongbaiStudy)
        steps=1410
        seconds=53
        if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldZhongbai); fi
    elif [[ $series == Liangcai ]]; then
        args+=(-JinCiOldZhongbai)
        args+=(-JinCiTingzhenStudy -JinCiLiangcaiStudy)
        steps=1230
        if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldLiangcai); fi
    elif [[ $series == Tingzhen ]]; then
        args+=(-JinCiTingzhenStudy)
        steps=1230
        if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldTingzhen); fi
    else
        args+=(-JinCiOldTingzhen)
        if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldZhusheng); fi
    fi
    if [[ $2 == keys ]]; then
        args+=(-JinCiZhushengTiming -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
               '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-JinCiZhushengTiming -novsync "-ExecCmds=t.MaxFPS 0"
                   -csvCaptureFrames=310 -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Zhusheng"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds="$seconds" > "$log" 2>&1
    grep -E 'JC_ZHONGBAI mesh=|JC_LIANGCAI side=|JC_TINGZHEN posts=|JC_ZHUSHENG metal=|JC_ZHUSHENG_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q 'JC_ZHUSHENG_RUN shot=0 step=299 ' "$log"
    else grep -q "JC_ZHUSHENG_END steps=$steps" "$log"; fi
done
