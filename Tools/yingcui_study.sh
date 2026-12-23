#!/bin/bash
# Isolated game processes. Keep the normal shader and mesh compiler settings.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[a-zA-Z][a-zA-Z0-9_-]{0,45}$ ]] || exit 2
case "$2" in
    views|gate) runs=(GateBase01 GateNew01 GateNew02 GateBase02) ;;
    timing|lead) runs=(TimeBase01 TimeNew01 TimeNew02 TimeBase02) ;;
    title) runs=(TitleBase01 TitleNew01) ;;
    ruler) runs=(Ruler) ;;
    books) runs=(Write Resume) ;;
    *) echo 'Usage: bash Tools/yingcui_study.sh LABEL views|timing|title|books|gate|lead|ruler'; exit 2 ;;
esac
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ed="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
root="$PWD/Saved/Yingcui/$1"
mkdir -p Saved/Yingcui
mkdir "$root"
if [[ $2 == books ]]; then
    token=$(uuidgen)
    mkdir "$root/Books"
fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    if [[ $2 == books ]]; then
        dir="$root/Books"
        log="$dir/$run.log"
        args=(-nullrhi -JinCiTest "-JinCiArchive=$token" "-JinCi$run" -JinCiYingcuiBooks -fps=60 -seconds=55)
    else
        dir="$root/$run"
        mkdir "$dir"
        log="$dir/log.txt"
        if [[ $2 == ruler ]]; then
            args=(-JinCiProof -JinCiYinchiKeys -nullrhi -fps=30 -seconds=53)
        else
            args=(-JinCiChuguangProbe -RenderOffscreen -windowed -ResX=1400 -ResY=850 -fps=30 -seconds=6)
            if [[ $run == *Base* ]]; then
                if [[ $2 == gate || $2 == lead ]]; then args+=(-JinCiOldYinchi)
                else args+=(-JinCiOldYingcui); fi
            fi
            if [[ $2 == title ]]; then
                cmds=r.TextureStreaming
                for n in 3 9 18 33 61 126; do
                    cmds+=,
                    for ((i=1;i<n;i++)); do cmds+="defer "; done
                    cmds+="Shot filename=Frame$n -nosuffix"
                done
                args+=("-ExecCmds=$cmds")
            else
                args+=(-JinCiCourt -JinCiBench -JinCiEntryProbe -JinCiYingcuiStudy)
                if [[ $2 == timing || $2 == lead ]]; then args+=(-JinCiYingcuiTime); fi
            fi
        fi
    fi
    nice -n 10 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" >"$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    if grep -Eq ': Error:|JC_FAIL|Fatal error:|Ensure condition failed' "$log"; then exit 1; fi
done
