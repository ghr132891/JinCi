#!/bin/bash
# Matched lighting, FOV and poses. "before" switches only the landscape assets.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
mode=${1:-after}
edition=Qingbo
shots=15
version=1.51
dir=Saved/ArtReview/$version/$mode
opts=(-JinCiOldQuanting -JinCiPortraits -JinCiQingboStudy)
case "$mode" in
    after) water=M_QingboWater; tree=SM_QingboCypress; walk=822994; court=62932 ;;
    before) water=M_TingyingWater; tree=SM_Cypress; walk=291218; court=23132
            opts+=(-JinCiOldQingbo) ;;
    *) echo "Usage: bash Tools/qingbo_study.sh [before|after] [--yihe|--chengting|--taiting]" >&2; exit 2 ;;
esac
case "${2:-}" in
    --taiting)
        edition=Taiting
        shots=20
        dir=Saved/ArtReview/1.57/$mode
        opts=(-JinCiPortraits -JinCiTaitingStudy -JinCiVerifyBeds -JinCiOldHanfang)
        court=62932
        tree=SM_BaiyinCypress
        bank=Taiting
        water=M_TaitingWater
        if [[ "$mode" == before ]]; then
            bank=Yihe
            water=M_ChengtingWater
            opts+=(-JinCiOldTaiting)
        fi ;;
    --chengting)
        edition=Chengting
        shots=17
        dir=Saved/ArtReview/1.56/$mode
        opts=(-JinCiPortraits -JinCiChengtingStudy -JinCiVerifyBeds -JinCiOldTaiting)
        court=62932
        tree=SM_BaiyinCypress
        bank=Yihe
        water=M_ChengtingWater
        if [[ "$mode" == before ]]; then
            water=M_YiheWater
            opts+=(-JinCiOldChengting)
        fi ;;
    --yihe)
        edition=Yihe
        shots=14
        dir=Saved/ArtReview/1.55/$mode
        opts=(-JinCiPortraits -JinCiYiheStudy -JinCiVerifyBeds -JinCiOldChengting)
        court=62932
        tree=SM_BaiyinCypress
        bank=Yihe
        water=M_YiheWater
        if [[ "$mode" == before ]]; then
            bank=Tingying
            water=M_QingboWater
            opts+=(-JinCiOldYihe)
        fi ;;
    '') ;;
    *) exit 2 ;;
esac
mkdir -p "Saved/$edition/study" "$dir"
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
    "${opts[@]}" -benchmark -fps=30 -seconds=45 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F "JC_YUZHAO meshes=5 water=$water leaves=12.00 scale=1.00" "$log"
grep -F "JC_QINGBO_TREES model=$tree" "$log"
if [[ "$edition" != Qingbo ]]; then
    lilies=$bank
    if [[ $edition == Taiting ]]; then lilies=Yihe; fi
    grep -F "JC_TINGYING bank=SM_${bank}Bank lilies=SM_${lilies}Lilies wet=1" "$log"
else
    grep -F "JC_GARDEN_ZONE zone=walk batches=40 triangles=$walk ready=1" "$log"
fi
grep -F "JC_GARDEN_ZONE zone=court batches=8 triangles=$court ready=1" "$log"
grep -F "JC_QINGBO_END shots=$shots" "$log"
grep -Fq 'LogExit: Exiting.' "$log"
python3 -B - "$log" "$dir" "$edition" <<'PYTHON'
from pathlib import Path
import re,sys,shutil
file=Path(sys.argv[1])
log=file.read_text(errors='replace')
views='CourtBed Lily Rushes Glint Wide BankFull BankHalf BankDry Flowers Fern Pool Cypress Avenue North South'.split()
yihe=sys.argv[3]!='Qingbo'
if yihe:
    views='Lily Heart Pad Bud Rushes Reed Trail Veil Glint Wide CourtBed BankFull BankHalf BankDry'.split()
if sys.argv[3] in ('Chengting','Taiting'):
    views[-3:-3]=['Causeway','Cross','Balcony']
if sys.argv[3]=='Taiting':
    views[8:8]=['Coping','Ivy']
    views.append('Masonry')
assert re.findall(r'Tracing Screenshot "JinCi_(\w+)" taken with size: 1600 x 1000',log)==views
assert re.findall(r'JC_QINGBO_VIEW (\w+) frame=0 tide=',log)==views
assert re.findall(r'JC_QINGBO_VIEW Bank\w+ frame=0 tide=(-?[\d.]+)',log)==['125.00','-352.50','-830.00']
cams=re.findall(r'JC_ART_CAMERA [^\r\n]+',log)
i=views.index('BankFull')
assert len(cams)==len(views) and cams[i]==cams[i+1]==cams[i+2]
src=Path('Saved')/sys.argv[3]/'study' if yihe else Path('Saved')
images=[src/f'JinCi_{name}.png' for name in views]
assert all(p.stat().st_size>10000 and p.stat().st_mtime>(file.parent/'started').stat().st_mtime for p in images)
for path in images+[file]:
    shutil.copy2(path,sys.argv[2])
PYTHON
