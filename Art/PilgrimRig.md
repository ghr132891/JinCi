# 行泉使沈汀 · 骨骼与动作

从[原始角色模型](JinCi_Pilgrim.blend)恢复中立姿态，将十四件模型合并为一张蒙皮网格。打开[骨架源文件](JinCi_PilgrimRig.blend)可在 Blender 动作编辑器切换九条动作。打开工程后可直接从 [UE 资源目录](../Content/PilgrimRig)查看 SK_ShenTing、SK_ShenTing_Skeleton 和 A_ST 系列动画。原始静态网格继续保留，原稿的材质未改动。

## 网格与绑定

- 角色面朝 +X，1 个场景单位等于 1 厘米。Blender 以 +Y 为左，进入 UE 时翻转 Y。角色胶囊中心为原点，鞋底高度 −90 厘米。
- 21 根骨骼包括根、腰、胸、背、颈、头、三节飘带，以及左右两组上臂、前臂、手、大腿、小腿和足。头、铜饰、腰扣等硬质区域保持形状。袖口、膝弯、衣襟、靴筒与飘带沿关节过渡。
- Blender 端 48,666 个顶点中 12,231 个由两根骨骼共同驱动。所有点权重和为 1。UE 网格共 91,924 个三角面、四个材质分区，保留服饰顶点色、布纹 UV、金属和漆面。
- 动作以 60 Hz 采样，UE 中由[角色动作组件](../Source/JinCi/PilgrimVisual.cpp)按游戏时钟混合。大位移由角色移动组件负责。动画中根位置固定，步态由行进距离驱动，缓行和跑动共享摆腿相位。起跳和长风场使用同一条腾空动作，风场中保持收腿姿态。

| 动作 | 动画名 | 关键约束 |
| --- | --- | --- |
| 待机 | A_ST_Idle | 3 秒循环，肩背和巾尾随呼吸起伏 |
| 缓行、跑动 | A_ST_Walk、A_ST_Run | 每周期 168、258 厘米。用腿长与支撑、摆动两段足迹计算膝角 |
| 起跳 | A_ST_Jump | 非对称收腿、展臂，落地转回当前步态 |
| 闪避 | A_ST_Dodge | 降重心并侧倾，游戏位移由角色胶囊判定 |
| 施印、回响 | A_ST_Seal、A_ST_Echo | 右手前伸，左手迎波。施印约在动作三分之一处到达最大伸展 |
| 负伤、饮泉 | A_ST_Hurt、A_ST_Drink | 受击时躯干后仰，饮泉抬手。回复与次数消耗取决于游戏逻辑 |

本次校验覆盖 21 个参考骨位和 9 段动画共 1,806 个关节位置样本。导入后与 Blender 世界坐标相比，最大偏差小于 0.01 厘米。

当前仍使用原稿的分层衣片，极端扭转时可能穿插。尚无坡地自适应足部 IK、指骨表情、披巾物理模拟或单独的泉囊道具动画。

## 复查与重建

已提交源文件和 UE 资产，正常试玩无需重复导入。从工程根目录执行下列命令会在 Saved/Rig 生成 FBX、骨位采样与预览，并通过独立 UE 命令行进程检查已有资产。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_rig.py -- --preview
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiInspectRig -ModelContextProtocolPort=8624 \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/pilgrim_rig_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding
```

在干净副本中重建时保留 Art/JinCi_Pilgrim.blend 和原版 Content/Pilgrim 目录。创建新源文件使用 `--publish`，遇到已有同名源文件会退出。仅对空的 Content/PilgrimRig 目录去掉 `-JinCiInspectRig` 执行首次导入。导入时使用 `-JinCiImportPilgrim` 临时跳过构造阶段加载网格。
