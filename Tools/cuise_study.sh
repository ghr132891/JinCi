#!/bin/bash
# Keep screenshot readback out of the frame-time experiment.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^(images|timing)$ && $2 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/cuise_study.sh images|timing NEW_LABEL"; exit 2; }
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/Cuise/$2"
mkdir -p Saved/Cuise
mkdir "$base"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
if [[ $1 == images ]]; then
    # DEFER advances real game ticks. HighResShot would redraw a frozen world.
    cmds=r.TextureStreaming
    for n in 2 8 17 32 60 125; do
        cmds+=,
        for ((i=0;i<n;i++)); do cmds+="defer "; done
        cmds+="Shot filename=Frame$((n+1)) -nosuffix"
    done
    profile=(-RenderOffscreen "-ExecCmds=$cmds" -benchmark -fps=30 -seconds=6)
else
    profile=(-novsync "-ExecCmds=t.MaxFPS 0,r.AsyncPipelineCompile" -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling)
fi
for sample in Sync01 Sync02 Sync03 Sync04; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    log="$base/$sample.log"
    version=""
    case $sample in Sync01|Sync04) version=-JinCiOldCuise;; esac
    echo "$sample"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${version:+"$version"} "-UserDir=$base/User_$sample" -windowed -ResX=1920 -ResY=1080 \
        "${profile[@]}" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8609 >"$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ -z $version ]]; then grep 'JC_CUISE slots=2 canopy=M_LintingGrove' "$log"; fi
done
