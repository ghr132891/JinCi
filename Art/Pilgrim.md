# 行泉使与镇水机关

> 历史原型记录。当前角色已使用[蒙皮骨架和九条动画](PilgrimRig.md)，下文的分件动作描述保留初版制作过程。

[角色源文件](JinCi_Pilgrim.blend)　·　[机关源文件](JinCi_Ritual.blend)　·　[UE 资产目录](../Content/Pilgrim)　·　[角色与操作设计](../Design/01-角色与操作.md)

## 为什么从背面设计

第三人称镜头沿着水面看向圣母殿。深靛色短袍与石地分开，肩上的朱色巾尾标记转身方向，衣背的铜环与脚下水纹呼应。长发盘起，减少遮挡。发簪、腰带、提花边、绑腿和鞋面均以模型和顶点色表达，色彩由 UE 材质读取。沈汀是本游戏的原创行泉使，年龄和来历属于虚构设定。

钟卫的铜铃轮廓与地下兽首共用青铜、漆面与蓝绿嵌饰。预警外环标出范围，内环向中心收拢，阵卫上方还显示倒计时。祭柱由固定石座和能独立转动的兽首组成，吻部与顶面箭头指向同一方向。青色升环表示可乘风的点，金环表示可操作的机关。

## 当前资产与代码

| 来源 | 组成 | 制作时的三角面数 |
| --- | --- | ---: |
| [角色](../Tools/pilgrim.py) | 腰、胸、头、巾尾和左右各五个肢体分件 | 91,924 |
| [机关](../Tools/ritual.py) | 铜铃阵卫、兽首、石座、警戒环、涟漪 | 103,570 |

表中按每个源网格各一份计数。场景会复用柱座、环和阵卫。共导入 19 个静态网格、7 个材质。Blender 原点和 FBX 关节偏移按厘米约定，生成脚本共享[建模与导出函数](../Tools/pilgrim_shapes.py)。

[程序动作](../Source/JinCi/PilgrimVisual.cpp)按关节原点组装角色，驱动呼吸、行走、跑动、腾空、施印、回响、闪避、受击和巾尾。分件之间没有连续蒙皮，脚掌也还没有坡面 IK。正式动画阶段保留角色胶囊与[动作时钟](../Source/JinCi/Resonance.h)，把姿态参数转接到骨骼网格与动画蓝图。应以动作时钟驱动判定，逐步把视觉接触点对齐判定帧。

[庭院运行代码](../Source/JinCi/Court.cpp)在单人游戏中复用同一套机关模型。六个独立碰撞体阻挡阵卫和柱子，跟随进度开关。旧版标记和穿过前殿的门框仅在游戏世界内隐藏。四张地图保留原始摆放，编辑状态不会显示运行时生成物。

## 复现

已有工程可直接使用提交的资产。只需看造型时，用下列命令输出预览与 FBX 到 Saved，现有 .blend 和 .uasset 不会被覆盖。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
for model in pilgrim ritual; do
  "$B" -b --factory-startup --python-exit-code 1 -P "Tools/$model.py" -- --preview
done
```

只有首次构建新目标时才用 `--publish` 同时写入源文件。生成脚本遇到同名源文件会退出。重新导入前在独立副本中准备空的 Content/Pilgrim，保留工程原有 Content/Blockout 和已编译的模块。先导入角色，再导入复用其材质的机关。命令行开关只在这两次导入时用于跳过构造器对尚未创建的网格的加载。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for model in pilgrim ritual; do
  "$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -ModelContextProtocolPort=8623 \
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
    -run=pythonscript -script="$PWD/Tools/${model}_import.py" -nullrhi -unattended \
    -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding || exit 1
done
```

最后从工程目录依次执行 `bash Tools/jinci.sh test`、`bash Tools/jinci.sh sneak` 和 `bash Tools/jinci.sh proof`。核查 JC_PARTS、两条路线的结尾和出生点、钟楼、祭柱、双杯画面。
