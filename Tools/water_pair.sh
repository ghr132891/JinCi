#!/bin/bash
# Run a balanced in-process comparison on the detailed approach.
set -euo pipefail
set -C
cd "$(dirname "$0")/.."
[[ ${1:-} =~ ^[A-Za-z0-9][a-zA-Z0-9_-]{0,60}$ ]] || { echo 'Expected a new run name'; exit 2; }
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
out=Saved/Lianjing
view=(-JinCiQuantingBench -JinCiJianboBench)
case "${2:-water}" in
    yinlin|yinlin-frame) args=(-JinCiOldQingdai); view=(-JinCiYinlinPair); out=Saved/Yinlin ;;
    dongbai|dongbai-frame) args=(-JinCiOldYinlin -JinCiOldQingdai); view=(-JinCiDongbaiPair); out=Saved/Dongbai ;;
    qingwu|qingwu-frame) args=(-JinCiOldDongbai); view=(-JinCiQingwuPair); out=Saved/Qingwu ;;
    wangchi|wangchi-frame) args=(-JinCiOldQingwu); view=(-JinCiWangchiPair); out=Saved/Wangchi ;;
    chuiman|chuiman-frame) args=(-JinCiChuimanPair -JinCiOldWangchi); view=(-JinCiXilanPair); out=Saved/Chuiman ;;
    xilan|xilan-frame) args=(-JinCiOldChuiman); view=(-JinCiXilanPair); out=Saved/Xilan ;;
    yunbai|yunbai-frame) args=(-JinCiOldXilan); view=(-JinCiYunbaiPair); out=Saved/Yunbai ;;
    zhiya|zhiya-frame) args=(-JinCiXiyePair -JinCiZhiyaPair -JinCiOldYunbai); view=(-JinCiGenpanPair); out=Saved/Zhiya ;;
    xiye|xiye-frame) args=(-JinCiXiyePair -JinCiOldZhiya); view=(-JinCiGenpanPair); out=Saved/Xiye ;;
    genpan|genpan-frame) args=(-JinCiOldXiye); view=(-JinCiGenpanPair); out=Saved/Genpan ;;
    cezhi|cezhi-frame) args=(-JinCiCezhiPair -JinCiOldGenpan); view=(-JinCiWestPair); out=Saved/Cezhi ;;
    west|west-frame) args=(-JinCiOldCezhi); view=(-JinCiWestPair); out=Saved/Xibai ;;
    bank|bank-frame) args=(-JinCiBankPair -JinCiOldXibai); view=(-JinCiTingpuBench -JinCiZesuiBench); out=Saved/Fenan ;;
    margin|margin-frame) args=(-JinCiBankPair -JinCiOldXibai); view=(-JinCiTaitingBench); out=Saved/Fenan ;;
    bed|bed-frame) args=(-JinCiBedPair -JinCiOldFenan); view=(-JinCiTingpuBench -JinCiZesuiBench); out=Saved/Qianhen ;;
    mirror) args=(-JinCiMirrorPair); view=(-JinCiLianboBench -JinCiOldGongji); out=Saved/Shoulan ;;
    xingmu|xingmu-frame) args=(-JinCiXingmuPair); view=(-JinCiQuantingBench -JinCiQiuzhiBench); out=Saved/Xingmu ;;
    tongqin|tongqin-frame) args=(-JinCiTingwaPair -JinCiTongqinBench -JinCiOldXingshao); view=(-JinCiQuantingBench -JinCiTingwaBench); out=Saved/Tongqin ;;
    tingwa|tingwa-frame) args=(-JinCiTingwaPair -JinCiOldTongqin); view=(-JinCiQuantingBench -JinCiTingwaBench); out=Saved/TilePair ;;
    water) args=(-JinCiWaterPair) ;;
    shadows) args=(-JinCiShadowPair) ;;
    track) args=(-JinCiShadowPair -JinCiTrackPair) ;;
    canopy) args=(-JinCiCanopyPair); out=Saved/Yuancui ;;
    walk) args=(-JinCiCanopyPair -JinCiTrackPair); out=Saved/Yuancui ;;
    roof) args=(-JinCiRoofPair); out=Saved/Yanying ;;
    avenue) args=(-JinCiRoofPair -JinCiTrackPair); out=Saved/Yanying ;;
    paper) args=(-JinCiPaperPair); out=Saved/Yingling ;;
    crossing) args=(-JinCiPaperPair -JinCiTrackPair); out=Saved/Yingling ;;
    *) echo 'Use xingmu, xingmu-frame, tongqin, tongqin-frame, tingwa, tingwa-frame, yinlin, yinlin-frame, dongbai, dongbai-frame, qingwu, qingwu-frame, wangchi, wangchi-frame, chuiman, chuiman-frame, xilan, xilan-frame, yunbai, yunbai-frame, zhiya, zhiya-frame, xiye, xiye-frame, genpan, genpan-frame, cezhi, cezhi-frame, west, west-frame, bank, bank-frame, margin, margin-frame, bed, bed-frame, mirror, water, shadows, track, canopy, walk, paper, crossing, roof or avenue'; exit 2 ;;
esac
if [[ $out == Saved/Yingling ]]; then args+=(-JinCiOldYanying)
elif [[ $out == Saved/Yanying ]]; then args+=(-JinCiOldYuyuan)
elif [[ $out != Saved/Xingmu && $out != Saved/Tongqin && $out != Saved/TilePair && $out != Saved/Shoulan && $out != Saved/Qianhen && $out != Saved/Fenan && $out != Saved/Xibai && $out != Saved/Cezhi && $out != Saved/Genpan && $out != Saved/Xiye && $out != Saved/Zhiya && $out != Saved/Yunbai && $out != Saved/Xilan && $out != Saved/Chuiman && $out != Saved/Wangchi && $out != Saved/Qingwu && $out != Saved/Dongbai && $out != Saved/Yinlin ]]; then args+=(-JinCiOldYingling)
fi
if [[ ${2:-water} == *-frame ]]; then args+=(-JinCiFrameOnly); else args+=(-csvGpuStats); fi
mkdir -p "$out"
log="$out/$1.log"
csv="$out/$1.csv"
if [[ -e "$log" || -e "$csv" ]] || pgrep -x UnrealEditor >/dev/null; then
    echo 'Choose a fresh label and run one UE session at a time.'; exit 1
fi
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -JinCiCourt "${view[@]}" \
    -JinCiBench "${args[@]}" -windowed -ResX=1920 -ResY=1080 \
    -novsync "-ExecCmds=t.MaxFPS 0" -nosound -unattended -NoSplash -NoLiveCoding \
    -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8609 \
    -csvCaptureFrames=928 -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1
grep -F 'JC_WATER_PAIR' "$log"
grep -q 'LogExit: Exiting.' "$log"
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material' "$log"; then exit 1; fi
profile=$(sed -nE 's|^.*Writing CSV to file : .*/CSV/(Profile[[:alnum:]_().-]*\.csv)[[:space:]]*$|\1|p' "$log")
[[ -n "$profile" && "$profile" != *$'\n'* ]]
cat "$HOME/Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling/CSV/$profile" >"$csv"
python3 -B Tools/water_pair.py "$csv"
