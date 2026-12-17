#!/bin/bash
# Reuse the archive fixture's isolated keyboard journey, then inspect the two
# lamp beds with a turn in both directions and three fixed close views.
set -euo pipefail
cd "$(dirname "$0")/.."
series=Jianshi
current=-JinCiOldTaihen
if [[ ${1:-} == --taihen ]]; then
    shift
    series=Taihen
    current=-JinCiOldYanjie
fi
[[ ( $# == 1 || ( $# == 2 && $2 == timing ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/jianshi_study.sh [--taihen] NEW_LABEL [timing]"; exit 2; }
base="Saved/$series/$1"
mkdir -p "Saved/$series"
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
# Keep screenshots and fixed-step simulation out of the real-frame profile.
if [[ ${2:-} == timing ]]; then
    for sample in Sync01 Sync02 Sync03 Sync04; do
        if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
        case $sample in
            Sync01|Sync04) config="-JinCiOld$series" ;;
            *) config="$current" ;;
        esac
        log="$base/$sample.log"
        echo "$sample"
        "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
            ${config:+"$config"} "-UserDir=$base/User_$sample" -windowed -ResX=1920 -ResY=1080 \
            -novsync "-ExecCmds=t.MaxFPS 0,r.AsyncPipelineCompile,r.NumBufferedOcclusionQueries,r.Occlusion.ResetHoldsBufferedFrames,r.HZBOcclusion" \
            -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling \
            -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
            -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8609 >"$log" 2>&1
        grep -q 'LogExit: Exiting.' "$log"
        if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
        grep -E 'r.(HZBOcclusion|NumBufferedOcclusionQueries|Occlusion.ResetHoldsBufferedFrames) = ' "$log"
    done
    exit 0
fi

for version in after before; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old="$current"
    if [[ $version == before ]]; then old="-JinCiOld$series"; fi
    log="$base/$version.log"
    echo "$version"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} "-UserDir=$base/$version" -windowed -ResX=1400 -ResY=850 -RenderOffscreen \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8609 -JinCiTest "-JinCiArchive=$(uuidgen)" -JinCiWrite \
        -JinCiGateStudy -JinCiVerifyBeds -benchmark -fps=60 -seconds=10 >"$log" 2>&1
    grep -E 'JC_GARDEN_ZONE|JC_QINGLU_CHECK|JC_JIANSHI_END' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    grep -q 'JC_JIANSHI_END frames=7' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
done
