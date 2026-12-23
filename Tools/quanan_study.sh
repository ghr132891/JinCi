#!/bin/bash
# South court approaches, cup lesson, walk past the pools and the return to the hall.
set -euo pipefail
cd "$(dirname "$0")/.."
study=Quanan
folder=Guanquan
capture=520
limit=22
edition=
comparison=
# The same routes and cameras as Jieyin, with a separate rollback switch.
if [[ ${1:-} == --cenci ]]; then
    comparison=Cenci
    shift
    set -- --jieyin "$@"
fi
if [[ ${1:-} == --chijiao || ${1:-} == --liyuan || ${1:-} == --yehu || ${1:-} == --tanwen || ${1:-} == --tingli || ${1:-} == --jieyin ]]; then
    edition=Chijiao
    if [[ $1 == --liyuan ]]; then edition=Liyuan; fi
    if [[ $1 == --yehu ]]; then edition=Yehu; fi
    if [[ $1 == --tanwen ]]; then edition=Tanwen; fi
    if [[ $1 == --tingli ]]; then edition=Tingli; fi
    if [[ $1 == --jieyin ]]; then edition=Jieyin; fi
    shift
    [[ ${2:-} == keys || ${2:-} == bank || ${2:-} == views || ${2:-} == timing || ( $edition == Tingli && ${2:-} == shoretime ) ]] || exit 2
    study=Guihuan; folder=Guihuan; capture=570; limit=25
elif [[ ${1:-} == --shicong ]]; then
    edition=Shicong
    shift
    [[ ${2:-} == keys || ${2:-} == lane || ${2:-} == views || ${2:-} == timing ]] || exit 2
    study=Guihuan; folder=Guihuan; capture=570; limit=25
elif [[ ${1:-} == --xianfang ]]; then
    edition=Xianfang
    shift
    [[ ${2:-} == keys || ${2:-} == edge || ${2:-} == views || ${2:-} == timing ]] || exit 2
    study=Guihuan; folder=Guihuan; capture=570; limit=23
elif [[ ${1:-} == --mencai || ${1:-} == --dengsha ]]; then
    edition=Mencai
    if [[ $1 == --dengsha ]]; then edition=Dengsha; fi
    shift
    case "${2:-}" in
        keys|views) study=Guihuan; folder=Guihuan ;;
        pools|timing) study=Chixi; folder=Chixi; capture=800; limit=30 ;;
        *) exit 2 ;;
    esac
elif [[ ${1:-} == --mendao ]]; then
    edition=Mendao
    shift
    [[ ${2:-} == keys || ${2:-} == lane || ${2:-} == pools || ${2:-} == timing || ${2:-} == transfer ]] || exit 2
    study=Chixi; folder=Chixi; capture=800; limit=30
elif [[ ${1:-} == --xinggen ]]; then
    edition=Xinggen
    shift
    [[ ${2:-} == keys || ${2:-} == roots || ${2:-} == pools || ${2:-} == timing ]] || exit 2
    study=Chixi; folder=Chixi; capture=800; limit=30
elif [[ ${1:-} == --tingyu || ${1:-} == --xingwan ]]; then
    edition=Tingyu
    if [[ $1 == --xingwan ]]; then edition=Xingwan; fi
    shift
    [[ ${2:-} == pools || ${2:-} == timing || ${2:-} == pier || ${2:-} == keys ]] || exit 2
    study=Chixi; folder=Chixi; capture=800; limit=30
elif [[ ${1:-} == --tongxiu ]]; then
    edition=Tongxiu
    shift
    case "${2:-}" in
        canal) study=Hanan ;;
        pools|timing) study=Chixi; folder=Chixi; capture=800; limit=30 ;;
        views|keys) study=Quanan ;;
        *) exit 2 ;;
    esac
elif [[ ${1:-} == --mohui || ${1:-} == --qupan || ${1:-} == --taimu ]]; then
    study=Hanan
    edition=Mohui
    if [[ $1 == --qupan ]]; then edition=Qupan; fi
    if [[ $1 == --taimu ]]; then edition=Taimu; fi
    shift
    [[ ${2:-} == archive || ${2:-} == canal || ${2:-} == timing ]] || exit 2
elif [[ ${1:-} == --tinglu || ${1:-} == --shilu || ${1:-} == --baiyi || ${1:-} == --hanan || ${1:-} == --shixia ]]; then
    study=Tinglu
    if [[ $1 == --shilu ]]; then study=Shilu; fi
    if [[ $1 == --baiyi ]]; then study=Baiyi; fi
    if [[ $1 == --hanan || $1 == --shixia ]]; then study=Hanan; fi
    if [[ $1 == --shixia ]]; then edition=Shixia; fi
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
edition=${edition:-$study}
case "$2" in
    pier) [[ $edition == Tingyu || $edition == Xingwan ]] || exit 2
          runs=(before after) ;;
    transfer) [[ $edition == Mendao ]] || exit 2
              study=Guihuan; runs=(south north southside northside) ;;
    bank) [[ $edition == Chijiao || $edition == Liyuan || $edition == Yehu || $edition == Tanwen || $edition == Tingli || $edition == Jieyin ]] || exit 2
          runs=(before after) ;;
    lane) [[ $edition == Mendao || $edition == Shicong ]] || exit 2
          runs=(before after) ;;
    roots) [[ $edition == Xinggen ]] || exit 2
           runs=(before after) ;;
    pools) [[ $edition == Tongxiu || $edition == Tingyu || $edition == Xingwan || $edition == Xinggen || $edition == Mendao || $edition == Mencai || $edition == Dengsha ]] || exit 2
           runs=(before after skip) ;;
    canal) [[ $edition == Shixia || $edition == Mohui || $edition == Qupan || $edition == Taimu || $edition == Tongxiu ]] || exit 2
           runs=(prior current)
           if [[ $edition == Qupan ]]; then runs+=(southbase south); fi ;;
    archive) [[ $study == Hanan ]] || exit 2
             runs=(prior current) ;;
    edge) [[ $edition == Xianfang ]] || exit 2
          runs=(before after) ;;
    keys) if [[ $edition == Jieyin || $edition == Tingli || $edition == Tanwen || $edition == Yehu || $edition == Liyuan || $edition == Chijiao || $edition == Shicong || $edition == Xianfang ]]; then runs=(before after northside southside)
          elif [[ $edition == Dengsha ]]; then runs=(northwestbase northwest northeastbase northeast north south northside southside)
          elif [[ $edition == Mencai ]]; then runs=(northbase north south northside southside)
          elif [[ $edition == Tingyu || $edition == Xingwan || $edition == Xinggen || $edition == Mendao ]]; then runs=(before after)
          elif [[ $study == Hanan ]]; then runs=(after south)
          elif [[ $study == Shilu || $study == Baiyi ]]; then runs=(print printbase after south)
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
    views) if [[ $edition == Jieyin || $edition == Tingli || $edition == Tanwen || $edition == Yehu || $edition == Liyuan || $edition == Chijiao || $edition == Shicong || $edition == Xianfang || $edition == Mencai || $edition == Dengsha ]]; then runs=(northbase north southbase south)
           elif [[ $study == Hanan || $study == Tinglu || $study == Shilu || $study == Baiyi ]]; then runs=(after before south southbase)
           elif [[ $study == Lianqu ]]; then runs=(after before east eastbase)
           elif [[ $study == Shuguang ]]; then runs=(after before south southbase)
           elif [[ $study == Baiwan ]]; then runs=(after before south southbase)
           elif [[ $study == Chiwen ]]; then runs=(after before west westbase)
           elif [[ $study == Lianguang ]]; then runs=(after before still)
           else runs=(after before); fi ;;
    rubbing) if [[ $study == Shilu || $study == Baiyi ]]; then runs=(print printbase)
             elif [[ $study == Tinglu ]]; then runs=(print lock)
             elif [[ $study == Lianqu ]]; then runs=(print)
             else exit 2; fi ;;
    junction) [[ $study == Shuguang || $study == Lianqu ]] || exit 2
              runs=(Base01 New02 New03 Base04) ;;
    shoretime) [[ $edition == Tingli ]] || exit 2
        capture=990
        limit=36
        runs=(Base01 New02 New03 Base04) ;;
    timing)
        runs=(Base01 New02 New03 Base04)
        # Keep mode names stable for the parser. Put both controls in
        # the middle for a second pass with reversed launch order.
        if [[ $comparison == Cenci && ${JINCI_CENCI_REVERSE:-0} == 1 ]]; then
            runs=(New02 Base01 Base04 New03)
        fi ;;
    *) echo 'Usage: bash Tools/quanan_study.sh [--chixi|--guihuan|--xianbian|--jinglang|--lianguang|--chiwen|--baiwan|--shuguang|--lianqu|--tinglu|--shilu|--baiyi|--hanan|--shixia|--mohui|--qupan|--taimu|--tongxiu|--tingyu|--xingwan|--xinggen|--mendao|--mencai|--dengsha|--xianfang|--shicong|--chijiao|--liyuan|--yehu|--tanwen|--tingli|--jieyin|--cenci] NEW_LABEL keys|bank|lane|transfer|roots|views|timing|archive|canal|junction|rubbing (--tingli also supports shoretime, --jieyin, --tanwen, --yehu, --liyuan and --chijiao support keys, bank, views and timing, --shicong supports keys, lane, views and timing, --xianfang supports keys, edge, views and timing, --dengsha and --mencai support keys, views, pools and timing, --mendao supports keys, lane, pools, timing and transfer, --xinggen supports keys, roots, pools and timing, --xingwan and --tingyu support keys, pier, pools and timing, --tongxiu supports keys, views, pools, canal and timing, --taimu, --qupan and --mohui support archive, canal and timing, canal for --shixia, archive for --hanan or --shixia, junction for --shuguang or --lianqu, rubbing for --lianqu, --tinglu, --shilu or --baiyi)'; exit 2 ;;
esac
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
if [[ $edition == Taimu && $2 != timing ]]; then runs+=(turn); fi
comparison=${comparison:-$edition}
base="Saved/$comparison/$1"
mkdir -p "Saved/$comparison"
mkdir "$base"
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    if [[ $2 == archive || $2 == canal || $edition == Mohui || $edition == Qupan || $edition == Taimu ]]; then
        token=$(uuidgen)
        args=("-JinCiArchive=$token" -JinCiHananArchive -JinCiTest)
        if [[ $edition == Tongxiu ]]; then args+=(-JinCiOldTingyu); fi
        frames=1260
        seconds=24
        if [[ $edition == Qupan || $edition == Taimu || $edition == Tongxiu ]]; then
            args+=(-JinCiShixiaCanal -JinCiMohuiCanal -JinCiQupanCanal)
            if [[ $edition == Taimu || $edition == Tongxiu ]]; then
                args+=(-JinCiTaimuStudy)
                if [[ $edition == Taimu ]]; then args+=(-JinCiOldTongxiu); fi
                if [[ $run == turn ]]; then args+=(-JinCiTaimuTurn); fi
            else
                args+=(-JinCiOldTaimu)
            fi
            if [[ $run == south* ]]; then args+=(-JinCiQupanSouth); fi
            frames=1810
            seconds=34
        elif [[ $edition == Mohui ]]; then args+=(-JinCiShixiaCanal -JinCiMohuiCanal -JinCiOldQupan)
        elif [[ $edition == Shixia ]]; then args+=(-JinCiShixiaCanal -JinCiOldMohui)
        else args+=(-JinCiOldShixia); fi
        if [[ $run == prior || $run == Base* || $run == southbase ]]; then args+=("-JinCiOld$edition"); fi
        mkdir "$base/$run"
        for phase in Write Resume; do
            log="$base/$run-$phase.log"
            display=(-nullrhi)
            if [[ ( $2 != archive && $phase == Resume ) || ( $edition == Mohui && $2 == canal ) ]]; then
                display=(-RenderOffscreen -windowed -ResX=1280 -ResY=800 -JinCiPortraits)
                if [[ $2 == timing ]]; then
                    display+=(-csvGpuStats -csvCaptureFrames="$frames" -csvCompression=0 -ExitAfterCsvProfiling)
                fi
            fi
            "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
                "-UserDir=$PWD/$base/$run" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
                -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 "${args[@]}" "${display[@]}" "-JinCi$phase" \
                -benchmark -fps=60 -seconds="$seconds" > "$log" 2>&1
            if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed' "$log"; then exit 1; fi
            grep -Ei "JC_HANAN_$phase " "$log"
            if [[ $edition != Hanan && $phase == Resume ]]; then grep -E 'JC_SHIXIA_END|JC_TAIMU_END' "$log"; fi
        done
        continue
    fi
    args=(-JinCiPortraits -JinCiLiangquanStudy "-JinCi${study}Study")
    if [[ $study == Tinglu || $study == Shilu || $study == Baiyi || $study == Hanan ]]; then
        if [[ $study == Hanan || $study == Baiyi ]]; then args+=(-JinCiShiluStudy); fi
        if [[ $edition == Hanan ]]; then args+=(-JinCiOldShixia); fi
        if [[ $edition == Shixia ]]; then args+=(-JinCiOldMohui); fi
        if [[ $study == Baiyi ]]; then args+=(-JinCiOldHanan); fi
        if [[ $study == Shilu ]]; then args+=(-JinCiOldBaiyi); fi
        if [[ $study == Tinglu ]]; then args+=(-JinCiOldShilu); fi
        args+=(-JinCiChiwenStudy -JinCiBaiwanStudy -JinCiLianquStudy)
        if [[ $run == print* || $run == lock ]]; then
            args+=(-JinCiShuguangReturn -JinCiLianquPrint)
            limit=48
            if [[ $study == Shilu ]]; then limit=58; fi
            if [[ $study == Baiyi ]]; then limit=62; fi
        fi
        if [[ $run == lock ]]; then args+=(-JinCiTingluLock); fi
        if [[ $run == skip ]]; then
            args+=(-JinCiShuguangReturn)
            limit=42
        fi
        if [[ $run == south* ]]; then args+=(-JinCiChiwenSouth); fi
        if [[ $run == *base ]]; then args+=("-JinCiOld$edition"); fi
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
        if [[ $edition == Chijiao || $edition == Liyuan || $edition == Yehu || $edition == Tanwen || $edition == Tingli || $edition == Jieyin ]]; then
            if [[ $edition == Jieyin || $edition == Tingli || $edition == Tanwen ]]; then
                if [[ $edition == Jieyin ]]; then args+=(-JinCiJieyinStudy -JinCiTingliStudy)
                elif [[ $edition == Tingli ]]; then args+=(-JinCiTingliStudy -JinCiOldJieyin)
                else args+=(-JinCiOldTingli); fi
                args+=(-JinCiTanwenStudy -JinCiYehuStudy -JinCiLiyuanStudy)
                if [[ $run == before || $run == after ]]; then limit=36; fi
            elif [[ $edition == Yehu ]]; then
                args+=(-JinCiYehuStudy -JinCiLiyuanStudy -JinCiOldTanwen)
                if [[ $run == before || $run == after ]]; then limit=30; fi
            elif [[ $edition == Liyuan ]]; then args+=(-JinCiLiyuanStudy -JinCiOldYehu)
            else args+=(-JinCiOldLiyuan); fi
            args+=(-JinCiChijiaoStudy -JinCiXianfangStudy -JinCiMencaiStudy)
            if [[ $run == *base ]]; then args+=("-JinCiOld$comparison"); fi
            if [[ $comparison == Cenci ]]; then args+=(-JinCiCenciStudy)
            elif [[ $edition == Jieyin ]]; then args+=(-JinCiOldCenci)
            fi
            if [[ $run == before || $run == after || $2 == shoretime ]]; then args+=(-JinCiChijiaoBank); fi
        elif [[ $edition == Shicong ]]; then
            args+=(-JinCiOldChijiao)
            args+=(-JinCiShicongStudy -JinCiXianfangStudy -JinCiMencaiStudy)
            if [[ $run == *base ]]; then args+=(-JinCiOldShicong); fi
            if [[ $run == before || $run == after ]]; then args+=(-JinCiShicongLane); fi
        elif [[ $edition == Xianfang ]]; then
            args+=(-JinCiXianfangStudy -JinCiMencaiStudy -JinCiOldShicong)
            if [[ $run == *base ]]; then args+=(-JinCiOldXianfang); fi
            if [[ $2 == edge || ( $2 == keys && ( $run == before || $run == after ) ) ]]; then
                args+=(-JinCiXianfangEdge)
            fi
        elif [[ $edition == Mencai || $edition == Dengsha ]]; then
            args+=(-JinCiMencaiStudy)
            if [[ $run == *base ]]; then args+=("-JinCiOld$edition"); fi
            if [[ $run == northwest* || $run == northeast* ]]; then args+=(-JinCiDengshaRim); fi
            if [[ $run == northeast* ]]; then args+=(-JinCiDengshaEast); fi
        elif [[ $edition == Mendao ]]; then args+=(-JinCiMendaoStudy)
        else args+=(-JinCiOldXianbian); fi
        if [[ $run == north* ]]; then args+=(-JinCiGuihuanNorth); fi
        if [[ $run == *side ]]; then args+=(-JinCiGuihuanSide); fi
    elif [[ $study == Chixi ]]; then
        if [[ $edition == Mencai || $edition == Dengsha ]]; then
            args+=(-JinCiMencaiStudy -JinCiXingwanStudy -JinCiTongxiuPools)
        elif [[ $edition == Mendao ]]; then
            args+=(-JinCiMendaoStudy)
            if [[ $2 == keys || $2 == lane ]]; then args+=(-JinCiMendaoLane)
            else args+=(-JinCiXingwanStudy -JinCiTongxiuPools); fi
        elif [[ $edition == Xinggen ]]; then
            args+=(-JinCiOldMendao -JinCiXinggenStudy)
            if [[ $2 == keys || $2 == roots ]]; then args+=(-JinCiGinkgoRun)
            else args+=(-JinCiXingwanStudy -JinCiTongxiuPools); fi
        elif [[ $edition == Xingwan ]]; then
            args+=(-JinCiOldXinggen -JinCiXingwanStudy -JinCiTongxiuPools)
            if [[ $2 == keys ]]; then args+=(-JinCiXingwanMouse); fi
            if [[ $2 == pier ]]; then args+=(-JinCiTingyuPier); fi
        elif [[ $edition == Tingyu && ( $2 == keys || $2 == pier ) ]]; then args+=(-JinCiTingyuPier)
        elif [[ $edition == Tongxiu || $edition == Tingyu ]]; then args+=(-JinCiTongxiuPools)
        else args+=(-JinCiOldGuihuan); fi
        if [[ $run == skip ]]; then args+=(-JinCiChixiSkip); fi
    elif [[ $study == Quanan ]]; then
        if [[ $edition == Tongxiu ]]; then args+=(-JinCiTongxiuLook)
        else args+=(-JinCiOldChixi); fi
        if [[ $run == tap ]]; then args+=(-JinCiYardGuide)
        else args+=(-JinCiGuanquanStudy); fi
        if [[ $run == turn ]]; then args+=(-JinCiQuananTurn); fi
        if [[ $run == mirror ]]; then args+=(-JinCiQuananMirror); fi
    fi
    if [[ $edition == Tongxiu ]]; then args+=(-JinCiOldTingyu); fi
    if [[ $edition == Tingyu ]]; then args+=(-JinCiOldXingwan); fi
    if [[ $edition == Mendao ]]; then args+=(-JinCiOldMencai); fi
    if [[ $edition == Mencai ]]; then args+=(-JinCiOldDengsha); fi
    if [[ $edition == Dengsha ]]; then args+=(-JinCiDengshaStudy -JinCiOldXianfang); fi
    if [[ $run == before || $run == Base* ]]; then args+=("-JinCiOld$comparison"); fi
    log="$base/$run.log"
    if [[ $2 == keys || $2 == transfer || ( $2 == pools && $run == skip ) ]]; then
        args+=(-nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800)
        if [[ $2 == timing || $2 == junction || $2 == shoretime ]]; then
            args+=(-csvGpuStats "-csvCaptureFrames=$capture" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/$folder"
        fi
    fi
    runpath="$base/$run"
    if [[ $edition == Jieyin || $edition == Tingli || $edition == Tanwen || $edition == Yehu || $edition == Liyuan || $edition == Chijiao || $edition == Shicong || $edition == Xianfang || $edition == Dengsha || $edition == Mencai || ( $edition == Tongxiu || $edition == Tingyu || $edition == Xingwan || $edition == Xinggen || $edition == Mendao ) && ( $study == Chixi || $2 == transfer ) ]]; then runpath="$PWD/$runpath"; fi
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$runpath" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        "${args[@]}" -benchmark -fps=30 "-seconds=$limit" > "$log" 2>&1
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    grep -E 'JC_JINGLANG_END |JC_XIANBIAN_END |JC_GUIHUAN_END |JC_QUANAN |JC_CHIXI |JC_LIANGQUAN_STOP |JC_LIANGQUAN_PROOF|JC_CHIXI_END' "$log"
    if [[ $study == Baiyi && $run == print* ]]; then
        grep -q "JC_JINGLANG_END frames=1740 pages=2" "$log"
    elif [[ $study == Shilu && $run == print* ]]; then
        grep -q "JC_JINGLANG_END frames=1620 pages=2" "$log"
    elif [[ ( $study == Lianqu || $study == Tinglu ) && ( $run == print* || $run == lock ) ]]; then
        grep -q "JC_JINGLANG_END frames=1330 pages=2" "$log"
    elif [[ $study == Tinglu && $run == skip ]]; then
        grep -q "JC_JINGLANG_END frames=1150 pages=0" "$log"
    elif [[ $study == Lianqu || $study == Tinglu || $study == Shilu || $study == Baiyi || $study == Hanan ]]; then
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
    elif [[ ( $edition == Chijiao || $edition == Liyuan || $edition == Yehu || $edition == Tanwen || $edition == Tingli || $edition == Jieyin ) && ( $run == before || $run == after || $2 == shoretime ) ]]; then
        grep -q 'JC_CHIJIAO_END frames=580 entered=1 clue=0' "$log"
    elif [[ $edition == Shicong && ( $run == before || $run == after ) ]]; then
        grep -q 'JC_SHICONG_END frames=600 walk=1 clue=0' "$log"
    elif [[ $edition == Xianfang && ( $2 == edge || ( $2 == keys && ( $run == before || $run == after ) ) ) ]]; then
        grep -q 'JC_XIANFANG_END frames=270 entered=1 clue=0' "$log"
    elif [[ $study == Guihuan ]]; then
        clue=1
        if [[ $run == north* ]]; then clue=0; fi
        grep -q "JC_GUIHUAN_END frames=510 entered=1 clue=$clue" "$log"
    elif [[ $edition == Mendao && ( $2 == keys || $2 == lane ) ]]; then grep -q 'JC_MENDAO_END frames=370 clue=1' "$log"
    elif [[ $edition == Xinggen && ( $2 == keys || $2 == roots ) ]]; then grep -q 'JC_GINKGO_END frames=300 clue=1' "$log"
    elif [[ $2 == pier || ( $edition == Tingyu && $2 == keys ) ]]; then grep -q 'JC_TINGYU_END frames=130 clue=1' "$log"
    elif [[ $study == Chixi ]]; then grep -q 'JC_CHIXI_END frames=740 clue=1' "$log"
    else grep -q 'JC_LIANGQUAN_PROOF old=0 clue=1' "$log"; fi
    grep -q 'LogExit: Exiting.' "$log"
done
