#!/bin/bash
# Water reflection, falling tide and wind in two approach gardens.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
case "${1:-}" in
    "") name=Qingbo; version=1.51; args=(-JinCiOldQuanting -JinCiQingboReel); midpoint=45 ;;
    --quanting) name=Quanting; version=1.52; args=(-JinCiOldBaiyin -JinCiQuantingReel); midpoint=405 ;;
    --baiyin) name=Baiyin; version=1.53; args=(-JinCiOldLinting -JinCiBaiyinReel); midpoint=45 ;;
    --linting) name=Linting; version=1.54; args=(-JinCiOldYihe -JinCiLintingReel); midpoint=135 ;;
    --qiuying) name=Qiuying; version=1.79; args=(-JinCiOldLiangquan -JinCiQiuyingReel -JinCiVerifyBeds); midpoint=45 ;;
    --qiuzhi) name=Qiuzhi; version=1.78; args=(-JinCiOldQiuying -JinCiQiuzhiReel -JinCiVerifyBeds); midpoint=45 ;;
    --yanbo) name=Yanbo; version=1.77; args=(-JinCiOldQiuzhi -JinCiYanboReel -JinCiVerifyBeds); midpoint=45 ;;
    --yunbo) name=Yunbo; version=1.76; args=(-JinCiOldYanbo -JinCiYunboReel -JinCiVerifyBeds); midpoint=45 ;;
    --puying) name=Puying; version=1.74; args=(-JinCiOldLanxiu -JinCiPuyingReel -JinCiVerifyBeds); midpoint=135 ;;
    --yingling) name=Yingling; version=1.70; args=(-JinCiOldYanying -JinCiYinglingReel -JinCiVerifyBeds); midpoint=135 ;;
    --baigu) name=Baigu; version=1.69; args=(-JinCiOldYingling -JinCiCuiyuReel -JinCiVerifyBeds); midpoint=225 ;;
    --cuiyu) name=Cuiyu; version=1.67; args=(-JinCiOldYuancui -JinCiCuiyuReel -JinCiVerifyBeds); midpoint=315 ;;
    --jianbo) name=Jianbo; version=1.64; args=(-JinCiOldLianjing -JinCiJianboReel); midpoint=135 ;;
    --qiye) name=Qiye; version=1.63; args=(-JinCiOldJianbo -JinCiQiyeReel); midpoint=135 ;;
    --qinglu) name=Qinglu; version=1.62; args=(-JinCiOldQiye -JinCiQingluReel); midpoint=135 ;;
    --taigen) name=Taigen; version=1.61; args=(-JinCiOldQinglu -JinCiTaigenReel); midpoint=225 ;;
    --suhen) name=Suhen; version=1.60; args=(-JinCiOldTaigen -JinCiSuhenReel); midpoint=225 ;;
    --qingjie) name=Qingjie; version=1.59; args=(-JinCiOldSuhen -JinCiQingjieReel); midpoint=225 ;;
    --hanfang) name=Hanfang; version=1.58; args=(-JinCiOldQingjie -JinCiHanfangReel); midpoint=225 ;;
    --taiting) name=Taiting; version=1.57; args=(-JinCiOldHanfang -JinCiTaitingReel); midpoint=45 ;;
    --chengting) name=Chengting; version=1.56; args=(-JinCiOldTaiting -JinCiChengtingReel); midpoint=135 ;;
    --yihe) name=Yihe; version=1.55; args=(-JinCiOldChengting -JinCiYiheReel); midpoint=45 ;;
    *) echo "Usage: bash Tools/qingbo_reel.sh [--qiuying|--qiuzhi|--yanbo|--yunbo|--puying|--quanting|--baiyin|--linting|--yihe|--chengting|--taiting|--hanfang|--qingjie|--suhen|--taigen|--qinglu|--qiye|--jianbo|--cuiyu|--baigu|--yingling]" >&2; exit 2 ;;
esac
base="Saved/$name"
frames="$base/reel"
log="$base/reel.log"
out="Saved/ArtReview/JinCi-$name-$version.mp4"
poster="Saved/ArtReview/$version/$name.png"
mkdir -p "$frames" "$(dirname "$poster")"
# Both editions follow the same camera rail. Its UE capture path is fixed.
# Keep the previous frame set intact, including on interrupted captures.
if [[ $name == Baigu ]]; then
    if pgrep -x UnrealEditor >/dev/null; then echo 'Close the existing UE session first'; exit 1; fi
    mkdir -p Saved/Cuiyu
    staging=$(mktemp -d "Saved/Baigu/capture-XXXXXX")
    function restore_cuiyu_frames() {
        if [[ -d Saved/Cuiyu/reel ]]; then mv Saved/Cuiyu/reel "$staging/new"; fi
        if [[ -d "$staging/original" ]]; then mv "$staging/original" Saved/Cuiyu/reel; fi
    }
    if [[ -d Saved/Cuiyu/reel ]]; then mv Saved/Cuiyu/reel "$staging/original"; fi
    trap restore_cuiyu_frames EXIT
    mkdir Saved/Cuiyu/reel
fi
touch "$frames/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits "${args[@]}" -benchmark -fps=30 -seconds=32 >"$log" 2>&1
if [[ $name == Baigu ]]; then
    trap - EXIT
    restore_cuiyu_frames
    for frame in "$staging/new"/Cuiyu_*.png; do
        mv "$frame" "$frames/Baigu_${frame##*_}"
    done
    rmdir "$staging/new" "$staging"
fi
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -E 'JC_QINGBO_END shots=450([^0-9]|$)' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
python3 -B - "$log" "$name" <<'PYTHON'
from pathlib import Path
import re
import sys

text = Path(sys.argv[1]).read_text(errors="replace")
prefix = sys.argv[2]
mesh, water = {"Qiuying":("Yihe","M_TaitingWater"),"Qiuzhi":("Yihe","M_TaitingWater"),"Yanbo":("Yihe","M_TaitingWater"),"Yunbo":("Yihe","M_TaitingWater"),"Puying":("Yihe","M_TaitingWater"),"Yingling":("Yihe","M_TaitingWater"),"Baigu":("Yihe","M_TaitingWater"),"Cuiyu":("Yihe","M_TaitingWater"),"Jianbo":("Yihe","M_TaitingWater"),"Qiye":("Yihe","M_TaitingWater"),"Qinglu":("Yihe","M_TaitingWater"),"Taigen":("Yihe","M_TaitingWater"),"Suhen":("Yihe","M_TaitingWater"),"Qingjie":("Yihe","M_TaitingWater"),"Hanfang":("Yihe","M_TaitingWater"),"Taiting":("Yihe","M_TaitingWater"),"Chengting":("Yihe","M_ChengtingWater"),"Yihe":("Yihe","M_YiheWater")}.get(prefix,("Tingying","M_QingboWater"))
bank = "Taiting" if prefix in ("Qiuying","Qiuzhi","Yanbo","Yunbo","Puying","Yingling","Baigu","Cuiyu","Taiting","Hanfang","Qingjie","Suhen","Taigen","Qinglu","Qiye","Jianbo") else mesh
assert set(re.findall(r"JC_TINGYING bank=[^\r\n]+", text)) == {
    f"JC_TINGYING bank=SM_{bank}Bank lilies=SM_{mesh}Lilies wet=1"
}, "鱼沼岸石、睡莲模型或湿痕材质异常"
assert set(re.findall(r"JC_YUZHAO meshes=[^\r\n]+", text)) == {
    f"JC_YUZHAO meshes=5 water={water} leaves=12.00 scale=1.00"
}, "鱼沼模型、水面材质或叶面位置异常"
names = ("Lily", "Glint", "BankFull", "Flowers", "Avenue")
if prefix in ("Qiuying","Qiuzhi","Yanbo","Yunbo","Puying"):
    from Tools.check_playtest import inspect_garden, inspect_grass, inspect_springs
    inspect_garden("reel", text, ("walk",), puying=True, qiuzhi=prefix in ("Qiuying","Qiuzhi"))
    inspect_grass("reel", text, puying=True)
    inspect_springs("reel", text, edition={"Qiuzhi":"Yanbo","Puying":"Xili"}.get(prefix,prefix))
    assert "JC_QINGLU_CHECK moving=581355 moss=25668 invalid=0" in text
    names = ("Slate","Spikes","FanRush","Sheath","Bend")
    if prefix in ("Qiuying","Qiuzhi","Yanbo","Yunbo"):
        from Tools.check_playtest import inspect_range
        inspect_range("reel", text)
        names = ("RippleRange","LongSky","EastWater","NorthWater","VeilPool")
        if prefix in ("Qiuying","Qiuzhi"):
            assert "JC_SHUYING bark=168672 invalid=0" in text
            assert "JC_LINTING_CROWN evergreen=14560 gold=6720 invalid=0" in text
            assert "JC_HANFANG_CHECK zone=walk floral=83248 foliage=237504 invalid=0" in text
            names=("Gold","Fan","AutumnBank","SouthFan","GateFan")
        if prefix=="Qiuying": names=("GoldPool","SouthGold","StageGold","GateGold","FanWater")
        if prefix=="Yanbo": names=("OfferingPool","StagePool","PorchPool","SidePool","ReturnPool")
elif prefix=="Yingling":
    from Tools.check_playtest import inspect_garden, inspect_apron, inspect_paper_motion, inspect_springs
    inspect_garden("reel", text, ("walk",))
    inspect_springs("reel", text)
    inspect_apron("reel", text)
    inspect_paper_motion("reel", text)
    names = ("StageMirror","Echo","Apron","Lip","ReturnStage")
elif prefix in ("Baigu","Cuiyu"):
    from Tools.check_playtest import inspect_garden, inspect_apron, inspect_springs
    inspect_garden("reel", text, ("walk",), old_bark=prefix=="Cuiyu")
    inspect_springs("reel",text,edition="Baigu" if prefix=="Baigu" else "Hanfang")
    inspect_apron("reel",text,legacy=True)
    assert "JC_LINTING_CROWN evergreen=14560 gold=6720 invalid=0" in text
    if prefix=="Baigu":
        assert "JC_SHUYING bark=132240 invalid=0" in text and "JC_YUANCUI enabled=1" in text
    else:
        assert "JC_SHUYING bark=111960 invalid=0" in text
    names = ("Pine","Needle","Crook","Rim","ShadeTree")
elif prefix in ("Qingjie","Suhen","Taigen","Qinglu","Qiye","Jianbo"):
    from Tools.check_playtest import inspect_garden, inspect_springs
    inspect_garden("reel", text, ("walk",),old_boughs=True,old_roots=prefix not in ("Taigen","Qinglu","Qiye","Jianbo"),old_grass=prefix not in ("Qinglu","Qiye","Jianbo"),old_litter=prefix not in ("Qiye","Jianbo"))
    inspect_springs("reel", text, edition="Hanfang")
    assert "JC_QINGJIE strips=10 slabs=1834 triangles=73360" in text
    if prefix in ("Taigen","Qinglu","Qiye","Jianbo"):
        from Tools.check_playtest import inspect_channels, inspect_roots
        inspect_channels("reel",text)
        inspect_roots("reel",text,old_litter=prefix not in ("Qiye","Jianbo"))
        if prefix in ("Jianbo","Qiye","Qinglu"):
            from Tools.check_playtest import inspect_grass
            inspect_grass("reel",text,old_litter=prefix not in ("Qiye","Jianbo"))
            if prefix=="Jianbo":
                from Tools.check_playtest import inspect_apron
                inspect_apron("reel",text,legacy=True)
                names = ("StageMirror","Echo","Apron","Lip","ReturnStage")
            else:
                names = ("Buttress","Fibres","Litter","PoolEdge","Verge") if prefix=="Qiye" else ("Buttress","Fibres","Moss","Verge","Slate")
        else:
            names = ("Buttress","Fibres","Trough","Creek","Terrace")
    elif prefix=="Suhen":
        from Tools.check_playtest import inspect_channels
        inspect_channels("reel",text)
        names = ("Channel","InkPair","Stream","Five","Nine")
    else:
        names = ("GateRoad","Sill","Channel","Junction","Crossway")
elif prefix=="Hanfang":
    from Tools.check_playtest import inspect_garden, inspect_springs
    inspect_garden("reel", text, ("court","walk"),old_roots=True)
    inspect_springs("reel", text, edition="Hanfang")
    names = ("CourtBed","Petals","Flowers","Anthers","Ripple")
elif prefix in ("Taiting","Chengting","Yihe"):
    from Tools.check_playtest import inspect_garden
    inspect_garden("reel", text, ("court",), old_shrubs=True)
    assert re.findall(r"JC_QUANTING_ZONE [^\r\n]+", text) == [
        "JC_QUANTING_ZONE zone=court workers=0 material=M_QuantingLeaf"
    ], "主庭院植被区域或材质异常"
    assert re.findall(r"JC_QINGBO_TREES model=[^\r\n]+", text) == [
        "JC_QINGBO_TREES model=SM_BaiyinCypress"
    ], "柏树模型异常"
    names = ("Lily", "Heart", "Reed", "Glint", "BankFull")
    if prefix in ("Taiting","Chengting"):
        names = (("Trail","Veil","Coping","Glide","BankFull") if prefix=="Taiting"
                 else ("Causeway","Wide","Glide","Lily","BankFull"))
        moves = re.findall(r"JC_CHENGTING_MOVE (\d+) bank=([01]) pads=([01])",text)
        assert [int(t) for t,_,_ in moves]==list(range(90))
        for group in (1,2):
            flags = [entry[group] for entry in moves]
            assert flags[0]=="1" and flags[-1]=="0" and flags==sorted(flags,reverse=True)
            print("JC_CHENGTING_SWITCH",group,flags.index("0"))
elif prefix in ("Quanting","Baiyin","Linting"):
    from Tools.check_playtest import inspect_garden, inspect_springs
    inspect_springs("reel",text,edition=prefix)
    inspect_garden("reel",text,("walk",),old_shrubs=True)
    names = (("Flowers", "Pool", "Marker", "Pavilion", "Bloom") if prefix=="Quanting"
             else ("Pine", "Fan", "Verge", "Corner", "Slate") if prefix=="Linting"
             else ("Avenue", "Bough", "Shade", "Marker", "Twin"))
views = re.findall(r"JC_QINGBO_VIEW (\w+) frame=(\d+) tide=(-?[\d.]+)", text)
assert views == [
    (name, frame, "-830.00" if name == "BankFull" and frame == "89" else "125.00")
    for name in names for frame in ("0", "89")
], f"五个机位的首尾帧或水位异常 {views}"
if prefix=="Baigu": prefix="Cuiyu"
shots = re.findall(rf'Tracing Screenshot "{prefix}_(\d+)" taken with size: 1280 x 800',text)
assert shots == [f"{i:04d}" for i in range(450)], "镜头帧序列或分辨率异常"
PYTHON
for ((i=0; i<450; ++i)); do
    printf -v frame '%s/%s_%04d.png' "$frames" "$name" "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt "$frames/started" ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
# Only publish after every presentation timestamp and midpoint has been decoded.
take=$(mktemp -d "$base/movie-XXXXXX")
xcrun swiftc -O Tools/mire_reel.swift -o "$base/encode"
"$base/encode" "$frames" "$take/movie.mp4" "$name" 450
# Use the decoded midpoint of the selected shot.
preview="$frames/decoded-$midpoint.png"
test -s "$preview"
test "$preview" -nt "$frames/started"
cp -p "$preview" "$poster"
mv "$take/movie.mp4" "$out"
rmdir "$take"
