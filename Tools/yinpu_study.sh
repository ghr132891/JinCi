#!/bin/bash
# Camera-relative guidance, real keyboard flight and the west stair planting.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
    --puzhao) edition=Puzhao; shift ;;
    --shuian) edition=Shuian; shift ;;
    --jiejue) edition=Jiejue; shift ;;
    --qitai) edition=Qitai; shift ;;
    --puxian) edition=Puxian; shift ;;
    --qibo) edition=Qibo; shift ;;
    --liuhen) edition=Liuhen; shift ;;
    --jilu) edition=Jilu; shift ;;
    --wangshui) edition=Wangshui; shift ;;
    --rangzhu) edition=Rangzhu; shift ;;
    --jielan) edition=Jielan; shift ;;
    --jierong) edition=Jierong; shift ;;
    --chengjie) edition=Chengjie; shift ;;
    --tingzhao) edition=Tingzhao; shift ;;
    --wanting) edition=Wanting; shift ;;
    --xiyin) edition=Xiyin; shift ;;
    *) edition=Yinpu ;;
esac
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys || ( $edition == Liuhen && $2 == async ) || ( $edition == Wangshui && ( $2 == back || $2 == beam ) ) || ( $edition == Jierong && ( $2 == east || $2 == west || $2 == sideways ) ) || ( $edition == Chengjie && ( $2 == blocked || $2 == rescue || $2 == passage || $2 == traverse ) ) || ( $edition == Xiyin && $2 == leap ) || ( $edition == Puzhao && $2 == bake ) || ( $edition == Tingzhao && ( $2 == bake || $2 == stairs ) )) ]] ||
    { echo 'Usage: bash Tools/yinpu_study.sh [--jielan|--puzhao|--shuian|--jiejue|--qitai|--puxian|--qibo|--liuhen|--jilu|--wangshui|--rangzhu|--jierong|--xiyin|--wanting|--tingzhao|--chengjie] NEW_LABEL views|timing|async|keys|leap|bake|stairs|blocked|rescue|traverse|passage|east|west|sideways|back|beam'; exit 2; }
base="Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    timing|async) runs=(Base01 New02 New03 Base04) ;;
    keys|back|bake|stairs|blocked|rescue|traverse)
        runs=(keys)
        if [[ $2 == keys && ( $edition == Shuian || $edition == Puzhao ) ]]; then runs=(before after mouse rim); fi
        if [[ $edition == Jielan ]]; then runs=(before after east westSlant eastSlant); fi
        if [[ $edition == Qibo ]]; then runs=(before after); fi
        if [[ $edition == Puxian ]]; then runs=(before after mouse); fi
        if [[ $edition == Qitai || $edition == Jiejue ]]; then runs=(before after reverse); fi ;;
    views|beam|leap|passage|east|west|sideways) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    folder="$base/$run"
    study=$edition
    limit=28
    capture=412
    if [[ $edition == Rangzhu ]]; then
        args=(-JinCiProof -JinCiRangzhuStudy -JinCiOldWangshui)
        capture=535
    elif [[ $edition == Yinpu ]]; then
        args=(-JinCiProof -JinCiOldGuosun -JinCiYinpuStudy)
    elif [[ $2 == leap ]]; then
        args=(-JinCiProof -JinCiGuilianStudy -JinCiDiaojieReview -JinCiDiaojieLeap)
        folder="$folder/leap"
        study=Guilian
    else
        args=(-JinCiProof -JinCiXiyinStudy)
        capture=450
    fi
    if [[ $2 == stairs ]]; then
        study=Yinpu
        args=(-JinCiProof -JinCiYinpuStudy -JinCiYinpuTiming -JinCiChengboStudy)
    elif [[ $edition == Shuian || $edition == Puzhao ]]; then
        study=Xiyin
        if [[ $edition == Shuian ]]; then args+=(-JinCiOldPuzhao)
        else args+=(-JinCiChengboStudy); fi
        args+=(-JinCiWantingStudy -JinCiTingzhaoStudy -JinCiQiboStudy -JinCiPuxianStudy)
        if [[ $run == mouse ]]; then args+=(-JinCiPuxianMouse); fi
        if [[ $run == rim ]]; then args+=(-JinCiShuianRim); fi
        if [[ $2 == bake ]]; then args+=(-JinCiPuzhaoBake -JinCiOldPuzhao); fi
        if [[ $2 == views ]]; then args+=(-JinCiShuianViews); fi
        if [[ $2 == timing ]]; then args+=(-csvGpuStats); fi
    elif [[ $edition == Qitai || $edition == Jiejue ]]; then
        study=Xiyin
        args+=(-JinCiTingzhaoStudy -JinCiQiboStudy -JinCiChengjieStudy -JinCiQitaiStudy)
        if [[ $edition == Jiejue ]]; then args+=(-JinCiJiejueStudy)
        else args+=(-JinCiOldJiejue); fi
        if [[ $run == reverse ]]; then args+=(-JinCiQitaiReverse); fi
        if [[ $2 == timing ]]; then args+=(-csvGpuStats); fi
    elif [[ $edition == Qibo || $edition == Puxian ]]; then
        study=Xiyin
        args+=(-JinCiWantingStudy -JinCiTingzhaoStudy -JinCiQiboStudy)
        if [[ $edition == Puxian ]]; then
            args+=(-JinCiPuxianStudy -JinCiOldQitai)
            if [[ $run == mouse ]]; then args+=(-JinCiPuxianMouse); fi
        else
            args+=(-JinCiOldPuxian)
        fi
        if [[ $2 == timing ]]; then args+=(-csvGpuStats); fi
    elif [[ $edition == Jilu || $edition == Liuhen ]]; then
        study=Xiyin
        args+=(-JinCiChengjieStudy -JinCiChengjiePassage -JinCiJierongStudy -JinCiJiluStudy)
        if [[ $edition == Liuhen ]]; then
            args+=(-JinCiLiuhenStudy -JinCiChuguangProbe)
            if [[ $2 == async ]]; then
                args+=(-JinCiLiuhenApproach -csvGpuStats)
                capture=690
                limit=38
            fi
        else
            args+=(-JinCiOldLiuhen)
        fi
        if [[ $2 == timing ]]; then args+=(-csvGpuStats); fi
    elif [[ $edition == Wangshui ]]; then
        study=Xiyin
        args+=(-JinCiChengjieStudy -JinCiChengjiePassage -JinCiJierongStudy -JinCiWangshuiStudy -JinCiOldJilu)
        if [[ $2 == timing ]]; then args+=(-csvGpuStats); fi
        if [[ $2 == back ]]; then args+=(-JinCiWangshuiBack); fi
        if [[ $2 == beam ]]; then args+=(-JinCiWangshuiBeam); fi
    elif [[ $edition == Jielan ]]; then
        study=Xiyin
        args+=(-JinCiChengjieStudy -JinCiChengjiePassage -JinCiJierongStudy -JinCiJielanStudy)
        if [[ $run == east* ]]; then args+=(-JinCiJierongEast); fi
        if [[ $run == *Slant ]]; then args+=(-JinCiJielanSlant); fi
        if [[ $2 == timing ]]; then args+=(-csvGpuStats); fi
    elif [[ $edition == Jierong ]]; then
        study=Xiyin
        args+=(-JinCiChengjieStudy -JinCiChengjiePassage -JinCiJierongStudy -JinCiOldRangzhu)
        if [[ $2 == east || $2 == sideways ]]; then args+=(-JinCiJierongEast); fi
    elif [[ $edition == Chengjie ]]; then
        study=Xiyin
        args+=(-JinCiChengjieStudy -JinCiOldJierong)
        if [[ $2 == rescue ]]; then args+=(-JinCiChengjieRescue); fi
        if [[ $2 == passage || $2 == traverse ]]; then
            args+=(-JinCiChengjiePassage)
            if [[ $run == before ]]; then args+=(-JinCiChengjieBlocked)
            else args+=(-JinCiChengjieRescue); fi
        fi
        if [[ $2 == blocked ]]; then args+=(-JinCiChengjieBlocked -JinCiOldChengjie); fi
    elif [[ $edition == Tingzhao ]]; then
        study=Xiyin
        args+=(-JinCiWantingStudy -JinCiTingzhaoStudy -JinCiOldChengjie)
        if [[ $2 == bake ]]; then args+=(-JinCiTingzhaoBake -JinCiOldTingzhao); fi
    elif [[ $edition == Wanting ]]; then
        study=Xiyin
        args+=(-JinCiWantingStudy -JinCiOldTingzhao)
    elif [[ $edition == Xiyin ]]; then
        args+=(-JinCiOldWanting)
    fi
    args+=("-UserDir=$folder")
    if [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$edition"); fi
    if [[ $2 == keys || $2 == back || $2 == west || $2 == east || $2 == bake || $2 == blocked || $2 == rescue || $2 == traverse ]]; then
        args+=("-JinCi${study}Timing" -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800)
        if [[ $2 != async ]]; then
            args+=('-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        fi
        if [[ $2 == timing || $2 == async ]]; then
            args+=("-JinCi${study}Timing" -novsync "-ExecCmds=t.MaxFPS 0"
                  "-csvCaptureFrames=$capture" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$folder/Saved/$study"
        fi
    fi
    log="$folder.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 "-seconds=$limit" > "$log" 2>&1
    grep -E 'JC_YINPU material=|JC_YINPU_END|JC_CHENGJIE |JC_TINGZHAO|JC_WANTING |JC_XIYIN |JC_XIYIN_END|JC_DIAOJIE_LEAP_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == leap ]]; then grep -q 'JC_DIAOJIE_LEAP_END frames=450' "$log"
    elif [[ $study == Rangzhu && $2 == timing ]]; then grep -q 'JC_RANGZHU_RUN i=440 ' "$log"
    elif [[ $study == Rangzhu ]]; then grep -q 'JC_RANGZHU_END frames=450' "$log"
    elif [[ $study == Xiyin && ( $2 == timing || $2 == async ) ]]; then grep -q 'JC_XIYIN_RUN i=388 ' "$log"
    elif [[ $study == Xiyin ]]; then grep -q 'JC_XIYIN_END frames=630' "$log"
    elif [[ $2 == timing ]]; then grep -q 'JC_YINPU_RUN shot=2 step=102 ' "$log"
    else grep -q 'JC_YINPU_END frames=300 flights=2' "$log"; fi
done
