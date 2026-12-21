#!/bin/bash
# Reuse the pool, walk and under-canopy cameras with the current south yard.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ( $# == 1 || ( $# == 2 && ( $2 == --baimai || $2 == --lianxi || $2 == --puwen || $2 == --pujing || $2 == --puqing || $2 == --lianpan || $2 == --lianyao ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || { echo "bash Tools/baiyu_study.sh NEW_LABEL [--baimai|--lianxi|--puwen|--pujing|--puqing|--lianpan|--lianyao]"; exit 2; }
series=Baiyu
tag=BAIYU
camera=-JinCiBaishaoStudy
case ${2:-} in
    --baimai) series=Baimai; tag=BAIMAI ;;
    --lianyao) series=Lianyao; tag=LIANYAO; camera=-JinCiQuanyiStudy ;;
    --lianpan) series=Lianpan; tag=LIANPAN; camera=-JinCiQuanyiStudy ;;
    --puqing) series=Puqing; tag=PUQING; camera=-JinCiQuanyiStudy ;;
    --pujing) series=Pujing; tag=PUJING; camera=-JinCiQuanyiStudy ;;
    --puwen) series=Puwen; tag=PUWEN; camera=-JinCiQuanyiStudy ;;
    --lianxi) series=Lianxi; tag=LIANXI; camera=-JinCiQuanyiStudy ;;
esac
base="Saved/$series/$1"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
mkdir -p "Saved/$series"
mkdir "$base"
for side in after before; do
    for pid in $(pgrep -x UnrealEditor || true); do
        if [[ $(ps -p "$pid" -o command=) != "$ED" ]] ||
            lsof -p "$pid" -Fn 2>/dev/null | grep -F "$PWD/Binaries/Mac/" |grep UnrealEditor-JinCi >/dev/null; then
            echo "Editor already running a project"
            exit 1
        fi
    done
    args=(-JinCiPortraits "$camera" "-JinCi${series}Study" -JinCiVerifyBeds)
    if [[ $series == Baiyu ]]; then args+=(-JinCiOldBaimai); fi
    if [[ $series == Baimai ]]; then args+=(-JinCiOldLianxi); fi
    if [[ $series == Lianyao ]]; then args+=(-JinCiOldQuanbai); fi
    if [[ $series == Lianpan ]]; then args+=(-JinCiOldLianyao); fi
    if [[ $series == Puqing ]]; then args+=(-JinCiOldLianpan); fi
    if [[ $series == Pujing ]]; then args+=(-JinCiOldPuqing); fi
    if [[ $series == Puwen ]]; then args+=(-JinCiOldPujing); fi
    if [[ $series == Lianxi ]]; then args+=(-JinCiOldPuwen); fi
    if [[ $side == before ]]; then args+=("-JinCiOld$series"); fi
    log="$base/$side.log"
    mkdir -p "$base/$side/Saved/$series/$side"
    touch "$base/$side/started"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        "-UserDir=$base/$side" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 "${args[@]}" \
        -benchmark -fps=30 -seconds=24 >"$log" 2>&1 || { tail -15 "$log"; exit 1; }
    grep 'JC_BAIYU ' "$log"
    grep "JC_${tag}_END frames=360 control=1" "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    test -s "$base/$side/Saved/$series/$side/North.png"
done
