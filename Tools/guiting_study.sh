#!/bin/bash
# North winch, wind landing on the stone arm, lotus and checkpoint.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Guiting
still=false
grove=false
case ${1:-} in
    --diaojie) edition=Diaojie; shift ;;
    --luochao) edition=Luochao; shift ;;
    --linying) edition=Linying; shift ;;
    --lisheng) edition=Lisheng; shift ;;
    --liying) edition=Liying; shift ;;
    --nanpu) edition=Nanpu; shift ;;
    --shijue) edition=Shijue; shift ;;
    --suimo) edition=Suimo; shift ;;
    --shenqing) edition=Shenqing; shift ;;
    --taixi) edition=Taixi; shift ;;
    --nanjian) edition=Nanjian; shift ;;
    --shushao) edition=Shushao; shift ;;
    --tuoliang) edition=Tuoliang; shift ;;
    --lvmu) edition=Lvmu; shift ;;
    --langyi) edition=Langyi; shift ;;
    --chengfang) edition=Chengfang; shift ;;
    --suigan) edition=Suigan; shift ;;
    --genxi) edition=Genxi; shift ;;
    --shigu) edition=Shigu; shift ;;
    --bailuo) edition=Bailuo; shift ;;
    --qinggen) edition=Qinggen; shift ;;
    --qiangyin) edition=Qiangyin; shift ;;
    --nanlan) edition=Nanlan; shift ;;
    --tingdian) edition=Tingdian; shift ;;
    --yanan) edition=Yanan; shift ;;
    --pingshi) edition=Pingshi; shift ;;
    --genzuo) edition=Genzuo; shift ;;
    --jiaopu) edition=Jiaopu; shift ;;
    --xiguang) edition=Xiguang; shift ;;
    --lanxi) edition=Lanxi; shift ;;
    --shupu) edition=Shupu; shift ;;
    --lianying) edition=Shupu; grove=ripple; shift ;;
    --xizhen) edition=Shupu; grove=true; shift ;;
    --biwen) edition=Biwen; shift ;;
    --shouyan) edition=Shouyan; shift ;;
    --rangfeng) edition=Rangfeng; shift ;;
    --jiye) edition=Jiye; shift ;;
    --bizhu) edition=Bizhu; shift ;;
    --anbo) edition=Anbo; shift ;;
    --nanxi) edition=Nanxi; shift ;;
    --xijue) edition=Xijue; shift ;;
    --fengzuo) edition=Fengzuo; shift ;;
    --xiyi) edition=Xiyi; shift ;;
    --xidun) edition=Xidun; shift ;;
    --beipu) edition=Beipu; shift ;;
    --beidun) edition=Beidun; shift ;;
    --donggen) edition=Donggen; shift ;;
    --jiaodun) edition=Jiaodun; shift ;;
    --tairang) edition=Tairang; shift ;;
    --pingshi-still) edition=Pingshi; still=true; shift ;;
    --chengbo) edition=Chengbo; shift ;;
esac
# Keep the original timing route intact. Compare the same current geometry
# with and without the existing prefiltered sky on a direct courtyard start.
court=false
landing=false
if [[ $grove == ripple && ${2:-} != landing ]]; then echo "Use --lianying with landing"; exit 2; fi
if [[ $grove == true && ${2:-} != landing ]]; then echo 'Use --xizhen with landing'; exit 2; fi
# Hold the west stair and all planting fixed while comparing the two
# courtyard skylight paths on the same 480-frame lift profile.
if [[ $# == 2 && $edition == Shupu && $2 == sky ]]; then
    court=sky
    set -- "$1" profile
fi
if [[ $# == 2 && ( $edition == Lanxi || $edition == Nanxi || $edition == Anbo || $edition == Bizhu || $edition == Jiye || $edition == Rangfeng || $edition == Shouyan || $edition == Biwen || $edition == Shupu ) && $2 == landing ]]; then
    landing=true
    set -- "$1" views
fi
if [[ $# == 2 && ( ( $edition == Chengfang && ( $2 == sky || $2 == first ) ) ||
                   ( ( $edition == Qinggen || $edition == Jiaopu || $edition == Xiguang ) && $2 == sky ) ) ]]; then
    court="$2"
    set -- "$1" timing
fi
[[ $# == 2 && ( $edition != Liying || $2 == keys || $2 == views ) && ( $edition != Lisheng || $2 == keys ) && ( $edition != Diaojie || $2 == timing ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ && ($2 == views || $2 == timing || $2 == keys || ( $edition == Chengbo && $2 == opening ) || ( $edition == Nanpu && $2 == paint ) || ( ( $edition == Qinggen || $edition == Qiangyin || $edition == Tairang || $edition == Jiaodun || $edition == Donggen || $edition == Beidun || $edition == Beipu || $edition == Xidun || $edition == Xiyi || $edition == Fengzuo || $edition == Xijue || $edition == Jiaopu || $edition == Xiguang || $edition == Lanxi || $edition == Nanxi || $edition == Anbo || $edition == Bizhu || $edition == Jiye || $edition == Rangfeng || $edition == Shouyan || $edition == Biwen || $edition == Shupu ) && $2 == profile )) ]] ||
    { echo 'Usage: bash Tools/guiting_study.sh [--luochao|--linying|--lisheng (keys only)|--liying (keys or views)|--nanpu|--shijue|--suimo|--shenqing|--taixi|--nanjian|--shushao|--tuoliang|--lvmu|--langyi|--chengfang|--suigan|--genxi|--shigu|--bailuo|--qinggen|--qiangyin|--nanlan|--tingdian|--yanan|--pingshi|--genzuo|--tairang|--jiaodun|--donggen|--beidun|--beipu|--xidun|--xiyi|--fengzuo|--xijue|--jiaopu|--xiguang|--lanxi|--nanxi|--anbo|--bizhu|--jiye|--rangfeng|--lianying|--xizhen (landing only)|--shupu|--biwen|--shouyan|--pingshi-still (views only)|--chengbo|--diaojie (timing only)] NEW_LABEL views|timing|keys|sky|first|landing (Lanxi, Nanxi, Anbo, Bizhu, Jiye, Rangfeng, Shouyan, Biwen or Shupu) (profile for Qinggen, Qiangyin or Tairang, sky for Chengfang, Qinggen, Jiaopu, Xiguang or Shupu, first for Chengfang)|paint (Nanpu only)|opening (Chengbo only)'; exit 2; }
# Pingshi reuses all Yanan cameras and key events, including the return visit.
if [[ $still == true && $2 != views ]]; then echo "Use views with --pingshi-still"; exit 2; fi
variant=$edition
if [[ $grove == true ]]; then variant=Xizhen; fi
if [[ $grove == ripple ]]; then variant=Lianying; fi
base="Saved/$variant/$1"
# The socket comparison follows all west bank cameras before the new turn.
comparison=$variant
if [[ $variant == Fengzuo || $variant == Xijue || $variant == Jiaopu || $variant == Xiguang || $variant == Lanxi || $variant == Nanxi || $variant == Anbo || $variant == Bizhu || $variant == Jiye || $variant == Rangfeng || $variant == Shouyan || $variant == Biwen || $variant == Shupu || $variant == Xizhen || $variant == Lianying ]]; then variant=Xiyi; fi
if [[ $variant == Pingshi || $variant == Genzuo || $variant == Tairang || $variant == Jiaodun || $variant == Donggen || $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then edition=Yanan; fi
bank=false
if [[ $edition == Nanpu || $edition == Shijue || $edition == Suimo || $edition == Shenqing || $edition == Taixi || $edition == Nanjian || $edition == Shushao || $edition == Tuoliang || $edition == Lvmu || $edition == Langyi || $edition == Chengfang || $edition == Suigan || $edition == Genxi || $edition == Shigu || $edition == Bailuo || $edition == Qinggen || $edition == Qiangyin || $edition == Nanlan || $edition == Tingdian || $edition == Yanan ]]; then bank=true; fi
if [[ $edition == Liying || $bank == true ]]; then base="$PWD/$base"; fi
mkdir -p "Saved/$comparison"
mkdir "$base"
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
seconds=95
if [[ $edition == Shijue ]]; then seconds=110; fi
if [[ $edition == Suimo ]]; then seconds=120; fi
if [[ $edition == Shenqing ]]; then seconds=130; fi
if [[ $edition == Taixi ]]; then seconds=145; fi
if [[ $edition == Nanjian || $edition == Shushao ]]; then seconds=165; fi
if [[ $edition == Tuoliang || $edition == Lvmu || $edition == Langyi || $edition == Chengfang || $edition == Suigan || $edition == Genxi || $edition == Shigu || $edition == Bailuo || $edition == Qinggen || $edition == Qiangyin || $edition == Nanlan || $edition == Tingdian || $edition == Yanan ]]; then seconds=179; fi
if [[ $edition == Langyi ]]; then seconds=186; fi
if [[ $edition == Chengfang ]]; then seconds=194; fi
if [[ $edition == Suigan ]]; then seconds=204; fi
if [[ $edition == Genxi ]]; then seconds=212; fi
if [[ $edition == Shigu ]]; then seconds=220; fi
if [[ $edition == Bailuo ]]; then seconds=228; fi
if [[ $edition == Qinggen ]]; then seconds=236; fi
if [[ $edition == Qiangyin ]]; then seconds=244; fi
if [[ $edition == Nanlan || $edition == Tingdian || $edition == Yanan ]]; then seconds=252; fi
if [[ $edition == Yanan ]]; then seconds=260; fi
if [[ $variant == Tairang || $variant == Jiaodun || $variant == Donggen || $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then seconds=309; fi
if [[ $variant == Beidun ]]; then seconds=326; fi
if [[ $variant == Beipu ]]; then seconds=355; fi
if [[ $variant == Xidun ]]; then seconds=380; fi
if [[ $variant == Xiyi ]]; then seconds=405; fi
if [[ $comparison == Fengzuo || $comparison == Xijue || $comparison == Jiaopu ]]; then seconds=420; fi
if [[ $comparison == Xiguang || $comparison == Lanxi || $comparison == Nanxi || $comparison == Anbo || $comparison == Bizhu || $comparison == Jiye || $comparison == Rangfeng || $comparison == Shouyan || $comparison == Biwen || $comparison == Shupu || $comparison == Xizhen || $comparison == Lianying ]]; then seconds=470; fi
case "$2" in
    opening) runs=(before after repeat); seconds=3 ;;
    timing|profile)
        # Keep the original case names for analysis, change only the process order.
        runs=(Base01 New02 New03 Base04)
        if [[ ${JINCI_REVERSE_TIMING:-0} == 1 ]]; then runs=(New02 Base01 Base04 New03); fi ;;
    paint) runs=(SyncWarm SyncSkip DefaultSkip DefaultWarm) ;;
    keys) runs=(keys) ;;
    views) runs=(after before) ;;
esac
if [[ $edition == Suimo && $2 == timing ]]; then
    runs=(Base01 New02 NewWait03 BaseWait04 BaseWait05 NewWait06 New07 Base08)
fi
if [[ $edition == Lisheng || $edition == Liying || ( $bank == true && $2 != timing && $2 != paint && $2 != profile ) ]]; then
    runs=(before/keys after/keys)
    mkdir "$base/before" "$base/after"
fi
for run in "${runs[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    args=(-JinCiProof -JinCiGuitingStudy "-UserDir=$base/$run")
    if [[ $edition == Chengfang ]]; then args+=(-JinCiOldSuigan); fi
    if [[ $edition == Suigan ]]; then args+=(-JinCiOldGenxi); fi
    if [[ $edition == Genxi ]]; then args+=(-JinCiOldShigu); fi
    if [[ $edition == Shigu ]]; then args+=(-JinCiOldBailuo); fi
    if [[ $edition == Bailuo ]]; then args+=(-JinCiOldQinggen); fi
    if [[ $edition == Qinggen ]]; then args+=(-JinCiOldQiangyin); fi
    if [[ $edition == Qiangyin ]]; then args+=(-JinCiOldNanlan); fi
    if [[ $edition == Nanlan ]]; then args+=(-JinCiOldTingdian); fi
    if [[ $edition == Tingdian ]]; then args+=(-JinCiOldYanan); fi
    if [[ $variant == Yanan ]]; then args+=(-JinCiOldPingshi); fi
    if [[ $variant == Pingshi || $variant == Genzuo || $variant == Tairang || $variant == Jiaodun || $variant == Donggen || $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiPingshiStudy); fi
    if [[ $variant == Pingshi ]]; then args+=(-JinCiOldGenzuo); fi
    if [[ $variant == Genzuo || $variant == Tairang || $variant == Jiaodun || $variant == Donggen || $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiGenzuoStudy); fi
    if [[ $variant == Genzuo ]]; then args+=(-JinCiOldTairang); fi
    if [[ $variant == Tairang ]]; then args+=(-JinCiOldJiaodun); fi
    if [[ $variant == Jiaodun ]]; then args+=(-JinCiOldDonggen); fi
    if [[ $variant == Donggen ]]; then args+=(-JinCiOldBeidun); fi
    if [[ $variant == Beidun ]]; then args+=(-JinCiOldBeipu); fi
    if [[ $variant == Beipu ]]; then args+=(-JinCiOldXidun); fi
    if [[ $variant == Xidun ]]; then args+=(-JinCiOldXiyi); fi
    if [[ $comparison == Shupu ]]; then args+=(-JinCiOldXizhen); fi
    if [[ $comparison == Xizhen ]]; then args+=(-JinCiOldZhenye); fi
    if [[ $comparison == Lianying ]]; then args+=(-JinCiOldLiangkou); fi
    if [[ $comparison == Shupu || $comparison == Xizhen || $comparison == Lianying ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiAnboStudy -JinCiBizhuStudy -JinCiJiyeStudy -JinCiRangfengStudy -JinCiShouyanStudy -JinCiBiwenStudy -JinCiShupuStudy)
    elif [[ $comparison == Biwen ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiAnboStudy -JinCiBizhuStudy -JinCiJiyeStudy -JinCiRangfengStudy -JinCiShouyanStudy -JinCiBiwenStudy -JinCiOldShupu)
    elif [[ $comparison == Shouyan ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiAnboStudy -JinCiBizhuStudy -JinCiJiyeStudy -JinCiRangfengStudy -JinCiShouyanStudy -JinCiOldBiwen)
    elif [[ $comparison == Rangfeng ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiAnboStudy -JinCiBizhuStudy -JinCiJiyeStudy -JinCiRangfengStudy -JinCiOldShouyan)
    elif [[ $comparison == Jiye ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiAnboStudy -JinCiBizhuStudy -JinCiJiyeStudy -JinCiOldRangfeng)
    elif [[ $comparison == Bizhu ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiAnboStudy -JinCiBizhuStudy -JinCiOldJiye)
    elif [[ $comparison == Anbo ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiAnboStudy -JinCiOldBizhu)
    elif [[ $comparison == Nanxi ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiNanxiStudy -JinCiOldAnbo)
    elif [[ $comparison == Lanxi ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiLanxiStudy -JinCiOldNanxi)
    elif [[ $comparison == Xiguang ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiXiguangStudy -JinCiOldLanxi)
    elif [[ $comparison == Jiaopu ]]; then args+=(-JinCiFengzuoStudy -JinCiJiaopuStudy -JinCiOldXiguang)
    elif [[ $comparison == Xijue ]]; then args+=(-JinCiFengzuoStudy -JinCiOldJiaopu)
    elif [[ $comparison == Fengzuo ]]; then args+=(-JinCiFengzuoStudy -JinCiOldXijue)
    elif [[ $variant == Xiyi ]]; then args+=(-JinCiOldFengzuo); fi
    if [[ $variant == Xiyi ]]; then args+=(-JinCiXiyiStudy); fi
    if [[ $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiXidunStudy); fi
    if [[ $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiBeipuStudy); fi
    if [[ $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiBeidunStudy); fi
    if [[ $variant == Donggen || $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiDonggenStudy); fi
    if [[ $variant == Jiaodun || $variant == Donggen || $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiJiaodunStudy); fi
    if [[ $variant == Tairang || $variant == Jiaodun || $variant == Donggen || $variant == Beidun || $variant == Beipu || $variant == Xidun || $variant == Xiyi ]]; then args+=(-JinCiTairangStudy); fi
    if [[ $edition == Diaojie ]]; then
        args+=(-JinCiLuochaoStudy -JinCiDiaojieReview)
    elif [[ $edition == Chengbo ]]; then
        args+=(-JinCiLuochaoStudy -JinCiChengboStudy -JinCiOldLiangcai)
    elif [[ $edition == Lisheng || $edition == Liying || $bank == true ]]; then
        args+=(-JinCiLuochaoStudy -JinCiLinyingStudy)
        if [[ $edition == Nanjian || $edition == Shushao || $edition == Tuoliang || $edition == Lvmu || $edition == Langyi || $edition == Chengfang || $edition == Suigan || $edition == Genxi || $edition == Shigu || $edition == Bailuo || $edition == Qinggen || $edition == Qiangyin || $edition == Nanlan || $edition == Tingdian || $edition == Yanan ]]; then
            args+=(-JinCiNanpuStudy -JinCiShijueStudy -JinCiSuimoStudy -JinCiShenqingStudy -JinCiTaixiStudy -JinCiNanjianStudy)
            if [[ $edition == Nanlan || $edition == Tingdian || $edition == Yanan ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy -JinCiSuiganStudy -JinCiGenxiStudy -JinCiShiguStudy -JinCiBailuoStudy -JinCiQinggenStudy -JinCiQiangyinStudy -JinCiNanlanStudy)
                if [[ $edition == Tingdian || $edition == Yanan ]]; then args+=(-JinCiTingdianStudy); fi
                if [[ $edition == Yanan ]]; then args+=(-JinCiYananStudy); fi
            elif [[ $edition == Qiangyin ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy -JinCiSuiganStudy -JinCiGenxiStudy -JinCiShiguStudy -JinCiBailuoStudy -JinCiQinggenStudy -JinCiQiangyinStudy)
            elif [[ $edition == Qinggen ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy -JinCiSuiganStudy -JinCiGenxiStudy -JinCiShiguStudy -JinCiBailuoStudy -JinCiQinggenStudy)
            elif [[ $edition == Bailuo ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy -JinCiSuiganStudy -JinCiGenxiStudy -JinCiShiguStudy -JinCiBailuoStudy)
            elif [[ $edition == Shigu ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy -JinCiSuiganStudy -JinCiGenxiStudy -JinCiShiguStudy)
            elif [[ $edition == Genxi ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy -JinCiSuiganStudy -JinCiGenxiStudy)
            elif [[ $edition == Suigan ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy -JinCiSuiganStudy)
            elif [[ $edition == Chengfang ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiChengfangStudy)
            elif [[ $edition == Langyi ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiLangyiStudy -JinCiOldChengfang)
            elif [[ $edition == Lvmu ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiLvmuStudy -JinCiOldLangyi)
            elif [[ $edition == Tuoliang ]]; then args+=(-JinCiShushaoStudy -JinCiTuoliangStudy -JinCiOldLvmu)
            elif [[ $edition == Shushao ]]; then args+=(-JinCiShushaoStudy -JinCiOldTuoliang)
            else args+=(-JinCiOldShushao); fi
        elif [[ $edition == Taixi ]]; then args+=(-JinCiNanpuStudy -JinCiShijueStudy -JinCiSuimoStudy -JinCiShenqingStudy -JinCiTaixiStudy -JinCiOldNanjian)
        elif [[ $edition == Shenqing ]]; then args+=(-JinCiNanpuStudy -JinCiShijueStudy -JinCiSuimoStudy -JinCiShenqingStudy -JinCiOldTaixi)
        elif [[ $edition == Suimo ]]; then args+=(-JinCiNanpuStudy -JinCiShijueStudy -JinCiSuimoStudy -JinCiOldShenqing)
        elif [[ $edition == Shijue ]]; then args+=(-JinCiNanpuStudy -JinCiShijueStudy -JinCiOldSuimo)
        elif [[ $edition == Nanpu ]]; then args+=(-JinCiNanpuStudy -JinCiOldShijue)
        else args+=(-JinCiOldNanpu); fi
        if [[ $edition == Lisheng ]]; then args+=(-JinCiOldLiying); fi
        if [[ $run == before/keys ]]; then args+=("-JinCiOld$comparison"); fi
    elif [[ $edition == Linying ]]; then
        args+=(-JinCiLuochaoStudy -JinCiLinyingStudy -JinCiOldChengbo)
    elif [[ $edition == Luochao ]]; then
        args+=(-JinCiLuochaoStudy -JinCiOldLinying)
    else
        args+=(-JinCiOldLuochao)
    fi
    if [[ $court == first ]]; then
        args+=(-JinCiCourt -JinCiOldGateSky)
        if [[ $run == Base* ]]; then args+=(-JinCiOldChuguang); fi
    elif [[ $court == sky ]]; then
        args+=(-JinCiCourt)
        if [[ $comparison == Shupu ]]; then args+=(-JinCiChuguangProbe); fi
        if [[ $run == Base* ]]; then args+=(-JinCiOldGateSky); fi
    elif [[ $run == Base* || $run == before ]]; then args+=("-JinCiOld$comparison"); fi
    if [[ ( $edition == Liying || $bank == true ) && $2 == views ]]; then
        if [[ $bank == true ]]; then args+=(-JinCiNanpuViews); fi
        if [[ $landing == true ]]; then args+=(-JinCiLanxiLanding); fi
        if [[ $still == true ]]; then args+=("-ExecCmds=r.AntiAliasingMethod 0"); fi
        mkdir -p "$base/$run/Saved/Guiting"
        args+=(-JinCiGuitingTiming -JinCiGuitingSweep -JinCiLiyingStudy -RenderOffscreen -windowed
               -ResX=1280 -ResY=800 '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
    elif [[ $2 == profile ]]; then
        # Leave enough frames after the south cypress walk for the CSV to flush.
        # Omit both screenshot flags to avoid readbacks and PNG encoding.
        frames=6500
        if [[ $variant == Tairang || $variant == Jiaodun ]]; then frames=540; args+=(-JinCiTairangProfile); fi
        if [[ $variant == Donggen || $variant == Beidun ]]; then frames=430; args+=(-JinCiDonggenProfile); fi
        if [[ $variant == Beipu ]]; then frames=810; args+=(-JinCiBeipuProfile); fi
        if [[ $comparison == Fengzuo || $comparison == Bizhu || $comparison == Jiye || $comparison == Rangfeng || $comparison == Shouyan || $comparison == Biwen || $comparison == Shupu ]]; then frames=480; args+=(-JinCiFengzuoProfile)
        elif [[ $variant == Xidun || $variant == Xiyi ]]; then frames=720; args+=(-JinCiXidunProfile); fi
        if [[ $edition == Qiangyin ]]; then frames=6760; fi
        args+=(-JinCiGuitingTiming -JinCiGuitingSweep -RenderOffscreen -windowed -ResX=1280 -ResY=800
               -novsync "-ExecCmds=t.MaxFPS 0" "-csvCaptureFrames=$frames" -csvCompression=0)
    elif [[ $2 == keys ]]; then
        args+=(-JinCiGuitingTiming -JinCiGuitingSweep -nullrhi)
    else
        args+=(-RenderOffscreen -windowed -ResX=1280 -ResY=800)
        if [[ $run != Default* && $edition != Shijue && $edition != Suimo && $edition != Shenqing && $edition != Taixi && $edition != Nanjian && $edition != Shushao && $edition != Tuoliang && $edition != Lvmu && $edition != Langyi && $edition != Chengfang && $edition != Suigan && $edition != Genxi && $edition != Shigu && $edition != Bailuo && $edition != Qinggen && $edition != Qiangyin && $edition != Nanlan && $edition != Tingdian && $edition != Yanan ]]; then
            args+=('-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')
        fi
        if [[ $run == *Skip ]]; then args+=(-JinCiNanpuNoPaint); fi
        if [[ $2 == timing || $2 == paint ]]; then
            frames=290
            if [[ $run == *Wait* || $edition == Shenqing || $edition == Taixi || $edition == Nanjian || $edition == Shushao || $edition == Tuoliang || $edition == Lvmu || $edition == Langyi || $edition == Chengfang || $edition == Suigan || $edition == Genxi || $edition == Shigu || $edition == Bailuo || $edition == Qinggen || $edition == Qiangyin || $edition == Nanlan || $edition == Tingdian || $edition == Yanan ]]; then frames=530; args+=(-JinCiSuimoWait); fi
            args+=(-JinCiGuitingTiming -novsync "-ExecCmds=t.MaxFPS 0"
                   "-csvCaptureFrames=$frames" -csvCompression=0 -ExitAfterCsvProfiling)
        else
            mkdir -p "$base/$run/Saved/Guiting"
        fi
    fi
    log="$base/$run.log"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound \
        -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 "${args[@]}" -benchmark -fps=30 -seconds="$seconds" > "$log" 2>&1
    grep -E 'JC_GUITING cast=|JC_GUITING_END|JC_FAIL' "$log" || true
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $2 == timing || $2 == paint ]]; then grep -q 'JC_GUITING_RUN shot=0 step=279 ' "$log"
    elif [[ $2 == opening ]]; then grep -q 'JC_CHENGBO step=60 ' "$log"
    elif [[ $2 == keys || $edition == Liying || $bank == true ]]; then grep -q 'JC_GUITING_END steps=2340' "$log"
    else grep -q 'JC_GUITING_END steps=1040' "$log"; fi
done
