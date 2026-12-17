#!/bin/bash
# Compare launch options in reverse order on the second pass. Isolate each profile.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 1 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/chujian_study.sh NEW_LABEL"; exit 2; }
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Chujian/$1"
mkdir -p Saved/Chujian
mkdir "$base"
for sample in Full01 Sync01 Play01 Play02 Sync02 Full02; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    JINCI_PLAY_TOOLS=0
    if [[ $sample == Full* ]]; then JINCI_PLAY_TOOLS=1; fi
    source Tools/standalone.sh
    # Play is the asynchronous candidate. Sync uses the standalone default.
    if [[ $sample == Play* ]]; then jinci_standalone_args+=(-AssetGatherSync=false); fi
    log="$base/$sample.log"
    echo "$sample"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        "-UserDir=$base/User_$sample" -windowed -ResX=1920 -ResY=1080 -novsync \
        "-ExecCmds=t.MaxFPS 0,r.AsyncPipelineCompile" -nosound -unattended \
        -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8609 -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1
    grep -F 'r.AsyncPipelineCompile = "2"' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
done
python3 -B Tools/chujian_check.py "$1"
