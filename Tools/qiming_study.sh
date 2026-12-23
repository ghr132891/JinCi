#!/bin/bash
# Two entry cameras and four direct keyboard descents. Keep player saves isolated.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[A-Za-z][A-Za-z0-9_-]{0,45}$ && ($2 == keys || $2 == views || $2 == reflection) ]] ||
    { echo "Usage: bash Tools/qiming_study.sh NEW_LABEL keys|views|reflection"; exit 2; }
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ed="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
d="$PWD/Saved/Qiming/$1"
mkdir -p Saved/Qiming
mkdir "$d"
samples=(OldKeys02 NewKeys02)
if [[ $2 != keys ]]; then
    samples=(CourtBase01 CourtNew01 CourtNew02 CourtBase02 GateBase01 GateNew01)
fi
for run in "${samples[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    dir="$d/$run"
    mkdir "$dir"
    args=()
    if [[ $2 == reflection ]]; then
        args+=(-JinCiYingchuStudy)
        if [[ $run == *Base* ]]; then args+=(-JinCiOldYingchu); fi
    elif [[ $run == Old* || $run == *Base* ]]; then
        args+=(-JinCiOldQiming)
    fi
    if [[ $2 == views ]]; then args+=(-JinCiOldYingchu); fi
    if [[ $2 == keys ]]; then
        args+=(-nullrhi -seconds=24 -JinCiProof -JinCiYinpuStudy -JinCiQimingStudy)
    else
        if [[ $run == Court* ]]; then args+=(-JinCiCourt -JinCiBench); fi
        cmds=r.TextureStreaming
        for n in 3 9 18 33 61 126; do
            cmds+=,
            for ((i=1;i<n;i++)); do cmds+="defer "; done
            cmds+="Shot filename=Frame$n -nosuffix"
        done
        args+=(-JinCiChuguangProbe -windowed -ResX=1400 -ResY=850 -RenderOffscreen "-ExecCmds=$cmds" -seconds=6)
    fi
    nice -n 10 "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$dir" -benchmark -fps=30 -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 "${args[@]}" >"$dir/log.txt" 2>&1
    grep -q 'LogExit: Exiting.' "$dir/log.txt"
done
