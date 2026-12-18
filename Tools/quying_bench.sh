#!/bin/bash
# Keep the same channel camera, scene and render mode across both editions.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ($# == 1 || $# == 2) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/quying_bench.sh NEW_LABEL [qutai|yuantai|chengli|chentong|qushi|runpo|shuxing|xingye|yuanxing|luoxing|piaoxing|qucao|yeshao|huilan]"; exit 2; }
order=(before1 after1 after2 before2)
mode=${2:-quying}
if [[ $mode == *-reverse ]]; then order=(after1 before1 before2 after2); fi
channel='JC_ART_CAMERA eye=X=-28048.000 Y=-166.000 Z=3728.000 target=X=-27900.000 Y=-63.000 Z=3594.000 fov=58.0'
west='JC_ART_CAMERA eye=X=-27946.000 Y=-943.000 Z=3632.000 target=X=-28048.000 Y=-995.000 Z=3611.000 fov=58.0'
camera=$channel
tree_view=0
case ${mode%-reverse} in
    quying) series=Quying; view=(-JinCiChannelBench -JinCiOldQutai) ;;
    qutai) series=Qutai; camera=$west; view=(-JinCiQutaiBench -JinCiOldChengli) ;;
    yuantai) series=Yuantai; camera=$west; view=(-JinCiQutaiBench -JinCiOldChengli -JinCiYuantai) ;;
    chengli) series=Chengli; view=(-JinCiChannelBench -JinCiOldChentong) ;;
    chentong) series=Chentong; view=(-JinCiChannelBench -JinCiOldQushi) ;;
    qushi) series=Qushi; camera=$west; view=(-JinCiQutaiBench -JinCiOldRunpo) ;;
    runpo) series=Runpo; camera=$west; view=(-JinCiQutaiBench -JinCiOldShuxing) ;;
    huilan)
        tree_view=1
        series=Huilan
        view=(-JinCiHuilanBench -JinCiOldXingzhi)
        camera='JC_ART_CAMERA eye=X=-28013.000 Y=-412.000 Z=3647.000 target=X=-27925.000 Y=-809.000 Z=3594.000 fov=36.0' ;;
    qucao|yeshao)
        tree_view=1
        series=Yeshao
        view=(-JinCiQutaiBench -JinCiOldHuilan)
        if [[ ${mode%-reverse} == qucao ]]; then
            series=Qucao
            view+=(-JinCiOldYeshao)
        fi
        camera=$west ;;
    piaoxing)
        tree_view=1
        series=Piaoxing
        view=(-JinCiPiaoxingBench -JinCiOldQucao)
        camera='JC_ART_CAMERA eye=X=-27963.000 Y=-1065.000 Z=3681.000 target=X=-27832.000 Y=-1460.000 Z=3594.000 fov=66.0' ;;
    luoxing)
        tree_view=1
        series=Luoxing
        view=(-JinCiLuoxingBench -JinCiOldPiaoxing)
        camera='JC_ART_CAMERA eye=X=-27670.000 Y=-988.000 Z=3762.000 target=X=-27270.000 Y=-1410.000 Z=3638.000 fov=72.0' ;;
    yuanxing)
        tree_view=1
        series=Yuanxing
        view=(-JinCiYuanxingBench -JinCiOldLuoxing)
        camera='JC_ART_CAMERA eye=X=-29460.000 Y=-1360.000 Z=3770.000 target=X=-27234.000 Y=-1490.000 Z=3975.000 fov=83.0' ;;
    shuxing|xingye)
        tree_view=1
        series=Xingye
        view=(-JinCiShuxingBench -JinCiOldYuanxing)
        if [[ ${mode%-reverse} == shuxing ]]; then
            series=Shuxing
            view+=(-JinCiOldXingye)
        fi
        camera='JC_ART_CAMERA eye=X=-27960.000 Y=-745.000 Z=3768.000 target=X=-27234.000 Y=-1490.000 Z=4010.000 fov=61.0' ;;
    *) echo "Unknown edition: $mode"; exit 2 ;;
esac
base="Saved/$series/$1"
mkdir -p "Saved/$series"
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
for name in "${order[@]}"; do
    if pgrep -x UnrealEditor >/dev/null; then echo "Editor already running"; exit 1; fi
    old=""
    bank_faces=75936
    material=M_QuyingWater
    if [[ $series == Chentong || $series == Qushi || $series == Runpo || $tree_view == 1 ]]; then material=M_ChengliWater; fi
    if [[ $name == before* ]]; then
        old="-JinCiOld$series"
        if [[ $series == Quying ]]; then material=M_SuhenWater; fi
    elif [[ $series == Chengli ]]; then
        material=M_ChengliWater
    fi
    log="$base/$name.log"
    echo "$name"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        ${old:+"$old"} -JinCiCourt -JinCiQuantingBench "${view[@]}" -JinCiBench -JinCiChuguangProbe \
        -windowed -ResX=1920 -ResY=1080 -RenderOffscreen -novsync "-ExecCmds=t.MaxFPS 0" \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout \
        -FullStdOutLogOutput -ModelContextProtocolPort=8613 -csvCaptureFrames=520 \
        -csvCompression=0 -ExitAfterCsvProfiling >"$log" 2>&1
    grep -Fq 'JC_BENCH point=springs input=0 save=0' "$log"
    grep -Fq "$camera" "$log"
    if [[ $series == Yuantai && $name == after* ]]; then
        grep -Fq 'JC_YUANTAI pairs=6 full=75936 reduced=22224' "$log"
        grep -Eq 'JC_YUANTAI_LOD far=[1-6] saved=[1-9]' "$log"
    elif grep -q 'JC_YUANTAI ' "$log"; then exit 1; fi
    if [[ $tree_view == 1 ]]; then
        faces=1803730
        if [[ $series == Shuxing && $name == before* ]]; then faces=1786370; fi
        if [[ $series == Yuanxing || ($series == Xingye && $name == after*) ]]; then faces=1907890; fi
        if [[ $series == Huilan ]]; then
            faces=1986130
            bank_faces=130176
            water=M_PiaoxingWater
            if [[ $name == after* ]]; then water=M_HuilanWater; fi
            grep -Fq 'JC_YUANXING_LOD far=0 reset=1 x=-28013 y=-412 fov=36.0' "$log"
            grep -Fq "JC_PIAOXING channel=-27900 vertices=468 triangles=600 water=$water leaf=M_PiaoxingLeaf collision=0" "$log"
        elif [[ $series == Qucao || $series == Yeshao ]]; then
            faces=1931890
            grep -Fq 'JC_YUANXING_LOD far=0 reset=1 x=-27946 y=-943 fov=58.0' "$log"
            grep -Fq 'JC_PIAOXING channel=-27900 vertices=468 triangles=600 water=M_PiaoxingWater leaf=M_PiaoxingLeaf collision=0' "$log"
            if [[ $series == Yeshao && $name == after* ]]; then
                faces=1986130
                bank_faces=130176
            elif [[ $series == Yeshao || $name == after* ]]; then
                faces=2004466
                bank_faces=148512
            fi
        elif [[ $series == Piaoxing ]]; then
            faces=1931890
            grep -Fq 'JC_YUANXING patch=1 full=100800 reduced=33600' "$log"
            grep -Fq 'JC_YUANXING_LOD far=0 reset=1 x=-27963 y=-1065 fov=66.0' "$log"
            grep -Fq 'JC_LUOXING leaves=480 bank=80 vertices=18720 triangles=24000' "$log"
            if [[ $name == after* ]]; then
                grep -Fq 'JC_PIAOXING channel=-27900 vertices=468 triangles=600 water=M_PiaoxingWater leaf=M_PiaoxingLeaf collision=0' "$log"
            elif grep -q 'JC_PIAOXING ' "$log"; then exit 1; fi
        elif [[ $series == Luoxing ]]; then
            faces=1907890
            grep -Fq 'JC_YUANXING patch=1 full=100800 reduced=33600' "$log"
            grep -Fq 'JC_YUANXING_LOD far=0 reset=1 x=-27670 y=-988 fov=72.0' "$log"
            if [[ $name == after* ]]; then
                faces=1931890
                grep -Fq 'JC_LUOXING leaves=480 bank=80 vertices=18720 triangles=24000' "$log"
            elif grep -q 'JC_LUOXING ' "$log"; then exit 1; fi
        elif [[ $series == Yuanxing && $name == after* ]]; then
            grep -Fq 'JC_YUANXING patch=1 full=100800 reduced=33600' "$log"
            grep -Fq 'JC_YUANXING_LOD far=1 reset=1 x=-29460 y=-1360 fov=83.0' "$log"
        elif grep -q 'JC_YUANXING ' "$log"; then exit 1; fi
        grep -Fq "JC_GARDEN_ZONE zone=walk batches=40 triangles=$faces ready=1" "$log"
    fi
    if [[ $tree_view == 1 || ($series == Runpo && $name == after*) ]]; then
        grep -Fq 'JC_RUNPO slopes=228 triangles=5472 material=M_XiliBank invalid=0' "$log"
    elif grep -q 'JC_RUNPO ' "$log"; then exit 1; fi
    if [[ $tree_view == 1 || $series == Runpo || ($series == Qushi && $name == after*) ]]; then
        grep -Fq 'JC_QUSHI sections=4 stones=228 triangles=19152 material=M_XiliBank invalid=0' "$log"
    elif grep -q 'JC_QUSHI ' "$log"; then exit 1; fi
    if [[ $tree_view == 1 || $series == Runpo || $series == Qushi || ($series == Chentong && $name == after*) ]]; then
        grep -Fq 'JC_CHENTONG sections=4 edges=6 pieces=318 triangles=17808 material=M_WenjinBrass invalid=0' "$log"
    elif grep -q 'JC_CHENTONG ' "$log"; then exit 1; fi
    if [[ $tree_view == 1 || $series == Runpo || $series == Qushi || $series == Chentong || $series == Chengli || $series == Yuantai || ($series == Qutai && $name == after*) ]]; then
        grep -Fq "JC_QUTAI beds=96 tufts=132 grains=144 triangles=$bank_faces" "$log"
    elif grep -q 'JC_QUTAI ' "$log"; then exit 1; fi
    grep -Fq "JC_SUHEN channels=3 traces=16 material=$material" "$log"
    grep -Fq 'LogExit: Exiting.' "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material' "$log"; then exit 1; fi
    profile=$(sed -nE 's|^.*Writing CSV to file : .*/CSV/(Profile[[:alnum:]_().-]*\.csv)[[:space:]]*$|\1|p' "$log")
    [[ -n "$profile" && "$profile" != *$'\n'* ]]
    cp "$HOME/Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling/CSV/$profile" "$base/$name.csv"
done
python3 -B Tools/zhenxi_check.py "$base"/*.csv
python3 -B Tools/frame_report.py --fixed-view "$base"/*.csv
for side in before after; do
    python3 -B Tools/frame_report.py --fixed-view --pool "$base/$side"*.csv
done
