#!/bin/bash
# Run once per label, for example: bash Tools/benchmark.sh After3
set -euo pipefail
set -C  # Also refuse a competing writer that appears after the existence check.
export LC_ALL=C
cd "$(dirname "$0")/.."
if [[ ( $# != 1 && $# != 2 ) || ( ${2:-court} != court && ${2:-court} != jiebai && ${2:-court} != oldjiebai && ${2:-court} != yeying && ${2:-court} != oldyeying && ${2:-court} != suibo && ${2:-court} != oldsuibo && ${2:-court} != pusui && ${2:-court} != oldpusui && ${2:-court} != puji && ${2:-court} != oldpuji && ${2:-court} != lianmai && ${2:-court} != oldlianmai && ${2:-court} != anpu && ${2:-court} != oldanpu && ${2:-court} != anpucrown && ${2:-court} != jianye && ${2:-court} != xingshao && ${2:-court} != oldxingshao && ${2:-court} != tingwa && ${2:-court} != oldtingwa && ${2:-court} != rongtai && ${2:-court} != oldrongtai && ${2:-court} != baishao && ${2:-court} != oldbaishao && ${2:-court} != chengyan && ${2:-court} != oldchengyan && ${2:-court} != quanyi && ${2:-court} != oldquanyi && ${2:-court} != oldtabo && ${2:-court} != fentingdescent && ${2:-court} != oldlianbo && ${2:-court} != suijing && ${2:-court} != oldsuijing && ${2:-court} != zesui && ${2:-court} != oldzesui && ${2:-court} != gongji && ${2:-court} != oldgongji && ${2:-court} != shoulan && ${2:-court} != lianbo && ${2:-court} != oldchulan && ${2:-court} != chulan && ${2:-court} != oldshixi && ${2:-court} != shixi && ${2:-court} != oldyingui && ${2:-court} != yingui && ${2:-court} != oldtingpu && ${2:-court} != tingpu && ${2:-court} != oldbaijie && ${2:-court} != baijie && ${2:-court} != oldzemai && ${2:-court} != zemai && ${2:-court} != oldyurun && ${2:-court} != yurun && ${2:-court} != oldzhijin && ${2:-court} != zhijin && ${2:-court} != oldfenting && ${2:-court} != oldyindengcourt && ${2:-court} != oldyindeng && ${2:-court} != yindeng && ${2:-court} != oldtaijing && ${2:-court} != oldfengsui && ${2:-court} != oldyuanjie && ${2:-court} != oldhuitan && ${2:-court} != steps && ${2:-court} != oldsteps && ${2:-court} != oldqianjie && ${2:-court} != crowns && ${2:-court} != oldcrowns && ${2:-court} != oldbaixi && ${2:-court} != oldxianjing && ${2:-court} != dilu && ${2:-court} != olddilu && ${2:-court} != quandeng && ${2:-court} != oldquandeng && ${2:-court} != yeju && ${2:-court} != oldyeju && ${2:-court} != liangquan && ${2:-court} != oldliangquan && ${2:-court} != qiuying && ${2:-court} != oldqiuying && ${2:-court} != qiuzhi && ${2:-court} != oldqiuzhi && ${2:-court} != yanbo && ${2:-court} != oldyanbo && ${2:-court} != yunbo && ${2:-court} != oldyunbo && ${2:-court} != lanxiu && ${2:-court} != oldlanxiu && ${2:-court} != puying && ${2:-court} != oldpuying && ${2:-court} != xili && ${2:-court} != oldxili && ${2:-court} != yuyuan && ${2:-court} != oldyuyuan && ${2:-court} != oldyihe && ${2:-court} != oldchengting && ${2:-court} != oldtaiting && ${2:-court} != margin && ${2:-court} != oldmargin && ${2:-court} != baigu && ${2:-court} != oldbaigu && ${2:-court} != cuiyu && ${2:-court} != oldcuiyu && ${2:-court} != shuying && ${2:-court} != oldshuying && ${2:-court} != jianbo && ${2:-court} != oldjianbo && ${2:-court} != qiye && ${2:-court} != oldqiye && ${2:-court} != qinglu && ${2:-court} != oldqinglu && ${2:-court} != taigen && ${2:-court} != oldtaigen && ${2:-court} != suhen && ${2:-court} != oldsuhen && ${2:-court} != qingjie && ${2:-court} != hanfang && ${2:-court} != linting && ${2:-court} != baiyin && ${2:-court} != springs && ${2:-court} != oldsprings && ${2:-court} != oldqingbo && ${2:-court} != oldtingying && ${2:-court} != oldyun && ${2:-court} != oldlan && ${2:-court} != oldyanqing && ${2:-court} != oldzhaolin && ${2:-court} != oldqingheng && ${2:-court} != oldlingxiao && ${2:-court} != oldhuaijin && ${2:-court} != oldlangyu && ${2:-court} != oldjiyue && ${2:-court} != oldheng && ${2:-court} != sanctuary && ${2:-court} != oldqiguang && ${2:-court} != oldxuanbo && ${2:-court} != oldzhaoying && ${2:-court} != oldlotus && ${2:-court} != oldaltar && ${2:-court} != oldregalia && ${2:-court} != cypress && ${2:-court} != oldtree && ${2:-court} != cistern && ${2:-court} != oldmire && ${2:-court} != oldchenyuan && ${2:-court} != oldhanguang && ${2:-court} != olddeep && ${2:-court} != oldabyss && ${2:-court} != oldtarn && ${2:-court} != oldcourt && ${2:-court} != columns && ${2:-court} != oldcolumns && ${2:-court} != theatre && ${2:-court} != oldtheatre && ${2:-court} != well && ${2:-court} != oldwell && ${2:-court} != gallery && ${2:-court} != oldlangying && ${2:-court} != oldqiansi && ${2:-court} != oldloft && ${2:-court} != oldnuo ) || ! ${1:-} =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$ ]]; then
    echo "Usage: bash Tools/benchmark.sh LABEL [court|jiebai|oldjiebai|yeying|oldyeying|suibo|oldsuibo|pusui|oldpusui|puji|oldpuji|lianmai|oldlianmai|anpu|oldanpu|anpucrown|jianye|xingshao|oldxingshao|tingwa|oldtingwa|rongtai|oldrongtai|baishao|oldbaishao|chengyan|oldchengyan|quanyi|oldquanyi|suijing|oldsuijing|zesui|oldzesui|gongji|oldgongji|shoulan|lianbo|oldlianbo|chulan|oldchulan|shixi|oldshixi|yingui|oldyingui|tingpu|oldtingpu|baijie|oldbaijie|zemai|oldzemai|yurun|oldyurun|zhijin|oldzhijin|oldfenting|fentingdescent|oldyindengcourt|yindeng|oldyindeng|oldtaijing|oldfengsui|oldyuanjie|oldhuitan|steps|oldsteps|oldqianjie|oldtabo|crowns|oldcrowns|oldbaixi|oldxianjing|dilu|olddilu|quandeng|oldquandeng|yeju|oldyeju|liangquan|oldliangquan|qiuying|oldqiuying|qiuzhi|oldqiuzhi|yanbo|oldyanbo|yunbo|oldyunbo|lanxiu|oldlanxiu|puying|oldpuying|xili|oldxili|yuyuan|oldyuyuan|margin|oldmargin|oldtaiting|oldchengting|oldyihe|baigu|oldbaigu|cuiyu|oldcuiyu|shuying|oldshuying|jianbo|oldjianbo|qiye|oldqiye|qinglu|oldqinglu|taigen|oldtaigen|suhen|oldsuhen|qingjie|hanfang|linting|baiyin|springs|oldsprings|oldqingbo|oldtingying|oldyanqing|oldzhaolin|oldqingheng|oldlingxiao|oldhuaijin|oldlangyu|oldjiyue|oldheng|oldlan|oldyun|sanctuary|oldqiguang|oldxuanbo|oldzhaoying|oldlotus|oldaltar|oldregalia|cypress|oldtree|cistern|oldchenyuan|oldmire|oldhanguang|olddeep|oldabyss|oldtarn|oldcourt|columns|oldcolumns|theatre|oldtheatre|well|oldwell|gallery|oldlangying|oldqiansi|oldloft|oldnuo] (1-64 letters, digits, _ or -, start with a letter or digit)" >&2
    exit 2
fi
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
P="$PWD/JinCi.uproject"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
log="Saved/Refine/$1.log"
csv="Saved/Refine/$1.csv"
for result in "$log" "$csv"; do
    if [[ -e "$result" || -L "$result" ]]; then
        echo "Refusing to overwrite $result. Choose another label." >&2
        exit 1
    fi
done
[[ -x "$ED" && -f "$P" ]] || { echo "Check UE_ENGINE and JinCi.uproject" >&2; exit 1; }
mkdir -p Saved/Refine
room=${2:-court}
scene=(-JinCiCourt)
# Keep historical comparisons on their original bank. The courtyard uses the current build.
if [[ $room != court ]]; then scene+=(-JinCiOldFenan); fi
expected='JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0'
if [[ $room == suijing || $room == oldsuijing ]]; then
    scene+=(-JinCiOldQianhen)
    scene+=(-JinCiTingpuBench -JinCiZesuiBench)
    if [[ $room == oldsuijing ]]; then scene+=(-JinCiOldSuijing); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == zesui || $room == oldzesui ]]; then
    scene+=(-JinCiOldSuijing)
    scene+=(-JinCiTingpuBench -JinCiZesuiBench)
    if [[ $room == oldzesui ]]; then scene+=(-JinCiOldZesui); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == gongji || $room == oldgongji ]]; then
    scene+=(-JinCiOldZesui)
    scene+=(-JinCiTingpuBench -JinCiGongjiBench)
    if [[ $room == oldgongji ]]; then scene+=(-JinCiOldGongji); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == shoulan || $room == lianbo || $room == oldlianbo ]]; then
    scene+=(-JinCiOldGongji)
    if [[ $room == lianbo ]]; then scene+=(-JinCiOldShoulan); fi
    scene+=(-JinCiLianboBench)
    if [[ $room == oldlianbo ]]; then scene+=(-JinCiOldLianbo); fi
    expected='JC_BENCH point=mirror open=0 input=0 save=0'
fi
if [[ $room == chulan ]]; then scene+=(-JinCiOldLianbo); fi
if [[ $room == chulan || $room == oldchulan ]]; then
    scene+=(-JinCiChulanBench)
    if [[ $room == oldchulan ]]; then scene+=(-JinCiOldChulan); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == shixi ]]; then scene+=(-JinCiOldChulan); fi
if [[ $room == shixi || $room == oldshixi ]]; then
    scene+=(-JinCiShixiBench)
    if [[ $room == oldshixi ]]; then scene+=(-JinCiOldShixi); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == yingui ]]; then scene+=(-JinCiOldShixi); fi
if [[ $room == yingui || $room == oldyingui ]]; then
    scene+=(-JinCiYinguiBench)
    if [[ $room == oldyingui ]]; then scene+=(-JinCiOldYingui); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == tingpu ]]; then scene+=(-JinCiOldYingui); fi
if [[ $room == tingpu || $room == oldtingpu ]]; then
    scene+=(-JinCiTingpuBench)
    if [[ $room == oldtingpu ]]; then scene+=(-JinCiOldTingpu); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == baijie ]]; then scene+=(-JinCiOldTingpu); fi
if [[ $room == baijie || $room == oldbaijie ]]; then
    scene+=(-JinCiBaijieBench)
    if [[ $room == oldbaijie ]]; then scene+=(-JinCiOldBaijie); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == zemai ]]; then scene+=(-JinCiOldBaijie); fi
if [[ $room == zemai || $room == oldzemai ]]; then
    scene+=(-JinCiZemaiBench)
    if [[ $room == oldzemai ]]; then scene+=(-JinCiOldZemai); fi
    expected='JC_BENCH point=bed open=1 input=0 save=0'
fi
if [[ $room == yurun ]]; then scene+=(-JinCiOldZemai); fi
if [[ $room == zhijin || $room == oldzhijin || $room == yurun || $room == oldyurun ]]; then
    if [[ $room == zhijin || $room == oldyurun ]]; then scene+=(-JinCiOldYurun); fi
    scene+=(-JinCiZhijinBench)
    if [[ $room == oldzhijin ]]; then scene+=(-JinCiOldZhijin); fi
    expected='JC_BENCH point=fork open=1 input=0 save=0'
fi
if [[ $room == oldfenting ]]; then scene+=(-JinCiOldFenting); fi
if [[ $room == oldyindengcourt ]]; then scene+=(-JinCiOldYindeng); fi
if [[ $room == yindeng || $room == oldyindeng || $room == fentingdescent ]]; then
    if [[ $room == yindeng ]]; then scene+=(-JinCiOldFenting); fi
    scene+=(-JinCiYindengBench)
    if [[ $room == oldyindeng ]]; then scene+=(-JinCiOldYindeng); fi
    expected='JC_BENCH point=descent open=1 input=0 save=0'
fi
if [[ $room == oldtaijing ]]; then scene+=(-JinCiOldTaijing); fi
if [[ $room == oldfengsui ]]; then scene+=(-JinCiOldFengsui); fi
if [[ $room == court && ${JINCI_OLD_QINGDAI:-0} == 1 ]]; then scene+=(-JinCiOldQingdai); fi
if [[ $room == court && ( ${JINCI_OLD_CENGLU:-0} == 1 || ${JINCI_OLD_QINGDAI:-0} == 1 ) ]]; then
    scene+=(-JinCiOldCenglu)
fi
if [[ $room == oldyuanjie ]]; then scene+=(-JinCiOldYuanjie); fi
if [[ $room != court && $room != steps && $room != oldyuanjie && $room != oldfengsui && $room != oldtaijing && $room != yindeng && $room != oldyindeng && $room != oldyindengcourt && $room != oldfenting && $room != fentingdescent && $room != zhijin && $room != oldzhijin && $room != yurun && $room != oldyurun && $room != zemai && $room != oldzemai && $room != baijie && $room != oldbaijie && $room != tingpu && $room != oldtingpu && $room != yingui && $room != oldyingui && $room != shixi && $room != oldshixi && $room != chulan && $room != oldchulan && $room != suijing && $room != oldsuijing && $room != zesui && $room != oldzesui && $room != gongji && $room != oldgongji && $room != shoulan && $room != lianbo && $room != oldlianbo ]]; then scene+=(-JinCiOldHuitan); fi
if [[ $room == steps || $room == oldsteps ]]; then
    scene+=(-JinCiHuitanBench)
    expected='JC_BENCH point=steps waves=4 input=0 save=0'
fi
if [[ $room == oldqianjie ]]; then scene+=(-JinCiOldQianjie); fi
if [[ $room == oldtabo ]]; then scene+=(-JinCiOldTabo); fi
if [[ $room == oldbaixi || $room == oldcrowns ]]; then scene+=(-JinCiOldBaixi); fi
if [[ $room == oldxianjing || $room == dilu || $room == quandeng ]]; then scene+=(-JinCiOldXianjing); fi
if [[ $room == jiebai || $room == oldjiebai ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiJiebaiBench)
    if [[ $room == oldjiebai ]]; then scene+=(-JinCiOldJiebai); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == yeying || $room == oldyeying || $room == suibo || $room == oldsuibo || $room == pusui || $room == oldpusui || $room == puji || $room == oldpuji || $room == lianmai || $room == oldlianmai ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiAnpuBench)
    if [[ $room == yeying ]]; then scene+=(-JinCiOldJiebai); fi
    if [[ $room == oldyeying || $room == suibo ]]; then scene+=(-JinCiOldYeying); fi
    if [[ $room == oldsuibo || $room == pusui ]]; then scene+=(-JinCiOldSuibo); fi
    if [[ $room == oldpusui ]]; then scene+=(-JinCiOldPusui); fi
    if [[ $room == puji ]]; then scene+=(-JinCiOldYuyin); fi
    if [[ $room == oldpuji || $room == lianmai ]]; then scene+=(-JinCiOldPuji); fi
    if [[ $room == oldlianmai ]]; then scene+=(-JinCiOldLianmai); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == anpu || $room == oldanpu ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiAnpuBench -JinCiOldJianye)
    if [[ $room == oldanpu ]]; then scene+=(-JinCiOldAnpu); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == xingshao || $room == oldxingshao || $room == anpucrown || $room == jianye ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiQiuzhiBench)
    if [[ $room == jianye ]]; then scene+=(-JinCiOldLianmai); fi
    if [[ $room != jianye ]]; then scene+=(-JinCiOldJianye); fi
    if [[ $room == xingshao || $room == oldxingshao ]]; then scene+=(-JinCiOldAnpu); fi
    if [[ $room == oldxingshao ]]; then scene+=(-JinCiOldXingshao); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == tingwa || $room == oldtingwa ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiTingwaBench -JinCiOldTongqin)
    if [[ $room == oldtingwa ]]; then scene+=(-JinCiOldTingwa); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == rongtai || $room == oldrongtai ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiRongtaiBench -JinCiOldTingwa)
    if [[ $room == oldrongtai ]]; then scene+=(-JinCiOldRongtai); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == baishao || $room == oldbaishao ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiBaishaoBench -JinCiOldRongtai)
    if [[ $room == oldbaishao ]]; then scene+=(-JinCiOldBaishao); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == quanyi || $room == oldquanyi || $room == chengyan || $room == oldchengyan ]]; then
    scene=(-JinCiCourt -JinCiQuantingBench -JinCiOldBaishao)
    if [[ $room != chengyan ]]; then scene+=(-JinCiOldChengyan); fi
    if [[ $room == oldquanyi ]]; then scene+=(-JinCiOldQuanyi); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == quandeng || $room == oldquandeng || $room == yeju || $room == oldyeju || $room == liangquan || $room == oldliangquan || $room == qiuying || $room == oldqiuying || $room == qiuzhi || $room == oldqiuzhi || $room == yanbo || $room == oldyanbo || $room == yunbo || $room == oldyunbo || $room == lanxiu || $room == oldlanxiu || $room == puying || $room == oldpuying || $room == xili || $room == oldxili || $room == yuyuan || $room == oldyuyuan ]]; then
    scene+=(-JinCiQuantingBench)
    if [[ $room == quandeng || $room == oldquandeng ]]; then scene+=(-JinCiQuandengBench); fi
    if [[ $room == oldquandeng || $room == yeju ]]; then scene+=(-JinCiOldQuandeng); fi
    if [[ $room == yeju || $room == oldyeju ]]; then scene+=(-JinCiYejuBench); fi
    if [[ $room == oldyeju || $room == liangquan ]]; then scene+=(-JinCiOldYeju); fi
    if [[ $room == liangquan || $room == oldliangquan ]]; then scene+=(-JinCiLiangquanBench); fi
    if [[ $room == oldliangquan || $room == qiuying ]]; then scene+=(-JinCiOldLiangquan); fi
    if [[ $room == qiuying || $room == oldqiuying ]]; then scene+=(-JinCiQiuyingBench); fi
    if [[ $room == oldqiuying || $room == qiuzhi ]]; then scene+=(-JinCiOldQiuying); fi
    if [[ $room == qiuzhi || $room == oldqiuzhi ]]; then scene+=(-JinCiQiuzhiBench); fi
    if [[ $room == oldqiuzhi || $room == yanbo ]]; then scene+=(-JinCiOldQiuzhi); fi
    if [[ $room == oldyanbo || $room == yunbo ]]; then scene+=(-JinCiOldYanbo); fi
    if [[ $room == oldyunbo || $room == lanxiu ]]; then scene+=(-JinCiOldYunbo); fi
    if [[ $room == oldlanxiu || $room == puying ]]; then scene+=(-JinCiOldLanxiu); fi
    if [[ $room == oldpuying || $room == xili ]]; then scene+=(-JinCiOldPuying); fi
    if [[ $room == oldxili || $room == yuyuan ]]; then scene+=(-JinCiOldXili); fi
    if [[ $room == oldyuyuan ]]; then scene+=(-JinCiOldYuyuan); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == baigu || $room == oldbaigu ]]; then
    scene+=(-JinCiOldYingling -JinCiQuantingBench -JinCiShuyingBench)
    if [[ $room == oldbaigu ]]; then scene+=(-JinCiOldBaigu); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == cuiyu || $room == oldcuiyu || $room == shuying || $room == oldshuying ]]; then
    scene+=(-JinCiOldYuancui -JinCiQuantingBench -JinCiShuyingBench)
    if [[ $room != cuiyu ]]; then scene+=(-JinCiOldCuiyu); fi
    if [[ $room == oldshuying ]]; then scene+=(-JinCiOldShuying); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == jianbo || $room == oldjianbo || $room == qiye || $room == oldqiye || $room == qinglu || $room == oldqinglu || $room == taigen || $room == oldtaigen || $room == suhen || $room == oldsuhen || $room == qingjie || $room == hanfang || $room == linting || $room == baiyin || $room == springs || $room == oldsprings ]]; then
    scene+=(-JinCiQuantingBench)
    if [[ $room == jianbo || $room == oldjianbo ]]; then scene+=(-JinCiOldLianjing -JinCiJianboBench); fi
    if [[ $room == qiye || $room == oldjianbo ]]; then scene+=(-JinCiOldJianbo); fi
    if [[ $room == qiye || $room == oldqiye || $room == qinglu || $room == oldqinglu ]]; then scene+=(-JinCiQingluBench); fi
    if [[ $room == qinglu || $room == oldqiye ]]; then scene+=(-JinCiOldQiye); fi
    if [[ $room == taigen || $room == oldqinglu ]]; then scene+=(-JinCiOldQinglu); fi
    if [[ $room == taigen || $room == oldtaigen ]]; then scene+=(-JinCiTaigenBench); fi
    if [[ $room == suhen || $room == oldtaigen ]]; then scene+=(-JinCiOldTaigen); fi
    if [[ $room == suhen || $room == oldsuhen ]]; then scene+=(-JinCiChannelBench); fi
    if [[ $room == qingjie || $room == oldsuhen ]]; then scene+=(-JinCiOldSuhen); fi
    if [[ $room == hanfang ]]; then scene+=(-JinCiOldQingjie); fi
    if [[ $room == linting ]]; then scene+=(-JinCiOldHanfang); fi
    if [[ $room == baiyin ]]; then scene+=(-JinCiOldLinting); fi
    if [[ $room == springs ]]; then scene+=(-JinCiOldBaiyin); fi
    if [[ $room == oldsprings ]]; then scene+=(-JinCiOldQuanting); fi
    expected='JC_BENCH point=springs input=0 save=0'
elif [[ $room == crowns || $room == oldcrowns ]]; then
    scene+=(-JinCiBaixiBench)
    expected='JC_BENCH point=crowns input=0 save=0'
elif [[ $room == dilu || $room == olddilu ]]; then
    scene+=(-JinCiDiluBench)
    if [[ $room == olddilu ]]; then scene+=(-JinCiOldDilu); fi
    expected='JC_BENCH point=dew input=0 save=0'
elif [[ $room == margin || $room == oldmargin ]]; then
    scene+=(-JinCiTaitingBench -JinCiOldHanfang)
    if [[ $room == oldmargin ]]; then scene+=(-JinCiOldTaiting); fi
    expected='JC_BENCH point=margin input=0 save=0'
elif [[ $room == oldtaiting ]]; then
    scene+=(-JinCiOldTaiting)
elif [[ $room == oldchengting ]]; then
    scene+=(-JinCiOldChengting)
elif [[ $room == oldyihe ]]; then
    scene+=(-JinCiOldYihe)
elif [[ $room == oldqingbo ]]; then
    scene+=(-JinCiOldQingbo -JinCiOldQuanting)
elif [[ $room == oldtingying ]]; then
    scene+=(-JinCiOldTingying)
elif [[ $room == oldyanqing ]]; then
    scene+=(-JinCiOldYanqing)
elif [[ $room == oldzhaolin ]]; then
    scene+=(-JinCiOldZhaolin)
elif [[ $room == oldqingheng ]]; then
    scene+=(-JinCiOldQingheng)
elif [[ $room == oldlingxiao ]]; then
    scene+=(-JinCiOldLingxiao)
elif [[ $room == oldhuaijin ]]; then
    scene+=(-JinCiOldHuaijin)
elif [[ $room == oldlangyu ]]; then
    scene+=(-JinCiOldLangyu)
elif [[ $room == oldjiyue ]]; then
    scene+=(-JinCiOldJiyue)
elif [[ $room == oldheng ]]; then
    scene+=(-JinCiOldHeng)
elif [[ $room == oldlan ]]; then
    scene+=(-JinCiOldLan)
elif [[ $room == oldyun ]]; then
    scene+=(-JinCiOldYun)
elif [[ $room == theatre || $room == oldtheatre || $room == well || $room == oldwell || $room == gallery || $room == oldlangying || $room == oldqiansi || $room == oldloft || $room == oldnuo ]]; then
    scene+=(-JinCiNuoBench)
    if [[ $room == oldlangying ]]; then scene+=(-JinCiOldLangying); fi
    if [[ $room == oldqiansi ]]; then scene+=(-JinCiOldQiansi); fi
    # Keep Qiansi and the carved shaft for both sides of the loft comparison.
    # Earlier comparisons use the original gallery on both sides.
    if [[ $room != gallery && $room != oldlangying && $room != oldqiansi ]]; then scene+=(-JinCiOldLoft); fi
    if [[ $room == oldwell || $room == well ]]; then
        scene+=(-JinCiWellBench)
    fi
    if [[ $room == theatre || $room == oldtheatre || $room == oldwell ]]; then
        scene+=(-JinCiOldWell)
    fi
    if [[ $room != gallery && $room != oldlangying && $room != oldqiansi && $room != oldloft ]]; then scene+=(-JinCiOldNuo); fi
    if [[ $room == oldtheatre ]]; then
        scene+=(-JinCiOldTheatre)
    fi
    expected='JC_BENCH point=rafters ready=1 input=0 save=0'
elif [[ $room == sanctuary || $room == oldqiguang || $room == oldxuanbo || $room == oldzhaoying || $room == oldlotus || $room == oldaltar || $room == oldregalia ]]; then
    scene=(-JinCiSanctum -JinCiMask=2)
    if [[ $room == oldqiguang || $room == oldxuanbo ]]; then scene+=(-JinCiOldQiguang); fi
    if [[ $room == oldxuanbo || $room == oldzhaoying ]]; then scene+=(-JinCiOldXuanbo); fi
    if [[ $room == oldzhaoying || $room == oldlotus ]]; then scene+=(-JinCiOldZhaoying); fi

    # oldaltar keeps the 1.27 figure. oldregalia also restores the earlier figure.
    if [[ $room == oldaltar || $room == oldregalia ]]; then scene+=(-JinCiOldAltar); fi
    if [[ $room == oldlotus || $room == oldaltar ]]; then scene+=(-JinCiOldLotus); fi
    if [[ $room == oldregalia ]]; then scene+=(-JinCiOldRegalia); fi
    expected='JC_BENCH point=sanctuary phase=2 water=60 side=110 input=0 save=0'
elif [[ $room == oldcourt || $room == columns || $room == oldcolumns ]]; then
    if [[ $room != columns ]]; then
        scene+=(-JinCiOldColumns)
    fi
    if [[ $room != oldcourt ]]; then
        scene+=(-JinCiColumnsBench)
        expected='JC_BENCH point=portico input=0 save=0'
    fi
elif [[ $room == cistern || $room == oldchenyuan || $room == oldhanguang || $room == olddeep || $room == oldabyss || $room == oldmire || $room == oldtarn ]]; then
    scene+=(-JinCiCisternBench)
    if [[ $room == oldmire ]]; then
        scene+=(-JinCiOldMire)
    elif [[ $room == oldchenyuan ]]; then
        scene+=(-JinCiOldChenyuan)
    elif [[ $room == oldhanguang ]]; then
        scene+=(-JinCiOldHanguang)
    elif [[ $room == olddeep ]]; then
        scene+=(-JinCiOldDeep)
    elif [[ $room == oldabyss ]]; then
        scene+=(-JinCiOldAbyss)
    elif [[ $room == oldtarn ]]; then
        scene+=(-JinCiOldTarn)
    fi
    expected='JC_BENCH point=cistern depth=3 water=110 input=0 save=0'
elif [[ $room == cypress || $room == oldtree ]]; then
    scene=(-JinCiCourt -JinCiCypressBench)
    crown=1
    if [[ $room == oldtree ]]; then
        crown=0
        scene+=(-JinCiOldCypress)
    fi
    expected="JC_BENCH point=cypress crown=$crown input=0 save=0"
fi
# Optional paired diagnostic. Keep offscreen captures separate from windowed runs.
if [[ ${JINCI_BENCH_OFFSCREEN:-0} == 1 ]]; then scene+=(-RenderOffscreen); fi
# GPU timestamps add overhead. Report these runs separately from frame-only captures.
if [[ ${JINCI_BENCH_GPU:-0} == 1 ]]; then scene+=(-csvGpuStats); fi
echo "Capturing 520 frames at 1920x1080. Log: $log"
"$ED" "$P" /Game/Maps/L_JinCi_Detail -game "${scene[@]}" -JinCiBench -windowed -ResX=1920 -ResY=1080 \
    -novsync "-ExecCmds=t.MaxFPS 0" -nosound -unattended -NoSplash -NoLiveCoding \
    -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8609 \
    -csvCaptureFrames=520 -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1

if ! grep -q "$expected" "$log" ||
   ! grep -q 'LogExit: Exiting.' "$log" || grep -Eq 'JC_FAIL|: Error:|Fatal error:' "$log"; then
    echo "Fixed-view benchmark did not complete. See $log" >&2
    exit 1
fi

# A frame sample with missing plants or a different sun/shadow preset
# cannot be compared with the documented court measurements.
python3 -B - "$log" "$room" <<'PYTHON'
from pathlib import Path
import sys
from Tools.check_playtest import inspect_altar, inspect_garden, inspect_hero, inspect_loft, inspect_newt, inspect_springs, inspect_tarn

log = Path(sys.argv[1])
text = log.read_text(errors="replace")
if sys.argv[2]=="court":
    import os
    from Tools.check_playtest import inspect_cenglu, inspect_qingdai
    guide=os.getenv("JINCI_OLD_QINGDAI")!="1"
    inspect_qingdai(log.stem,text,enabled=guide)
    inspect_cenglu(log.stem,text,enabled=guide and os.getenv("JINCI_OLD_CENGLU")!="1")
stairs=sys.argv[2] in ("jiebai","oldjiebai")
rushes=stairs or sys.argv[2] in ("pusui","oldpusui","suibo","oldsuibo","yeying","oldyeying")
seeded=rushes and sys.argv[2]!="oldpusui"
if rushes or sys.argv[2] in ("puji","oldpuji","lianmai","oldlianmai","anpu","oldanpu","anpucrown","jianye","xingshao","oldxingshao"):
    from Tools.check_playtest import inspect_tingwa, inspect_chengyan, inspect_range, inspect_xingying
    if stairs:
        assert ("JC_ART_CAMERA eye=X=-16210.000 Y=5490.000 Z=3790.000 "
                "target=X=-15035.000 Y=6760.000 Z=4130.000 fov=60.0") in text
    elif rushes or sys.argv[2] in ("puji","oldpuji","lianmai","oldlianmai","anpu","oldanpu"):
        assert ("JC_ART_CAMERA eye=X=-13692.000 Y=4540.000 Z=3660.000 "
                "target=X=-13855.000 Y=4697.000 Z=3623.000 fov=57.0") in text
    else:
        assert ("JC_ART_CAMERA eye=X=-15759.000 Y=5510.000 Z=3841.000 "
                "target=X=-15058.000 Y=4740.000 Z=4047.000 fov=60.0") in text
    assert "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
    fringe=rushes or sys.argv[2] in ("anpu","anpucrown","jianye","puji","oldpuji","lianmai","oldlianmai")
    if rushes or sys.argv[2] in ("jianye","puji","oldpuji","lianmai","oldlianmai"):
        assert 'JC_JIANYE active=1 beds=10' in text
    else:
        assert 'JC_JIANYE active=1' not in text
    ginkgo=sys.argv[2]!="oldxingshao"
    pads=rushes or sys.argv[2] in ("lianmai","puji","oldpuji")
    if rushes:
        from Tools.check_playtest import inspect_grass
        inspect_grass(log.stem,text,puying=True,yeju=True,rongtai=True,pusui=seeded)
    inspect_garden(log.stem,text,("walk",),rongtai=True,xingshao=ginkgo,anpu=fringe,lianmai=pads,
                   puji=rushes or sys.argv[2]=='puji',pusui=seeded,jiebai=sys.argv[2]=="jiebai")
    inspect_springs(log.stem,text,edition="Qiuying")
    inspect_chengyan(log.stem,text)
    inspect_range(log.stem,text)
    inspect_tingwa(log.stem,text,tongqin=True)
    inspect_xingying(log.stem,text,enabled=ginkgo,anpu=fringe,lianmai=pads,
                     suibo=sys.argv[2] in ("suibo","oldyeying"),yeying=stairs or sys.argv[2]=="yeying")
elif sys.argv[2] in ("tingwa","oldtingwa"):
    from Tools.check_playtest import inspect_tingwa, inspect_chengyan, inspect_range
    assert ("JC_ART_CAMERA eye=X=-16308.000 Y=5600.000 Z=3784.000 "
            "target=X=-16100.000 Y=5900.000 Z=3604.000 fov=58.0") in text
    assert "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
    inspect_garden(log.stem,text,("walk",),yeju=True,baishao=True,rongtai=True)
    inspect_springs(log.stem,text,edition="Qiuying")
    inspect_chengyan(log.stem,text)
    inspect_range(log.stem,text)
    inspect_tingwa(log.stem,text,enabled=sys.argv[2]=="tingwa")
elif sys.argv[2] in ("rongtai","oldrongtai"):
    from Tools.check_playtest import inspect_quanyi, inspect_chengyan, inspect_range, inspect_grass
    assert ("JC_ART_CAMERA eye=X=-15303.000 Y=-4910.000 Z=3662.000 "
            "target=X=-15058.000 Y=-4740.000 Z=3624.000 fov=55.0") in text
    assert "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
    moss=sys.argv[2]=="rongtai"
    inspect_garden(log.stem,text,("walk",),yeju=True,baishao=True,rongtai=moss)
    inspect_grass(log.stem,text,puying=True,yeju=True,rongtai=moss)
    inspect_springs(log.stem,text,edition="Qiuying")
    inspect_quanyi(log.stem,text)
    inspect_chengyan(log.stem,text)
    inspect_range(log.stem,text)
elif sys.argv[2] in ("baishao","oldbaishao"):
    from Tools.check_playtest import inspect_quanyi, inspect_chengyan, inspect_range
    assert ("JC_ART_CAMERA eye=X=-15800.000 Y=-5310.000 Z=3790.000 "
            "target=X=-15058.000 Y=-4740.000 Z=3840.000 fov=60.0") in text
    assert "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
    inspect_garden(log.stem,text,("walk",),yeju=True,baishao=sys.argv[2]=="baishao")
    inspect_springs(log.stem,text,edition="Qiuying")
    inspect_quanyi(log.stem,text)
    inspect_chengyan(log.stem,text)
    inspect_range(log.stem,text)
elif sys.argv[2] in ("quanyi","oldquanyi","chengyan","oldchengyan"):
    from Tools.check_playtest import inspect_quanyi, inspect_chengyan, inspect_range
    assert ("JC_ART_CAMERA eye=X=-15420.000 Y=-5870.000 Z=3802.000 "
            "target=X=-12500.000 Y=-7300.000 Z=3660.000 fov=68.0") in text
    assert "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
    inspect_springs(log.stem,text,edition="Qiuying")
    inspect_quanyi(log.stem,text,enabled=sys.argv[2]!="oldquanyi")
    inspect_chengyan(log.stem,text,enabled=sys.argv[2]=="chengyan")
    inspect_range(log.stem,text)
elif sys.argv[2] in ("quandeng","oldquandeng","yeju","oldyeju","liangquan","oldliangquan","qiuying","oldqiuying","qiuzhi","oldqiuzhi","yanbo","oldyanbo","yunbo","oldyunbo","lanxiu","oldlanxiu","puying","oldpuying","xili","oldxili","yuyuan","oldyuyuan"):
    from Tools.check_playtest import inspect_apron, inspect_paving, inspect_roofs, inspect_walls
    if sys.argv[2] in ("quandeng","oldquandeng"):
        from Tools.check_playtest import inspect_lamps
        assert ("JC_ART_CAMERA eye=X=-30122.000 Y=-328.000 Z=3743.000 "
                "target=X=-30300.000 Y=-603.000 Z=3678.000 fov=53.0") in text
        inspect_lamps(log.stem, text, legacy=sys.argv[2]=="oldquandeng")
    elif sys.argv[2] in ("yeju","oldyeju"):
        assert ("JC_ART_CAMERA eye=X=-29531.000 Y=-748.000 Z=3716.000 "
                "target=X=-29498.000 Y=-786.000 Z=3658.000 fov=39.0") in text
    elif sys.argv[2] in ("liangquan","oldliangquan"):
        assert ("JC_ART_CAMERA eye=X=-16105.000 Y=-5510.000 Z=4030.000 "
                "target=X=-16100.000 Y=-5934.000 Z=3785.000 fov=51.0") in text
        active = sys.argv[2]=="liangquan"
        assert ("JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater" in text) == active
        assert ("JC_LIANGQUAN_STOP large=2 small=3" in text) == active
    elif sys.argv[2] in ("qiuying","oldqiuying"):
        assert ("JC_ART_CAMERA eye=X=-12390.000 Y=4290.000 Z=3777.000 "
                "target=X=-15058.000 Y=4740.000 Z=3150.000 fov=47.0") in text
    elif sys.argv[2] in ("qiuzhi","oldqiuzhi"):
        assert ("JC_ART_CAMERA eye=X=-15759.000 Y=5510.000 Z=3841.000 "
                "target=X=-15058.000 Y=4740.000 Z=4047.000 fov=60.0") in text
    else:
        assert ("JC_ART_CAMERA eye=X=-15420.000 Y=-5870.000 Z=3802.000 "
                "target=X=-12500.000 Y=-7300.000 Z=3660.000 fov=68.0") in text
    assert "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
    assert "JC_LIANJING trim=1" in text and "JC_LIANJING trim=0" not in text
    assert "JC_YUANCUI enabled=1" in text and "JC_YUANCUI enabled=0" not in text
    from Tools.check_playtest import inspect_grass, inspect_range
    inspect_range(log.stem, text, active=sys.argv[2] in ("quandeng","oldquandeng","yeju","oldyeju","liangquan","oldliangquan","qiuying","oldqiuying","qiuzhi","oldqiuzhi","yanbo","oldyanbo","yunbo","oldyunbo","lanxiu"))
    reeds = sys.argv[2] in ("quandeng","oldquandeng","yeju","oldyeju","liangquan","oldliangquan","qiuying","oldqiuying","qiuzhi","oldqiuzhi","yanbo","oldyanbo","yunbo","oldyunbo","lanxiu","oldlanxiu","puying")
    inspect_garden(log.stem, text, ("walk",), puying=reeds, yeju=sys.argv[2] in ("quandeng","oldquandeng","yeju"), qiuzhi=sys.argv[2] in ("quandeng","oldquandeng","yeju","oldyeju","liangquan","oldliangquan","qiuying","oldqiuying","qiuzhi"))
    inspect_grass(log.stem, text, puying=reeds, yeju=sys.argv[2] in ("quandeng","oldquandeng","yeju"))
    edition = "Xili" if reeds or sys.argv[2] in ("oldpuying","xili") else "Baigu"
    if sys.argv[2] in ("oldyanbo","yunbo"):
        edition = "Yunbo"
    elif sys.argv[2] in ("quandeng","oldquandeng","yeju","oldyeju","liangquan","oldliangquan","qiuying"):
        edition = "Qiuying"
    elif sys.argv[2] in ("oldqiuying","qiuzhi","oldqiuzhi","yanbo"):
        edition = "Yanbo"
    inspect_springs(log.stem, text, edition=edition)
    inspect_apron(log.stem, text)
    inspect_paving(log.stem, text)
    inspect_roofs(log.stem, text)
    inspect_walls(log.stem, text, legacy=sys.argv[2]=="oldyuyuan")
elif sys.argv[2] in ("baigu","oldbaigu","cuiyu","oldcuiyu","shuying","oldshuying"):
    from Tools.check_playtest import inspect_apron
    assert ("JC_ART_CAMERA eye=X=-15322.000 Y=-4976.000 Z=3788.000 "
            "target=X=-15058.000 Y=-4740.000 Z=3810.000 fov=43.0") in text
    assert "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
    assert "JC_LIANJING trim=1" in text and "JC_LIANJING trim=0" not in text
    inspect_garden(log.stem, text, ("walk",), old_boughs=sys.argv[2]=="oldshuying",
                   old_fans=sys.argv[2] in ("shuying","oldcuiyu"), old_bark=sys.argv[2]!="baigu")
    if sys.argv[2] in ("baigu","oldbaigu"):
        assert "JC_YUANCUI enabled=1" in text and "JC_YUANCUI enabled=0" not in text
    inspect_springs(log.stem, text, edition="Baigu" if sys.argv[2]=="baigu" else "Hanfang")
    inspect_apron(log.stem, text, legacy=True)
elif sys.argv[2] in ("jianbo","oldjianbo","qiye","oldqiye","qinglu","oldqinglu","taigen","oldtaigen","suhen","oldsuhen","qingjie","hanfang","linting","baiyin","springs","oldsprings"):
    camera = ("JC_ART_CAMERA eye=X=-15420.000 Y=-5870.000 Z=3802.000 "
              "target=X=-12500.000 Y=-7300.000 Z=3660.000 fov=68.0")
    if sys.argv[2] in ("suhen","oldsuhen"):
        from Tools.check_playtest import inspect_channels, inspect_paving
        camera = ("JC_ART_CAMERA eye=X=-28048.000 Y=-166.000 Z=3728.000 "
                  "target=X=-27900.000 Y=-63.000 Z=3594.000 fov=58.0")
        inspect_paving(log.stem, text)
        if sys.argv[2]=="suhen":
            inspect_channels(log.stem,text)
        else:
            assert "JC_SUHEN channels=" not in text
    if sys.argv[2] in ("taigen","oldtaigen"):
        from Tools.check_playtest import inspect_channels, inspect_paving, inspect_roots
        camera = ("JC_ART_CAMERA eye=X=-29090.000 Y=-1410.000 Z=3732.000 "
                  "target=X=-28804.000 Y=-1669.000 Z=3635.000 fov=62.0")
        inspect_paving(log.stem, text)
        inspect_channels(log.stem,text)
        if sys.argv[2]=="taigen":
            inspect_roots(log.stem,text,old_litter=True)
        else:
            assert "JC_TAIGEN trees=" not in text
    if sys.argv[2] in ("jianbo","oldjianbo","qiye","oldqiye","qinglu","oldqinglu"):
        from Tools.check_playtest import inspect_channels, inspect_grass, inspect_paving, inspect_roots
        camera = ("JC_ART_CAMERA eye=X=-29041.000 Y=-1514.000 Z=3679.000 "
                  "target=X=-28942.000 Y=-1624.000 Z=3614.000 fov=58.0")
        inspect_paving(log.stem, text)
        inspect_channels(log.stem, text)
        inspect_roots(log.stem, text, old_litter=sys.argv[2] not in ("jianbo","oldjianbo","qiye"))
        if sys.argv[2]!="oldqinglu":
            inspect_grass(log.stem, text, old_litter=sys.argv[2] not in ("jianbo","oldjianbo","qiye"))
        else:
            assert "JC_QINGLU " not in text
    if sys.argv[2] in ("jianbo","oldjianbo"):
        camera = ("JC_ART_CAMERA eye=X=-20125.000 Y=-244.000 Z=3710.000 "
                  "target=X=-19785.000 Y=15.000 Z=3613.000 fov=65.0")
        if sys.argv[2]=="jianbo":
            from Tools.check_playtest import inspect_apron
            inspect_apron(log.stem, text, legacy=True)
        else:
            assert "JC_JIANBO " not in text
    if camera not in text or "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" not in text:
        raise SystemExit(f"{log}: unexpected garden camera or light")
    assert ("JC_QINGJIE strips=10 slabs=1834 triangles=73360" in text)==(sys.argv[2] in ("jianbo","oldjianbo","qiye","oldqiye","qinglu","oldqinglu","taigen","oldtaigen","suhen","oldsuhen","qingjie"))
    inspect_garden(log.stem, text, ("walk",), old_boughs=True, old_litter=sys.argv[2] not in ("jianbo","oldjianbo","qiye"),
                   old_grass=sys.argv[2] not in ("jianbo","oldjianbo","qiye","oldqiye","qinglu"),
                   old_roots=sys.argv[2] not in ("jianbo","oldjianbo","qiye","oldqiye","taigen","qinglu","oldqinglu"), old_shrubs=sys.argv[2] not in ("jianbo","oldjianbo","qiye","oldqiye","qinglu","oldqinglu","taigen","oldtaigen","suhen","oldsuhen","qingjie","hanfang"))
    inspect_springs(log.stem, text, edition={"jianbo":"Hanfang", "oldjianbo":"Hanfang", "qiye":"Hanfang", "oldqiye":"Hanfang", "qinglu":"Hanfang", "oldqinglu":"Hanfang", "taigen":"Hanfang", "oldtaigen":"Hanfang", "suhen":"Hanfang", "oldsuhen":"Hanfang", "qingjie":"Hanfang", "hanfang":"Hanfang", "linting":"Linting", "baiyin":"Baiyin", "springs":"Quanting", "oldsprings":"Qingbo"}[sys.argv[2]])
elif sys.argv[2] in ("sanctuary","oldqiguang","oldxuanbo","oldzhaoying","oldlotus","oldaltar","oldregalia"):
    inspect_altar(log.stem, text, old_altar=sys.argv[2] in ("oldaltar","oldregalia"),
                  old_qiguang=sys.argv[2] in ("oldqiguang","oldxuanbo"),
                  old_xuanbo=sys.argv[2] in ("oldxuanbo","oldzhaoying"),
                  old_zhaoying=sys.argv[2] in ("oldzhaoying","oldlotus"),
                  old_regalia=sys.argv[2]=="oldregalia", old_lotus=sys.argv[2] in ("oldlotus","oldaltar"))
    camera = ("JC_ART_CAMERA eye=X=14158.000 Y=391.000 Z=7187.000 "
              "target=X=15000.000 Y=0.000 Z=7282.000 fov=55.0")
    strike = "JC_REGALIA_STRIKE t=2.000 z=1088.00 bow=2.30"
    if text.count("JC_ART_CAMERA eye=") != 1 or camera not in text or strike not in text:
        raise SystemExit(f"{log}: unexpected sanctuary camera or strike time")
elif sys.argv[2] in ("theatre","oldtheatre","well","oldwell","gallery","oldlangying","oldqiansi","oldloft","oldnuo"):
    room=sys.argv[2]
    model={"oldtheatre":"Theatre","gallery":"Xianyin","oldlangying":"Xianyin","oldqiansi":"Qiansi","oldloft":"Qiansi"}.get(room,"Nuo")
    link="Muling" if model=="Theatre" else model
    tag="NUO" if model=="Theatre" else model.upper()
    puppet=f"JC_{tag} body=SM_{model}Body mask=SM_{model}Mask link=SM_{link}Link votive=SM_{model}Votive"
    inspect_loft(log.stem, text, old_loft=room not in ("gallery","oldlangying","oldqiansi"),
                 old_well=room in ("theatre","oldtheatre","oldwell"), old_deck=room!="gallery", puppet=puppet)
    camera=("X=2250.000 Y=3630.000 Z=4720.000" if room in ("well","oldwell")
            else "X=1860.000 Y=3840.000 Z=4620.000")
    if "JC_LIGHT region=loft" not in text or f"JC_ART_CAMERA eye={camera}" not in text:
        raise SystemExit(f"{log}: expected {model} and fixed loft camera")
elif sys.argv[2] in ("cistern","oldchenyuan","oldhanguang","olddeep","oldabyss","oldmire","oldtarn"):
    new=sys.argv[2]!="oldmire"
    model=dict(cistern="SK_Futan",oldchenyuan="SK_Chenyuan",oldhanguang="SK_Chenyuan",olddeep="SK_Deep",oldtarn="SK_Deep",oldabyss="SK_Abyss",oldmire="SK_Mire")[sys.argv[2]]
    if new:
        inspect_newt(log.stem, text, model)
    water = dict(cistern="M_HanguangWater",oldchenyuan="M_HanguangWater",oldhanguang="M_TarnWater",olddeep="M_TarnWater",oldmire="M_MireWater").get(sys.argv[2], "M_AbyssWater")
    inspect_tarn(log.stem, text, water=water)
    if not all(marker in text for marker in (f"JC_MIRE mesh={model} bones=25 limbs=4 collision=0",
                                            "JC_ART_CAMERA eye=X=352.000 Y=-4712.000 Z=-3657.000")):
        raise SystemExit(f"{log}: expected swimming model and fixed pool camera")
    if ("JC_LIGHT region=cistern" in text)!=new:
        raise SystemExit(f"{log}: unexpected pool lighting")
else:
    if sys.argv[2] in ("oldyun","oldlan","oldheng","oldjiyue","oldlangyu","oldhuaijin","oldlingxiao","oldqingheng","oldzhaolin","oldyanqing","oldtingying","oldqingbo","court"):
        hero=dict(oldyun="Yun",oldlan="Lan",oldheng="Heng",oldjiyue="Jiyue",oldlangyu="Langyu",oldhuaijin="Huaijin",oldlingxiao="Lingxiao",oldqingheng="Qingheng",oldzhaolin="Zhaolin",oldyanqing="Yanqing",oldtingying="Mingche",oldqingbo="Mingche",court="Mingche")[sys.argv[2]]
        inspect_hero(log.stem, text, hero)
        if "JC_HERON morphs=2 bones=21 collision=0" not in text:
            raise SystemExit(f"{log}: expected expressive hero {hero}")
    mode=sys.argv[2]
    if mode in ("crowns","oldcrowns"):
        from Tools.check_playtest import inspect_grove, inspect_bank, inspect_court_shadows
        inspect_grove(log.stem,text,legacy=mode=="oldcrowns")
        inspect_bank(text)
        inspect_court_shadows(log.stem,text)
        if "JC_ART_CAMERA eye=X=2250.000 Y=-1580.000 Z=1860.000 target=X=3870.000 Y=-2530.000 Z=1770.000 fov=66.0" not in text:
            raise SystemExit(f"{log}: incorrect canopy view")
    if mode in ("suijing","oldsuijing","zesui","oldzesui"):
        mode="gongji"
    if mode in ("gongji","oldgongji"):
        from Tools.check_playtest import inspect_gongji
        inspect_gongji(log.stem,text,enabled=mode=="gongji")
        mode="shoulan"
    if mode in ("shoulan","lianbo","oldlianbo"):
        from Tools.check_playtest import inspect_lianbo
        inspect_lianbo(log.stem,text,enabled=mode!="oldlianbo",deferred=mode=="shoulan")
        mode="chulan"
    if mode in ("chulan","oldchulan"):
        from Tools.check_playtest import inspect_chulan
        inspect_chulan(log.stem,text,enabled=mode=="chulan")
        mode="shixi"
    if mode in ("shixi","oldshixi"):
        from Tools.check_playtest import inspect_shixi
        inspect_shixi(log.stem,text,enabled=mode=="shixi")
        mode="yingui"
    if mode in ("yingui","oldyingui"):
        from Tools.check_playtest import inspect_yingui
        inspect_yingui(log.stem,text,enabled=mode=="yingui")
        mode="tingpu"
    if mode in ("tingpu","oldtingpu","baijie","oldbaijie","zemai","oldzemai"):
        from Tools.check_playtest import inspect_baijie, inspect_tingpu
        inspect_tingpu(log.stem,text,enabled=mode=="tingpu",flowers=sys.argv[2] in ("zesui","oldsuijing"),
                       ranges=sys.argv[2]=="suijing")
        inspect_baijie(log.stem,text,enabled=mode in ("baijie","tingpu","oldtingpu"))
        from Tools.check_playtest import inspect_zemai, inspect_yurun, inspect_zhijin, inspect_stairs
        inspect_zemai(log.stem,text,enabled=mode!="oldzemai")
        inspect_yurun(log.stem,text)
        inspect_zhijin(log.stem,text,hud=[])
        inspect_stairs(log.stem,text)
        camera=("X=1900.000 Y=-2130.000 Z=-490.000 target=X=1440.000 Y=-1570.000 Z=-558.000 fov=67.0"
                if mode in ("baijie","oldbaijie") else
                "X=980.000 Y=-1050.000 Z=-569.000 target=X=52.000 Y=15.000 Z=-672.000 fov=72.0")
        if mode in ("tingpu","oldtingpu"):
            camera="X=1970.000 Y=-1830.000 Z=-604.000 target=X=1700.000 Y=-1470.000 Z=-669.000 fov=64.0"
        if sys.argv[2] in ("yingui","oldyingui"):
            camera="X=1900.000 Y=1560.000 Z=-433.000 target=X=1380.000 Y=2190.000 Z=-537.000 fov=67.0"
        if sys.argv[2] in ("shixi","oldshixi"):
            camera="X=1190.000 Y=2675.000 Z=-591.000 target=X=1535.000 Y=2920.000 Z=-667.000 fov=65.0"
        if sys.argv[2] in ("chulan","oldchulan"):
            camera="X=1880.000 Y=1840.000 Z=-91.000 target=X=1450.000 Y=2225.000 Z=-315.000 fov=64.0"
        if sys.argv[2] in ("shoulan","lianbo","oldlianbo"):
            camera="X=2060.000 Y=1680.000 Z=-390.000 target=X=1660.000 Y=2130.000 Z=-640.000 fov=61.0"
        if sys.argv[2] in ("gongji","oldgongji"):
            camera="X=2150.000 Y=-1568.000 Z=-625.000 target=X=1670.000 Y=-1480.000 Z=-654.000 fov=59.0"
        if sys.argv[2] in ("suijing","oldsuijing","zesui","oldzesui"):
            camera="X=1925.000 Y=-1792.000 Z=-650.000 target=X=1713.000 Y=-1582.000 Z=-671.000 fov=60.0"
        if "JC_ART_CAMERA eye="+camera not in text:
            raise SystemExit(f"{log}: incorrect bed camera")
    if mode in ("yurun","oldyurun"):
        from Tools.check_playtest import inspect_yurun
        inspect_yurun(log.stem,text,enabled=mode=="yurun")
        mode="zhijin"
    if mode in ("zhijin","oldzhijin"):
        from Tools.check_playtest import inspect_zhijin, inspect_fenting, inspect_yindeng, inspect_fengsui
        from Tools.check_playtest import inspect_court_shadows, inspect_grove, inspect_bank, inspect_stairs
        changed=mode=="zhijin"
        inspect_zhijin(log.stem,text,enabled=changed,hud=[0] if changed else [])
        inspect_fenting(log.stem,text)
        inspect_yindeng(log.stem,text)
        inspect_fengsui(log.stem,text)
        inspect_court_shadows(log.stem,text)
        inspect_grove(log.stem,text)
        inspect_bank(text,huitan=True)
        inspect_stairs(log.stem,text)
    if mode in ("court","oldfenting"):
        from Tools.check_playtest import inspect_fenting
        inspect_fenting(log.stem,text,enabled=mode=="court",zhiya=sys.argv[2]=="court")
        mode="court"
    if mode in ("court","oldyindengcourt"):
        from Tools.check_playtest import inspect_yindeng
        inspect_yindeng(log.stem,text,enabled=mode=="court")
        mode="court"
    if mode in ("yindeng","fentingdescent"):
        from Tools.check_playtest import inspect_fenting
        inspect_fenting(log.stem,text,enabled=mode=="fentingdescent")
        mode="yindeng"
    if mode in ("yindeng","oldyindeng"):
        from Tools.check_playtest import inspect_yindeng, inspect_fengsui, inspect_court_shadows, inspect_grove, inspect_bank, inspect_stairs
        inspect_yindeng(log.stem,text,enabled=mode=="yindeng")
        inspect_fengsui(log.stem,text)
        inspect_court_shadows(log.stem,text)
        inspect_grove(log.stem,text)
        inspect_bank(text,huitan=True)
        inspect_stairs(log.stem,text)
        if "JC_ART_CAMERA eye=X=143.000 Y=-2090.000 Z=-174.000 target=X=-48.000 Y=-2910.000 Z=-512.000 fov=67.0" not in text:
            raise SystemExit(f"{log}: incorrect descent camera")
    if mode=="oldtaijing":
        mode="court"
    if mode in ("court","oldfengsui"):
        from Tools.check_playtest import inspect_fengsui
        inspect_fengsui(log.stem,text,enabled=mode=="court")
        mode="court"
    if mode in ("court","steps","oldyuanjie"):
        states=[line.partition("JC_YUANJIE ")[2] for line in text.splitlines() if "JC_YUANJIE " in line]
        if mode=="court" and states!=["far=1 material=M_YuanjieSteps wake=0"]:
            raise SystemExit(f"{log}: missing distant step switch {states}")
        if mode=="oldyuanjie" and states:
            raise SystemExit(f"{log}: unexpected step switch in control {states}")
        if mode=="steps" and states and not states[-1].startswith("far=0 material=MID_M_HuitanSteps_"):
            raise SystemExit(f"{log}: missing close stair material {states}")
    recessed=mode in ("court","steps","oldyuanjie")
    near=mode in ("steps","oldsteps")
    if near and ("JC_ART_CAMERA eye=X=-2600.000 Y=-307.000 Z=418.000 "
                 "target=X=-3070.000 Y=0.000 Z=100.000 fov=64.0") not in text:
        raise SystemExit(f"{log}: incorrect west stair camera")
    if mode in ("court","oldyuanjie","oldhuitan","steps","oldsteps","oldqianjie"):
        from Tools.check_playtest import inspect_bank, inspect_qianjie
        inspect_bank(text,huitan=recessed,split=sys.argv[2]=="court",xilan=sys.argv[2]=="court",chuiman=sys.argv[2]=="court",wangchi=sys.argv[2]=="court",qingwu=sys.argv[2]=="court",yingbo=sys.argv[2]=="court")
        inspect_qianjie(log.stem,text,enabled=mode in ("oldhuitan","oldsteps"))
        mode="court"
    if mode in ("court","oldtabo"):
        from Tools.check_playtest import inspect_stairs
        inspect_stairs(log.stem,text,enabled=mode=="court")
        mode="court"
    if mode in ("court","oldbaixi"):
        from Tools.check_playtest import inspect_grove
        inspect_grove(log.stem,text,legacy=mode=="oldbaixi")
        mode="court"
    if mode in ("court","oldxianjing"):
        from Tools.check_playtest import inspect_court_shadows
        inspect_court_shadows(log.stem,text,legacy=mode=="oldxianjing")
        mode="court"
    epochs=("court","dilu","olddilu","oldtaiting","margin","oldmargin","oldchengting")
    if mode in epochs+("oldqingbo","oldtingying","oldyanqing","oldyihe"):
        water={"court":"M_YingboPool" if sys.argv[2]=="court" else "M_HuitanPool" if recessed else "M_DiluWater","dilu":"M_DiluWater","oldtingying":"M_YuZhaoWater","oldqingbo":"M_TingyingWater",
               "oldyihe":"M_QingboWater","oldchengting":"M_YiheWater",
               "oldtaiting":"M_ChengtingWater","oldmargin":"M_ChengtingWater"}.get(mode,"M_TaitingWater")
        if mode in epochs+("oldyihe",):
            lilies="Tingying" if mode=="oldyihe" else "Yihe"
            bank="Taiting" if mode in ("court","margin","dilu","olddilu") else lilies
            mesh="SM_Chuiman0" if sys.argv[2]=="court" else f"SM_{bank}Bank"
            if f"JC_TINGYING bank={mesh} lilies=SM_{lilies}Lilies wet=1" not in text:
                raise SystemExit(f"{log}: expected {bank} bank and {lilies} lilies")
        if mode in epochs:
            lod="JC_CHENGTING bank=SM_ChengtingBank lilies=SM_ChengtingLilies shared_wet=1"
            if (lod in text)!=(mode!="oldchengting"):
                raise SystemExit(f"{log}: unexpected pond range")
            states=[line.partition("JC_CHENGTING_RANGE ")[2] for line in text.splitlines() if "JC_CHENGTING_RANGE " in line]
            if not near and mode in ("court","oldtaiting") and (not states or states[-1]!="bank=1 pads=1"):
                raise SystemExit(f"{log}: distant view has wrong ranges {states}")
            if mode in ("court","dilu","olddilu"):
                bead="JC_DILU mesh=SM_Dilu material=M_DiluBead collision=0"
                if (bead in text)!=(mode!="olddilu"):
                    raise SystemExit(f"{log}: unexpected dew mesh")
            if mode in ("dilu","olddilu"):
                pose="JC_ART_CAMERA eye=X=-2471.000 Y=-2708.000 Z=198.000 target=X=-2377.000 Y=-2622.000 Z=125.000 fov=54.0"
                if pose not in text or (states and states[-1]!="bank=0 pads=0"):
                    raise SystemExit(f"{log}: incorrect dew pose or ranges {states}")
            if mode in ("margin","oldmargin"):
                pose="JC_ART_CAMERA eye=X=-2370.000 Y=-2625.000 Z=213.500 target=X=-2046.000 Y=-2950.000 Z=171.000 fov=56.0"
                if pose not in text or (states and states[-1]!="bank=0 pads=0"):
                    raise SystemExit(f"{log}: incorrect margin pose or ranges {states}")
        if f"JC_YUZHAO meshes=5 water={water} leaves=12.00 scale=1.00" not in text:
            raise SystemExit(f"{log}: expected pond water {water}")
    columns="JC_CHILONG baseline original=1" if sys.argv[2] in ("oldcolumns","oldcourt") else "JC_CHILONG meshes=8 collision=0 original=0 preserved=1"
    if columns not in text:
        raise SystemExit(f"{log}: expected {columns}")
    if sys.argv[2] in ("oldcolumns","columns") and "JC_ART_CAMERA eye=X=2540.000 Y=-476.000 Z=341.000" not in text:
        raise SystemExit(f"{log}: unexpected column camera")
    inspect_garden(log.stem, text, ("court",), old_tree=sys.argv[2]=="oldtree", old_garden=sys.argv[2]=="oldqingbo",
                   taijing=sys.argv[2] in ("court","steps","yindeng","oldyindeng","oldyindengcourt","oldfenting","fentingdescent","zhijin","oldzhijin","yurun","oldyurun","zemai","oldzemai","baijie","oldbaijie","tingpu","oldtingpu","yingui","oldyingui","shixi","oldshixi","chulan","oldchulan","suijing","oldsuijing","zesui","oldzesui","gongji","oldgongji","shoulan","lianbo","oldlianbo"),
                   old_shrubs=mode in ("oldyihe","oldchengting","oldtaiting","margin","oldmargin"))
    if sys.argv[2] in ("oldtree","cypress") and "JC_ART_CAMERA eye=X=2890.000 Y=3490.000 Z=433.000" not in text:
        raise SystemExit(f"{log}: expected cypress camera")
    if "JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68" not in text:
        raise SystemExit(f"{log}: expected detailed courtyard sunlight and shadows")
PYTHON

# UE logs a relative engine path. Use only the basename of this run's capture.
profile=$(sed -nE 's|^.*Writing CSV to file : .*/CSV/(Profile[[:alnum:]_().-]*\.csv)[[:space:]]*$|\1|p' "$log")
source_csv="$HOME/Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling/CSV/$profile"
if [[ -z "$profile" || "$profile" == *$'\n'* || ! -s "$source_csv" || ! -f "$source_csv" ]]; then
    echo "Expected one completed CSV profile in $log. Check UE output." >&2
    exit 1
fi
cat "$source_csv" >"$csv"
python3 -B Tools/frame_report.py --fixed-view "$csv"
