#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "${1:---qianjie}" in
    --qianjie) series=Qianjie; study=(-JinCiQianjieStudy -JinCiOldHuitan) ;;
    --huitan) series=Huitan; study=(-JinCiHuitanStudy -JinCiOldYuanjie) ;;
    --yuanjie) series=Yuanjie; study=(-JinCiYuanjieStudy -JinCiOldFengsui) ;;
    --fengsui) series=Fengsui; study=(-JinCiFengsuiStudy -JinCiOldLangbai -JinCiOldTaijing) ;;
    --taijing) series=Taijing; study=(-JinCiTaijingStudy -JinCiOldYindeng) ;;
    --yindeng) series=Yindeng; study=(-JinCiYindengStudy -JinCiOldFenting) ;;
    --fenting) series=Fenting; study=(-JinCiFentingStudy -JinCiOldZhijin) ;;
    --zhijin) series=Zhijin; study=(-JinCiZhijinStudy -JinCiOldYurun) ;;
    --yurun) series=Yurun; study=(-JinCiYurunStudy -JinCiOldZemai) ;;
    --zemai) series=Zemai; study=(-JinCiZemaiStudy -JinCiOldBaijie) ;;
    --baijie) series=Baijie; study=(-JinCiBaijieStudy -JinCiOldTingpu) ;;
    --tingpu) series=Tingpu; study=(-JinCiTingpuStudy -JinCiOldYingui) ;;
    --yingui) series=Yingui; study=(-JinCiYinguiStudy -JinCiOldShixi) ;;
    --shixi) series=Shixi; study=(-JinCiShixiStudy -JinCiOldChulan) ;;
    --chulan) series=Chulan; study=(-JinCiChulanStudy -JinCiOldLianbo) ;;
    --lianbo) series=Lianbo; study=(-JinCiLianboStudy -JinCiOldShoulan) ;;
    --shoulan) series=Shoulan; study=(-JinCiShoulanStudy -JinCiOldGongji) ;;
    --gongji) series=Gongji; study=(-JinCiGongjiStudy -JinCiOldZesui) ;;
    --zesui) series=Zesui; study=(-JinCiZesuiStudy -JinCiOldSuijing) ;;
    --suijing) series=Suijing; study=(-JinCiSuijingStudy -JinCiOldQianhen) ;;
    --qianhen) series=Qianhen; study=(-JinCiQianhenStudy -JinCiOldFenan) ;;
    --fenan) series=Fenan; study=(-JinCiFenanStudy -JinCiOldXibai) ;;
    --xibai) series=Xibai; study=(-JinCiXibaiStudy -JinCiOldCezhi) ;;
    --cezhi) series=Cezhi; study=(-JinCiCezhiStudy -JinCiOldGenpan) ;;
    --genpan) series=Genpan; study=(-JinCiGenpanStudy -JinCiOldXiye) ;;
    --xiye) series=Xiye; study=(-JinCiXiyeStudy -JinCiOldZhiya) ;;
    --zhiya) series=Zhiya; study=(-JinCiZhiyaStudy -JinCiOldYunbai) ;;
    --yunbai) series=Yunbai; study=(-JinCiYunbaiStudy -JinCiOldXilan) ;;
    --xilan) series=Xilan; study=(-JinCiXilanStudy -JinCiOldChuiman) ;;
    --chuiman) series=Chuiman; study=(-JinCiChuimanStudy -JinCiOldWangchi) ;;
    --wangchi) series=Wangchi; study=(-JinCiWangchiStudy -JinCiOldQingwu) ;;
    --qingwu) series=Qingwu; study=(-JinCiQingwuStudy -JinCiOldDongbai) ;;
    --dongbai) series=Dongbai; study=(-JinCiDongbaiStudy -JinCiOldYinlin -JinCiOldQingdai) ;;
    --yinlin) series=Yinlin; study=(-JinCiYinlinStudy -JinCiOldQingdai) ;;
    --qingdai) series=Qingdai; study=(-JinCiQingdaiStudy -JinCiOldLangbai -JinCiOldCenglu) ;;
    --cenglu) series=Cenglu; study=(-JinCiCengluStudy -JinCiOldLangbai -JinCiOldQuanyi) ;;
    --quanyi) series=Quanyi; study=(-JinCiQuanyiStudy -JinCiOldChengyan) ;;
    --chengyan) series=Chengyan; study=(-JinCiChengyanStudy -JinCiOldBaishao) ;;
    --baishao) series=Baishao; study=(-JinCiBaishaoStudy -JinCiVerifyBeds -JinCiOldRongtai) ;;
    --rongtai) series=Rongtai; study=(-JinCiRongtaiStudy -JinCiVerifyBeds -JinCiOldTingwa) ;;
    --tingwa) series=Tingwa; study=(-JinCiTingwaStudy -JinCiOldTongqin) ;;
    --tongqin) series=Tongqin; study=(-JinCiTingwaStudy -JinCiTongqinStudy -JinCiOldXingshao) ;;
    --xingshao) series=Xingshao; study=(-JinCiXingshaoStudy -JinCiVerifyBeds -JinCiOldXingying) ;;
    --xingying) series=Xingying; study=(-JinCiXingshaoStudy -JinCiXingyingStudy -JinCiVerifyBeds -JinCiOldAnpu) ;;
    --anpu) series=Anpu; study=(-JinCiXingshaoStudy -JinCiAnpuStudy -JinCiVerifyBeds -JinCiOldXingmu -JinCiOldJianye) ;;
    --xingmu) series=Xingmu; study=(-JinCiXingshaoStudy -JinCiXingmuStudy -JinCiVerifyBeds -JinCiXingmu -JinCiOldJianye) ;;
    --jianye) series=Jianye; study=(-JinCiXingshaoStudy -JinCiJianyeStudy -JinCiVerifyBeds -JinCiOldLianmai) ;;
    --lianmai) series=Lianmai; study=(-JinCiXingshaoStudy -JinCiLianmaiStudy -JinCiVerifyBeds -JinCiOldPuji) ;;
    --puji) series=Puji; study=(-JinCiXingshaoStudy -JinCiPujiStudy -JinCiVerifyBeds -JinCiOldYuyin) ;;
    *) echo 'Use --qianjie, --huitan, --yuanjie, --fengsui, --taijing, --yindeng, --fenting, --zhijin, --yurun, --zemai, --baijie, --tingpu, --yingui, --shixi, --chulan, --lianbo, --shoulan, --gongji, --zesui, --suijing, --qianhen, --fenan, --xibai, --cezhi, --genpan, --xiye, --zhiya, --yunbai, --xilan, --chuiman, --wangchi, --qingwu, --dongbai, --yinlin, --qingdai, --cenglu, --quanyi, --chengyan, --baishao, --rongtai, --tingwa, --tongqin, --xingshao, --xingying, --anpu, --xingmu, --jianye, --lianmai or --puji'; exit 2 ;;
esac
base=Saved/$series
if [[ $series == Qianhen || $series == Fenan || $series == Xibai || $series == Cezhi || $series == Genpan || $series == Xiye || $series == Zhiya || $series == Yunbai || $series == Xilan || $series == Chuiman || $series == Wangchi || $series == Qingwu || $series == Dongbai || $series == Yinlin || $series == Qingdai || $series == Cenglu || $series == Quanyi || $series == Chengyan || $series == Baishao || $series == Rongtai || $series == Tingwa || $series == Tongqin || $series == Xingshao || $series == Xingying || $series == Anpu || $series == Xingmu || $series == Jianye || $series == Lianmai || $series == Puji ]]; then
    image_python=${JINCI_IMAGE_PYTHON:-python3}
    if [[ -z ${JINCI_IMAGE_PYTHON:-} ]] && ! "$image_python" -B -c 'import numpy, PIL.Image' 2>/dev/null; then
        image_python=/usr/bin/python3
    fi
    "$image_python" -B -c 'import numpy, PIL.Image' || {
        echo 'Set JINCI_IMAGE_PYTHON to a Python 3 interpreter with NumPy and Pillow.' >&2
        exit 2
    }
fi
mkdir -p "$base"/{before,after}
if pgrep -x UnrealEditor >/dev/null; then echo 'Editor already running'; exit 1; fi
for side in after before; do
    args=("${study[@]}")
    seconds=18
    if [[ $series == Yingui || $series == Qingdai || $series == Cenglu ]]; then seconds=21; fi
    if [[ $series == Quanyi || $series == Chengyan || $series == Baishao || $series == Rongtai || $series == Tingwa || $series == Tongqin || $series == Xingshao || $series == Xingying || $series == Anpu || $series == Xingmu || $series == Jianye || $series == Lianmai || $series == Puji ]]; then seconds=24; fi
    if [[ $side == before ]]; then args+=("-JinCiOld$series"); fi
    log="$base/$side.log"
    touch "$base/$side/started"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
        -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
        -JinCiPortraits "${args[@]}" -benchmark -fps=30 -seconds="$seconds" >"$log" 2>&1
    case "$series" in
        Yuanjie) grep 'JC_YUANJIE_END' "$log" ;;
        Xibai|Cezhi|Genpan|Xiye|Zhiya|Yunbai|Dongbai|Yinlin) grep 'JC_XIBAI_END' "$log" ;;
        Puji) grep 'JC_PUJI_END frames=360 control=1' "$log" ;;
        Lianmai) grep 'JC_LIANMAI_END frames=360 control=1' "$log" ;;
        Jianye) grep 'JC_JIANYE_END frames=360 control=1' "$log" ;;
        Xingmu) grep 'JC_XINGMU_END frames=360 control=1' "$log" ;;
        Anpu) grep 'JC_ANPU_END frames=360 control=1' "$log" ;;
        Xingying) grep 'JC_XINGYING_END frames=360 control=1' "$log" ;;
        Xingshao) grep 'JC_XINGSHAO_END frames=360 control=1' "$log" ;;
        Tingwa|Tongqin) grep 'JC_TINGWA_END frames=360 control=1' "$log" ;;
        Rongtai) grep 'JC_RONGTAI_END frames=360 control=1' "$log" ;;
        Baishao) grep 'JC_BAISHAO_END frames=360 control=1' "$log" ;;
        Chengyan) grep 'JC_CHENGYAN_END frames=360 control=1' "$log" ;;
        Quanyi) grep 'JC_QUANYI_END frames=360 control=1' "$log" ;;
        Qingdai|Cenglu) grep 'JC_QINGDAI_END frames=360' "$log" ;;
        Qingwu) grep 'JC_QINGWU_END frames=270' "$log" ;;
        Xilan|Chuiman|Wangchi) grep 'JC_XILAN_END' "$log" ;;
        Fenan) grep 'JC_FENAN_END' "$log" ;;
        Qianhen) grep 'JC_QIANHEN_END' "$log" ;;
        Suijing) grep 'JC_SUIJING_END' "$log" ;;
        Zesui) grep 'JC_ZESUI_END' "$log" ;;
        Gongji) grep 'JC_GONGJI_END' "$log" ;;
        Shoulan) grep 'JC_SHOULAN_END' "$log" ;;
        Lianbo) grep 'JC_LIANBO_END' "$log" ;;
        Chulan) grep 'JC_CHULAN_END' "$log" ;;
        Shixi) grep 'JC_SHIXI_END' "$log" ;;
        Yingui) grep 'JC_YINGUI_END' "$log" ;;
        Tingpu) grep 'JC_TINGPU_END' "$log" ;;
        Baijie) grep 'JC_BAIJIE_END' "$log" ;;
        Zemai) grep 'JC_ZEMAI_END' "$log" ;;
        Yurun) grep 'JC_YURUN_END' "$log" ;;
        Zhijin) grep 'JC_ZHIJIN_END' "$log" ;;
        Fenting) grep 'JC_FENTING_END' "$log" ;;
        Yindeng) grep 'JC_YINDENG_END' "$log" ;;
        Taijing) grep 'JC_TAIJING_END' "$log" ;;
        Fengsui) grep 'JC_FENGSUI_END' "$log" ;;
        *) grep 'JC_TABO_END' "$log" ;;
    esac
    if grep -Eq 'JC_FAIL|Fatal error:|: Error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
if [[ $series == Puji ]]; then
    "$image_python" -B Tools/xingshao_check.py --puji
elif [[ $series == Lianmai ]]; then
    "$image_python" -B Tools/xingshao_check.py --lianmai
elif [[ $series == Jianye ]]; then
    "$image_python" -B Tools/xingshao_check.py --jianye
elif [[ $series == Xingmu ]]; then
    "$image_python" -B Tools/xingshao_check.py --xingmu
elif [[ $series == Anpu ]]; then
    "$image_python" -B Tools/xingshao_check.py --anpu
elif [[ $series == Xingying ]]; then
    "$image_python" -B Tools/xingshao_check.py --xingying
elif [[ $series == Xingshao ]]; then
    "$image_python" -B Tools/xingshao_check.py
elif [[ $series == Tongqin ]]; then
    "$image_python" -B Tools/tingwa_check.py --tongqin
elif [[ $series == Tingwa ]]; then
    "$image_python" -B Tools/tingwa_check.py
elif [[ $series == Rongtai ]]; then
    "$image_python" -B Tools/baishao_check.py --rongtai
elif [[ $series == Baishao ]]; then
    "$image_python" -B Tools/baishao_check.py
elif [[ $series == Chengyan ]]; then
    "$image_python" -B Tools/chengyan_check.py
elif [[ $series == Quanyi ]]; then
    "$image_python" -B Tools/quanyi_check.py
elif [[ $series == Cenglu ]]; then
    "$image_python" -B Tools/qingdai_check.py --cenglu
elif [[ $series == Qingdai ]]; then
    "$image_python" -B Tools/qingdai_check.py
elif [[ $series == Yinlin ]]; then
    "$image_python" -B Tools/dongbai_check.py --yinlin
elif [[ $series == Dongbai ]]; then
    "$image_python" -B Tools/dongbai_check.py
elif [[ $series == Qingwu ]]; then
    "$image_python" -B Tools/qingwu_check.py
elif [[ $series == Wangchi ]]; then
    "$image_python" -B Tools/xilan_check.py --wangchi
elif [[ $series == Chuiman ]]; then
    "$image_python" -B Tools/xilan_check.py --chuiman
elif [[ $series == Xilan ]]; then
    "$image_python" -B Tools/xilan_check.py
elif [[ $series == Yunbai ]]; then
    "$image_python" -B Tools/xibai_check.py --yunbai
elif [[ $series == Zhiya ]]; then
    "$image_python" -B Tools/xibai_check.py --zhiya
elif [[ $series == Xiye ]]; then
    "$image_python" -B Tools/xibai_check.py --xiye
elif [[ $series == Genpan ]]; then
    "$image_python" -B Tools/xibai_check.py --genpan
elif [[ $series == Cezhi ]]; then
    "$image_python" -B Tools/xibai_check.py --cezhi
elif [[ $series == Xibai ]]; then
    "$image_python" -B Tools/xibai_check.py
elif [[ $series == Fenan ]]; then
    python3 -B Tools/tingpu_check.py --fenan
    "$image_python" -B Tools/fenan_check.py
elif [[ $series == Qianhen ]]; then
    python3 -B Tools/tingpu_check.py --qianhen
    "$image_python" -B Tools/qianhen_check.py
elif [[ $series == Suijing ]]; then
    python3 -B Tools/tingpu_check.py --suijing
    node Tools/suijing_motion.mjs
elif [[ $series == Zesui ]]; then
    python3 -B Tools/tingpu_check.py --zesui
    node Tools/zesui_motion.mjs
elif [[ $series == Gongji ]]; then
    python3 -B Tools/tingpu_check.py --gongji
    node Tools/gongji_motion.mjs
elif [[ $series == Shoulan ]]; then
    python3 -B Tools/lianbo_check.py --shoulan
    node Tools/shoulan_motion.mjs
elif [[ $series == Lianbo ]]; then
    python3 -B Tools/lianbo_check.py
    node Tools/lianbo_motion.mjs
elif [[ $series == Chulan ]]; then
    python3 -B Tools/chulan_check.py
    node Tools/chulan_motion.mjs
elif [[ $series == Shixi ]]; then
    python3 -B Tools/shixi_check.py
    node Tools/shixi_motion.mjs
elif [[ $series == Yingui ]]; then
    python3 -B Tools/yingui_check.py
    node Tools/yingui_motion.mjs
elif [[ $series == Tingpu ]]; then
    python3 -B Tools/tingpu_check.py
    node Tools/tingpu_motion.mjs
elif [[ $series == Baijie ]]; then
    python3 -B Tools/baijie_check.py
    node Tools/baijie_motion.mjs
elif [[ $series == Zemai ]]; then
    python3 -B Tools/zemai_check.py
    node Tools/zemai_motion.mjs
elif [[ $series == Yurun ]]; then
    python3 -B Tools/yurun_check.py
    node Tools/yurun_motion.mjs
elif [[ $series == Zhijin ]]; then
    python3 -B Tools/zhijin_check.py
    node Tools/zhijin_guide.mjs
elif [[ $series == Fenting ]]; then
    python3 -B Tools/fenting_check.py
    node Tools/fenting_motion.mjs
elif [[ $series == Yindeng ]]; then
    python3 -B Tools/yindeng_check.py
    node Tools/yindeng_light.mjs
elif [[ $series == Taijing ]]; then
    python3 -B Tools/taijing_check.py
    node Tools/taijing_motion.mjs
elif [[ $series == Fengsui ]]; then
    python3 -B Tools/fengsui_check.py
    node Tools/fengsui_motion.mjs
elif [[ $series == Yuanjie ]]; then
    python3 -B Tools/yuanjie_check.py
    node Tools/yuanjie_motion.mjs
else
    python3 -B Tools/tabo_check.py "${1:---qianjie}"
    if [[ $series == Huitan ]]; then node Tools/huitan_motion.mjs; else node Tools/qianjie_motion.mjs; fi
fi
take=$(mktemp -d "$base/movie-XXXXXX")
xcrun swiftc -O Tools/mire_reel.swift -o "$base/encode"
frames=270
if [[ $series == Qingdai || $series == Cenglu || $series == Quanyi || $series == Chengyan || $series == Baishao || $series == Rongtai || $series == Tingwa || $series == Tongqin || $series == Xingshao || $series == Xingying || $series == Anpu || $series == Xingmu || $series == Jianye || $series == Lianmai || $series == Puji ]]; then frames=360; fi
"$base/encode" "$base/after" "$take/movie.mp4" "$series" "$frames"
mv "$take/movie.mp4" "$base/$series.mp4"
if [[ $series == Huitan ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.89　浅阶　·　调整前' '1.90　洄滩　·　调整后'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Yuanjie ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.90　洄滩　·　全程折射' '1.91　远阶　·　按距离切换'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Fengsui ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.91　原风场' '1.92　风穗'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Taijing ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.92　风穗' '1.93　苔径'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Yindeng ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.93　原入口' '1.94　引灯'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Fenting ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.94　整院地被' '1.95　分庭'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Puji ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.135　莲脉' '1.136　蒲矶'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Lianmai ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.134　原浮叶' '1.135　莲脉'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Jianye ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.133　原叶簇' '1.134　剪叶'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Xingmu ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '林汀　双纹理' '杏幕　纹理数组'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Anpu ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.132　原北池' '1.133　岸蒲'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Xingying ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '原北池倒影' '1.132　北池杏影'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Xingshao ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.131　原银杏' '1.132　杏梢'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Tongqin ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.130　听瓦' '1.131　铜沁'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Tingwa ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.129　原听音砖' '1.130　听瓦'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Rongtai ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.127　原树脚' '1.128　绒苔'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Baishao ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.126　原树冠' '1.127　柏梢'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Chengyan ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.125　原回廊' '1.126　承檐'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Quanyi ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.124　南院原池' '1.125　泉漪'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Cenglu ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.123　原侧坡' '1.124　层麓'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Qingdai ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" "$frames" --compare "$base/before" \
        '1.122　原入口' '1.123　青带'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Yinlin ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.121　东柏' '1.122　隐林'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Dongbai ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.120　轻舞' '1.121　东柏'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Qingwu ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.119　望池' '1.120　轻舞'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Wangchi ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.118　完整远岸' '1.119　望池'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Chuiman ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.117　细澜' '1.118　垂蔓'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Xilan ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.116　云柏' '1.117　细澜'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Yunbai ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.115　枝桠' '1.116　云柏'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Zhiya ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.114　细叶' '1.115　枝桠'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Xiye ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.113　根盘' '1.114　细叶'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Genpan ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.112　侧枝' '1.113　根盘'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Cezhi ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.111　西柏' '1.112　侧枝'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Xibai ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.110　分岸' '1.111　西柏'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Fenan ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.109　浅痕' '1.110　分岸'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Qianhen ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.108　穗径' '1.109　浅痕'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Suijing ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.107　泽穗' '1.108　穗径'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Zesui ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.106　汀蒲' '1.107　泽穗'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Gongji ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.105　白阶' '1.106　拱基'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Shoulan ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.104　涟波' '1.105　收澜'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Lianbo ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.103　原水面' '1.104　涟波'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Chulan ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.102　原侧洞' '1.103　出澜'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Shixi ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.101　原岸脚' '1.102　石隙'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Yingui ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.100　原侧洞' '1.101　引归'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Tingpu ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.99　原阶脚' '1.100　汀蒲'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Baijie ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.98　原踏步' '1.99　白阶'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Zemai ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.97　原池底' '1.98　泽脉'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Yurun ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.96　原飞梁' '1.97　余润'
    mv "$take/compare.mp4" "$base/compare.mp4"
elif [[ $series == Zhijin ]]; then
    "$base/encode" "$base/after" "$take/compare.mp4" "$series" 270 --compare "$base/before" \
        '1.95　原桥心' '1.96　指津'
    mv "$take/compare.mp4" "$base/compare.mp4"
fi
rmdir "$take"
