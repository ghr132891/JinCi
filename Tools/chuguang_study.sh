#!/bin/bash
# The first game frame can precede the first pawn tick. Keep the CSV's frame zero.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^(timing|gate|images)$ && $2 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/chuguang_study.sh timing|gate|images NEW_LABEL"; exit 2; }
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
base="Saved/Chuguang/$2"
mkdir -p Saved/Chuguang
mkdir "$base"
if [[ $1 != images ]]; then
    samples=(Gate01 Stage01 Stage02 Gate02 Gate03 Stage03 Stage04 Gate04)
    # Repeat the gate in reverse version order to check for an order effect.
    if [[ $1 == gate ]]; then samples=(Gate02 Gate01 Gate04 Gate03); fi
    mode=(-novsync "-ExecCmds=t.MaxFPS 0,r.AsyncPipelineCompile" -csvCaptureFrames=320 -csvCompression=0 -ExitAfterCsvProfiling)
else
    samples=(Gate01 Stage01 Stage02 Gate02)
    cmds=r.TextureStreaming
    for n in 3 9 18 33 61 126; do
        cmds+=,
        for ((i=1;i<n;i++)); do cmds+="defer "; done
        cmds+="Shot filename=Frame$n -nosuffix"
    done
    mode=(-RenderOffscreen "-ExecCmds=$cmds" -benchmark -fps=30 -seconds=6)
fi
for run in "${samples[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    opts=(-JinCiChuguangProbe -JinCiOldZhuzi)
    if [[ $run == Stage* ]]; then opts+=(-JinCiCourt -JinCiQuantingBench -JinCiYanjieBench -JinCiBench); fi
    if [[ $run == *01 || $run == *04 ]]; then opts+=(-JinCiOldChuguang); fi
    log="$base/$run.log"
    echo "$run"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        "${opts[@]}" "-UserDir=$base/$run" -windowed -ResX=1920 -ResY=1080 "${mode[@]}" \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8614 >"$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    grep 'JC_CHUGUANG' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
done
