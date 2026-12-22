#!/bin/bash
# Capture a quiet crossing and the return to the bridge on foot.
set -euo pipefail
cd "$(dirname "$0")/.."
edition=Nizong
count=300
extra=(-JinCiTinggenStudy)
if [[ ${1:-} == --zhuji || ${1:-} == --chihen ]]; then
    edition=Zhuji
    if [[ $1 == --chihen ]]; then
        edition=Chihen
        extra+=(-JinCiChihenStudy)
    else
        extra+=(-JinCiOldChihen)
    fi
    count=360
    extra+=(-JinCiZhujiStudy)
    shift
fi
if [[ $edition == Nizong && ${1:-} == --tinggen ]]; then edition=Tinggen; shift; fi
[[ ( $# == 1 || ( $# == 2 && ( $2 == --after-only || $2 == --timing || ( $edition != Nizong && $2 == --keys ) ) ) ) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] || {
    echo "Usage: bash Tools/nizong_study.sh [--tinggen|--zhuji|--chihen] NEW_LABEL [--after-only|--timing|--keys]"; exit 2;
}
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
base="Saved/$edition/$1"
mkdir -p "Saved/$edition"
mkdir "$base"
idle_editor() {
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
}
if [[ ${2:-} == --keys ]]; then
    # Reuse the actual side-door journey at reduced resolution. The second
    # run follows the rubbing route with no frame capture or CSV early exit.
    d="$base"
    if [[ $edition == Zhuji || $edition == Chihen ]]; then extra+=(-JinCiZhujiReturn); fi
    mkdir -p "$d/Canal/Saved/Yingui/after"
    idle_editor
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython "-UserDir=$d/Canal" -nosound \
      -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
      -ModelContextProtocolPort=8613 '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
      -RenderOffscreen -windowed -ResX=640 -ResY=400 -JinCiPortraits -JinCiYinguiStudy -benchmark -fps=30 -seconds=21 >"$d/canal.qa" 2>&1
    grep -E 'JC_YINGUI_USE|JC_YINGUI_ROUTE|JC_YINGUI_END|JC_FAIL' "$d/canal.qa"
    grep -q 'JC_YINGUI_END frames=270' "$d/canal.qa"
    grep -q 'JC_YINGUI_ROUTE step=314 .* enter=1 leave=0' "$d/canal.qa"
    grep -q 'LogExit: Exiting.' "$d/canal.qa"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$d/canal.qa"; then exit 1; fi
    idle_editor
    mkdir -p "$d/Keys/Saved"
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython "-UserDir=$d/Keys" -nosound \
      -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput \
      -ModelContextProtocolPort=8613 -nullrhi -JinCiProof -JinCiNizongStudy -JinCiNizongTiming "${extra[@]}" -benchmark -fps=30 -seconds=24 >"$d/keys.qa" 2>&1
    grep -q "JC_NIZONG_END frames=$count exposed=1 wet=0.00 high=0 page=1" "$d/keys.qa"
    grep -q 'LogExit: Exiting.' "$d/keys.qa"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$d/keys.qa"; then exit 1; fi
    exit 0
fi
runs=(after before)
if [[ ${2:-} == --timing ]]; then runs=(Base01 New02 New03 Base04); fi
for side in "${runs[@]}"; do
    idle_editor
    args=(-JinCiProof -JinCiNizongStudy)
    if [[ $edition == Zhuji || $edition == Chihen ]]; then
        args+=("${extra[@]}")
    elif [[ $edition == Tinggen ]]; then
        args+=(-JinCiOldZhuji)
        args+=(-JinCiTinggenStudy)
    else
        args+=(-JinCiOldTinggen)
    fi
    if [[ $side == before || $side == Base* ]]; then args+=("-JinCiOld$edition"); fi
    log="$base/$side.log"
    folder="$base/$side/Saved/Nizong"
    if [[ ${2:-} == --timing ]]; then
        # Match the foot contacts at 30 simulation steps/s, but time the GPU
        # without writing PNGs. Exclude stairs where the two paths separate.
        args+=(-JinCiNizongTiming -novsync "-ExecCmds=t.MaxFPS 0"
            -csvCaptureFrames=236 -csvCompression=0 -ExitAfterCsvProfiling)
    else
        mkdir -p "$folder"
    fi
    "$ed" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
        "-UserDir=$base/$side" -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages \
        -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613 \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -RenderOffscreen -windowed -ResX=1280 -ResY=800 "${args[@]}" \
        -benchmark -fps=30 -seconds=24 > "$log" 2>&1
    grep "JC_ZEMAI bed=" "$log"
    grep -q 'LogExit: Exiting.' "$log"
    if grep -E 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ ${2:-} == --timing ]]; then
        grep -q 'JC_NIZONG_RUN shot=1 step=110 ' "$log"
        continue
    fi
    grep "JC_NIZONG_END frames=$count exposed=1 wet=0.00 high=0 page=1" "$log"
    for ((frame=0;frame<count;frame++)); do
        printf -v image 'Nizong_%04d.png' "$frame"
        test -s "$folder/$image"
    done
    if [[ ${2:-} == --after-only ]]; then break; fi
done
