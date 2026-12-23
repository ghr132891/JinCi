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
    --chengbo) edition=Chengbo; shift ;;
esac
[[ $# == 2 && ( $edition != Liying || $2 == keys || $2 == views ) && ( $edition != Lisheng || $2 == keys ) && ( $edition != Diaojie || $2 == timing ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys || ( $edition == Chengbo && $2 == opening )) ]] ||
    { echo 'Usage: bash Tools/guiting_study.sh [--luochao|--linying|--lisheng (keys only)|--liying (keys or views)|--chengbo|--diaojie (timing only)] NEW_LABEL views|timing|keys|opening (Chengbo only)'; exit 2; }
base="Saved/$edition/$1"
if [[ $edition == Liying ]]; then base="$PWD/$base"; fi
mkdir -p "Saved/$edition"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
seconds=95
case "$2" in
    opening) runs=(before after repeat); seconds=3 ;;
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
if [[ $edition == Lisheng || $edition == Liying ]]; then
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
    elif [[ $edition == Lisheng || $edition == Liying ]]; then
        args+=(-JinCiLuochaoStudy -JinCiLinyingStudy)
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
    if [[ $edition == Liying && $2 == views ]]; then
        mkdir -p "$base/$run/Saved/Guiting"
        args+=(-JinCiGuitingTiming -JinCiGuitingSweep -JinCiLiyingStudy -RenderOffscreen -windowed
               -ResX=1280 -ResY=800 '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    elif [[ $2 == keys ]]; then
        args+=(-JinCiGuitingTiming -JinCiGuitingSweep -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
               '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-JinCiGuitingTiming -novsync "-ExecCmds=t.MaxFPS 0"
                   -csvCaptureFrames=290 -csvCompression=0 -ExitAfterCsvProfiling)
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
    if [[ $2 == timing ]]; then grep -q 'JC_GUITING_RUN shot=0 step=279 ' "$log"
    elif [[ $2 == opening ]]; then grep -q 'JC_CHENGBO step=60 ' "$log"
    elif [[ $2 == keys || $edition == Liying ]]; then grep -q 'JC_GUITING_END steps=2340' "$log"
    else grep -q 'JC_GUITING_END steps=1040' "$log"; fi
done
