#!/bin/bash
# South court approaches, cup lesson, walk past the pools and the return to the hall.
set -euo pipefail
cd "$(dirname "$0")/.."
study=Quanan
folder=Guanquan
capture=520
limit=22
if [[ ${1:-} == --tinglu || ${1:-} == --shilu ]]; then
    study=Tinglu
    if [[ $1 == --shilu ]]; then study=Shilu; fi
    folder=Chiwen
    capture=700
    limit=27
    shift
elif [[ ${1:-} == --lianqu ]]; then
    study=Lianqu
    folder=Chiwen
    capture=700
    limit=27
    shift
elif [[ ${1:-} == --shuguang ]]; then
    study=Shuguang
    folder=Chiwen
    capture=700
    limit=27
    shift
elif [[ ${1:-} == --baiwan ]]; then
    study=Baiwan
    folder=Chiwen
    capture=700
    limit=27
    shift
elif [[ ${1:-} == --chiwen ]]; then
    study=Chiwen
    folder=Chiwen
    capture=700
    limit=27
    shift
elif [[ ${1:-} == --lianguang ]]; then
    study=Lianguang
    folder=Lianguang
    capture=660
    limit=26
    shift
elif [[ ${1:-} == --jinglang ]]; then
    study=Jinglang
    folder=Jinglang
    capture=860
    limit=33
    shift
elif [[ ${1:-} == --xianbian ]]; then
    study=Xianbian
    folder=Xianbian
    capture=720
    limit=28
    shift
elif [[ ${1:-} == --guihuan ]]; then
    study=Guihuan
    folder=Guihuan
    capture=570
    limit=23
    shift
elif [[ ${1:-} == --chixi ]]; then
    study=Chixi
    folder=Chixi
    capture=800
    limit=30
    shift
fi
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || exit 2
case "$2" in
    keys) if [[ $study == Shilu ]]; then runs=(print printbase after south)
          elif [[ $study == Tinglu ]]; then runs=(after before south southbase print printbase lock skip)
          elif [[ $study == Lianqu ]]; then runs=(print printbase east eastsouth after south)
          elif [[ $study == Shuguang ]]; then runs=(after before south southbase east eastbase eastsouth)
          elif [[ $study == Baiwan ]]; then runs=(after before south southbase)
          elif [[ $study == Chiwen ]]; then runs=(after before south west westsouth)
          elif [[ $study == Lianguang ]]; then runs=(after before skip)
          elif [[ $study == Jinglang ]]; then runs=(after before)
          elif [[ $study == Xianbian ]]; then runs=(after before north south)
          elif [[ $study == Guihuan ]]; then runs=(after before side north northside)
          elif [[ $study == Chixi ]]; then runs=(after before skip)
          else runs=(after before mirror tap turn); fi ;;
    views) if [[ $study == Tinglu || $study == Shilu ]]; then runs=(after before south southbase)
           elif [[ $study == Lianqu ]]; then runs=(after before east eastbase)
           elif [[ $study == Shuguang ]]; then runs=(after before south southbase)
           elif [[ $study == Baiwan ]]; then runs=(after before south southbase)
           elif [[ $study == Chiwen ]]; then runs=(after before west westbase)
           elif [[ $study == Lianguang ]]; then runs=(after before still)
           else runs=(after before); fi ;;
    rubbing) if [[ $study == Shilu ]]; then runs=(print printbase)
             elif [[ $study == Tinglu ]]; then runs=(print lock)
             elif [[ $study == Lianqu ]]; then runs=(print)
             else exit 2; fi ;;
    junction) [[ $study == Shuguang || $study == Lianqu ]] || exit 2
              runs=(Base01 New02 New03 Base04) ;;
    timing) runs=(Base01 New02 New03 Base04) ;;
    *) echo 'Usage: bash Tools/quanan_study.sh [--chixi|--guihuan|--xianbian|--jinglang|--lianguang|--chiwen|--baiwan|--shuguang|--lianqu|--tinglu|--shilu] NEW_LABEL keys|views|timing|junction|rubbing (junction for --shuguang or --lianqu, rubbing for --lianqu, --tinglu or --shilu)'; exit 2 ;;
esac
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/$study/$1"
mkdir -p "Saved/$study"
mkdir "$base"
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiPortraits -JinCiLiangquanStudy "-JinCi${study}Study")
    if [[ $study == Tinglu || $study == Shilu ]]; then
        if [[ $study == Tinglu ]]; then args+=(-JinCiOldShilu); fi
        args+=(-JinCiChiwenStudy -JinCiBaiwanStudy -JinCiLianquStudy)
        if [[ $run == print* || $run == lock ]]; then
            args+=(-JinCiShuguangReturn -JinCiLianquPrint)
            limit=48
            if [[ $study == Shilu ]]; then limit=58; fi
        fi
        if [[ $run == lock ]]; then args+=(-JinCiTingluLock); fi
        if [[ $run == skip ]]; then
            args+=(-JinCiShuguangReturn)
            limit=42
        fi
        if [[ $run == south* ]]; then args+=(-JinCiChiwenSouth); fi
        if [[ $run == *base ]]; then args+=("-JinCiOld$study"); fi
    elif [[ $study == Lianqu ]]; then
        args+=(-JinCiOldTinglu -JinCiChiwenStudy -JinCiBaiwanStudy)
        limit=27
        if [[ $run == print* ]]; then
            args+=(-JinCiShuguangReturn -JinCiLianquPrint)
            limit=48
        elif [[ $run != east* && $2 != junction ]]; then args+=(-JinCiChiwenWest); fi
        if [[ $run == *south ]]; then args+=(-JinCiChiwenSouth); fi
        if [[ $run == *base ]]; then args+=(-JinCiOldLianqu); fi
    elif [[ $study == Shuguang ]]; then
        args+=(-JinCiOldLianqu -JinCiChiwenStudy -JinCiBaiwanStudy)
        if [[ $run != east* && $2 != junction ]]; then args+=(-JinCiChiwenWest); fi
        if [[ $run == *south* ]]; then args+=(-JinCiChiwenSouth); fi
        if [[ $run == *base ]]; then args+=(-JinCiOldShuguang); fi
        if [[ $run == east* ]]; then limit=42; fi
        if [[ $2 == keys || $run == south* ]]; then args+=(-JinCiShuguangReturn); fi
    elif [[ $study == Baiwan ]]; then
        args+=(-JinCiOldShuguang -JinCiChiwenStudy -JinCiChiwenWest)
        if [[ $run == south* ]]; then args+=(-JinCiChiwenSouth); fi
        if [[ $run == southbase ]]; then args+=(-JinCiOldBaiwan); fi
    elif [[ $study == Chiwen ]]; then
        args+=(-JinCiOldBaiwan)
        if [[ $run == west* ]]; then args+=(-JinCiChiwenWest); fi
        if [[ $run == *south ]]; then args+=(-JinCiChiwenSouth); fi
        if [[ $run == westbase ]]; then args+=(-JinCiOldChiwen); fi
    elif [[ $study == Lianguang ]]; then
        args+=(-JinCiOldChiwen)
        if [[ $run == skip ]]; then args+=(-JinCiLianguangSkip); fi
        if [[ $run == still ]]; then args+=(-JinCiLianguangStill); fi
    elif [[ $study == Jinglang ]]; then
        args+=(-JinCiOldLianguang)
    elif [[ $study == Xianbian ]]; then
        args+=(-JinCiOldJinglang)
        if [[ $run == north ]]; then args+=(-JinCiXianbianNorth); fi
        if [[ $run == south ]]; then args+=(-JinCiXianbianSouth); fi
    elif [[ $study == Guihuan ]]; then
        args+=(-JinCiOldXianbian)
        if [[ $run == north* ]]; then args+=(-JinCiGuihuanNorth); fi
        if [[ $run == *side ]]; then args+=(-JinCiGuihuanSide); fi
    elif [[ $study == Chixi ]]; then
        args+=(-JinCiOldGuihuan)
        if [[ $run == skip ]]; then args+=(-JinCiChixiSkip); fi
    elif [[ $study == Quanan ]]; then
        args+=(-JinCiOldChixi)
        if [[ $run == tap ]]; then args+=(-JinCiYardGuide)
        else args+=(-JinCiGuanquanStudy); fi
        if [[ $run == turn ]]; then args+=(-JinCiQuananTurn); fi
        if [[ $run == mirror ]]; then args+=(-JinCiQuananMirror); fi
    fi
    if [[ $run == before || $run == Base* ]]; then args+=("-JinCiOld$study"); fi
    log="$base/$run.log"
    if [[ $2 == keys ]]; then
        args+=(-nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800)
        if [[ $2 == timing || $2 == junction ]]; then
            args+=(-csvGpuStats "-csvCaptureFrames=$capture" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/$folder"
        fi
    fi
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$run" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        "${args[@]}" -benchmark -fps=30 "-seconds=$limit" > "$log" 2>&1
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    grep -E 'JC_JINGLANG_END |JC_XIANBIAN_END |JC_GUIHUAN_END |JC_QUANAN |JC_CHIXI |JC_LIANGQUAN_STOP |JC_LIANGQUAN_PROOF|JC_CHIXI_END' "$log"
    if [[ $study == Shilu && $run == print* ]]; then
        grep -q "JC_JINGLANG_END frames=1620 pages=2" "$log"
    elif [[ ( $study == Lianqu || $study == Tinglu ) && ( $run == print* || $run == lock ) ]]; then
        grep -q "JC_JINGLANG_END frames=1330 pages=2" "$log"
    elif [[ $study == Tinglu && $run == skip ]]; then
        grep -q "JC_JINGLANG_END frames=1150 pages=0" "$log"
    elif [[ $study == Lianqu || $study == Tinglu || $study == Shilu ]]; then
        grep -q "JC_JINGLANG_END frames=640 pages=0" "$log"
    elif [[ $study == Shuguang && $run == east* ]]; then
        grep -q "JC_JINGLANG_END frames=1150 pages=0" "$log"
    elif [[ $study == Chiwen || $study == Baiwan || $study == Shuguang ]]; then
        grep -q "JC_JINGLANG_END frames=640 pages=0" "$log"
    elif [[ $study == Lianguang ]]; then
        pages=2
        if [[ $run == skip ]]; then pages=0; fi
        grep -q "JC_JINGLANG_END frames=600 pages=$pages" "$log"
    elif [[ $study == Jinglang ]]; then
        grep -q "JC_JINGLANG_END frames=800 pages=2" "$log"
    elif [[ $study == Xianbian ]]; then
        walk=0
        if [[ $run == north || $run == south ]]; then walk=1; fi
        grep -q "JC_XIANBIAN_END frames=660 walk=$walk" "$log"
    elif [[ $study == Guihuan ]]; then
        clue=1
        if [[ $run == north* ]]; then clue=0; fi
        grep -q "JC_GUIHUAN_END frames=510 entered=1 clue=$clue" "$log"
    elif [[ $study == Chixi ]]; then grep -q 'JC_CHIXI_END frames=740 clue=1' "$log"
    else grep -q 'JC_LIANGQUAN_PROOF old=0 clue=1' "$log"; fi
    grep -q 'LogExit: Exiting.' "$log"
done
