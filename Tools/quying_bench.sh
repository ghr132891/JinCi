#!/bin/bash
# Keep the same channel camera, scene and render mode across both editions.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 1 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/quying_bench.sh NEW_LABEL"; exit 2; }
base="Saved/Quying/$1"
mkdir -p Saved/Quying
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
for name in before1 after1 after2 before2; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    material=M_QuyingWater
    if [[ $name == before* ]]; then old=-JinCiOldQuying; material=M_SuhenWater; fi
    log="$base/$name.log"
    echo "$name"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} -JinCiCourt -JinCiQuantingBench -JinCiChannelBench -JinCiBench \
        -windowed -ResX=1920 -ResY=1080 -RenderOffscreen -novsync "-ExecCmds=t.MaxFPS 0" \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout \
        -FullStdOutLogOutput -ModelContextProtocolPort=8613 -csvCaptureFrames=520 \
        -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1
    grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
    grep -Fq 'JC_ART_CAMERA eye=X=-28048.000 Y=-166.000 Z=3728.000 target=X=-27900.000 Y=-63.000 Z=3594.000 fov=58.0' "$log"
    grep -Fq "JC_SUHEN channels=3 traces=16 material=$material" "$log"
    grep -Fq 'LogExit: Exiting.' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    profile=$(sed -nE 's|^.*Writing CSV to file : .*/CSV/(Profile[[:alnum:]_().-]*\.csv)[[:space:]]*$|\1|p' "$log")
    [[ -n "$profile" && "$profile" != *$'\n'* ]]
    cp "$HOME/Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling/CSV/$profile" "$base/$name.csv"
done
python3 -B Tools/frame_report.py --fixed-view "$base"/*.csv
for side in before after; do
    python3 -B Tools/frame_report.py --fixed-view --pool "$base/$side"*.csv
done
