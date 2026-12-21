#!/bin/bash
# Bridge return point, keyboard journal and the original lotus overview.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == archive || $2 == views || $2 == timing) ]] ||
    { echo 'Usage: bash Tools/guilian_study.sh NEW_LABEL archive|views|timing'; exit 2; }
base="Saved/Guilian/$1"
mkdir -p Saved/Guilian
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    archive) runs=(Write Resume); token=$(uuidgen) ;;
    timing) runs=(Base01 New02 New03 Base04) ;;
    views) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    if [[ $2 == timing ]]; then
        args=(-JinCiCourt -JinCiBench -JinCiZhijinBench "-UserDir=$base/$run" -RenderOffscreen
              -windowed -ResX=1920 -ResY=1080 -novsync "-ExecCmds=t.MaxFPS 0"
              -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling)
        if [[ $run == Base* ]]; then args+=(-JinCiOldGuilian); fi
    elif [[ $2 == archive ]]; then
        args=(-nullrhi -JinCiTest "-JinCiArchive=$token" -JinCiGuilianArchive "-JinCi$run" "-UserDir=$base/book" -fps=60)
    else
        mkdir -p "$base/$run/Saved/Guilian"
        args=(-JinCiProof -JinCiGuilianStudy "-UserDir=$base/$run" -RenderOffscreen
              -windowed -ResX=1280 -ResY=800 -fps=30
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $run == before ]]; then args+=(-JinCiOldGuilian); fi
    fi
    if [[ $2 != timing ]]; then args+=(-benchmark -seconds=23); fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" > "$log" 2>&1
    grep -E 'JC_BENCH point=fork|JC_GUILIAN_(RELIEF|END|WRITE|RESUME)|JC_FAIL' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    case "$run" in
        New*|Base*) grep -q 'JC_BENCH point=fork open=1 input=0 save=0' "$log" ;;
        Write) grep -q 'JC_GUILIAN_WRITE lower=0 manual=1 auto=2' "$log" ;;
        Resume) grep -q 'JC_GUILIAN_RESUME manual=1 auto=2 retry=1' "$log" ;;
        *) grep -q 'JC_GUILIAN_END frames=270 rest=1' "$log" ;;
    esac
done
