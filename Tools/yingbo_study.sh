#!/bin/bash
# Matched entrance and detail shots in isolated user directories.
set -euo pipefail
cd "$(dirname "$0")/.."
series=Yingbo
study=-JinCiYingboStudy
end=JC_QINGWU_END
if [[ ${1:-} == --cengbai ]]; then
    series=Cengbai
    study=-JinCiDongbaiStudy
    end=JC_XIBAI_END
    shift
fi
[[ ( $# == 1 || ( $# == 2 && $2 == timing ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/yingbo_study.sh [--cengbai] NEW_LABEL [timing]"; exit 2; }
base="Saved/$series/$1"
mkdir -p Saved/$series
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
# The Cengbai pair compares crowns with the same historic bank on both sides.
jinci_standalone_args+=(-JinCiOldShenqing)
if [[ $series == Yingbo ]]; then jinci_standalone_args+=(-JinCiOldCengbai); fi
# Measure the full pond without fixed time steps, screenshot capture or archive input.
if [[ ${2:-} == timing ]]; then
    for sample in Base01 New02 New03 Base04; do
        if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
        old=""
        if [[ $sample == Base* ]]; then old="-JinCiOld$series"; fi
        log="$base/$sample.log"
        echo "$sample"
        "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
            ${old:+"$old"} "-UserDir=$base/$sample" -windowed -ResX=1920 -ResY=1080 \
            -JinCiCourt -JinCiBench -novsync "-ExecCmds=t.MaxFPS 0" \
            -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling \
            -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
            -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
        grep -q 'LogExit: Exiting.' "$log"
        grep -q 'JC_BENCH point=court' "$log"
        if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    done
    exit 0
fi
for version in after before; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    if [[ $version == before ]]; then old="-JinCiOld$series"; fi
    log="$base/$version.log"
    if [[ $series == Cengbai ]]; then
        mkdir -p "$base/$version/Saved/Dongbai/after"
        touch "$base/$version/Saved/Dongbai/after/started"
    fi
    echo "$version"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} "-UserDir=$base/$version" -windowed -ResX=1280 -ResY=800 -RenderOffscreen \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 -JinCiPortraits "$study" -benchmark -fps=30 -seconds=23 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' >"$log" 2>&1
    grep -E "JC_HUITAN material|JC_DONGBAI mesh|$end|: Error:|Failed to compile Material" "$log"
    grep -q 'LogExit: Exiting.' "$log"
    grep -q "$end frames=270" "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
done
