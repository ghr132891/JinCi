# 1.80　量泉

## 到南院试水

过水镜台后从南侧院口转入。石案两端有灯，中间是一高一低两只铜杯。第一次走进南院会记下线索，任何时候可按 **Tab** 回看。站在石案前按 **E**，看水流越过小杯杯沿。第二次按 **E**，起始水量变小。每次演示约 3.9 秒，结束后可以重复。

| 观察顺序 | 引水前 | 停流时 | 水流停下的原因 |
| --- | --- | --- | --- |
| 第一次 | 大杯 5，小杯 0 | 大杯 2，小杯 3 | 小杯先满 |
| 第二次 | 大杯 2，小杯 0 | 大杯 0，小杯 2 | 大杯先空 |

两次都能直接走开，继续沿院墙前往献殿。重复按键不会重置流动中的水。手记仍然只记录原有的南院线索，地宫双杯需要玩家自行操作。演示结束、离开区域或重读旅程，都不会把演示的杯量写进地宫。

## 场景与玩法

这组器物是为游戏机关设计的陈设。铜杯与石案沿用南院泉渠的配色，周身铸出莲瓣、双耳和分层底座。高杯与低杯各有五颗、三颗刻度珠。两杯内壁沿同一截面放样，尺度比约为 5∶3 的立方根。保留了石案的原碰撞体与两侧灯位，杯体和水面均不新增碰撞。

- [Blender 源码](../Tools/liangquan.py) 生成 47,448 个三角面的器物，杯口敞开。黄铜边和青铜杯身使用独立材质，叠加两档矿物纹理调节铜绿与粗糙度。
- [流量与容积](../Source/JinCi/SpringLesson.h) 用临时的 `Shrine` 执行地宫的倒水操作。根据内壁分段圆台的体积求水位，出水和入水之间保留水柱下落的时间。演示开始的 0.72 秒用于恢复本次初始杯量。
- [杯面和水柱](../Source/JinCi/MeasureFlow.cpp) 从铜嘴沿抛物线生成水柱，根据小杯实时水位确定落点，在落点生成涟漪和飞沫。杯面反射复用庭院环境贴图，无法实时映出玩家。水柱用截面近似，未模拟折射或完整流体。演示空闲时不重建网格。

## 复核

在工程根目录运行以下命令。短片验证使用 macOS 的 AVFoundation。

```sh
bash Tools/jinci.sh build
bash Tools/liangquan_study.sh
```

实机脚本在同一精细地图、同一坐标分别拍摄当前版本与开发参数 `-JinCiOldLiangquan` 下的旧场景。新场景通过模拟键盘的 **E** 进入正常交互流程，在第一次引水中途加按一次，再触发第二次。检查起止次数、结束杯量和地宫杯量，复核两种场景均获得南院线索。固定帧率用于重放，不代表运行帧率。

输出保存在本机的 `Saved/Liangquan/`。在 `before/` 和 `after/` 下比较 `Play.png`、`Flow_0064.png` 和 `Flow_0192.png`。短片 `Liangquan.mp4` 由新场景的 270 张 1280 × 800 图像编码，时长 9 秒。常规 `sneak` 路线另行检查玩家触发后直接离开，水流仍能自行停下。

### 源资产重建

仓库已包含可在 UE 中使用的资产。需要从空目录生成模型时，先运行 Blender 导出源网格，随后执行导入。已有模型会被保留。应用参数会重建本组的材质图并更新槽位，省略该参数可只校验已保存资产。

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/liangquan.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiLiangquanApply \
  -run=pythonscript -script="$PWD/Tools/liangquan_import.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```
