#!/bin/bash
# Matched player, shore and planting views followed by a separate timing pass.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Yanjie
flags=(-JinCiOldZhuzi)
if [[ ${1:-} == --suifeng ]]; then
    shift
    edition=Suifeng
    flags=(-JinCiOldYishi)
fi
[[ ( $# == 1 || ( $# == 2 && ( $2 == timing || $2 == steady ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/yanjie_study.sh [--suifeng] NEW_LABEL [timing|steady]"; exit 2; }
base="Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
if [[ $# == 2 ]]; then
    frames=220
    if [[ $2 == steady ]]; then frames=720; fi
    runs=(Base01 New02 New03 Base04)
    mode=(-JinCiCourt -JinCiQuantingBench -JinCiYanjieBench -JinCiBench -novsync "-ExecCmds=t.MaxFPS 0"
          -ResX=1920 -ResY=1080 "-csvCaptureFrames=$frames" -csvCompression=0 -ExitAfterCsvProfiling)
    end="JC_BENCH point=springs"
else
    runs=(after before)
    mode=(-JinCiPortraits -JinCiYanjieStudy -benchmark -fps=30 -seconds=32
          -ResX=1280 -ResY=800 -RenderOffscreen '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    end="JC_YANJIE_END frames=450"
fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    if [[ $run == before || $run == Base* ]]; then old="-JinCiOld$edition"; fi
    mkdir "$base/$run"
    touch "$base/$run/started"
    log="$base/$run.log"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} "-UserDir=$base/$run" -windowed "${mode[@]}" -JinCiVerifyBeds ${flags[@]+"${flags[@]}"} \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
    echo "$run"
    grep -E 'JC_YANJIE_END|JC_YANJIE_SIDE|JC_QINGLU_CHECK|JC_BENCH point|: Error:' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    grep -q "$end" "$log"
    grep -q 'JC_QINGLU_CHECK .* invalid=0' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
