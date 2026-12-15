#!/bin/bash
# Three moving pond studies followed by a full drain, each 90 frames at 30 Hz.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
frames=Saved/Tingying/reel
log=Saved/Tingying/reel.log
out=Saved/ArtReview/JinCi-Tingying-1.49.mp4
poster=Saved/ArtReview/1.49/Tingying.png
mkdir -p "$frames" "$(dirname "$poster")"
touch "$frames/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiOldQingbo -JinCiTingyingReel -benchmark -fps=30 -seconds=24 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -E 'JC_TINGYING_END shots=360([^0-9]|$)' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
python3 -B - "$log" <<'PYTHON'
from pathlib import Path
import re
import sys

text = Path(sys.argv[1]).read_text(errors="replace")
assert "JC_TINGYING bank=SM_TingyingBank lilies=SM_TingyingLilies wet=1" in text
assert set(re.findall(r"JC_YUZHAO meshes=[^\r\n]+", text)) == {
    "JC_YUZHAO meshes=5 water=M_TingyingWater leaves=12.00 scale=1.00"
}, "鱼沼模型、水面材质或叶面位置异常"
views = re.findall(r"JC_TINGYING_VIEW (\w+) frame=(\d+) tide=(-?[\d.]+)", text)
assert views == [
    (name, frame, "-830.00" if name == "BankFull" and frame == "89" else "125.00")
    for name in ("Lily", "Rushes", "Glint", "BankFull") for frame in ("0", "89")
], f"四个机位的首尾帧或水位异常 {views}"
shots = re.findall(r'Tracing Screenshot "Tingying_(\d+)" taken with size: 1280 x 800',text)
assert shots == [f"{i:04d}" for i in range(360)], "镜头帧序列或分辨率异常"
PYTHON
for ((i=0; i<360; ++i)); do
    printf -v frame '%s/Tingying_%04d.png' "$frames" "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt "$frames/started" ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
# Only publish after every presentation timestamp and midpoint has been decoded.
take=$(mktemp -d Saved/Tingying/movie-XXXXXX)
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Tingying/encode
Saved/Tingying/encode "$frames" "$take/movie.mp4" Tingying
# Use the first shot's decoded midpoint for the lily poster.
preview="$frames/decoded-45.png"
test -s "$preview"
test "$preview" -nt "$frames/started"
cp -p "$preview" "$poster"
mv "$take/movie.mp4" "$out"
rmdir "$take"
