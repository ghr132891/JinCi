#!/bin/bash
# Keep the camera, pond level and flower sway identical on both passes.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Shuye
case "${1:-}" in
    --gongying) edition=Gongying; shift ;;
    --nizong) edition=Nizong; shift ;;
esac
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/shuye_study.sh [--gongying|--nizong] NEW_LABEL tide|distance|timing"; exit 2; }
runs=(before after)
case "$2" in
    tide) study=Qianhen ;;
    distance) study=Suijing ;;
    timing) study=Zesui; runs=(Base01 New02 New03 Base04) ;;
    *) exit 2 ;;
esac
base="Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    if [[ $run == before || $run == Base* ]]; then old="-JinCiOld$edition"; fi
    log="$base/$run.log"
    if [[ $2 == timing ]]; then
        mode=(-JinCiCourt -JinCiTingpuBench -JinCiZesuiBench -JinCiBench -novsync "-ExecCmds=t.MaxFPS 0"
              -ResX=1920 -ResY=1080 -csvCaptureFrames=720 -csvCompression=0 -ExitAfterCsvProfiling)
        end="JC_BENCH point=bed open=1 input=0 save=0"
    else
        mkdir -p "$base/$run/Saved/$study/after"
        mode=(-JinCiPortraits "-JinCi${study}Study" -benchmark -fps=30 -seconds=18
              -ResX=1280 -ResY=800 -RenderOffscreen
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False'
              '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False')
        end="JC_$(echo "$study" | tr 'a-z' 'A-Z')_END frames=270"
    fi
    echo "$run"
    # Pin the historical plant comparison to the original bed.
    if [[ $edition == Shuye ]]; then mode+=(-JinCiOldGongying); fi
    if [[ $edition == Gongying ]]; then mode+=(-JinCiOldNizong); fi
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} "-UserDir=$base/$run" -windowed "${mode[@]}" \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout \
        -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    grep "$end" "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
