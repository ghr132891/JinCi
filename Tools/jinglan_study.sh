#!/bin/bash
# Capture both apron materials in independent user directories.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Jinglan
bench=-JinCiJianboBench
flags=(-JinCiOldWenjin)
if [[ ${1:-} == --wenjin ]]; then
    shift
    edition=Wenjin
    flags=(-JinCiOldYanjie)
    bench=-JinCiWenjinBench
elif [[ ${1:-} == --zhuzi ]]; then
    shift
    edition=Zhuzi
    flags=(-JinCiOldSuifeng)
    bench=-JinCiZhuziBench
elif [[ ${1:-} == --yishi ]]; then
    shift
    edition=Yishi
    flags=(-JinCiOldSuiying)
elif [[ ${1:-} == --suiying ]]; then
    shift
    edition=Suiying
    flags=(-JinCiOldLianguang)
    bench=-JinCiSuiyingBench
    if [[ -z ${2:-} ]]; then flags+=(-JinCiSuiyingStudy); fi
fi
case "$edition:${2:-}" in
    Jinglan:|Wenjin:|Yishi:|Yishi:retry|Suiying:|Suiying:retry|*:timing|Jinglan:retry|Wenjin:retry|Wenjin:inlay|Zhuzi:inlay|Zhuzi:low) valid=1 ;;
    *) valid=0 ;;
esac
[[ $# -ge 1 && $# -le 2 && $valid == 1 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/jinglan_study.sh [--wenjin|--zhuzi|--yishi|--suiying] NEW_LABEL [timing|retry|inlay|low]"; exit 2; }
base="Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
if [[ ${2:-} == timing ]]; then
    runs=(Base01 New02 New03 Base04)
    frames=220
    if [[ $edition == Yishi || $edition == Suiying ]]; then
        frames=720
        flags+=(-JinCiVerifyBeds)
    fi
    mode=(-JinCiCourt -JinCiQuantingBench "$bench" -JinCiBench -novsync "-ExecCmds=t.MaxFPS 0"
          -ResX=1920 -ResY=1080 "-csvCaptureFrames=$frames" -csvCompression=0 -ExitAfterCsvProfiling)
    end="JC_BENCH point=springs"
elif [[ ${2:-} == low ]]; then
    runs=(after before)
    cmds=r.TextureStreaming,
    for ((i=1;i<126;i++)); do cmds+="defer "; done
    cmds+="Shot filename=Relief -nosuffix"
    mode=(-JinCiCourt -JinCiQuantingBench "$bench" -JinCiBench -benchmark -fps=30 -seconds=6
          -ResX=1280 -ResY=800 -RenderOffscreen "-ExecCmds=$cmds"
          '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    end="JC_BENCH point=springs"
elif [[ ${2:-} == inlay ]]; then
    runs=(after before)
    mode=(-JinCiPortraits -JinCiWenjinStudy -JinCiVerifyBeds -benchmark -fps=30 -seconds=15
          -ResX=1280 -ResY=800 -RenderOffscreen '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    end="JC_WENJIN_END frames=180"
elif [[ ${2:-} == retry ]]; then
    runs=(after before)
    mode=(-JinCiPortraits -JinCiJinglanStudy -JinCiVerifyBeds -benchmark -fps=30 -seconds=15
          -ResX=1280 -ResY=800 -RenderOffscreen '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    end="JC_JINGLAN_END frames=180"
else
    runs=(after before)
    mode=(-JinCiPortraits -JinCiYinglingReel -JinCiVerifyBeds -benchmark -fps=30 -seconds=32
          -ResX=1280 -ResY=800 -RenderOffscreen '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    end="JC_QINGBO_END shots=450"
fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    if [[ $run == before || $run == Base* ]]; then old="-JinCiOld$edition"; fi
    log="$base/$run.log"
    echo "$run"
    if [[ ${2:-} != timing ]]; then
        mkdir -p "$base/$run"
        if [[ ${2:-} != retry ]]; then mkdir -p "$base/$run/Saved/Yingling/reel"; fi
        touch "$base/$run/started"
    fi
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${flags[@]+"${flags[@]}"} ${old:+"$old"} "-UserDir=$base/$run" -windowed "${mode[@]}" \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
    grep -E 'JC_JIANBO material|JC_QINGBO_END|JC_JINGLAN_END|JC_WENJIN_END|JC_BENCH point|: Error:|Failed to compile Material' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    grep -q "$end" "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
