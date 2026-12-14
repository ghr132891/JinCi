#!/bin/bash
# Commands for local UE 5.9 development on Apple Silicon.
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
P="$PWD/JinCi.uproject"
APP="$E/Binaries/Mac/UnrealEditor.app"
ED="$APP/Contents/MacOS/UnrealEditor"
mkdir -p Saved
case "${2:-surface}" in
  surface) level=/Game/Maps/L_JinCi_Surface; output=Saved/SurfaceProof ;;
  art) level=/Game/Maps/L_JinCi; output=Saved/Architecture ;;
  whitebox) level=/Game/Maps/L_FishPond; output=Saved/Whitebox ;;
  *) echo "Unknown map variant, use surface, art or whitebox"; exit 2 ;;
esac
mkdir -p "$output"
case "${1:-help}" in
  build)
    "$E/Build/BatchFiles/Mac/Build.sh" JinCiEditor Mac Development -Project="$P" -WaitMutex -MaxParallelActions=4 -NoHotReloadFromIDE ;;
  editor)
    open -n "$APP" --args "$P" "$level" -NoSplash -NoLiveCoding "-abslog=$PWD/Saved/editor.log" ;;
  check)
    python3 -B Prep/UE59/check_ue59.py --project "$P" --port 8599 --level "$level" ;;
  play)
    "$ED" "$P" "$level" -game -windowed -ResX=1400 -ResY=850 -NoSplash -NoLiveCoding -ModelContextProtocolPort=8600 ;;
  test|proof)
    common=("$level" -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8601)
    if [ "$1" = test ]; then
      "$ED" "$P" "${common[@]}" -nullrhi -JinCiTest -benchmark -fps=60 -seconds=120 >"$output/run.txt" 2>&1
      grep -q "LoadMap($level)" "$output/run.txt"
      grep 'JC_' "$output/run.txt"
      grep -q JC_PASS "$output/run.txt"
    else
      touch Saved/proof.started
      "$ED" "$P" "${common[@]}" -windowed -ResX=1400 -ResY=850 -JinCiProof >"$output/proof.txt" 2>&1
      grep -q "LoadMap($level)" "$output/proof.txt"
      for image in Start High Low Overview; do
        test "Saved/JinCi_$image.png" -nt Saved/proof.started
        cp "Saved/JinCi_$image.png" "$output/JinCi_$image.png"
        echo "$PWD/$output/JinCi_$image.png"
      done
    fi ;;
  *) echo "bash Tools/jinci.sh {build|editor|check|play|test|proof} [surface|art|whitebox]" ;;
esac
