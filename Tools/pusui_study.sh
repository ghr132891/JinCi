#!/bin/bash
# Replay the north garden cameras without writing into the older study or player saves.
set -eo pipefail
cd "$(dirname "$0")/.."
series=Pusui
camera=Puji
tag=PUJI
old='1.138　首景'
new='1.139　蒲穗'
mode=--pusui
if [[ ${1:-} == --suibo ]]; then
    shift
    series=Suibo
    old="$new"
    new='1.140　穗波'
    mode=--suibo
elif [[ ${1:-} == --yeying ]]; then
    shift
    series=Yeying
    old='1.140　穗波'
    new='1.141　叶映'
    mode=--yeying
elif [[ ${1:-} == --jiebai ]]; then
    shift
    series=Jiebai
    camera=Jiebai
    tag=JIEBAI
    old='1.141　叶映'
    new='1.142　阶柏'
    mode=--jiebai
fi
[[ $# == 1 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] || { echo 'Expected new study label'; exit 2; }
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/$series/$1"
mkdir -p "Saved/$series"
mkdir "$base"
for side in after before; do
    if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
    extra=()
    folder=after
    if [[ $series == Jiebai ]]; then folder=$side; extra+=(-JinCiOldJianshi); fi
    if [[ $series == Yeying ]]; then extra+=(-JinCiOldJiebai); fi
    if [[ $series == Suibo ]]; then extra+=(-JinCiOldYeying); fi
    if [[ $series == Pusui ]]; then extra+=(-JinCiOldSuibo); fi
    if [[ $side == before ]]; then extra+=("-JinCiOld$series"); fi
    out="$base/User_$side"
    src="$out/Saved/$camera/$folder"
    mkdir -p "$src"
    log="$base/$side.log"
    touch "$src/started"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
        -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "-UserDir=$out" \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 -JinCiPortraits \
        -JinCiXingshaoStudy "-JinCi${camera}Study" -JinCiVerifyBeds "${extra[@]}" \
        -benchmark -fps=30 -seconds=24 >"$log" 2>&1
    grep "JC_${tag}_END frames=360 control=1" "$log"
    if grep -Eq 'JC_FAIL|Fatal error:|: Error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
    mv "$src" "$base/$side"
done
"${JINCI_IMAGE_PYTHON:-/usr/bin/python3}" -B Tools/xingshao_check.py "$mode" "$1"

xcrun swiftc -O Tools/mire_reel.swift -o "$base/encode"
"$base/encode" "$base/after" "$base/$series.mp4" "$camera" 360
"$base/encode" "$base/after" "$base/compare.mp4" "$camera" 360 --compare "$base/before" "$old" "$new"
