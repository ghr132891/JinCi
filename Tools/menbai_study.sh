#!/bin/bash
# Approach, inspect and walk around trees using isolated user directories.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 2 || ( $# == 3 && ($3 == Toulin || $3 == Tingbai || $3 == Rangbai) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys) ]] ||
    { echo 'Usage: bash Tools/menbai_study.sh NEW_LABEL views|timing|keys [Toulin|Tingbai|Rangbai]'; exit 2; }
study=${3:-Menbai}
tag=MENBAI
if [[ $study == Toulin ]]; then tag=TOULIN; fi
if [[ $study == Tingbai ]]; then tag=TINGBAI; fi
if [[ $study == Rangbai ]]; then tag=RANGBAI; fi
last=1
if [[ $study == Rangbai ]]; then last=5; fi
base="Saved/$study/$1"
mkdir -p "Saved/$study"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof "-JinCi${study}Study" "-UserDir=$base/$run")
    if [[ $study == Menbai || $study == Toulin ]]; then args+=(-JinCiOldTingbai); fi
    if [[ $study == Tingbai ]]; then args+=(-JinCiOldRangbai); fi
    if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$study"); fi
    if [[ $2 == keys ]]; then
        args+=("-JinCi${study}Timing" -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $2 == timing ]]; then
            args+=("-JinCi${study}Timing" -novsync "-ExecCmds=t.MaxFPS 0"
                  "-csvCaptureFrames=$((120*last+116))" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/$study"
        fi
    fi
    if [[ $2 != timing ]]; then args+=(-JinCiVerifyBeds); fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8615 "${args[@]}" -benchmark -fps=30 -seconds=31 > "$log" 2>&1
    grep -E "JC_MENBAI trees=|JC_TOULIN beds=|JC_${tag}_SWEEP|JC_${tag}_END|JC_FAIL" "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing ]]; then grep -q "JC_${tag}_RUN shot=$last step=110 " "$log"
    else grep -q "JC_${tag}_END frames=540 pages=0 closed=1" "$log"; fi
done
