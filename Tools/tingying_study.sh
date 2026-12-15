#!/bin/bash
# Reproduce six pond shots with old or new bank, lilies and water.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
dir=Saved/ArtReview/1.49
opts=(-JinCiPortraits -JinCiOldQingbo -JinCiTingyingStudy)
case "${1:-new}" in
    new) water=M_TingyingWater ;;
    old) dir=Saved/ArtReview/1.48/pond
         opts+=(-JinCiOldTingying)
         water=M_YuZhaoWater ;;
    *) echo "Usage: bash Tools/tingying_study.sh [old|new]" >&2; exit 2 ;;
esac
mkdir -p Saved/Tingying "$dir"
take=$(mktemp -d Saved/Tingying/study-XXXXXX)
log="$take/pond.txt"
echo "Study log: $log"
touch "$take/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8608 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1600 -ResY=1000 \
    "${opts[@]}" -benchmark -fps=30 -seconds=30 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
marker="JC_YUZHAO meshes=5 water=$water leaves=12.00 scale=1.00"
grep -F "$marker" "$log"
if grep -F 'JC_YUZHAO meshes=' "$log" | grep -Fv "$marker"; then exit 1; fi
grep -E 'JC_TINGYING_END shots=6([^0-9]|$)' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
test "$(grep -c 'Tracing Screenshot "JinCi_' "$log")" = 6
python3 -B - "$log" "$water" <<'PYTHON'
import re
import sys
from pathlib import Path
log=Path(sys.argv[1]).read_text(errors='replace')
bank="JC_TINGYING bank=SM_TingyingBank lilies=SM_TingyingLilies wet=1"
assert (bank in log)==(sys.argv[2]=="M_TingyingWater")
views=re.findall(r"JC_TINGYING_VIEW (\w+) frame=0 tide=(-?[\d.]+)",log)
assert views==[(k,"125.00") for k in ("Lily","Rushes","Glint","BankFull")]+[
    ("BankHalf","-352.50"),("BankDry","-830.00")],views
cameras=re.findall(r"JC_ART_CAMERA [^\r\n]+",log)
assert len(cameras)==6 and cameras[3]==cameras[4]==cameras[5],cameras
PYTHON
for key in Lily Rushes Glint BankFull BankHalf BankDry; do
    name="JinCi_$key"
    grep -Fq "Tracing Screenshot \"$name\" taken with size: 1600 x 1000" "$log"
    if [[ ! -s "Saved/$name.png" || ! "Saved/$name.png" -nt "$take/started" ]]; then
        echo "Missing or stale screenshot: $name" >&2
        exit 1
    fi
done
cp -p Saved/JinCi_{Lily,Rushes,Glint,BankFull,BankHalf,BankDry}.png "$log" "$dir/"
