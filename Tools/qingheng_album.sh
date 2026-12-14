#!/bin/bash
# Three square UE portraits. Run one build at a time to isolate the camera and files.
set -euo pipefail
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
dir="${2:-Saved/ArtReview/1.41}"
opts=(-JinCiPortraits -JinCiHeroAlbum)
case "${1:-new}" in
    new) model=Qingheng; opts+=(-JinCiOldQingheng) ;;
    old) dir="$dir/before"
         opts+=(-JinCiOldLingxiao)
         model=Lingxiao ;;
    *) echo "Usage: bash Tools/qingheng_album.sh [new|old] [folder]" >&2; exit 2 ;;
esac
mkdir -p Saved/Qingheng "$dir"
take=$(mktemp -d Saved/Qingheng/album-XXXXXX)
log="$take/album.txt"
echo "Album log: $log"
touch "$take/started"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail \
    -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
    -ModelContextProtocolPort=8608 \
    '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
    '-ini:Engine:[DevOptions.Shaders]:bAllowCompilingThroughWorkers=False' \
    -RenderOffscreen -windowed -ResX=1800 -ResY=1800 \
    "${opts[@]}" -benchmark -fps=30 -seconds=28 >"$log" 2>&1
if grep -E 'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
grep -F 'JC_HERO_ALBUM shots=3' "$log"
grep -Fq 'JC_HERON morphs=2 bones=21 collision=0' "$log"
grep -Fq 'LogExit: Exiting.' "$log"
python3 -B - "$log" "$model" <<'PYTHON'
import re
import sys
from pathlib import Path
from Tools.check_playtest import inspect_hero

text=Path(sys.argv[1]).read_text(errors="replace")
inspect_hero("肖像", text, sys.argv[2])
assert re.findall(r"JC_ART_CAMERA eye=.*?fov=([\d.]+)",text)==["30.8","30.0","38.2"]
PYTHON
for name in JinCi_HeroBrow JinCi_HeroTurn JinCi_HeroCoat; do
    grep -Fq "Tracing Screenshot \"$name\" taken with size: 1800 x 1800" "$log"
    test -s "Saved/$name.png" && test "Saved/$name.png" -nt "$take/started" || exit 1
done
cp -p Saved/JinCi_Hero{Brow,Turn,Coat}.png "$log" "$dir/"
