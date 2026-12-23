#!/bin/bash
# North winch, wind landing on the stone arm, lotus and checkpoint.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Guiting
case ${1:-} in
    --diaojie) edition=Diaojie; shift ;;
    --luochao) edition=Luochao; shift ;;
    --linying) edition=Linying; shift ;;
    --lisheng) edition=Lisheng; shift ;;
    --liying) edition=Liying; shift ;;
    --nanpu) edition=Nanpu; shift ;;
    --shijue) edition=Shijue; shift ;;
    --suimo) edition=Suimo; shift ;;
    --chengbo) edition=Chengbo; shift ;;
esac
[[ $# == 2 && ( $edition != Liying || $2 == keys || $2 == views ) && ( $edition != Lisheng || $2 == keys ) && ( $edition != Diaojie || $2 == timing ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys || ( $edition == Chengbo && $2 == opening ) || ( $edition == Nanpu && $2 == paint )) ]] ||
    { echo 'Usage: bash Tools/guiting_study.sh [--luochao|--linying|--lisheng (keys only)|--liying (keys or views)|--nanpu|--shijue|--suimo|--chengbo|--diaojie (timing only)] NEW_LABEL views|timing|keys|paint (Nanpu only)|opening (Chengbo only)'; exit 2; }
base="Saved/$edition/$1"
bank=false
if [[ $edition == Nanpu || $edition == Shijue || $edition == Suimo ]]; then bank=true; fi
if [[ $edition == Liying || $bank == true ]]; then base="$PWD/$base"; fi
mkdir -p "Saved/$edition"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
seconds=95
if [[ $edition == Shijue ]]; then seconds=110; fi
if [[ $edition == Suimo ]]; then seconds=120; fi
case "$2" in
    opening) runs=(before after repeat); seconds=3 ;;
    timing) runs=(Base01 New02 New03 Base04) ;;
    paint) runs=(SyncWarm SyncSkip DefaultSkip DefaultWarm) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
if [[ $edition == Suimo && $2 == timing ]]; then
    runs=(Base01 New02 NewWait03 BaseWait04 BaseWait05 NewWait06 New07 Base08)
fi
if [[ $edition == Lisheng || $edition == Liying || ( $bank == true && $2 != timing && $2 != paint ) ]]; then
    runs=(before/keys after/keys)
    mkdir "$base/before" "$base/after"
fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof -JinCiGuitingStudy "-UserDir=$base/$run")
    if [[ $edition == Diaojie ]]; then
        args+=(-JinCiLuochaoStudy -JinCiDiaojieReview)
    elif [[ $edition == Chengbo ]]; then
        args+=(-JinCiLuochaoStudy -JinCiChengboStudy -JinCiOldLiangcai)
    elif [[ $edition == Lisheng || $edition == Liying || $bank == true ]]; then
        args+=(-JinCiLuochaoStudy -JinCiLinyingStudy)
        if [[ $edition == Suimo ]]; then args+=(-JinCiNanpuStudy -JinCiShijueStudy -JinCiSuimoStudy)
        elif [[ $edition == Shijue ]]; then args+=(-JinCiNanpuStudy -JinCiShijueStudy -JinCiOldSuimo)
        elif [[ $edition == Nanpu ]]; then args+=(-JinCiNanpuStudy -JinCiOldShijue)
        else args+=(-JinCiOldNanpu); fi
        if [[ $edition == Lisheng ]]; then args+=(-JinCiOldLiying); fi
        if [[ $run == before/keys ]]; then args+=("-JinCiOld$edition"); fi
    elif [[ $edition == Linying ]]; then
        args+=(-JinCiLuochaoStudy -JinCiLinyingStudy -JinCiOldChengbo)
    elif [[ $edition == Luochao ]]; then
        args+=(-JinCiLuochaoStudy -JinCiOldLinying)
    else
        args+=(-JinCiOldLuochao)
    fi
    if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$edition"); fi
    if [[ ( $edition == Liying || $bank == true ) && $2 == views ]]; then
        if [[ $bank == true ]]; then args+=(-JinCiNanpuViews); fi
        mkdir -p "$base/$run/Saved/Guiting"
        args+=(-JinCiGuitingTiming -JinCiGuitingSweep -JinCiLiyingStudy -RenderOffscreen -windowed
               -ResX=1280 -ResY=800 '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    elif [[ $2 == keys ]]; then
        args+=(-JinCiGuitingTiming -JinCiGuitingSweep -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800)
        if [[ $run != Default* && $edition != Shijue && $edition != Suimo ]]; then
            args+=('-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        fi
        if [[ $run == *Skip ]]; then args+=(-JinCiNanpuNoPaint); fi
        if [[ $2 == timing || $2 == paint ]]; then
            frames=290
            if [[ $run == *Wait* ]]; then frames=530; args+=(-JinCiSuimoWait); fi
            args+=(-JinCiGuitingTiming -novsync "-ExecCmds=t.MaxFPS 0"
                   "-csvCaptureFrames=$frames" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Guiting"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds="$seconds" > "$log" 2>&1
    grep -E 'JC_GUITING cast=|JC_GUITING_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing || $2 == paint ]]; then grep -q 'JC_GUITING_RUN shot=0 step=279 ' "$log"
    elif [[ $2 == opening ]]; then grep -q 'JC_CHENGBO step=60 ' "$log"
    elif [[ $2 == keys || $edition == Liying || $bank == true ]]; then grep -q 'JC_GUITING_END steps=2340' "$log"
    else grep -q 'JC_GUITING_END steps=1040' "$log"; fi
done
