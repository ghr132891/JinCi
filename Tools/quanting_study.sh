#!/bin/bash
# Compare the same camera poses before/after Quanting, Baiyin or Linting.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
side=${1:-after}
opts=(-JinCiPortraits -JinCiVerifyBeds)
leaf=M_QuantingLeaf
water=M_QuantingWater
tree=SM_QingboCypress
grove=M_Spray
workers=1
case "${2:-}:$side" in
    --qiuying:before|--qiuying:after|--qiuying:serial)
        edition=Qiuying; version=1.79
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_QiuyingWater
        opts+=(-JinCiOldLiangquan -JinCiQiuyingStudy)
        if [[ $side == before ]]; then
            opts+=(-JinCiOldQiuying); water=M_YanboWater
            if [[ ${JINCI_BAKE_TREES:-0} == 1 ]]; then
                mkdir -p Saved/Qiuying/trees
                opts+=(-JinCiQiuyingBake -JinCiSerialBeds); workers=0
            fi
        fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --qiuzhi:before|--qiuzhi:after|--qiuzhi:serial)
        edition=Qiuzhi; version=1.78
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_YanboWater
        opts+=(-JinCiOldQiuying -JinCiQiuzhiStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldQiuzhi); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --yanbo:before|--yanbo:after|--yanbo:serial)
        edition=Yanbo; version=1.77
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_YanboWater
        opts+=(-JinCiOldQiuzhi -JinCiYanboStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldYanbo); water=M_YunboWater; fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --yunbo:before|--yunbo:after|--yunbo:serial)
        edition=Yunbo; version=1.76
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_YunboWater
        opts+=(-JinCiOldYanbo -JinCiYunboStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldYunbo); water=M_XiliWater; fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --lanxiu:before|--lanxiu:after|--lanxiu:serial)
        edition=Lanxiu; version=1.75
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_XiliWater
        opts+=(-JinCiOldYunbo -JinCiLanxiuStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldLanxiu); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --puying:before|--puying:after|--puying:serial)
        edition=Puying; version=1.74
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_XiliWater
        opts+=(-JinCiOldLanxiu -JinCiPuyingStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldPuying); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --xili:before|--xili:after|--xili:serial)
        edition=Xili; version=1.73
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldPuying -JinCiXiliStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldXili); else water=M_XiliWater; fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --yuyuan:before|--yuyuan:after|--yuyuan:serial)
        edition=Yuyuan; version=1.72
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldXili -JinCiYuyuanStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldYuyuan); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --yanying:before|--yanying:after|--yanying:serial)
        edition=Yanying; version=1.71
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldYuyuan -JinCiYanyingStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldYanying); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --yingling:before|--yingling:after|--yingling:serial)
        edition=Yingling; version=1.70
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldYanying -JinCiYinglingStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldYingling); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --baigu:before|--baigu:after|--baigu:serial)
        edition=Baigu; version=1.69
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldYingling -JinCiShuyingStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldBaigu); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --yuancui:before|--yuancui:after|--yuancui:serial)
        edition=Yuancui; version=1.68
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldBaigu -JinCiShuyingStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldYuancui); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --cuiyu:before|--cuiyu:after|--cuiyu:serial)
        edition=Cuiyu; version=1.67
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldYuancui -JinCiShuyingStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldCuiyu); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --shuying:before|--shuying:after|--shuying:serial)
        edition=Shuying; version=1.66
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldCuiyu -JinCiShuyingStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldShuying); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --lianjing:before|--lianjing:after|--lianjing:serial)
        edition=Lianjing; version=1.65
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldShuying -JinCiJianboStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldLianjing); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --jianbo:before|--jianbo:after|--jianbo:serial)
        edition=Jianbo; version=1.64
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldLianjing -JinCiJianboStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldJianbo); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --qiye:before|--qiye:after|--qiye:serial)
        edition=Qiye; version=1.63
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldJianbo -JinCiQiyeStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldQiye); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --qinglu:before|--qinglu:after|--qinglu:serial)
        edition=Qinglu; version=1.62
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldQiye -JinCiQingluStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldQinglu); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --taigen:before|--taigen:after|--taigen:serial)
        edition=Taigen; version=1.61
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldQinglu -JinCiTaigenStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldTaigen); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --suhen:before|--suhen:after)
        edition=Suhen; version=1.60
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldTaigen -JinCiSuhenStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldSuhen); fi ;;
    --qingjie:before|--qingjie:after)
        edition=Qingjie; version=1.59
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_HanfangWater
        opts+=(-JinCiOldSuhen -JinCiQingjieStudy)
        if [[ $side == before ]]; then opts+=(-JinCiOldQingjie); fi ;;
    --hanfang:before|--hanfang:after|--hanfang:serial)
        edition=Hanfang; version=1.58
        tree=SM_BaiyinCypress; grove=M_LintingGrove; water=M_LintingWater
        opts+=(-JinCiOldQingjie -JinCiHanfangStudy)
        if [[ $side != before ]]; then water=M_HanfangWater; fi
        if [[ $side == before ]]; then opts+=(-JinCiOldHanfang); fi
        if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi ;;
    --linting:before|--linting:after|--linting:serial)
        edition=Linting; version=1.54
        tree=SM_BaiyinCypress
        opts+=(-JinCiOldYihe -JinCiLintingStudy)
        if [[ $side == before ]]; then
            opts+=(-JinCiOldLinting); grove=M_BaiyinGrove; water=M_BaiyinWater
        else
            grove=M_LintingGrove; water=M_LintingWater
            if [[ $side == serial ]]; then opts+=(-JinCiSerialBeds); workers=0; fi
        fi ;;
    --baiyin:before|--baiyin:after)
        edition=Baiyin; version=1.53
        opts+=(-JinCiOldLinting -JinCiBaiyinStudy)
        if [[ $side == before ]]; then
            opts+=(-JinCiOldBaiyin)
        else
            tree=SM_BaiyinCypress; grove=M_BaiyinGrove; water=M_BaiyinWater
        fi ;;
    :before|:after|:serial)
        edition=Quanting; version=1.52
        opts+=(-JinCiOldBaiyin -JinCiQuantingStudy)
        if [[ $side == before ]]; then
            opts+=(-JinCiOldQuanting); leaf=M_QingboLeaf; water=M_Spring; workers=0
        elif [[ $side == serial ]]; then
            opts+=(-JinCiSerialBeds); workers=0
        fi ;;
    *) echo "Usage: bash Tools/quanting_study.sh [before|after|serial] [--qiuying|--qiuzhi|--yanbo|--yunbo|--lanxiu|--puying|--baiyin|--linting|--hanfang|--qingjie|--suhen|--taigen|--qinglu|--qiye|--jianbo|--lianjing|--shuying|--cuiyu|--yuancui|--baigu|--yingling|--yanying|--yuyuan|--xili]"; exit 2 ;;
esac
out="Saved/ArtReview/$version/$side"
if [[ $edition == Qiuying && $side == before && $workers == 0 ]]; then out=Saved/Qiuying/bake; fi
mkdir -p "Saved/$edition/study" "$out"
take=$(mktemp -d "Saved/$edition/study-XXXXXX")
log="$take/scene.txt"
echo "Study log: $log"
touch "$take/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8608 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1600 -ResY=1000 \
    "${opts[@]}" -benchmark -fps=30 -seconds=42 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
# Since Lanxiu the same Puying beds are used on both sides.
capture=$edition
if [[ $water == M_QiuyingWater ]]; then
    grep -F 'JC_QIUYING pools=9 profile=1281x3 material=M_QiuyingWater' "$log"
fi
if [[ $water == M_YanboWater ]]; then
    grep -F 'JC_YANBO pools=9 profile=1281x3 material=M_YanboWater' "$log"
elif grep -F 'JC_YANBO ' "$log"; then exit 1; fi
if [[ $water == M_YunboWater ]]; then
    grep -F 'JC_YUNBO pools=9 profile=1281x3 material=M_YunboWater' "$log"
elif grep -F 'JC_YUNBO ' "$log"; then exit 1; fi
if [[ $capture == Lanxiu || $capture == Yunbo || $capture == Yanbo || $capture == Qiuzhi || $capture == Qiuying ]]; then
    if [[ $capture == Lanxiu && $side == before ]]; then
        if grep -F 'JC_LANXIU ' "$log"; then exit 1; fi
    else
        grep -F 'JC_LANXIU ridges=3 triangles=53760 cloud=M_LanxiuVeil ready=1' "$log"
    fi
    edition=Puying
fi
moving=464730
if [[ $edition == Puying || ( $edition == Xili && $side != before ) ]]; then
    grep -F 'JC_XILI pools=9 stones=714 triangles=39984 bank=M_XiliBank' "$log"
elif grep -F 'JC_XILI pools=' "$log"; then exit 1; fi
if [[ $edition == Puying || $edition == Xili || ( $edition == Yuyuan && $side != before ) ]]; then
    grep -F 'JC_YUYUAN walls=14 modules=344 lime=M_YuyuanLime collision=0 shadow=0' "$log"
elif grep -F 'JC_YUYUAN walls=' "$log"; then exit 1; fi
if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || ( $edition == Yanying && $side != before ) ]]; then
    grep -F 'JC_YANYING groups=2 instances=9' "$log"
elif grep -F 'JC_YANYING groups=' "$log"; then exit 1; fi
grep -F "JC_QUANTING_POOLS count=9 material=$water" "$log"
grep -F "JC_QINGBO_TREES model=$tree" "$log"
grep -F "JC_BAIYIN_TREES count=20 nonblocking=20" "$log"
grep -F "JC_BAIYIN_GROVE material=$grove" "$log"
if [[ $grove == M_LintingGrove ]]; then
    bark=M_LintingBark
    if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || ( $edition == Baigu && $side != before ) ]]; then bark=M_BaiguBark; fi
    grep -F "JC_LINTING_BARK material=$bark" "$log"
    evergreen=10920
    if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || $edition == Baigu || $edition == Yuancui || ( $edition == Cuiyu && $side != before ) ]]; then evergreen=14560; fi
    grep -F "JC_LINTING_CROWN evergreen=$evergreen gold=6720 invalid=0" "$log"
    if [[ $workers == 1 ]]; then grep -F "JC_LINTING_WALK jobs=10 " "$log"; fi
fi
if [[ $water != M_Spring ]]; then grep -F "JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0" "$log"; fi
grep -F "JC_QUANTING_ZONE zone=walk workers=$workers material=$leaf" "$log"
if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || $edition == Baigu || $edition == Yuancui || $edition == Cuiyu || $edition == Shuying || $edition == Lianjing || $edition == Jianbo && $side != before ]]; then
    apron=M_JianboWater
    if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || ( $edition == Yingling && $side != before ) ]]; then
        apron=M_YinglingWater
        grep -q 'JC_YINGLING x=-19800.0 y=0.0 ' "$log"
    fi
    grep -F "JC_JIANBO material=$apron size=796x1008 collision=0" "$log"
elif grep -F 'JC_JIANBO material=' "$log"; then exit 1; fi
if [[ $edition == Taigen || $edition == Qinglu || $edition == Qiye || $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || $edition == Baigu || $edition == Yuancui || $edition == Cuiyu || $edition == Shuying || $edition == Lianjing || $edition == Jianbo ]]; then
    walk=938658
    roots=23280
    moss=11808
    grass=M_QingluGrass
    if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || $edition == Baigu || $edition == Yuancui || $edition == Cuiyu || $edition == Shuying || $edition == Lianjing || $edition == Jianbo || $edition == Qiye || ( $edition == Qinglu && $side != before ) ]]; then
        walk=1012130
        if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || $edition == Baigu || $edition == Yuancui || $edition == Cuiyu || $edition == Shuying || $edition == Lianjing || $edition == Jianbo || ( $edition == Qiye && $side != before ) ]]; then
            roots=29760
            walk=1041522
            if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || $edition == Baigu || $edition == Yuancui || $edition == Cuiyu || ( $edition == Shuying && $side != before ) ]]; then
                walk=1080444
                if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || $edition == Baigu || $edition == Yuancui || ( $edition == Cuiyu && $side != before ) ]]; then walk=1153244; fi
                branches=111960
                if [[ $edition == Puying || $edition == Xili || $edition == Yuyuan || $edition == Yanying || $edition == Yingling || ( $edition == Baigu && $side != before ) ]]; then walk=1173524; branches=132240; fi
                if [[ $capture == Qiuying || ( $capture == Qiuzhi && $side != before ) ]]; then
                    branches=168672
                    grep -E 'JC_YUANCUI_CHECK beds=10 verts=127680 far=85120 near=170240 bytes=[0-9]+ hash=[a-f0-9]+ invalid=0' "$log"
                fi
                grep -F "JC_SHUYING bark=$branches invalid=0" "$log"
            elif grep -F "JC_SHUYING bark=" "$log"; then exit 1; fi
            moss=25668
            grass=M_QiyeLeaf
            if [[ $edition == Puying && ( $capture != Puying || $side != before ) ]]; then
                grass=M_PuyingLeaf
                moving=581355; walk=1359704
                if [[ $capture == Qiuying || ( $capture == Qiuzhi && $side != before ) ]]; then walk=1453256; fi
                grep -F "JC_PUYING tufts=225 blades=2475 sheaths=900 heads=165" "$log"
            elif grep -F "JC_PUYING tufts=" "$log"; then exit 1; fi
            grep -F "JC_QIYE leaves=1148 seams=36" "$log"
        elif grep -F "JC_QIYE " "$log"; then exit 1; fi
        grep -F "JC_QINGLU beds=41 blades=2870 batches=10 material=$grass" "$log"
        grep -F "JC_QINGLU_CHECK moving=$moving moss=$moss invalid=0" "$log"
    elif grep -F "JC_QINGLU beds=" "$log"; then exit 1; fi
    if [[ $edition == Taigen && $side == before ]]; then
        walk=915378
        if grep -F 'JC_TAIGEN trees=' "$log"; then exit 1; fi
    else
        grep -F 'JC_TAIGEN_ANCHORS materials=3' "$log"
        grep -F "JC_TAIGEN trees=20 faces=$roots invalid=0" "$log"
    fi
    grep -F "JC_GARDEN_ZONE zone=walk batches=40 triangles=$walk ready=1" "$log"
    foliage=207264
    if [[ $capture == Qiuying || ( $capture == Qiuzhi && $side != before ) ]]; then foliage=237504; fi
    grep -F "JC_HANFANG_CHECK zone=walk floral=83248 foliage=$foliage invalid=0" "$log"
    grep -F 'JC_SUHEN channels=3 traces=16 material=M_SuhenWater' "$log"
    grep -F "JC_QINGJIE strips=10 slabs=1834 triangles=73360" "$log"
    grep -F "supports=136 ready=1" "$log"
elif [[ $edition == Qingjie || $edition == Suhen ]]; then
    grep -F "JC_GARDEN_ZONE zone=walk batches=40 triangles=915378 ready=1" "$log"
    grep -F "JC_HANFANG_CHECK zone=walk floral=83248 foliage=207264 invalid=0" "$log"
    grep -F "supports=136 ready=1" "$log"
    if [[ $edition == Suhen ]]; then
        grep -F "JC_QINGJIE strips=10 slabs=1834 triangles=73360" "$log"
        if [[ $side == before ]]; then
            if grep -F 'JC_SUHEN channels=' "$log"; then exit 1; fi
        else
            grep -F 'JC_SUHEN channels=3 traces=16 material=M_SuhenWater' "$log"
        fi
    elif [[ $side == before ]]; then
        if grep -F 'JC_QINGJIE strips=' "$log"; then exit 1; fi
    else
        grep -F "JC_QINGJIE strips=10 " "$log"
    fi
elif [[ $edition == Hanfang ]]; then
    walk=915378; court=75156
    if [[ $side == before ]]; then walk=822994; court=62932; fi
    grep -F "JC_GARDEN_ZONE zone=walk batches=40 triangles=$walk ready=1" "$log"
    grep -F "JC_GARDEN_ZONE zone=court batches=8 triangles=$court ready=1" "$log"
    if [[ $side != before ]]; then
        grep -F "JC_HANFANG_CHECK zone=walk floral=83248 foliage=207264 invalid=0" "$log"
        grep -F "JC_HANFANG_CHECK zone=court floral=11616 foliage=21056 invalid=0" "$log"
    fi
    grep -F "JC_TINGYING bank=SM_TaitingBank lilies=SM_YiheLilies wet=1" "$log"
else
    grep -F "JC_GARDEN_ZONE zone=walk batches=40 triangles=822994 ready=1" "$log"
fi
if [[ $edition == Quanting ]]; then grep -F "JC_GARDEN_ZONE zone=court batches=8 triangles=62932 ready=1" "$log"; fi
grep -Fq 'LogExit: Exiting.' "$log"
python3 -B - "$log" "$out" "$capture" <<'PYTHON'
from pathlib import Path
import re,sys,shutil
file=Path(sys.argv[1])
log=file.read_text(errors='replace')
if sys.argv[3] in ('Baigu','Yuancui','Cuiyu','Shuying'):
    views='Pine Needle Crook Canopy ShadeTree Rim Trunk Gold StageMirror Echo North South'.split()
    source=Path('Saved/Shuying/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Qiuying':
    views='GoldPool SouthGold StageGold GateGold FanWater OfferingPool StagePool PorchPool SidePool ReturnPool AutumnBank Gold Fan LongSky RippleRange NorthWater EastWater VeilPool Springs Slate North South'.split()
    source=Path('Saved/Qiuying/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Qiuzhi':
    views='Gold Fan AmberBole AutumnBank SouthFan GateFan OfferingPool StagePool PorchPool SidePool ReturnPool SouthRange Pine Needle North South Springs'.split()
    source=Path('Saved/Qiuzhi/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Yanbo':
    views='OfferingPool StagePool PorchPool SidePool ReturnPool LongSky RippleRange NorthWater EastWater VeilPool Springs SouthRange Twin Slate Marker Pavilion Mirror BackRush Gravel StageMirror North South'.split()
    source=Path('Saved/Yanbo/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Yunbo':
    views='RippleRange LongSky EastWater NorthWater VeilPool Springs SouthRange Twin Slate Marker Pavilion Mirror Waterline Bloom BackRush Gravel Still StageMirror North South'.split()
    source=Path('Saved/Yunbo/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Lanxiu':
    views='WestRange SouthRange NorthRange EastPlain WestCloud Springs North South StageMirror Marker Pavilion Mirror Twin Slate BackRush'.split()
    source=Path('Saved/Lanxiu/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Puying':
    views='Gravel Bend WetEdge Still Narrow LotusRock Slate Twin Marker Pavilion Mirror Springs Waterline Bloom Corner North South StageMirror Echo Spikes FanRush Sheath BackRush'.split()
    source=Path('Saved/Puying/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Xili':
    views='Gravel Bend WetEdge Still Narrow LotusRock Slate Twin Marker Pavilion Mirror Springs Waterline Bloom Corner North South StageMirror Echo'.split()
    source=Path('Saved/Xili/study')
    zones=[('walk',40)]
elif sys.argv[3] in ('Yuyuan','Yanying'):
    views='StageMirror Echo Apron Lip Carving SideStage Overhang ReturnStage Slate Twin North South GateShade EaveLight WingPath RoofEdge LongShade'.split()
    if sys.argv[3]=='Yuyuan':
        views += 'WallPath Drip Coping Lime Plinth ReturnWall'.split()
    source=Path('Saved')/sys.argv[3]/'study'
    zones=[('walk',40)]
elif sys.argv[3] in ('Yingling','Jianbo','Lianjing'):
    views='StageMirror Echo Apron Lip Carving SideStage Overhang ReturnStage Slate Twin North South'.split()
    source=Path('Saved/Yingling/study' if sys.argv[3]=='Yingling' else 'Saved/Jianbo/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Qiye':
    views='Litter Fibres Buttress Moss VergeRoot Fork Creek Landing Lantern Trunk PoolEdge Verge Slate Twin North South'.split()
    source=Path('Saved/Qiye/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Qinglu':
    views='Fibres Buttress Moss VergeRoot Fork Creek Landing Lantern Trunk Verge Slate Twin North South'.split()
    source=Path('Saved/Qinglu/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Taigen':
    views='Buttress Fibres VergeRoot Fork Moss Trough Creek Terrace Landing Lantern Twin Springs North South'.split()
    source=Path('Saved/Taigen/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Suhen':
    views='Channel InkPair SiltGauge OnBank Stream Five DarkRun Nine WestBank GateRoad'.split()
    source=Path('Saved/Suhen/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Qingjie':
    views='GateRoad Sill LampFoot Gauge Channel Porch Junction Crossway North South Springs Verge Slate Arch'.split()
    source=Path('Saved/Qingjie/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Hanfang':
    views='CourtBed Petals Causeway Glint Flowers Fern Anthers Border Pool Ripple Bloom Waterline Marker Springs North South'.split()
    source=Path('Saved/Hanfang/study')
    zones=[('court',8),('walk',40)]
elif sys.argv[3]=='Linting':
    views='Pine Needle Gold Fan Trunk Verge Corner Slate Arch Pool Cypress North South Twin'.split()
    source=Path('Saved/Linting/study')
    zones=[('walk',40)]
elif sys.argv[3]=='Baiyin':
    views='Cypress Avenue North South Marker Pavilion Mirror Springs Bough Shade Glade Twin'.split()
    source=Path('Saved/Baiyin/study')
    zones=[('walk',40)]
else:
    views='CourtBed Flowers Fern Pool Cypress Avenue North South Marker Pavilion Mirror Springs Waterline Bloom'.split()
    source=Path('Saved')
    zones=[('court',8),('walk',40)]
assert re.findall(r'JC_QINGBO_END shots=(\d+)',log)==[str(len(views))]
assert re.findall(r'Tracing Screenshot "JinCi_(\w+)" taken with size: 1600 x 1000',log)==views
assert re.findall(r'JC_QINGBO_VIEW (\w+) frame=0 tide=',log)==views
assert len(re.findall(r'JC_ART_CAMERA [^\r\n]+',log))==len(views)
sections=re.findall(r'JC_BED_CHECK (\w+) (\d+) verts=(\d+) indices=(\d+) hash=[0-9a-f]+ centre=.*?radius=([\d.]+) collision=(\d+)',log)
assert all(int(v)>0 and int(i)>0 and float(r)>0 and c=="0" for z,n,v,i,r,c in sections)
assert [(z,int(n)) for z,n,*_ in sections]==[(zone,j) for zone,count in zones for j in range(count)]
images=[source/f'JinCi_{name}.png' for name in views]
assert all(p.stat().st_size>10000 and p.stat().st_mtime>(file.parent/'started').stat().st_mtime for p in images)
for path in images+[file]:
    shutil.copy2(path,sys.argv[2])
PYTHON
