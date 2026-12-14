# 行泉使沈汀 · 骨骼与动作

从[原始角色模型](JinCi_Pilgrim.blend)恢复中立姿态，将十四件模型合并为一张蒙皮网格。打开[骨架源文件](JinCi_PilgrimRig.blend)可在 Blender 动作编辑器切换九条动作。打开工程后可直接从 [UE 资源目录](../Content/PilgrimRig)查看 SK_ShenTing、SK_ShenTing_Skeleton 和 A_ST 系列动画。原始静态网格继续保留，原稿的材质未改动。

## 网格与绑定

- 角色面朝 +X，1 个场景单位等于 1 厘米。Blender 以 +Y 为左，进入 UE 时翻转 Y。角色胶囊中心为原点，鞋底高度 −90 厘米。
- 21 根骨骼包括根、腰、胸、背、颈、头、三节飘带，以及左右两组上臂、前臂、手、大腿、小腿和足。头、铜饰、腰扣等硬质区域保持形状。袖口、膝弯、衣襟、靴筒与飘带沿关节过渡。
- Blender 端 48,666 个顶点中 12,231 个由两根骨骼共同驱动。所有点权重和为 1。UE 网格共 91,924 个三角面、四个材质分区，保留服饰顶点色、布纹 UV、金属和漆面。
- 动作以 60 Hz 采样，UE 中由[角色动作组件](../Source/JinCi/PilgrimVisual.cpp)按游戏时钟混合。大位移由角色移动组件负责。动画中根位置固定，缓行和跑动共享摆腿相位。起跳和长风场使用同一条腾空动作，风场中保持收腿姿态。

| 动作 | 动画名 | 关键约束 |
| --- | --- | --- |
| 待机 | A_ST_Idle | 3 秒循环，肩背和巾尾随呼吸起伏 |
| 缓行、跑动 | A_ST_Walk、A_ST_Run | 每周期 168、258 厘米。用腿长与支撑、摆动两段足迹计算膝角 |
| 起跳 | A_ST_Jump | 非对称收腿、展臂，落地转回当前步态 |
| 闪避 | A_ST_Dodge | 降重心并侧倾，游戏位移由角色胶囊判定 |
| 施印、回响 | A_ST_Seal、A_ST_Echo | 右手前伸，左手迎波。施印约在动作三分之一处到达最大伸展 |
| 负伤、饮泉 | A_ST_Hurt、A_ST_Drink | 受击时躯干后仰，饮泉抬手。回复与次数消耗取决于游戏逻辑 |

本次校验覆盖 21 个参考骨位和 9 段动画共 1,806 个关节位置样本。导入后与 Blender 世界坐标相比，最大偏差小于 0.01 厘米。

## 运行时动作修正

1. **步幅与支撑脚。** 逐帧测量胶囊的水平位移。缓行、过渡和跑动在稳定速度 240、420、600 厘米/秒时，每个完整步态周期分别前进 168、213、258 厘米。右脚在周期起点接地，左脚晚半个周期。缓行和跑动支撑期分别取自导出脚本的 49% 和 29.5%。支撑时保留脚的世界位置，横向修正最多 5 厘米。闪避、腾空、跨场景传送时释放足部约束。
2. **地面贴合。** 先扣除导入时的足骨参考旋转，沿靴子的实际朝向探测。鞋底在踝下 10 厘米，脚跟探点在踝后 4.7 厘米，前掌探点在踝前 15.3 厘米。支撑权重大于 0.25 时同时检查两端，低摆时只探随动作翘起的前掌，完全离开地面的高摆脚跳过探测。双脚着地时合计每帧最多四次短射线。大腿长 43 厘米，小腿长 38 厘米，膝盖沿原动作的弯曲方向求解，腰部协同降低。向上修正限 32 厘米，向下限 19 厘米。
3. **跳跃与落地。** 下降时每帧做一次地面探测，按落速、重力与剩余高度估计触地时间，提前伸腿。落地后约 0.066 秒达到最大缓冲，约 0.295 秒恢复。短暂离地和低速小台阶会衰减缓冲。移动施印和回响时保留腿部步态，技能命中与回响窗口仍由战斗时钟判定。
4. **披巾与黑鳞蓑衣。** 根据速度、转向和落地冲量计算两级阻尼。先在躯干坐标中求偏转，再换算到 Scarf、Ribbon、Hem 的父骨空间。蓑衣肩扣跟随脊背，衣身与垂边分别延迟响应。

### 坡面与跨阶

每个命中点沿碰撞面的坡度推算踝部应有的高度。连续斜坡的两端通常会得到相同结果，融合两端坡度即可贴合。跨越台阶时，两个结果相差超过 1 厘米，或纵横任一方向的坡度差超过 0.1，就选择较高的有效踏面，避免把两级阶梯连成陡坡。只有一端落在实体上时沿用该端的支撑面。落脚时会剔除墙面、起点穿入几何体的命中，以及相对胶囊底部过低或过高的表面。

支撑权重大于 0.95 且连续两帧目标世界高度相差不到 2 厘米时，踝部先抵消胶囊升降，再对剩余误差进行阻尼修正。这样角色踏上一级台阶、胶囊随后升高时，落稳的脚不会跟着再抬一次。腾空或传送会清除此状态。

窄到仅能托住足弓的石条可能落在两个探点之间。两端都没有有效支撑时，脚会渐退到原动作。高差超出腿部伸展范围的临边仍可能悬脚。当前仍使用分层衣片和程序化摆动，未做布料碰撞，急转时衣片可能穿插。指骨表情和独立泉囊道具动画尚未制作。

## 复查与重建

可从工程根目录运行[动作数学测试](../Prep/UE59/test_pilgrim_motion.cpp)。测试覆盖 24、30、60、90、120、144 帧/秒下的跨阶与胶囊升降，以及单端支撑、纵横坡面、远处无效地面、三种稳定步速、腾空与着地、衣摆回稳和 1,025 组腿部伸展距离。实机复查可在山门浅渠缓行、北院斜坡转向，再到圣母殿分别沿 14 厘米低阶和 24 厘米末级上下行，中途停步并施印，观察前后脚高度。离线测试不含 UE 地面碰撞或最终画面。

```bash
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic \
  Prep/UE59/test_pilgrim_motion.cpp -o /tmp/jinci-pilgrim-animation-test
/tmp/jinci-pilgrim-animation-test
```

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
