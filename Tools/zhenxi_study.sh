#!/bin/bash
# Test a fresh user directory and a separate one seeded with the project registry.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 1 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/zhenxi_study.sh NEW_LABEL"; exit 2; }
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
base="Saved/Zhenxi/$1"
root="$HOME/Library/Application Support/Epic/UnrealEngine/5.9"
[[ ! -e "$root/$base" ]] || { echo "Choose an unused UE user directory"; exit 1; }
mkdir -p Saved/Zhenxi
mkdir "$base"
for view in Menu Gate Tree; do
    opts=(-windowed)
    if [[ $view != Menu ]]; then
        opts+=(-JinCiCourt -JinCiQuantingBench -JinCiBench)
        if [[ $view == Gate ]]; then opts+=(-JinCiYuanxingBench); else opts+=(-JinCiShuxingBench); fi
    fi
    for run in First Cached; do
        if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
        name="$view$run"
        if [[ $run == Cached ]]; then
            # Standalone -game may exit without writing a new registry.
            # Copy into a new directory. Never link the original or reuse a player profile.
            cache="$root/$base/$name/Intermediate/CachedAssetRegistry"
            mkdir -p "$root/$base/$name/Intermediate"
            mkdir "$cache"
            cp Intermediate/CachedAssetRegistry/CachedAssetRegistry_*.{ref,bin} "$cache/"
        fi
        log="$base/$name.log"
        echo "$name"
        "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
            "${opts[@]}" "-UserDir=$base/$name" -JinCiChuguangProbe -ResX=1920 -ResY=1080 \
            -novsync "-ExecCmds=t.MaxFPS 0" -nosound -unattended -NoSplash -NoLiveCoding \
            -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
            -csvCaptureFrames=520 -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1
        grep -Fq 'LogExit: Exiting.' "$log"
        if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
        profile=$(sed -nE 's|^.*Writing CSV to file : .*/CSV/(Profile[[:alnum:]_().-]*\.csv)[[:space:]]*$|\1|p' "$log")
        [[ -n "$profile" && "$profile" != *$'\n'* ]]
        cp "$root/$base/$name/Saved/Profiling/CSV/$profile" "$base/$name.csv"
        grep 'JC_CHUGUANG frame=' "$log"
    done
    if [[ $view != Menu ]]; then python3 -B Tools/frame_report.py --fixed-view "$base/$view"*.csv; fi
done
python3 -B Tools/zhenxi_check.py "$base"
