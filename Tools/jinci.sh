#!/bin/bash
# Commands for local UE 5.9 development on Apple Silicon.
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
P="$PWD/JinCi.uproject"
APP="$E/Binaries/Mac/UnrealEditor.app"
ED="$APP/Contents/MacOS/UnrealEditor"
mkdir -p Saved
case "${1:-help}" in
  build)
    "$E/Build/BatchFiles/Mac/Build.sh" JinCiEditor Mac Development -Project="$P" -WaitMutex -MaxParallelActions=4 -NoHotReloadFromIDE ;;
  editor)
    open -n "$APP" --args "$P" -NoSplash -NoLiveCoding "-abslog=$PWD/Saved/editor.log" ;;
  check)
    python3 -B Prep/UE59/check_ue59.py --project "$P" --port 8599 --level /Game/Maps/L_FishPond ;;
  play)
    "$ED" "$P" -game -windowed -ResX=1400 -ResY=850 -NoSplash -NoLiveCoding -ModelContextProtocolPort=8600 ;;
  test|proof)
    common=(-game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8601)
    if [ "$1" = test ]; then
      "$ED" "$P" "${common[@]}" -nullrhi -JinCiTest -benchmark -fps=60 -seconds=120 >Saved/run.txt 2>&1
      grep 'JC_' Saved/run.txt
      grep -q JC_PASS Saved/run.txt
    else
      touch Saved/proof.started
      "$ED" "$P" "${common[@]}" -windowed -ResX=1400 -ResY=850 -JinCiProof >Saved/proof.txt 2>&1
      for image in Start High Low Overview; do
        test "Saved/JinCi_$image.png" -nt Saved/proof.started
        echo "$PWD/Saved/JinCi_$image.png"
      done
    fi ;;
  *) echo "bash Tools/jinci.sh {build|editor|check|play|test|proof}" ;;
esac
