#!/bin/bash
# Measure a settled court -> gate transition, including frames after registration.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
series=Yuyin
mode=--yuyin
samples=(Old01 Court01 Court02 Old02)
case "${1:-}" in
    --jiebai)
        series=Jiebai
        mode="$1"
        shift ;;
    --shoujing|--warm|--fallback)
        series=Shoujing
        mode="$1"
        shift
        if [[ $mode == --fallback ]]; then samples=(Shallow Legacy); fi ;;
esac
if [[ $# != 1 || ! $1 =~ ^[a-zA-Z0-9_-]+$ ]]; then echo "Usage: bash Tools/yuyin_entry.sh [--shoujing|--warm|--fallback|--jiebai] LABEL"; exit 2; fi
base=Saved/"$series"/"$1"
mkdir -p "Saved/$series"
mkdir "$base"
for sample in "${samples[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    # Keep these historical studies on the pre-Fenjin pipeline mode.
    args=(-JinCiCourt -JinCiBench -JinCiEntryProbe -JinCiOldJinglan '-ini:Engine:[SystemSettings]:r.AsyncPipelineCompile=1')
    if [[ $series != Jiebai ]]; then args+=(-JinCiOldPusui); fi
    if [[ $series == Yuyin ]]; then args+=(-JinCiOldShoujing); fi
    if [[ $sample == Old* ]]; then args+=("-JinCiOld$series"); fi
    if [[ $mode == --warm && $sample == Court* ]]; then args+=(-JinCiShoujingWarm); fi
    if [[ $sample == Shallow ]]; then args+=(-JinCiWaterFallback=1); fi
    if [[ $sample == Legacy ]]; then args+=(-JinCiWaterFallback=2); fi
    log="$base/$sample.log"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game "${args[@]}" \
        -windowed -ResX=1920 -ResY=1080 -novsync "-ExecCmds=t.MaxFPS 0" -nosound -unattended \
        -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8609 \
        -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    grep -q 'JC_ENTRY tick=20 ' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed' "$log"; then exit 1; fi
    echo "$sample"
    grep -E 'JC_POOL_LOAD|JC_SHOUJING|JC_YUYIN|JC_GARDEN_COST zone=walk|JC_ENTRY (pose|tick=0 )|JC_LIANJING' "$log" | cut -c49-
done
python3 -B Tools/yuyin_check.py "$base" "$mode"
