#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ($# == 1 || ($# == 2 && ($2 == chengli || $2 == chentong || $2 == qushi || $2 == runpo || $2 == shuxing || $2 == xingye || $2 == piaoxing || $2 == huilan || $2 == luoxing || $2 == yuanxing || $2 == xingzhi || $2 == yunbian || $2 == caifang || $2 == fangying || $2 == helin))) && $1 =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}$ ]] ||
    { echo "Usage: bash Tools/quying_study.sh NEW_LABEL [chengli|chentong|qushi|runpo|shuxing|xingye|yuanxing|xingzhi|yunbian|caifang|fangying|helin|luoxing|piaoxing|huilan]"; exit 2; }
series=Quying
view=(-JinCiQuyingStudy -JinCiOldQutai)
stamp='JC_QUYING_END frames=34'
seconds=20
case ${2:-} in
    chengli) series=Chengli; view=(-JinCiQuyingStudy -JinCiOldChentong) ;;
    chentong) series=Chentong; view=(-JinCiChentongStudy -JinCiVerifyBeds -JinCiOldQushi)
        stamp='JC_CHENTONG_END frames=15'; seconds=25 ;;
    qushi) series=Qushi; view=(-JinCiQushiStudy -JinCiVerifyBeds -JinCiOldRunpo)
        stamp='JC_QUSHI_END frames=19'; seconds=31 ;;
    shuxing) series=Shuxing; view=(-JinCiShuxingStudy -JinCiVerifyBeds -JinCiOldXingye)
        stamp='JC_SHUXING_END frames=33'; seconds=19 ;;
    xingye) series=Xingye; view=(-JinCiShuxingStudy -JinCiVerifyBeds -JinCiOldYuanxing)
        stamp='JC_SHUXING_END frames=33'; seconds=19 ;;
    huilan) series=Huilan; view=(-JinCiShuxingStudy -JinCiPiaoxingStudy -JinCiHuilanStudy -JinCiVerifyBeds -JinCiOldXingzhi)
        stamp='JC_SHUXING_END frames=33'; seconds=19 ;;
    piaoxing) series=Piaoxing; view=(-JinCiShuxingStudy -JinCiPiaoxingStudy -JinCiVerifyBeds -JinCiOldQucao)
        stamp='JC_SHUXING_END frames=33'; seconds=19 ;;
    luoxing) series=Luoxing; view=(-JinCiShuxingStudy -JinCiLuoxingStudy -JinCiVerifyBeds -JinCiOldPiaoxing)
        stamp='JC_SHUXING_END frames=33'; seconds=19 ;;
    helin) series=Helin; view=(-JinCiYunbianStudy -JinCiCaifangStudy -JinCiVerifyBeds -JinCiOldBaiyu)
        stamp='JC_CAIFANG_END frames=12'; seconds=22 ;;
    fangying) series=Fangying; view=(-JinCiYunbianStudy -JinCiCaifangStudy -JinCiOldHelin)
        stamp='JC_CAIFANG_END frames=12'; seconds=22 ;;
    caifang) series=Caifang; view=(-JinCiYunbianStudy -JinCiCaifangStudy -JinCiOldFangying)
        stamp='JC_CAIFANG_END frames=12'; seconds=22 ;;
    yunbian) series=Yunbian; view=(-JinCiYunbianStudy -JinCiOldCaifang)
        stamp='JC_YUNBIAN_END frames=8'; seconds=16 ;;
    xingzhi) series=Xingzhi; view=(-JinCiShuxingStudy -JinCiYuanxingStudy -JinCiXingzhiStudy -JinCiVerifyBeds -JinCiOldYunbian)
        stamp='JC_SHUXING_END frames=33'; seconds=19 ;;
    yuanxing) series=Yuanxing; view=(-JinCiShuxingStudy -JinCiYuanxingStudy -JinCiVerifyBeds -JinCiOldLuoxing)
        stamp='JC_SHUXING_END frames=33'; seconds=19 ;;
    runpo) series=Runpo; view=(-JinCiQushiStudy -JinCiVerifyBeds -JinCiOldShuxing)
        stamp='JC_QUSHI_END frames=19'; seconds=31 ;;
esac
base="Saved/$series/$1"
mkdir -p "Saved/$series"
mkdir "$base"
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
JINCI_PLAY_TOOLS=0
source Tools/standalone.sh
for run in after before; do
    # Leave the project browser alone. Never run two game sessions together.
    for pid in $(pgrep -x UnrealEditor || true); do
        if [[ $(ps -p "$pid" -o command=) != "$ED" ]] ||
            lsof -p "$pid" -Fn 2>/dev/null | grep -F "$PWD/Binaries/Mac/" |grep UnrealEditor-JinCi >/dev/null; then
            echo "Editor already running a project"
            exit 1
        fi
    done
    profile=("${view[@]}")
    if [[ $run == before ]]; then profile+=("-JinCiOld$series"); fi
    if [[ $series == Helin && ( $run == after || ${JINCI_HELIN_CONTROL:-0} == 1 ) ]]; then
        profile+=(-AsyncStaticMeshCompilation=0)
    fi
    log="$base/$run.log"
    mkdir "$base/$run"
    echo "$run"
    "$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail "${jinci_standalone_args[@]}" \
        "-UserDir=$base/$run" -windowed -JinCiPortraits "${profile[@]}" \
        -benchmark -fps=30 -seconds="$seconds" -ResX=1400 -ResY=850 -RenderOffscreen \
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False' \
        -nosound -unattended -NoSplash -NoLiveCoding -NoScreenMessages -stdout \
        -FullStdOutLogOutput -ModelContextProtocolPort=8613 >"$log" 2>&1
    grep -q 'LogExit: Exiting.' "$log"
    grep -F "$stamp" "$log"
    if grep -Eq 'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag' "$log"; then exit 1; fi
done
