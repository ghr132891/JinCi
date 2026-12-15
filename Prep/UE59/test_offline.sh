#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 -B test_check.py -v
python3 -B test_frame_report.py -v
python3 -B test_garden.py -v
work=$(mktemp -d "${TMPDIR:-/tmp}/jinci-test.XXXXXXXX")
trap 'rm -f "$work/pond"; rmdir "$work"' EXIT
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_pond.cpp -o "$work/pond"
"$work/pond"
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_resonance.cpp -o "$work/pond"
"$work/pond"
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_spring_lesson.cpp -o "$work/pond"
"$work/pond"
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_undercurrent.cpp -o "$work/pond"
"$work/pond"
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_canopy.cpp -o "$work/pond"
"$work/pond"
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_sanctum.cpp -o "$work/pond"
"$work/pond"
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_gatewatch.cpp -o "$work/pond"
"$work/pond"
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic test_prologue.cpp -o "$work/pond"
"$work/pond"
for suite in test_pond_range test_heron test_newtstroke test_pilgrim_motion test_stick; do
    xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic "$suite.cpp" -o "$work/pond"
    "$work/pond"
done
python3 -B test_shrine_puzzles.py -v
python3 -B test_finale.py -v
