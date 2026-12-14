#!/bin/bash
# Match Lingxiao camera paths and gestures, capturing the new mesh at 30 Hz.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
frames=Saved/Qingheng/reel
log=Saved/Qingheng/reel.log
out="${1:-Saved/ArtReview/JinCi-Qingheng-1.41.mp4}"
poster="${out%.mp4}.png"
if [[ $out == Saved/ArtReview/JinCi-Qingheng-1.41.mp4 ]]; then poster=Saved/ArtReview/1.41/Qingheng.png; fi
if [[ $out != *.mp4 || -e "$out" || -L "$out" || -e "$poster" || -L "$poster" ]]; then
    echo "Select a new .mp4 path with room for its .png preview." >&2
    exit 2
fi
mkdir -p "$frames" "$(dirname "$poster")" "$(dirname "$out")"
touch "$frames/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8612 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 \
    -JinCiPortraits -JinCiQinghengReel -benchmark -fps=30 -seconds=24 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F 'JC_QINGHENG_REEL frames=360 fps=30' "$log"
grep -F 'JC_HERON morphs=2 bones=21 collision=0' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
python3 -B - "$log" <<'PYTHON'
from pathlib import Path
import re
import sys
from Tools.check_playtest import inspect_hero

text = Path(sys.argv[1]).read_text(errors="replace")
inspect_hero("短片", text, "Qingheng")
assert re.findall(r"JC_ART_CAMERA eye=.*?fov=([\d.]+)", text) == ["15.4", "27.0", "47.0", "34.0"]
assert re.findall(r"JC_MOTION (\d+) aim=(-?\d+)", text) == [("3", "-1"), ("2", "-1")]
shots = re.findall(r'Tracing Screenshot "Qingheng_(\d+)" taken with size: 1280 x 800',text)
assert shots == [f"{i:04d}" for i in range(360)], "镜头帧序列或分辨率异常"
PYTHON
for ((i=0; i<360; ++i)); do
    printf -v frame '%s/Qingheng_%04d.png' "$frames" "$i"
    if [[ ! -s "$frame" || ! "$frame" -nt "$frames/started" ]]; then
        echo "Missing or stale frame: $frame" >&2
        exit 1
    fi
done
# Only publish after every presentation timestamp and midpoint has been decoded.
take=$(mktemp -d Saved/Qingheng/movie-XXXXXX)
xcrun swiftc -O Tools/mire_reel.swift -o Saved/Qingheng/encode
Saved/Qingheng/encode "$frames" "$take/movie.mp4" Qingheng
# The first shot's midpoint catches the blink. The last shows his face and crown.
preview="$frames/decoded-315.png"
test -s "$preview"
test "$preview" -nt "$frames/started"
cp -p "$preview" "$poster"
mv "$take/movie.mp4" "$out"
rmdir "$take"
