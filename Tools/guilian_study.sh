#!/bin/bash
# Bridge return point, keyboard journal and the original lotus overview.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Guilian
frames=270
limit=23
bench=Zhijin
point=fork
if [[ ${1:-} == --chutai || ${1:-} == --jiechu || ${1:-} == --jieyi || ${1:-} == --diaojie ]]; then
    edition=Jiechu
    if [[ $1 == --chutai ]]; then edition=Chutai; fi
    if [[ $1 == --jieyi ]]; then edition=Jieyi; fi
    if [[ $1 == --diaojie ]]; then edition=Diaojie; fi
    frames=420
    bench=Jiechu
    point=seats
    shift
    if [[ $# == 2 && $2 == upper ]]; then
        bench=Linglan
        point=upper
        set -- "$1" timing
    fi
elif [[ ${1:-} == --taibai || ${1:-} == --lingcui || ${1:-} == --longchu || ${1:-} == --zhejie ]]; then
    edition=Taibai
    if [[ $1 == --lingcui ]]; then edition=Lingcui; fi
    frames=330
    if [[ $1 == --zhejie ]]; then edition=Zhejie; frames=570; limit=31; fi
    if [[ $1 == --longchu ]]; then edition=Longchu; frames=300; fi
    bench=Linglan
    point=upper
    shift
elif [[ ${1:-} == --liangyin ]]; then
    edition=Liangyin
    frames=480
    bench=Lingxi
    point=wing
    shift
    if [[ $# == 2 && $2 == silk ]]; then
        bench=Chuishou
        point=silk
        set -- "$1" timing
    fi
elif [[ ${1:-} == --lingxi ]]; then
    edition=Lingxi
    frames=480
    bench=Lingxi
    point=wing
    shift
elif [[ ${1:-} == --chuishou ]]; then
    edition=Chuishou
    frames=480
    bench=Chuishou
    point=silk
    shift
elif [[ ${1:-} == --lanlian ]]; then
    edition=Lanlian
    frames=540
    limit=30
    shift
elif [[ ${1:-} == --beiyin || ${1:-} == --fengjin ]]; then
    edition=Beiyin
    if [[ $1 == --fengjin ]]; then edition=Fengjin; fi
    frames=450
    limit=24
    shift
elif [[ ${1:-} == --linglan || ${1:-} == --yuling ]]; then
    edition=Linglan
    frames=450
    limit=24
    bench=Linglan
    point=upper
    if [[ $1 == --yuling ]]; then
        edition=Yuling
        frames=570
        limit=30
    fi
    shift
elif [[ ${1:-} == --xiejie ]]; then
    edition=Xiejie
    frames=450
    limit=24
    bench=Yindeng
    point=descent
    shift
fi
[[ $# == 2 && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == archive || $2 == views || $2 == timing || ( $edition == Fengjin && $2 == close ) || ( $edition == Liangyin && $2 == dodge ) || ( $edition == Diaojie && $2 == leap ) || ( $edition != Guilian && $2 == keys )) ]] ||
    { echo 'Usage: bash Tools/guilian_study.sh [--chutai|--fengjin|--beiyin|--lanlian|--xiejie|--linglan|--yuling|--chuishou|--lingxi|--liangyin|--taibai|--lingcui|--longchu|--zhejie|--jiechu|--jieyi|--diaojie] NEW_LABEL archive|views|timing|close|keys|dodge|silk|upper|leap'; exit 2; }
base="Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "$2" in
    archive) runs=(Write Resume); token=$(uuidgen) ;;
    leap) runs=(leap) ;;
    timing) runs=(Base01 New02 New03 Base04) ;;
    keys|dodge)
        runs=("$2")
        if [[ $edition == Beiyin ]]; then runs+=(beforeRecover recover); fi
        if [[ $edition == Fengjin ]]; then runs+=(hold release recover west); fi
        if [[ $edition == Lingcui ]]; then runs+=(recover); fi
        if [[ $edition == Jiechu || $edition == Jieyi ]]; then runs+=(block side stair); fi
        if [[ $edition == Chutai ]]; then runs+=(block side before left right); fi
        if [[ $edition == Diaojie ]]; then runs+=(block side stair winch leap); fi
        if [[ $edition == Longchu ]]; then runs+=(valve); fi ;;
    views|close) runs=(after before) ;;
esac
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    if [[ $2 == timing && ( $edition == Beiyin || $edition == Fengjin ) ]]; then
        args=(-JinCiProof -JinCiGuilianStudy "-UserDir=$base/$run" -RenderOffscreen
              -windowed -ResX=1280 -ResY=800 -benchmark -fps=30 -seconds=24 -novsync "-ExecCmds=t.MaxFPS 0"
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False'
              -csvGpuStats -csvCaptureFrames=420 -csvCompression=0 -ExitAfterCsvProfiling)
        if [[ $run == Base* ]]; then args+=("-JinCiOld$edition"); fi
    elif [[ $2 == timing ]]; then
        args=(-JinCiCourt -JinCiBench "-JinCi${bench}Bench" "-UserDir=$base/$run" -RenderOffscreen
              -windowed -ResX=1920 -ResY=1080 -novsync "-ExecCmds=t.MaxFPS 0"
              -csvCaptureFrames=220 -csvCompression=0 -ExitAfterCsvProfiling)
        if [[ $run == Base* ]]; then args+=("-JinCiOld$edition"); fi
    elif [[ $2 == keys || $2 == dodge ]]; then
        args=(-JinCiProof -JinCiGuilianStudy "-JinCi${edition}Keys" "-UserDir=$base/$run" -nullrhi -fps=30)
    elif [[ $2 == archive ]]; then
        args=(-nullrhi -JinCiTest "-JinCiArchive=$token" -JinCiGuilianArchive "-JinCi$run" "-UserDir=$base/book" -fps=60)
    else
        if [[ $2 == close ]]; then
            mkdir -p "$base/$run/Saved/Fengsui/after"
            route=(-JinCiPortraits -JinCiFengsuiStudy)
        else
            mkdir -p "$base/$run/Saved/Guilian"
            route=(-JinCiProof -JinCiGuilianStudy)
        fi
        args=("${route[@]}" "-UserDir=$base/$run" -RenderOffscreen
              -windowed -ResX=1280 -ResY=800 -fps=30
              '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        if [[ $run == before ]]; then args+=("-JinCiOld$edition"); fi
    fi
    if [[ $edition == Beiyin || $edition == Fengjin ]]; then
        if [[ $edition == Beiyin ]]; then args+=(-JinCiOldFengjin)
        else
            args+=(-JinCiFengjinStudy -JinCiOldQibo)
            if [[ $run == hold ]]; then args+=(-JinCiFengjinHold); fi
            if [[ $run == release ]]; then args+=(-JinCiFengjinRelease); fi
        fi
        if [[ $2 != close && $2 != archive ]]; then args+=(-JinCiLinglanStudy -JinCiBeiyinStudy); fi
        if [[ $2 == keys || $2 == timing ]]; then args+=(-JinCiLinglanKeys); fi
        if [[ $run == beforeRecover || $run == recover ]]; then
            args+=(-JinCiBeiyinRecover)
            frames=492
        fi
        if [[ $run == beforeRecover ]]; then args+=(-JinCiOldBeiyin); fi
    elif [[ $edition == Lanlian ]]; then
        if [[ $2 == keys || $2 == views ]]; then args+=(-JinCiLanlianStudy); fi
        args+=(-JinCiOldXiejie)
    elif [[ $edition == Chutai ]]; then
        # Both sides of the 1.315 mesh benchmark must use the original sky.
        if [[ $2 == timing ]]; then args+=(-JinCiOldTingguang); fi
        if [[ $2 == keys || $2 == views ]]; then args+=(-JinCiJiechuStudy -JinCiChutaiStudy); fi
        if [[ $2 == keys ]]; then
            args+=(-JinCiJiechuKeys)
            if [[ $run == before ]]; then args+=(-JinCiOldChutai); fi
            if [[ $run == side ]]; then args+=(-JinCiJiechuSide); fi
            if [[ $run == block || $run == before || $run == left || $run == right ]]; then
                args+=(-JinCiJiechuBlock)
                if [[ $run != block ]]; then args+=(-JinCiChutaiSlant); fi
                if [[ $run == right ]]; then args+=(-JinCiChutaiEast); fi
            fi
        fi
    elif [[ $edition == Diaojie && $run == leap ]]; then
        args+=(-JinCiDiaojieLeap -JinCiDiaojieReview)
    elif [[ $edition == Diaojie && ( $run == winch || $2 == views ) ]]; then
        args+=(-JinCiDiaojieStudy)
    elif [[ $edition == Jiechu || $edition == Jieyi || $edition == Diaojie ]]; then
        if [[ $edition == Diaojie ]]; then
            args+=(-JinCiDiaojieReview)
            if [[ $2 == keys ]]; then args+=(-JinCiJiechuKeys); fi
        elif [[ $edition == Jiechu ]]; then
            args+=(-JinCiOldJieyi)
        else
            args+=(-JinCiOldDiaojie)
            args+=(-JinCiJieyiReview)
            if [[ $2 == keys ]]; then args+=(-JinCiJiechuKeys); fi
        fi
        if [[ $run == stair ]]; then
            args+=(-JinCiTaibaiStudy -JinCiLongchuStudy -JinCiZhejieStudy -JinCiChuishouKeys)
        elif [[ $2 == keys || $2 == views ]]; then args+=(-JinCiJiechuStudy); fi
        if [[ $run == block ]]; then args+=(-JinCiJiechuBlock); fi
        if [[ $run == side ]]; then args+=(-JinCiJiechuSide); fi
    elif [[ $edition == Longchu || $edition == Zhejie ]]; then
        if [[ $edition == Zhejie ]]; then args+=(-JinCiOldJiechu); fi
        if [[ $edition == Longchu ]]; then args+=(-JinCiOldZhejie); fi
        if [[ $edition == Zhejie && ( $2 == keys || $2 == views ) ]]; then args+=(-JinCiZhejieStudy); fi
        if [[ $2 == keys || $2 == views ]]; then args+=(-JinCiTaibaiStudy -JinCiLongchuStudy); fi
        if [[ $2 == keys ]]; then args+=(-JinCiChuishouKeys); fi
        if [[ $run == valve ]]; then args+=(-JinCiLongchuValve); fi
    elif [[ $edition == Taibai || $edition == Lingcui ]]; then
        if [[ $edition == Lingcui ]]; then args+=(-JinCiOldLongchu); fi
        if [[ $edition == Taibai ]]; then args+=(-JinCiOldLingcui); fi
        if [[ $run == recover ]]; then args+=(-JinCiLingcuiReturn); frames=410; fi
        if [[ $2 == keys || $2 == views ]]; then args+=(-JinCiTaibaiStudy); fi
        if [[ $2 == keys ]]; then args+=(-JinCiChuishouKeys); fi
    elif [[ $edition == Liangyin ]]; then
        args+=(-JinCiOldTaibai)
        if [[ $2 != timing && $2 != archive ]]; then args+=(-JinCiChuishouStudy -JinCiLiangyinStudy); fi
        if [[ $2 == keys || $2 == dodge ]]; then args+=(-JinCiChuishouKeys); fi
        if [[ $2 == dodge ]]; then args+=(-JinCiLiangyinDodge); frames=555; fi
    elif [[ $edition == Chuishou || $edition == Lingxi ]]; then
        if [[ $edition == Lingxi ]]; then args+=(-JinCiOldLiangyin); fi
        if [[ $edition == Chuishou ]]; then args+=(-JinCiOldLingxi); fi
        if [[ $edition == Lingxi && $2 == keys ]]; then args+=(-JinCiChuishouKeys); fi
        if [[ $2 == keys || $2 == views ]]; then args+=(-JinCiChuishouStudy); fi
    elif [[ $edition == Yuling ]]; then
        args+=(-JinCiOldChuishou)
        if [[ $2 == keys || $2 == views ]]; then args+=(-JinCiLinglanStudy -JinCiYulingStudy); fi
    elif [[ $edition == Xiejie || $edition == Linglan ]]; then
        if [[ $2 == keys || $2 == views ]]; then args+=("-JinCi${edition}Study"); fi
        if [[ $edition == Xiejie ]]; then args+=(-JinCiOldLinglan); fi
        if [[ $edition == Linglan ]]; then args+=(-JinCiOldYuling); fi
    elif [[ $2 != archive ]]; then
        args+=(-JinCiOldLanlian)
    fi
    if [[ $edition == Fengjin && $run == west ]]; then
        limit=28
        args=(-JinCiProof -JinCiXiyinStudy -JinCiChengjieStudy -JinCiChengjiePassage -JinCiJierongStudy
              -JinCiFengjinWest -JinCiOldQibo -JinCiXiyinTiming "-UserDir=$base/$run" -nullrhi -fps=30)
    fi
    if [[ $2 != timing ]]; then args+=(-benchmark -seconds="$limit"); fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" > "$log" 2>&1
    grep -E 'JC_BENCH point=|JC_DIAOJIE_LEAP_END|JC_DIAOJIE_END|JC_JIECHU_END|JC_CHUISHOU_END|JC_LINGLAN_END|JC_XIEJIE_END|JC_GUILIAN_(RELIEF|END|WRITE|RESUME)|JC_FAIL' "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    case "$run" in
        New*|Base*)
            if [[ $edition == Beiyin || $edition == Fengjin ]]; then grep -q 'JC_LINGLAN_RUN i=380 ' "$log"
            else grep -q "JC_BENCH point=$point open=1 input=0 save=0" "$log"; fi ;;
        Write) grep -q 'JC_GUILIAN_WRITE lower=0 manual=1 auto=2' "$log" ;;
        Resume) grep -q 'JC_GUILIAN_RESUME manual=1 auto=2 retry=1' "$log" ;;
        leap) grep -q 'JC_DIAOJIE_LEAP_END frames=450' "$log" ;;
        west) grep -q 'JC_XIYIN_END frames=630' "$log" ;;
        stair) grep -q 'JC_CHUISHOU_END frames=570 gallery=0' "$log" ;;
        *) if [[ $edition == Fengjin && $2 == close ]]; then
               grep -q 'JC_FENGSUI_END frames=270' "$log"
           elif [[ $edition == Diaojie && ( $run == winch || $2 == views ) ]]; then
               grep -q 'JC_DIAOJIE_END frames=450' "$log"
           elif [[ $edition == Chutai || $edition == Jiechu || $edition == Jieyi || $edition == Diaojie ]]; then
               grep -q "JC_JIECHU_END frames=$frames high=0 dry=1" "$log"
           elif [[ $edition == Chuishou || $edition == Lingxi || $edition == Liangyin || $edition == Taibai || $edition == Lingcui || $edition == Longchu || $edition == Zhejie ]]; then
               grep -q "JC_CHUISHOU_END frames=$frames " "$log"
           elif [[ $edition == Linglan || $edition == Yuling || $edition == Beiyin || $edition == Fengjin ]]; then
               grep -q "JC_LINGLAN_END frames=$frames " "$log"
           elif [[ $edition == Xiejie ]]; then
               grep -q "JC_XIEJIE_END frames=$frames " "$log"
           else
               grep -q "JC_GUILIAN_END frames=$frames rest=1" "$log"
           fi ;;
    esac
done
