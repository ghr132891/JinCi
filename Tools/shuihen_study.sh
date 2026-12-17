#!/bin/bash
# Render matched high-water, bridge and falling-water views with isolated user directories.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 1 || ( $# == 2 && $2 == timing ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/shuihen_study.sh NEW_LABEL [timing]"; exit 2; }
base="Saved/Shuihen/$1"
mkdir -p Saved/Shuihen
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
# Keep both historical wall samples on the same open-water material.
jinci_standalone_args+=(-JinCiOldYingbo)
# Measure the bridge without fixed time steps, screenshot capture or archive input.
if [[ ${2:-} == timing ]]; then
    for sample in Base01 New02 New03 Base04; do
        if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
        old=""
        if [[ $sample == Base* ]]; then old=-JinCiOldShuihen; fi
        log="$base/$sample.log"
        echo "$sample"
        "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
            ${old:+"$old"} "-UserDir=$base/$sample" -windowed -ResX=1920 -ResY=1080 \
            -JinCiCourt -JinCiBench -JinCiZhijinBench -novsync "-ExecCmds=t.MaxFPS 0" \
            -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling \
            -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
            -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
        grep -q 'LogExit: Exiting.' "$log"
        grep -q 'JC_BENCH point=fork' "$log"
        if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    done
    exit 0
fi
for version in after before; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    if [[ $version == before ]]; then old=-JinCiOldShuihen; fi
    log="$base/$version.log"
    echo "$version"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} "-UserDir=$base/$version" -windowed -ResX=1400 -ResY=850 -RenderOffscreen \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 -JinCiPortraits -JinCiShuihenStudy -benchmark -fps=30 -seconds=23 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' >"$log" 2>&1
    grep -E 'JC_SHUIHEN stone|JC_SHUIHEN_END|: Error:|Failed to compile Material' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    grep -q 'JC_SHUIHEN_END frames=10' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
done
