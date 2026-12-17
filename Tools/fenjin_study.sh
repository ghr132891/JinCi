#!/bin/bash
# Compare the previous Mac default with the project setting in separate processes.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && ($1 == gate || $1 == menu) && $2 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/fenjin_study.sh gate|menu NEW_LABEL"; exit 2; }
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Fenjin/$2"
mkdir -p Saved/Fenjin
mkdir "$base"
for sample in Old01 Court01 Court02 Old02; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    opts=()
    if [[ $1 == gate ]]; then
        opts+=(-JinCiCourt -JinCiBench -JinCiEntryProbe -JinCiOldJinglan)
    else
        opts+=("-UserDir=$base/User_$sample")
    fi
    mode=2
    if [[ $sample == Old* ]]; then
        opts+=('-ini:Engine:[SystemSettings]:r.AsyncPipelineCompile=1')
        mode=1
    fi
    log="$base/$sample.log"
    echo "$1 $sample"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game "${opts[@]}" \
        -windowed -ResX=1920 -ResY=1080 -novsync "-ExecCmds=t.MaxFPS 0,r.AsyncPipelineCompile" \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8609 -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1
    grep -F "r.AsyncPipelineCompile = \"$mode\"" "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
done
python3 -B Tools/fenjin_check.py "$1" "$2"
