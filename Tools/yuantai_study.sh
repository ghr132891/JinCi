#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 1 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/yuantai_study.sh NEW_LABEL"; exit 2; }
base="Saved/Yuantai/$1"
mkdir -p Saved/Yuantai
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
for run in after before; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    if [[ $run == before ]]; then old=-JinCiOldYuantai; fi
    log="$base/$run.log"
    mkdir "$base/$run"
    echo "$run"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} "-UserDir=$base/$run" -windowed -JinCiPortraits -JinCiOldChengli -JinCiYuantaiStudy -JinCiYuantai \
        -benchmark -fps=30 -seconds=27 -JinCiVerifyBeds -ResX=1400 -ResY=850 -RenderOffscreen \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout \
        -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    grep 'JC_YUANTAI_END frames=17' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
