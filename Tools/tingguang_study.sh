#!/bin/bash
# Standalone only. Use a fresh UserDir and never overwrite a reviewed capture.
set -euo pipefail
cd "$(dirname "$0")/.."
stage=Tingguang
old=-JinCiOldTingguang
if [[ ${1:-} == --lisheng || ${1:-} == --liying ]]; then
    if [[ $1 == --liying ]]; then stage=Liying; old=-JinCiOldLiying
    else stage=Lisheng; old=-JinCiOldLisheng; fi
    shift
    [[ ${2:-} =~ ^(views|timing|keys)$ ]] || exit 2
elif [[ ${2:-} == keys ]]; then exit 2
fi
[[ $# == 2 && $1 =~ ^[[:alnum:]][[:alnum:]_-]{0,49}$ && $2 =~ ^(views|timing|bake|fallback|keys)$ ]] ||
    { echo 'Usage: bash Tools/tingguang_study.sh [--lisheng|--liying] NEW_LABEL views|timing|bake|fallback|keys'; exit 2; }
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/$stage/$1"
mkdir -p "Saved/$stage"
mkdir "$base"
case "$2" in
    bake) runs=(Court Seats) ;;
    views) runs=(before after back) ;;
    timing) runs=(Base01 New02 New03 Base04 CourtOld CourtNew) ;;
    fallback) runs=(Disabled) ;;
esac
if [[ $stage != Tingguang ]]; then
    case "$2" in
        views|keys) runs=(before after back left right) ;;
        timing) runs=(Base01 New02 New03 Base04) ;;
    esac
fi
for name in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    dir="$base/$name"
    args=(-JinCiCourt -JinCiChuguangProbe)
    # Pin the previous comparison to its original gravel geometry.
    if [[ $stage == Lisheng ]]; then args+=(-JinCiOldLiying); fi
    render=(-RenderOffscreen -windowed -ResX=1920 -ResY=1080)
    if [[ $2 == views || $2 == keys ]]; then
        dir="$PWD/$dir"
        args+=(-JinCiProof -JinCiNizongStudy -JinCiTinggenStudy -JinCiZhujiStudy -JinCiChihenStudy
               -JinCiTingguangStudy -benchmark -fps=30 -seconds=22)
        if [[ $name == before ]]; then args+=("$old"); fi
        if [[ $name == back || $name == right ]]; then args+=(-JinCiZhujiReturn); fi
        if [[ $name == left || $name == right ]]; then
            args+=(-JinCiLishengTurn)
            if [[ $stage == Liying ]]; then args+=(-JinCiLiyingTurn); fi
        fi
        if [[ $2 == keys || $name == back || $name == left || $name == right ]]; then
            args+=(-JinCiNizongTiming)
            render=(-nullrhi)
        else
            mkdir -p "$dir/Saved/Nizong"
            render=(-RenderOffscreen -windowed -ResX=1280 -ResY=800
                '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        fi
    elif [[ $2 == bake ]]; then
        dir="$PWD/$dir"
        mkdir -p "$dir/Saved/GateSky"
        if [[ $name == Seats ]]; then args+=(-JinCiJiechuBench); fi
        args+=(-JinCiBench -JinCiBakeGateSky -benchmark -fps=30 -seconds=15)
        render=(-RenderOffscreen -windowed -ResX=1280 -ResY=800)
    else
        args+=(-JinCiBench -novsync "-ExecCmds=t.MaxFPS 0" -csvCaptureFrames=360 -csvCompression=0 -ExitAfterCsvProfiling)
        if [[ $name != Court* ]]; then args+=(-JinCiJiechuBench); fi
        if [[ $name == Base* || $name == CourtOld ]]; then args+=("$old"); fi
        if [[ $name == Disabled ]]; then args+=("-ini:Engine:[SystemSettings]:r.SkyLight.UsePreFiltered=0"); fi
    fi
    echo "$name"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "-UserDir=$dir" "${args[@]}" "${render[@]}" > "$dir.log" 2>&1
    grep -q 'LogExit: Exiting.' "$dir.log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$dir.log"; then exit 1; fi
    if [[ $2 == views || $2 == keys ]]; then grep -q 'JC_NIZONG_END frames=360 exposed=1 wet=0.00 high=0 page=1' "$dir.log"; fi
    if [[ $2 == bake ]]; then test -s "$dir/Saved/GateSky/Capture.jcsky"; fi
done
