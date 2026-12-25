#!/bin/bash
# South gallery running jump, close pass and missed jump recovery.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ($# == 2 || ($# == 3 && ($3 == Liangkou || $3 == Lianying || $3 == Zhenye || $3 == Xizhen || $3 == Langbai || ($3 == Nanjian && $2 == keys)))) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ &&
   ($2 == views || $2 == timing || $2 == keys || ($2 == drift && $# == 3 && $3 == Langbai)) ]] ||
    { echo 'Usage: bash Tools/guosun_study.sh NEW_LABEL views|timing|keys [Langbai|Xizhen|Zhenye|Lianying|Liangkou] or NEW_LABEL drift Langbai or NEW_LABEL keys Nanjian'; exit 2; }
series=${3:-Guosun}
base="Saved/$series/$1"
mkdir -p "Saved/$series"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys)
        if [[ $series == Langbai ]]; then runs+=(drift legacy); fi
        if [[ $series == Xizhen || $series == Zhenye || $series == Lianying || $series == Liangkou ]]; then runs+=(drift); fi ;;
    views) runs=(after before) ;;
    drift) runs=(drift legacy) ;;
esac
samples=550
seconds=28
end=780
if [[ $series == Xizhen ]]; then seconds=39; end=1110; fi
if [[ $series == Zhenye || $series == Lianying || $series == Liangkou ]]; then seconds=51; end=1470; fi
if [[ $series == Liangkou ]]; then seconds=54; end=1560; samples=1555; fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof -JinCiGuosunStudy "-UserDir=$base/$run")
    if [[ $series != Nanjian && $series != Xizhen && $series != Zhenye && $series != Lianying && $series != Liangkou ]]; then args+=(-JinCiOldMingliang); fi
    if [[ $series == Zhenye || $series == Lianying || $series == Liangkou ]]; then
        args+=(-JinCiLangbaiStudy -JinCiXizhenStudy -JinCiZhenyeStudy)
        if [[ $series == Lianying || $series == Liangkou ]]; then args+=(-JinCiLianyingStudy)
        else args+=(-JinCiOldLianying); fi
        if [[ $series == Liangkou ]]; then args+=(-JinCiLiangkouStudy)
        else args+=(-JinCiOldLiangkou); fi
        if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$series"); fi
        if [[ $run == drift ]]; then args+=(-JinCiLangbaiDrift); fi
    elif [[ $series == Xizhen ]]; then
        args+=(-JinCiLangbaiStudy -JinCiXizhenStudy -JinCiOldZhenye)
        if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldXizhen); fi
        if [[ $run == drift ]]; then args+=(-JinCiLangbaiDrift); fi
    elif [[ $series == Nanjian ]]; then
        args+=(-JinCiLangbaiStudy)
    elif [[ $series == Langbai ]]; then
        args+=(-JinCiLangbaiStudy)
        if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldLangbaiTrees); fi
        if [[ $run == drift || $run == legacy ]]; then args+=(-JinCiLangbaiDrift); fi
        if [[ $run == legacy ]]; then args+=(-JinCiOldLangbai); fi
    else
        args+=(-JinCiOldLangbai)
        if [[ $run == Base* || $run == before ]]; then args+=(-JinCiOldGuosun); fi
    fi
    if [[ $2 == keys ]]; then
        args+=(-JinCiGuosunTiming -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-JinCiGuosunTiming -novsync "-ExecCmds=t.MaxFPS 0"
                  "-csvCaptureFrames=$samples" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Guosun"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds="$seconds" > "$log" 2>&1
    grep -E 'JC_GUOSUN material=|JC_GUOSUN_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q 'JC_GUOSUN_RUN shot=1 step=149 ' "$log"
    else grep -q "JC_GUOSUN_END steps=$end" "$log"; fi
done
