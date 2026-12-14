# 沈汀 · 黑鳞蓑衣

[组合源文件](JinCi_Cloak.blend)以相对路径链接同目录的 [沈汀动作源](JinCi_PilgrimRig.blend)。保留两个文件即可在 Blender 内检查背部比例。肩绳从右后侧埋入朱巾下缘，左肩留空让两片朱巾单独摆动。背面 69 片黑青漆鳞分 11 道铺设，铜玉水滴扣呼应沈汀发饰，侧边由双股绳绞合，底边收为 17 束染色蓑草。

## UE 附着

三件静态网格位于 `/Game/Cloak/`。复用沈汀的 Silk、Bronze、Lacquer 材质与顶点色。以下数值采用 UE 角色组件空间，单位 cm，+X 朝前，+Y 向右。每件枢轴位于悬挂处。三件合计 33,144 个三角面，LOD0 共 9 段。

| 网格 | 父组件 | 参考姿势绝对枢轴 | 相对位移 | 三角面 |
| --- | --- | --- | --- | ---: |
| SM_Yoke | Body，跟随 Spine | (-13, 6, 51) | 见下文 | 12,508 |
| SM_Mantle | SM_Yoke | (-21, 6, 34) | (-8, 0, -17) | 6,672 |
| SM_Fringe | SM_Mantle | (-26, 6, 12) | (-5, 0, -22) | 13,964 |

在 `FPilgrimVisual` 中将三件设为可移动，关闭碰撞、重叠和导航影响。Yoke 直接挂在 Body 下。使用姿势差去掉 FBX 导入时的骨骼轴向差异。在当前帧的骨骼动画混合完毕后，从 Spine 沿父链向 Root 依次用 `*=` 累积参考局部变换得到 Rest，用同样顺序累积 BoneSpaceTransforms 得到 Pose。Yoke 相对 Body 的变换为 `FTransform(FVector(-13,6,51)) * Rest.Inverse() * Pose`。显隐切换应传播至两件子组件。

下两件保持表中的相对位置，用负 Pitch 向身后掀起。Blender 检查使用以下动作值。Wind 取待机 0、走 0.33、跑 1，跳跃和闪避用半个正弦周期。受击值取 `clamp(min(t/0.13, (1-t)/0.6),0,1)`，其余动作置零。t 为动作相位。

- Mantle 的局部 Pitch 取 `-(2 + 10*Wind + 16*Hurt)` 度。
- Fringe 的局部 Pitch 取 `-(2 + 8*Wind + 8*Hurt + 1.6*sin(2π*t))` 度。运行时可用独立呼吸相位维持微动。

这是两级刚性摆动。脚本对源动作做几何接触测试，未模拟近墙碰撞或所有动作之间的混合。潜行数值和装备条件由游戏逻辑控制。

## 复查与再生成

从项目根目录执行。脚本每次生成 `Saved/Cloak/` 内的 FBX 和 parts.json。`--publish` 仅用于首次创建源文件，拒绝覆盖已有编辑。

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/cloak.py -- --preview --all
```

`--preview` 生成 Rear.png、Run.png、Jump.png。`--check` 每段抽查 7 帧。`--all` 逐帧比较 9 段动作中已蒙皮角色和三件蓑衣的表面接触并记录 fit.json。允许上肩绳与衣领保持固定接触，其他部位出现新接触时会报错。

本次检查覆盖 457 帧（含每段首尾），固定接触总数在各帧一致。没有检测到蓑衣与飘动的朱巾、手臂或腿脚相交。UE 5.9 独立进程读回了三件网格，包围盒与导出清单误差小于 0.12 cm，每件均有三段，材料绑定正确。

UE 导入使用 [cloak_import.py](../Tools/cloak_import.py)，首次导入要求三个目标全部为空。已有模型仅运行下方的回读命令。新项目首次导入将 `-JinCiCheckCloak` 替换为 `-JinCiImportCloak`，关闭进程后再运行回读。

```sh
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiCheckCloak -ModelContextProtocolPort=8625 \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/cloak_import.py" -nullrhi -unattended -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding
```
