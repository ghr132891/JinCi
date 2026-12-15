#!/bin/bash
# Rebuild the overhead environment from the in-game theatre. No editor viewport required.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
dir=Saved/Jianbo/probe
mkdir -p "$dir"
touch "$dir/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
  -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
  -ModelContextProtocolPort=8613 -RenderOffscreen -windowed -ResX=1536 -ResY=1536 \
  '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
  -JinCiPortraits -JinCiOldJianbo -JinCiJianboProbe -benchmark -fps=30 -seconds=22 >"$dir/bake.log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material' "$dir/bake.log"; then exit 1; fi
grep -F "JC_JIANBO_PROBE faces=5" "$dir/bake.log"
grep -Fq "LogExit: Exiting." "$dir/bake.log"
python3 -B Tools/jianbo_dome.py
