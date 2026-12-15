#!/bin/bash
# Reuse the Abyss water levels and camera cuts, capturing the new mesh at 30 Hz.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
frames=Saved/Chenyuan/reel
log=Saved/Chenyuan/reel.log
out=Saved/ArtReview/JinCi-Chenyuan-1.39.mp4
poster=Saved/ArtReview/1.39/Chenyuan.png
mkdir -p "$frames" "$(dirname "$poster")"
touch "$frames/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiChenyuanReel -benchmark -fps=30 -seconds=24 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F 'JC_CHENYUAN_REEL frames=360 fps=30' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
python3 -B - "$log" <<'PYTHON'
from pathlib import Path
import re
import sys
from Tools.check_playtest import inspect_newt, inspect_tarn

text = Path(sys.argv[1]).read_text(errors="replace")
inspect_newt("短片", text, "SK_Chenyuan")
inspect_tarn("短片", text, water="M_TarnWater")
assert re.findall(r"JC_ART_CAMERA eye=.*?fov=([\d.]+)", text) == ["58.0", "59.0", "50.0", "49.0"]
shots = re.findall(r'Tracing Screenshot "Chenyuan_(\d+)" taken with size: 1280 x 800',text)
assert shots == [f"{i:04d}" for i in range(360)], "镜头帧序列或分辨率异常"
PYTHON
for ((i=0; i<360; ++i)); do
    printf -v frame '%s/Chenyuan_%04d.png' "$frames" "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt "$frames/started" ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
# Only publish after every presentation timestamp and midpoint has been decoded.
take=$(mktemp -d Saved/Chenyuan/movie-XXXXXX)
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Chenyuan/encode
Saved/Chenyuan/encode "$frames" "$take/movie.mp4" Chenyuan
# At the third midpoint both the low muzzle and the crown are in view.
preview="$frames/decoded-225.png"
test -s "$preview"
test "$preview" -nt "$frames/started"
cp -p "$preview" "$poster"
mv "$take/movie.mp4" "$out"
rmdir "$take"
