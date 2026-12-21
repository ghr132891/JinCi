#!/bin/bash
# Offline readback and matched Mac standalone comparisons. No player saves.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 2 && $2 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,50}$ ]] ||
    { echo 'Usage: bash Tools/gate_sky.sh images|bench|bake|fallback|leaves|leaves-bench|branches|branches-bench|branches-reverse|boards-bench|boards-reverse|beams-bench|beams-reverse|casts-bench|casts-reverse|helin-bench|helin-gate-reverse|baiyu-bench|baiyu-reverse|baimai-bench|baimai-reverse|lianxi-bench|lianxi-reverse|puwen-bench|puwen-reverse|pujing-bench|pujing-reverse|puqing-bench|puqing-reverse|lianpan-bench|lianpan-reverse|lianyao-bench|lianyao-reverse NEW_LABEL'; exit 2; }
study=GateSky
modeName=$1
baseline=-JinCiOldGateSky
case "$1" in
    leaves|leaves-bench) study=Chuye; baseline=-JinCiOldChuye ;;
    lianyao-bench|lianyao-reverse) study=Lianyao; baseline=-JinCiOldLianyao ;;
    lianpan-bench|lianpan-reverse) study=Lianpan; baseline=-JinCiOldLianpan ;;
    puqing-bench|puqing-reverse) study=Puqing; baseline=-JinCiOldPuqing ;;
    pujing-bench|pujing-reverse) study=Pujing; baseline=-JinCiOldPujing ;;
    puwen-bench|puwen-reverse) study=Puwen; baseline=-JinCiOldPuwen ;;
    lianxi-bench|lianxi-reverse) study=Lianxi; baseline=-JinCiOldLianxi ;;
    baimai-bench|baimai-reverse) study=Baimai; baseline=-JinCiOldBaimai ;;
    baiyu-bench|baiyu-reverse) study=Baiyu; baseline=-JinCiOldBaiyu ;;
    helin-bench|helin-gate-reverse) study=Helin; baseline=-JinCiOldHelin ;;
    casts-bench|casts-reverse) study=Fangying; baseline=-JinCiOldFangying ;;
    beams-bench|beams-reverse) study=Caifang; baseline=-JinCiOldCaifang ;;
    boards-bench|boards-reverse) study=Yunbian; baseline=-JinCiOldYunbian ;;
    branches|branches-bench|branches-reverse) study=Xingzhi; baseline=-JinCiOldXingzhi ;;
esac
case "$1" in
    leaves|branches) modeName=images ;;
    leaves-bench|branches-bench|branches-reverse|boards-bench|boards-reverse|beams-bench|beams-reverse|casts-bench|casts-reverse|helin-bench|helin-gate-reverse|baiyu-bench|baiyu-reverse|baimai-bench|baimai-reverse|lianxi-bench|lianxi-reverse|puwen-bench|puwen-reverse|pujing-bench|pujing-reverse|puqing-bench|puqing-reverse|lianpan-bench|lianpan-reverse|lianyao-bench|lianyao-reverse) modeName=bench ;;
esac
base="Saved/$study/$2"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
mkdir -p "Saved/$study"
mkdir "$base"
common=("$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" -JinCiChuguangProbe
    -windowed -RenderOffscreen -ResX=1920 -ResY=1080 -novsync -nosound -unattended
    -NoSplash -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8613)
case "$modeName" in
    images)
        runs=(GateNew GateOld MenuOld MenuNew WaterNew WaterOld)
        frames=(9 54 180 246)
        if [[ $study == Chuye ]]; then
            runs=(MenuNew GateNew GateOld MenuOld)
            frames=(3 9 18 33 54 180 246)
        elif [[ $study == Xingzhi ]]; then
            runs=(GateNew GateOld)
            frames=(54 120 180 210 246)
        fi
        cmds=r.TextureStreaming
        for n in "${frames[@]}"; do
            cmds+=,
            for ((i=1;i<n;i++)); do cmds+="defer "; done
            cmds+="Shot filename=Frame$n -nosuffix"
        done
        mode=(-benchmark -fps=30 -seconds=9 "-ExecCmds=$cmds") ;;
    bench)
        runs=(GateOld1 GateNew1 GateNew2 GateOld2)
        if [[ $1 == *-reverse ]]; then runs=(GateNew1 GateOld1 GateOld2 GateNew2); fi
        mode=("-ExecCmds=t.MaxFPS 0" -csvCaptureFrames=520 -csvCompression=0 -ExitAfterCsvProfiling) ;;
    fallback)
        runs=(GateDisabled)
        mode=("-ini:Engine:[SystemSettings]:r.SkyLight.UsePreFiltered=0" -benchmark -fps=30 -seconds=8) ;;
    bake)
        runs=(GateBake)
        mode=(-JinCiBakeGateSky -benchmark -fps=30 -seconds=15) ;;
    *) exit 2 ;;
esac
for run in "${runs[@]}"; do
    # Leave the project browser alone. Never run two game sessions together.
    for pid in $(pgrep -x UnrealEditor || true); do
        if [[ $(ps -p "$pid" -o command=) != "$ED" ]] ||
            lsof -p "$pid" -Fn 2>/dev/null | grep -F "$PWD/Binaries/Mac/" |grep UnrealEditor-JinCi >/dev/null; then
            echo "Editor already running a project"
            exit 1
        fi
    done
    view=()
    if [[ $run != Menu* ]]; then
        view+=(-JinCiCourt -JinCiQuantingBench -JinCiBench)
        if [[ $study == Yunbian || $study == Caifang || $study == Fangying || $1 == helin-bench ]]; then view+=(-JinCiWenjinBench)
        elif [[ $study == Lianpan || $study == Lianyao ]]; then view+=(-JinCiLianpanBench)
        elif [[ $study == Pujing || $study == Puqing ]]; then view+=(-JinCiPujingBench)
        elif [[ $study == Puwen ]]; then view+=(-JinCiPuwenBench)
        elif [[ $study == Lianxi ]]; then view+=(-JinCiLianxiBench)
        elif [[ $study == Baiyu || $study == Baimai ]]; then view+=(-JinCiBaishaoBench)
        elif [[ $run == Water* ]]; then view+=(-JinCiHuilanBench)
        else view+=(-JinCiYuanxingBench); fi
    fi
    if [[ $study == Lianyao ]]; then view+=(-JinCiOldQuanbai); fi
    if [[ $study == Lianpan ]]; then view+=(-JinCiOldLianyao); fi
    if [[ $study == Puqing ]]; then view+=(-JinCiOldLianpan); fi
    if [[ $study == Pujing ]]; then view+=(-JinCiOldPuqing); fi
    if [[ $study == Puwen ]]; then view+=(-JinCiOldPujing); fi
    if [[ $study == Lianxi ]]; then view+=(-JinCiOldPuwen); fi
    if [[ $study == Baimai ]]; then view+=(-JinCiOldLianxi); fi
    if [[ $study == Baiyu ]]; then view+=(-JinCiOldBaimai); fi
    if [[ $study == Helin ]]; then view+=(-JinCiOldBaiyu); fi
    if [[ $study == Fangying ]]; then view+=(-JinCiOldHelin); fi
    if [[ $study == Xingzhi ]]; then view+=(-JinCiOldYunbian); fi
    if [[ $study == Yunbian ]]; then view+=(-JinCiOldCaifang); fi
    if [[ $study == Caifang ]]; then view+=(-JinCiOldFangying); fi
    if [[ $run == *Old* ]]; then
        view+=("$baseline")
    fi
    # Optionally hold mesh compilation constant to isolate the batch itself.
    if [[ $study == Helin && ( $run == *New* || ${JINCI_HELIN_CONTROL:-0} == 1 ) ]]; then
        view+=(-AsyncStaticMeshCompilation=0)
    fi
    if [[ $modeName != bench ]]; then mkdir "$base/$run"; view+=("-UserDir=$base/$run"); fi
    if [[ $1 == bake ]]; then mkdir -p "$base/$run/Saved/GateSky"; fi
    log="$base/$run.log"
    echo "$run"
    "$ED" "${common[@]}" "${view[@]}" "${mode[@]}" >"$log" 2>&1 || { tail -12 "$log";exit 1; }
    grep -Fq 'LogExit: Exiting.' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    if [[ $study == Lianpan || $study == Lianyao ]]; then
        faces=2056260
        if [[ $study == Lianpan && $run == *Old* ]]; then faces=2013420; fi
        grep -Fq "JC_GARDEN_ZONE zone=walk batches=40 triangles=$faces" "$log"
        grep -Fq 'JC_ART_CAMERA eye=X=-12303.000 Y=-6434.000 Z=3658.000 target=X=-12303.000 Y=-6280.000 Z=3604.000 fov=53.0' "$log"
        grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
    elif [[ $study == Pujing || $study == Puqing ]]; then
        grep -Fq "JC_GARDEN_ZONE zone=walk batches=40 triangles=2013420" "$log"
        grep -Fq 'JC_ART_CAMERA eye=X=-12236.000 Y=-6350.000 Z=3658.000 target=X=-12236.000 Y=-6110.000 Z=3596.000 fov=55.0' "$log"
        grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
    elif [[ $study == Puwen ]]; then
        faces=2013420
        if [[ $run == *Old* ]]; then faces=1994124; fi
        grep -Fq "JC_GARDEN_ZONE zone=walk batches=40 triangles=$faces ready=1" "$log"
        grep -Fq 'JC_ART_CAMERA eye=X=-12472.000 Y=-6210.000 Z=3733.000 target=X=-12291.000 Y=-6100.000 Z=3604.000 fov=57.0' "$log"
        grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
    elif [[ $study == Lianxi ]]; then
        surface=M_LianxiWater
        if [[ $run == *Old* ]]; then surface=M_QuanyiWater; fi
        grep -Fq "JC_QUANYI gauges=3 others=6 material=$surface" "$log"
        grep -Fq 'JC_ART_CAMERA eye=X=-13230.000 Y=-6800.000 Z=3720.000 target=X=-12200.000 Y=-7000.000 Z=3440.000 fov=53.0' "$log"
        grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
    elif [[ $study == Baiyu || $study == Baimai ]]; then
        faces=1986130
        if [[ $study == Baimai && $run == *New* ]]; then faces=1994124; fi
        grep -Fq 'JC_ART_CAMERA eye=X=-15800.000 Y=-5310.000 Z=3790.000 target=X=-15058.000 Y=-4740.000 Z=3840.000 fov=60.0' "$log"
        grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
        grep -Fq "JC_GARDEN_ZONE zone=walk batches=40 triangles=$faces ready=1" "$log"
    elif [[ $study == Helin ]]; then
        batch=1
        if [[ $run == *Old* ]]; then batch=0; fi
        grep -F "JC_HELIN batch=$batch patches=40 " "$log" |cut -c49-
        grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
        grep -Fq 'JC_FANGYING x=-18800 cores=5 ' "$log"
    elif [[ $study == Yunbian || $study == Caifang || $study == Fangying ]]; then
        grep -Fq 'JC_ART_CAMERA eye=X=-20730.000 Y=-56.000 Z=3780.000 target=X=-18990.000 Y=0.000 Z=3764.000 fov=69.0' "$log"
        grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
        if [[ $study == Caifang ]]; then
            if [[ $run == *New* ]]; then
                grep -Fq 'JC_CAIFANG x=-29300 beams=4' "$log"
                grep -Fq 'JC_CAIFANG x=-18800 beams=5' "$log"
            elif grep -q 'JC_CAIFANG x=' "$log"; then exit 1; fi
        fi
        if [[ $study == Fangying ]]; then
            if [[ $run == *New* ]]; then
                grep -Fq 'JC_FANGYING x=-29300 cores=4 faces=192 hidden=1 cast=1 collision=0' "$log"
                grep -Fq 'JC_FANGYING x=-18800 cores=5 faces=240 hidden=1 cast=1 collision=0' "$log"
            elif grep -q 'JC_FANGYING x=' "$log"; then exit 1; fi
        fi
        if [[ $run == *New* || $study == Caifang || $study == Fangying ]]; then
            for mesh in Gate Stage; do grep -Fq "JC_YUNBIAN mesh=SM_Yunbian$mesh " "$log"; done
        elif grep -q 'JC_YUNBIAN mesh=' "$log"; then exit 1; fi
    elif [[ $study == Xingzhi ]]; then
        grep -Fq 'JC_GATE_SKY active=1' "$log"
        grep -Fq 'JC_CHUYE menu=0' "$log"
        grep -F 'JC_YUANXING_LOD far=1 reset=1 x=-29460 y=-1360 fov=83.0' "$log"
    elif [[ $study == Chuye ]]; then
        grep -Fq 'JC_GATE_SKY active=1' "$log"
        if [[ $run == *New* ]]; then grep -F 'JC_CHUYE menu=' "$log"
        elif grep -q 'JC_CHUYE menu=' "$log"; then exit 1; fi
    elif [[ $run == *New* ]]; then grep -F 'JC_GATE_SKY active=1' "$log"
    elif grep -q 'JC_GATE_SKY active=' "$log"; then exit 1; fi
    if [[ $modeName == bench ]]; then
        profile=$(sed -nE 's|^.*Writing CSV to file : .*/CSV/(Profile[[:alnum:]_().-]*\.csv)[[:space:]]*$|\1|p' "$log")
        [[ -n "$profile" && "$profile" != *$'\n'* ]]
        cp "$HOME/Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling/CSV/$profile" "$base/$run.csv"
        python3 -B Tools/zhenxi_check.py "$base/$run.csv" |tail -1
    elif [[ $1 == fallback ]]; then
        grep -E 'JC_CHUGUANG frame=[0-9]+ sky=0' "$log" |head -1
    elif [[ $1 == bake ]]; then
        grep 'JC_GATE_SKY saved=' "$log"
        test -f "$base/$run/Saved/GateSky/Capture.jcsky"
    fi
done
if [[ $modeName == bench ]]; then python3 -B Tools/frame_report.py --fixed-view "$base"/*.csv; fi
