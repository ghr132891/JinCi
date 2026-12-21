#!/bin/bash
# Compare bare stone, player-driven fans, and identical wind with foot motion suppressed.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 2 || ( $# == 3 && $3 == Luodi ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys) ]] ||
    { echo 'Usage: bash Tools/xinglu_study.sh NEW_LABEL views|timing|keys [Luodi]'; exit 2; }
study=${3:-Xinglu}
base="Saved/$study/$1"
frames=540
mkdir -p "Saved/$study"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views) runs=(after before still) ;;
esac
if [[ $study == Luodi ]]; then
    frames=690
    if [[ $2 == views ]]; then runs=(after before); fi
fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null || pgrep -f '[U]nrealBuildTool.dll JinCiEditor' >/dev/null; then exit 1; fi
    args=(-JinCiProof -JinCiXingluStudy "-UserDir=$base/$run")
    if [[ $study == Luodi ]]; then args+=(-JinCiLuodiStudy); else args+=(-JinCiOldLuodi); fi
    if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$study"); fi
    if [[ $run == still ]]; then args+=(-JinCiStillXinglu); fi
    if [[ $2 == keys ]]; then
        args+=(-JinCiXingluTiming -nullrhi)
    else
        args+=(-RenderOffscreen -windowed '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=(-ResX=1280 -ResY=800 -JinCiXingluTiming -novsync "-ExecCmds=t.MaxFPS 0"
                   -csvCaptureFrames=236 -csvCompression=0 -ExitAfterCsvProfiling)
        else
            args+=(-ResX=960 -ResY=600)
            mkdir -p "$base/$run/Saved/Xinglu"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8614 "${args[@]}" -benchmark -fps=30 -seconds=33 > "$log" 2>&1
    grep -E 'JC_XINGLU |JC_XINGLU_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q 'JC_XINGLU_RUN shot=1 step=110 ' "$log"
    else grep -q "JC_XINGLU_END frames=$frames pages=0 closed=1" "$log"; fi
done
