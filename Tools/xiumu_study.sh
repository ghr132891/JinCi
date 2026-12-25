#!/bin/bash
# Simulate E at the tower in three isolated, full detail-map playthroughs.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ${1:-} =~ ^[A-Za-z0-9_-]+$ && ( $# == 1 || ( $# == 2 && $2 == --check ) ) ]] ||
    { echo "Usage: bash Tools/xiumu_study.sh LABEL [--check]"; exit 2; }
engine="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
editor="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
map=/Game/Maps/L_JinCi_Detail
base="$PWD/Saved/Xiumu/$1"
if [[ ${2:-} != --check ]]; then
    mkdir -p Saved/Xiumu
    mkdir "$base"
fi
source Tools/standalone.sh
run_route() {
    if pgrep -x UnrealEditor >/dev/null || pgrep -f '[U]nrealBuildTool.dll' >/dev/null; then
        echo "Another editor or build is active"; exit 1
    fi
    extra=(-JinCiXiumuTest)
    if [[ $route != mixed ]]; then extra+=(-JinCiBothWood); fi
    if [[ $route == retry ]]; then extra+=(-JinCiWoodRetry); fi
    "$editor" "$PWD/JinCi.uproject" "$map" "${jinci_standalone_args[@]}" "-UserDir=$base/$route" \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
        -ModelContextProtocolPort=8601 -nullrhi -JinCiTest -JinCiSneak "${extra[@]}" \
        -benchmark -fps=60 -seconds=650 >"$log" 2>&1
}
for route in mixed both retry; do
    log="$base/$route.log"
    if [[ ${2:-} != --check ]]; then run_route; fi
    grep -E 'JC_(FAIL|STEP (10|11) |XIUMU|PASS full court)' "$log"
    python3 -B - "$log" "$route" <<'PY'
import re
import sys
from pathlib import Path
log = Path(sys.argv[1]).read_text(errors="replace")
both = sys.argv[2] != "mixed"
retry = sys.argv[2] == "retry"
expected = ["LoadMap(/Game/Maps/L_JinCi_Detail)", "JC_WALK_COMPLETE", "JC_STEP 9 ", "JC_STEP 10 "]
if retry:
    expected.extend(["JC_XIUMU_KEY id=0", "JC_XIUMU_ARM id=0", "JC_XIUMU_ABORT remaining=2", "JC_STEP 10 "])
for i in ([0, 1] if both else [1]):
    expected.extend([f"JC_XIUMU_KEY id={i}", f"JC_XIUMU_ARM id={i}",
                     f"remaining={2-i}", f"JC_XIUMU_FALL id={i} life=100 remaining={1-i}"])
    if retry and i == 0:
        expected.extend(["JC_SAVE 1 floor=0", "JC_LOAD 1 floor=0", "JC_XIUMU_LOAD east=1 west=0", "JC_STEP 10 "])
expected.extend(["JC_XIUMU_AISLE x=", f"JC_XIUMU_WINCH both={int(both)} manual=1 life=100", "JC_STEP 11 ",
                 "JC_BRIDGE safe", "JC_BRIDGE retracted", "JC_PALACE_COMPLETE",
                 "JC_RAFTERS_COMPLETE", "JC_FLUSH cleared=1", "JC_SANCTUM_PASS mask=3",
                 "JC_ENDING_LOAD", "JC_REPLAY_RETURN", "JC_PASS full court", "LogExit: Exiting."])
pos = 0
for item in expected:
    index = log.find(item, pos)
    if index < 0:
        sys.exit(f"Missing or out of order: {item}")
    pos = index + len(item)
tower = log.split("JC_STEP 10 ", 1)[1].split("JC_STEP 11 ", 1)[0]
aisle = re.search(r"JC_XIUMU_AISLE x=([-0-9.]+) y=([0-9.]+) z=([0-9.]+)", tower)
if not aisle:
    sys.exit("Missing aisle coordinates")
x, y, z = map(float, aisle.groups())
if abs(x - (-72 if both else 672)) > 52 or abs(y - 3580) > 52 or abs(z - 992) > 6:
    sys.exit("Wrong side aisle or floor")
keys = re.findall(r"JC_XIUMU_KEY id=([01]) pos=X=([0-9.]+) Y=([0-9.]+) Z=([0-9.]+)", tower)
if len(keys) != 1 + int(both) + int(retry):
    sys.exit("Missing plate contact")
for guard, x, y, z in keys:
    if abs(float(x) - (90 if guard == "0" else 510)) > 79 or abs(float(y) - 3250) > 70 or abs(float(z) - 992) > 6:
        sys.exit("Test must stand on the target plate before unsealing")
if "JC_WAVE " in tower or re.search(r"JC_FAIL|: Error:|Fatal error:|Assertion failed|Ensure condition failed", log):
    sys.exit("Unexpected pulse or runtime failure")
for event in ("KEY", "ARM", "FALL", "WINCH"):
    count = 1 if event == "WINCH" else 1 + int(both) + int(retry and event in ("KEY", "ARM"))
    if log.count(f"JC_XIUMU_{event} ") != count:
        sys.exit(f"Unexpected event count for {event}")
PY
done
