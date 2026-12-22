# 1.80　量泉

## 到南院试水

过水镜台后从南侧院口转入。石案两端有灯，中间是一高一低两只铜杯。第一次走进南院会记下线索，任何时候可按 **Tab** 回看。站在石案前按 **E**，看水流越过小杯杯沿。第二次按 **E**，起始水量变小。每次演示约 3.9 秒，结束后可以重复。

| 观察顺序 | 引水前 | 停流时 | 水流停下的原因 |
| --- | --- | --- | --- |
| 第一次 | 大杯 5，小杯 0 | 大杯 2，小杯 3 | 小杯先满 |
| 第二次 | 大杯 2，小杯 0 | 大杯 0，小杯 2 | 大杯先空 |

两次都能直接走开，继续沿院墙前往献殿。重复按键不会重置流动中的水。手记仍然只记录原有的南院线索，地宫双杯需要玩家自行操作。演示结束、离开区域或重读旅程，都不会把演示的杯量写进地宫。

## 1.261 泉案 · 量泉石案与接水波纹

从水镜台进入南院，先看两盏石灯之间的铜杯。走在石案正前方的空地上，目标栏会显示可选试水的按键和步行距离。按键随镜头朝向调整。若直走会擦过交互区，先按提示转动视角。出现 E 后可以轻按试水或按住俯看。沿院墙直接前进仍可离开，不影响手记、地宫双杯或通关。

[按键和距离](../Source/JinCi/Quanan.h)按离玩家最近的八方向走法计算。只在尚未开始试水、站在石案前方的地面时提示。交互半径仍为 4.75 米，距离指向圈内 45 厘米的落脚处，提前出现 E 就可以停。路径横向偏差超过 3.4 米时显示转向角度。进入范围后由原本的试水、引水和两次停流提示接管。

### 石案与水流

依据[庭院空间关系](Detail.md#实景依据与关卡取舍)和关卡原有的两盏灯与铜杯定位，保留长 5.34 米、宽 2.34 米的案面。水纹与承盘是为引泉演示设计的装饰。没有现场测绘。原有石案继续负责碰撞和承托，[新增石材饰面](../Source/JinCi/MeasureFlow.cpp)采用鱼沼石灰岩材质，束腰雕两道相交的浅水纹，接近地面的勒脚加深，杯脚外侧各有一圈带潮痕的浅盘。低处与案沿每道纹样采四段，浮雕采十六段，饰面从试作的 38,784 个三角形减到 21,312 个。新增一个无碰撞组件，未新增贴图。

按住 E 看小杯。水柱接触杯面后，落点下凹，周围形成一圈较亮的水脊。凹陷和亮边跟随落点与流速变化，接近杯沿时衰减，停流时消失。法线根据同一高度函数计算。沿用观泉水材质、原有容量与飞行时间，未增加杯面网格密度。水下铜壁与反射仍为近似表现。开发参数 `-JinCiOldQuanan` 可恢复 1.260 的石案、接水效果与提示。

### 泉案复测

编译 UE 5.9 后，从工程根目录使用新标签运行。检查脚本沿用 NumPy 和 Pillow。

```sh
tag=Table01
for mode in keys views timing; do
  bash Tools/quanan_study.sh "${tag}_$mode" "$mode" || break
  python3 -B Tools/quanan_check.py "Saved/Quanan/${tag}_$mode" "$mode" || break
done
```

键鼠回放从南院石道走到案前，检查 W+A、W+D、按提示用鼠标转向后按 W、轻按 E、按住 E 俯看和移动退出。画面对照每版 400 帧。第 3 帧观察两盏灯与池岸，第 40 帧看 E 交互接管，第 95 帧看石案轮廓，第 189、203、314 帧看落水点，第 243 帧看水流结束。两次演示最终水量依次为 2 与 3、0 与 2。

本机 Mac Development 在 1280 × 800 下关闭截图，按旧、新、新、旧各采样 520 帧，其中 400 帧逐帧核对角色、相机与水量。步行帧耗中位数依次为 12.08、12.15、12.18、12.38 毫秒，P95 为 12.92、12.69、13.00、13.35 毫秒。第一次俯看接水的中位帧耗为 8.70、8.87、8.78、8.63 毫秒，平均增加约 0.16 毫秒。仅覆盖本机和本路线，未测其他平台或发行包。

## 1.197 观泉

从南院石案前正常看过去，大杯的杯沿挡住水位。轻按 **E** 保留原来的第三人称演示。按住 **E** 超过 0.18 秒，镜头在 0.41 秒内移到石案斜上方，能同时看到倒出和接收的水量。松开 **E**，镜头在 0.29 秒内回到玩家视角。移动或明显转动鼠标也会退出俯看，继续按住不会重新进入。引水中途仍可再次按住 E 观察，水流沿用当次进度。

相机在原跟随视角与石案上方之间插值，保留玩家朝向和弹簧臂设置。只有南院演示收到实际 E 键按下才激活。镜头状态和演示水量都不会写入旅程。第一次观察小杯盛满后大杯还剩两份，第二次观察大杯空了、小杯还缺一份，这也是地宫双杯互倒的两种停止条件。

水面沿用原有杯内截面、飞行时间和每圈 48 段的网格。[水面材质](../Tools/guanquan_water.py)根据视线、波纹法线和折射方向近似计算铜壁落点，复用庭院倒影与矿物纹理。靠杯壁的水面略向上弯，水量降低时杯壁遮光增加。水柱、飞沫与杯面按顶点透明度通道区分。水下铜壁是计算得到的近似形状，无法实时反射角色。未增加相机实例、碰撞或纹理资源。

### 复测观泉

在工程根目录使用新标签启动三组独立用户目录。前两组同样按住 E，第二组用 `-JinCiOldGuanquan` 恢复原始水面与法线。第三组只轻按，并在引水中途加按一次。检查脚本需要 NumPy 和 Pillow。

```bash
bash Tools/jinci.sh build
bash Tools/guanquan_study.sh South01
python3 -B Tools/guanquan_check.py Saved/Guanquan/South01
clang++ -std=c++17 -Wall -Wextra -Werror Prep/UE59/test_spring_lesson.cpp -o Saved/Guanquan/South01/lesson
Saved/Guanquan/South01/lesson
```

已有材质默认只读验证。仅在缺少新材质时为下方命令追加 `-JinCiGuanquanApply`，再去掉该参数重新回读。实机对照另行检查 Metal 编译是否成功。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/guanquan_water.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

在 Mac UE 5.9 的精细地图上，每组采集 270 帧。按住 E 时，两次演示均进入俯看。第一次放开后，控制器偏航角保持在 −90°。第二次按住 E 同时按 D，角色向右移动约 38 厘米，镜头在松开 E 之前恢复。三组均只启动两次，结算量依次为 2 和 3、0 和 2，地宫杯量始终为零。

最初只强调水下铜锈时，停流后很难看出水线。最后一版加强了天空反光和贴近杯沿的窄高光。以同一俯视机位比较原水面和最终水面，选取 39 对画面，统计任一通道相差超过 8 级的像素。大杯和小杯取样区中位数分别为 43,083 和 11,269，顶部界面和石案对照区均为零。这里只核对差异范围，未单独测量 GPU 帧耗。完整通关和读档回归使用同一游戏模块，最后一次纯材质调色后另行重跑上述三组量泉操作。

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
