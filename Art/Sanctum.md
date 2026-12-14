# 邑姜之影 · 浊水莲座

[Blender 源文件](JinCi_Sanctum.blend)　·　[UE 资产](../Content/Sanctum)　·　[建模与导出](../Tools/sanctum.py)　·　[UE 导入与回读](../Tools/sanctum_import.py)

## 战斗信息怎样体现在造型上

沿用[原板解读](../JinCi-UE5-关卡解读.md)第 4 节与[终战设计](../Design/03-敌人与首领.md)第 5 节。敌对的异象来自黑水，金身手中的一滴清泉始终保留。冠上两只金凤相向而立，冠沿垂下青玉和珍珠，披帛在背光前展开。宽袖和交领将视线引向捧水的双手，再落到裙摆下的莲座。人物、服饰和器物采用本游戏的原创造型。

玩家靠近时，最先看到的是黑色的莲瓣外壁和朱红锁纹。开甲时锁纹消失，莲瓣向外翻开，露出浅青内壁和中央发光的水滴。黑水卷须、锁纹和活动莲瓣各自独立。铜楔可以去除污染，同时保留锁纹。龙柱可以让花瓣保持打开，同时保留黑水。两种效果允许叠加。

## 模型与轴点

UE 单位为厘米。O 表示莲座在池底的中心，正面指向本地 +X。闭合时组合总高 504 厘米。下表按 5 个源网格各一份计算，总计 163,824 个三角面。八片莲瓣复用同一网格，整组 12 个组件在全部可见时为 191,600 个三角面。

| UE 网格 | 包围盒 X × Y × Z | 源三角面 | 轴点和摆放 |
| --- | --- | ---: | --- |
| SM_YiJiang | 192.0 × 340.0 × 390.0 | 107,344 | 金身底部中心，置于 O 上方 114 厘米 |
| SM_Throne | 314.5 × 314.5 × 124.0 | 21,900 | 固定莲座底部中心，置于 O |
| SM_Petal | 52.4 × 109.1 × 141.4 | 3,968 | 莲瓣根部铰点，置于半径 124、高 42 的环上 |
| SM_Lock | 308.1 × 308.1 × 35.4 | 10,080 | 轴点与莲座相同，置于 O。锁环几何已在 Z 60.3–95.7 |
| SM_Silt | 452.4 × 449.2 × 149.1 | 20,532 | 黑水与异化卷须底部中心，置于 O |

### 八片莲瓣的开合

第 i 片的方位角为 45° × i，i 取 0 到 7。下方为 UE 局部变换，外层再叠加莲座的世界位置、朝向与统一缩放。Open 从 0 变到 1。**UE 的正 Pitch 将 +Z 转向 −X，向外张开要用负 Pitch。** Blender 已在导出时翻转了 Y 轴，UE 中不再翻转。

```cpp
const double Degrees = 45.0 * i;
const double A = FMath::DegreesToRadians(Degrees);
const FVector Pivot(124 * FMath::Cos(A), 124 * FMath::Sin(A), 42);
const FRotator Rotation(-66.0 * Open, Degrees, 0.0);
```

锁纹只在完全闭合时显示。原点设在莲座底部，可直接统一收放。八道主卷须和莲瓣的初始方位相差 22.5°，卷须变化宜以竖向起伏为主，避免绕中心大幅旋转。开合与净水在逻辑层独立判定，模型无自动凸包碰撞。当前五件皆为静态网格，莲瓣有实际旋转轴，卷须和金身可分别由游戏组件移动，未设置单独的面部、披帛和触须骨骼。

## 复现与检查

从工程根目录运行下列命令，输出 5 个 FBX、尺寸清单与合甲、开甲两张 Blender 预览到 Saved/Sanctum。只有首次生成源文件时才追加 `--publish`，遇到已有 .blend 会退出。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/sanctum.py -- --preview
```

UE 复用 Pilgrim 的 Silk、Bronze、Lacquer，Ritual 的 Carving、Inlay，以及 Grotto 的 Radiance。确保 Content/Pilgrim 和 Content/Grotto 已存在。已有主殿模型时，下列命令只做检查。若需在独立空目标中首次导入，将 `-JinCiCheckSanctum` 换为 `-JinCiImportSanctum`，再用原命令重新载入验证。导入时保护已有同名模型。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8625 -JinCiImportPilgrim \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/sanctum_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -JinCiCheckSanctum
```

2026 年 12 月 14 日使用 Blender 5.2.2 重开源文件，核验 5 个网格、12 个对象、8 个铰点、材质、顶点色与 UV。分别在 0°、22°、44° 和 66° 开度采样，莲瓣从中心到最外点的半径依次为 146.00、175.12、202.71 和 240.78 厘米，八个方位相互一致。UE 5.9.0 独立进程导入与回读的通过标记为 JC_SANCTUM_IMPORTED 和 JC_SANCTUM_READBACK，核验几何边界、锁环和铰点、材质引用与 LOD0 材质分区。

## 殿内渲染与复测

正殿、梁廊与山门使用实例化网格。现有 21 个木作、彩绘、石材与饰物材质已启用对应着色器。重建旧版材质后用 UE Python 命令行运行 `Tools/enable_instancing.py`，加 `-JinCiWriteISM` 会补齐支持；去掉此参数可独立核对。日志应为 `JC_ISM checked=21 changed=0`。

殿内水位独立于鱼沼。用 `Tools/sanctum_water.py` 生成黑、清两套材质，复用庭院泉水法线贴图，双向水纹叠加，按法线与视线估算两侧悬灯和莲座的反光。镜像采用近似投影。低台、左台与右台分别由同一潮汐时钟驱动，第一阶段左右均可避潮，第二阶段交替。
