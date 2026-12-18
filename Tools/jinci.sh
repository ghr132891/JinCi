#!/bin/bash
# Commands for local UE 5.9 development on Apple Silicon.
set -eu
cd "$(dirname "$0")/.."
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
P="$PWD/JinCi.uproject"
APP="$E/Binaries/Mac/UnrealEditor.app"
ED="$APP/Contents/MacOS/UnrealEditor"
mkdir -p Saved
case "${2:-detail}" in
  detail) level=/Game/Maps/L_JinCi_Detail; output=Saved/DetailProof ;;
  surface) level=/Game/Maps/L_JinCi_Surface; output=Saved/SurfaceProof ;;
  art) level=/Game/Maps/L_JinCi; output=Saved/Architecture ;;
  whitebox) level=/Game/Maps/L_FishPond; output=Saved/Whitebox ;;
  *) echo "Unknown map variant, use detail, surface, art or whitebox"; exit 2 ;;
esac
mkdir -p "$output"
case "${1:-help}" in
  play|court|palace|rafters|sanctum|archive|endings|test|sneak|proof)
    source Tools/standalone.sh
    # Opt in only for a standalone detail-map session. Synchronous compilation
    # can improve the first playable frames but lengthens uncooked map loading.
    if [[ $level == /Game/Maps/L_JinCi_Detail && ${JINCI_BATCH_GARDEN:-0} == 1 && ${JINCI_PLAY_TOOLS:-0} != 1 ]]; then
      jinci_standalone_args+=(-AsyncStaticMeshCompilation=0)
    fi ;;
esac
# The Mac editor may initialize with all shadows disabled. Match the game in detail previews.
preview=''
if [ "$level" = /Game/Maps/L_JinCi_Detail ]; then
  preview="-ExecCmds=sg.ShadowQuality 3,sg.PostProcessQuality 3,sg.TextureQuality 3,sg.FoliageQuality 3,sg.EffectsQuality 3,sg.AntiAliasingQuality 3"
fi
case "${1:-help}" in
  build)
    "$E/Build/BatchFiles/Mac/Build.sh" JinCiEditor Mac Development -Project="$P" -WaitMutex -MaxParallelActions=4 -NoHotReloadFromIDE ;;
  editor)
    open -n "$APP" --args "$P" "$level" -NoSplash -NoLiveCoding "-abslog=$PWD/Saved/editor.log" ${preview:+"$preview"} ;;
  studies)
    test "$level" = /Game/Maps/L_JinCi_Detail || { echo "Use studies with the detail map"; exit 2; }
    touch Saved/studies.started
    "$ED" "$P" "$level" -ModelContextProtocolPort=8611 -JinCiDetail -JinCiStudy "$preview" \
      -ExecutePythonScript="$PWD/Tools/surface_studies.py" -unattended -RenderOffscreen -NoTextureStreaming -nosound -nop4 \
      -NoSplash -stdout -FullStdOutLogOutput -NoLiveCoding >"$output/studies.txt" 2>&1
    grep 'JC_STUDY' "$output/studies.txt"
    for image in Dragon Lantern Joinery Zhou Veranda Canopy Tile Rafter Front Hall Bracket Eaves Courtyard Wood Garden Piers Stone; do
      test "$output/$image.png" -nt Saved/studies.started
    done ;;
  check)
    python3 -B Prep/UE59/check_ue59.py --project "$P" --port 8599 --level "$level" ;;
  play|court|palace|rafters|sanctum)
    entry=''
    if [ "$1" = sanctum ]; then
      case "${3:-3}" in 0|1|2|3) ;; *) echo "Expected preparation 0..3"; exit 2 ;; esac
      "$ED" "$P" "$level" "${jinci_standalone_args[@]}" -JinCiSanctum "-JinCiMask=${3:-3}" -windowed -ResX=1400 -ResY=850 -NoSplash -NoLiveCoding -ModelContextProtocolPort=8600
      exit 0
    fi
    if [ "$1" = court ]; then entry=-JinCiCourt; fi
    if [ "$1" = rafters ]; then entry=-JinCiRafters; fi
    if [ "$1" = palace ]; then entry=-JinCiPalace; fi
    "$ED" "$P" "$level" "${jinci_standalone_args[@]}" ${entry:+"$entry"} -windowed -ResX=1400 -ResY=850 -NoSplash -NoLiveCoding -ModelContextProtocolPort=8600 ;;
  portraits)
    test "$level" = /Game/Maps/L_JinCi_Detail || { echo "Use portraits with the detail map"; exit 2; }
    log="$output/portraits.txt"
    # Keep newly imported materials from appearing as the checkerboard on a cold DDC.
    touch Saved/portraits.started
    "$ED" "$P" "$level" -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8607 '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' -RenderOffscreen -windowed -ResX=1600 -ResY=1000 -JinCiPortraits -benchmark -fps=30 -seconds=205 >"$log" 2>&1
    grep -q "LoadMap($level)" "$log"
    grep -q 'LogExit: Exiting.' "$log"
    grep -q 'JC_PORTRAIT_STEP .*landed=1' "$log"
    if grep -E 'JC_FAIL|missing usage flag|Failed to compile Material|: Error:' "$log"; then exit 1; fi
    for portrait in Reflection Reeds Qinian Furrow Buttress Needles ChiGate ChiHead ChiFang ChiClaw ChiOuter ChiReach Shut Mullions Crossing Lattice Corbel Ajar Treads Dais Votive Passage Glove Invocation Gaze Profile Face Costume ThreeQuarter Ponytail HeronRest HeronBlink HeronFocus HeronSilk Bronze NewtProfile NewtHead Step LotusDetail NewtCall NewtRelic NewtPalm NewtFlood NewtHunt NewtReach NewtPull Suspended Mask Hook Unhook Filigree Tension Impact Apparition Diadem Stillness Brocade Undercurl Descent Undertow Absolution; do
      test "Saved/JinCi_$portrait.png" -nt Saved/portraits.started
      cp "Saved/JinCi_$portrait.png" "$output/JinCi_$portrait.png"
      echo "$PWD/$output/JinCi_$portrait.png"
    done ;;
  pad)
    log="$output/controller.txt"
    "$ED" "$P" "$level" -game -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8605 -nullrhi -JinCiTest -JinCiPad -benchmark -fps=60 -seconds=80 >"$log" 2>&1
    grep 'JC_PAD' "$log"
    grep -q 'JC_PAD_PASS' "$log"
    if grep -E 'JC_FAIL|: Error:' "$log"; then exit 1; fi ;;
  archive)
    token=$(uuidgen)
    for phase in Write Resume; do
      log="$output/archive-$phase.txt"
      "$ED" "$P" "$level" "${jinci_standalone_args[@]}" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8604 -nullrhi -JinCiTest "-JinCiArchive=$token" "-JinCi$phase" -benchmark -fps=60 -seconds=55 >"$log" 2>&1
      grep "JC_ARCHIVE $phase" "$log"
      if grep -E 'JC_FAIL|: Error:' "$log"; then exit 1; fi
    done ;;
  endings)
    for mask in 0 1 2 3; do
      log="$output/end-$mask.txt"
      "$ED" "$P" "$level" "${jinci_standalone_args[@]}" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8603 -nullrhi -JinCiTest -JinCiSanctum "-JinCiMask=$mask" -benchmark -fps=60 -seconds=520 >"$log" 2>&1
      grep "JC_SANCTUM_PASS mask=$mask used=$mask" "$log"
      grep -q "JC_REPLAY_RETURN" "$log"
      grep "JC_ENDING_LOAD used=$mask prepared=$mask" "$log"
      grep "JC_PASS sanctum traversal mask=$mask" "$log"
      if [ "$mask" = 0 ]; then grep "JC_SANCTUM_RETRY" "$log"; fi
    done ;;
  test|sneak|proof)
    port=8601
    if [ "$1" = proof ]; then port=8602; fi
    common=("$level" "${jinci_standalone_args[@]}" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort="$port")
    if [ "$1" != proof ]; then
      log="$output/run.txt"
      variant=''
      if [ "$1" = sneak ]; then log="$output/sneak.txt"; variant=-JinCiSneak; fi
      "$ED" "$P" "${common[@]}" -nullrhi -JinCiTest ${variant:+"$variant"} -benchmark -fps=60 -seconds=650 >"$log" 2>&1
      grep -q "LoadMap($level)" "$log"
      grep 'JC_' "$log"
      if [ "$1" = sneak ]; then
        grep -q JC_STEALTH "$log"
        grep -q "JC_BRIDGE safe" "$log"
        grep -q "JC_BRIDGE retracted" "$log"
      else
        grep -q JC_DUEL "$log"
        grep -q "JC_PRACTICE_RESET entries=3 launch_preserves=1 future_guard=1" "$log"
        grep -q JC_POSTSCRIPT "$log"
        grep -q "JC_BOOKS slots=3 manual_fallback=1 overwrite=guarded empty_path=1" "$log"
      fi
      grep -q JC_PRIOR_JOURNAL "$log"
      grep -q JC_WALK_COMPLETE "$log"
      if [ "$1" = sneak ]; then
        grep -q "JC_WALK_COMPLETE lessons=0 clues=2 pages=0" "$log"
      else
        grep -q "JC_WALK_COMPLETE lessons=15 clues=1 pages=7" "$log"
      fi
      grep -q JC_SHRINE "$log"
      grep -q JC_JOURNAL "$log"
      grep -q JC_PALACE_COMPLETE "$log"
      grep -q JC_RAFTERS_COMPLETE "$log"
      grep -q 'JC_CLOAK equip=0 shown=0' "$log"
      grep -q 'JC_CLOAK equip=1 shown=1' "$log"
      grep -q JC_SLUICE "$log"
      if [ "$1" = sneak ]; then grep -q "JC_FLUSH cleared=1" "$log"; fi
      test "$(grep -c JC_KNOT "$log")" -eq 3
      grep -q "JC_SANCTUM_PASS mask=3" "$log"
      grep -q "JC_ENDING_LOAD" "$log"
      grep -q "JC_REPLAY_RETURN" "$log"
      grep -q "JC_PASS full court" "$log"
      if [ "$1" = sneak ]; then
        grep -q "JC_PLUNGE foe=4" "$log"
        grep -q "JC_PLUNGE foe=5" "$log"
      else
        grep -q "JC_CLEAN id=5 mist=0" "$log"
      fi
    else
      touch Saved/proof.started
      "$ED" "$P" "${common[@]}" -windowed -ResX=1400 -ResY=850 '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' -JinCiProof >"$output/proof.txt" 2>&1
      grep -q "LoadMap($level)" "$output/proof.txt"
      if grep -E 'missing usage flag InstancedStaticMeshes|Failed to compile Material|: Error:' "$output/proof.txt"; then exit 1; fi
      for image in Start High Low Overview Wardens Seal Shrine Cups Bridge Gallery Cistern Wheel Newt Spell Reward Rafters Rain Puppet Hall Lotus Bloom Tide Clear Cloak Gate Sluice Portico Offering Mountain WaterStage Paper NorthGarden SouthGarden Rubbing Notes Journeys Replace Controller Pause ControllerLesson BellGuide; do
        test "Saved/JinCi_$image.png" -nt Saved/proof.started
        cp "Saved/JinCi_$image.png" "$output/JinCi_$image.png"
        echo "$PWD/$output/JinCi_$image.png"
      done
    fi ;;
  *) echo "bash Tools/jinci.sh {build|editor|check|play|court|palace|rafters|sanctum|test|sneak|pad|archive|endings|proof|portraits|studies} [detail|surface|art|whitebox]" ;;
esac
