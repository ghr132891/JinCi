# 邑姜之影 · 浊水莲座

[Blender 源文件](JinCi_Sanctum.blend)　·　[UE 资产](../Content/Sanctum)　·　[建模与导出](../Tools/sanctum.py)　·　[UE 导入与回读](../Tools/sanctum_import.py)

## 1.18　邑姜之影 · 落柱与净水

[可编辑源文件](JinCi_YiJiangRegalia.blend)　·　[UE 资产](../Content/Regalia)　·　[面相与宝冠](../Tools/regalia_head.py)　·　[袍服与双手](../Tools/regalia_robe.py)　·　[黑水卷须](../Tools/regalia_silt.py)　·　[材质](../Tools/regalia_materials.py)

### 从原画到交锋

放大查看 [JinCi 白板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23 区下方的邑姜图板，对照第 26 区的阶段说明。画面中，金身闭目端坐，镂空高冠的中央突出，两耳悬着长坠。胸前有层叠的叶形金饰，肩帛退到手臂后方，指尖松开向下。腰以下黑泥缠绕，画面右侧的大弧越过手腕，左侧的回钩贴近莲座。建模先拉开左右的高度，再沿膝前留出负空间，让掌指与水流分开。

五峰冠的枝叶、红色额珠、两道珠串、胸前青玉扣和袖缘刺绣是本作的细化。膝前的 S 形水流为悬空泉滴避让。莲座、锁环、能张开的莲瓣和净水后露出的暗色裙褶用于区分交互状态。金箔有局部磨损，织锦与珐琅对光的响应不同。黑水带滑动的细亮纹，水面沿用近似投影的倒影。殿内压低天光与灯笼亮度，泉滴另加一盏小范围的冷色补光。

盘龙柱使用梁廊已有的浮雕配重。按 G 后柱底加速落到莲座上方 548 厘米，0.45 至 0.54 秒短暂停留，1.28 秒回升到顶。落柱特写中金身俯首约 8.4°，双臂回摆，莲瓣张开。黑水仍能维持回复，按 Q 使用铜楔后才在 1.04 秒内退去。两件道具分别生效，按不同顺序使用和缺少道具的路线仍可通关。镜头与实机演示见[美术复核](CharacterReview.md)。

### 模型与净空

Blender 八件合计 416,578 个三角面，UE LOD0 回读 416,461 个。金面连冠 138,607 个，衣身 108,296 个，两臂各 37,078 个，中央黑水 49,164 个，左右卷须各 19,644 和 20,942 个，泉滴连灯座 5,652 个。面冠和灯座导入后分别少 107 和 10 个三角面。七种材质含殿内灯罩与墨潮水面。配重、莲座、锁环和莲瓣另计。八件造型网格均不参与阻挡，保留半径 205 厘米的胶囊与 24 处承托。

- 静止冠顶约高 530.03 厘米。以颈部为轴包住整顶金冠并计入升降，冠顶上界 538.804 厘米，距离柱底至少 9.19 厘米。
- 按黑水偏转 ±4°、放大 10% 和下沉行程检查泉滴。计入灯座 8% 放大和 1.1 厘米浮动后，正面投影重叠处沿前轴至少相隔 10.10 厘米。此数值不代表任意观察方向都无遮挡。左右臂摆动范围与灯座至少相隔 24.42 和 22.45 厘米。
- 三组黑水半径最大 188 厘米。退潮进度达到 99.9% 时，三件最高点均在基面以下，最接近基面的一件仍低 5.93 厘米。

### 复建与回读

保留 1.10 的源模型和 UE 包。以下命令重新生成 `Saved/Regalia/mesh` 中的导出文件，读取现有 Blender 源文件并检查 UE 资产。首次生成新源文件时才加 `--publish`。UE 默认只读，新建缺失资产时才同时指定 `-JinCiRegalia` 和 `-JinCiRegaliaApply`。查找 `JC_READBACK_YI_OK` 与 `JC_REGALIA_OK apply=0` 确认可复核。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/yijiang.py -- --regalia --preview
"$BL" -b --factory-startup --disable-autoexec Art/JinCi_YiJiangRegalia.blend --python-exit-code 1 -P Tools/yijiang_check.py

E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiRegalia \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/yijiang_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

## 1.10　浊水圣母 · 邑姜之影

[新版源文件](JinCi_YiJiang.blend)　·　[UE 资产](../Content/Veil)　·　[组合与导出](../Tools/yijiang.py)　·　[材质与回读](../Tools/yijiang_import.py)　·　[动作曲线](../Source/JinCi/YiJiangPose.h)

[JinCi 白板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 26 区写明，上半身保留庄严金身，腰下由水祟和淤泥缠成。第 23 区底部的分镜中，额上是镂空金冠，双眼闭合，两肩披帛向后垂，掌心摊向两侧。黑色水流从腰间盘绕到池面，后方伸起两道回卷的大弧。

本作把冠叶组织为五峰，胸前用珠链与水滴纹收拢，保留墨色衣褶作为净水后的下装。旧版双手捧起的清泉移到莲座前方，普通施印的目标仍是莲心。三层动作各有用途。

- 双环合拢，金身微微抬掌。盘龙柱落下时，头部绕颈轴短暂俯低。腕、指与长披帛随整臂转动，耳坠与后发随头部转动。
- 两侧卷须分别偏转，第二潮起伏更大。铜楔净水时，三组黑水用 1.04 秒下沉，露出原本藏在里面的深色衣摆。净水只去除污染，仍需避浪。
- 锁定时镜头俯仰随人物到莲座的水平距离和台阶标高变化。起跳不改变地面参考高度。瞄准点、施印距离、莲瓣开合时机和角色碰撞保持不变。

### 分件与表面

| 分件 | UE LOD0 三角面 | 说明 |
| --- | ---: | --- |
| SM_YiVisage | 109,838 | 闭目金面、发束、垂饰和五峰镂空冠，颈轴位于源坐标 (0, 0, 465) |
| SM_YiVesture | 88,528 | 肩颈、交领、胸饰、腰带和坐姿衣褶 |
| SM_YiGraceL、SM_YiGraceR | 各 25,118 | 肩轴 (0, ±55, 436)，金臂、腕饰、披帛和低垂的双手 |
| SM_YiSpate | 34,218 | 腰下主流、漩涡边缘和水滴 |
| SM_YiEddyL、SM_YiEddyR | 16,154、17,170 | 左右回卷，入潮时增高，跟随水位变化 |
| SM_YiSpring | 5,652 | 独立水滴与小莲灯，中心在莲座正前 120 厘米、高 210 厘米 |

八件合计 321,796 个三角面，旧金身与旧黑水合计 127,876 个。沿用宝座、锁环和八片活动莲瓣。除泉灯外统一缩放为 0.86，放置后冠顶离地约 531 厘米。系统沿用半径 205 厘米的角色与相机阻挡体，八件新网格不参与碰撞。上述数据是几何量，本轮未测终战帧率。

金面、金饰、织物和发束分开控制色泽与粗糙度。黑水卷须用局部空间生成流痕，叠加随视线变化的高光。墨潮使用原泉水法线纹理，以反射方向估算灯笼、立柱和金身的倒影。清水复用原正殿材质。倒影为近似投影，无法反映玩家的精确动作。殿内也保留原有的红灯、彩绘与日照，整体明度高于原画。

### 新版复建与验收

先运行 Blender 导出约定尺寸与 FBX，再回读现有源文件，最后独立回读 UE 资产。仅首次创建源文件时添加 `--publish`。已有源文件会受到保护。UE 回读命令默认只读，在新目录首次导入才添加 `-JinCiVeilApply`。需要工程现有的庭院水纹和地宫发光材质。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/yijiang.py -- --preview
"$BL" -b --factory-startup --disable-autoexec Art/JinCi_YiJiang.blend --python-exit-code 1 -P Tools/yijiang_check.py

E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/yijiang_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

Blender 检查三角面、轴点、包围盒、材质槽、UV 和顶点色。正面间距按投影重叠的三角面包围盒估算，覆盖黑水 ±4° 偏转、10% 增高、下沉全程及灯座的 8% 放大。现版剩余约 5.79 厘米，侧向观察仍需实机复核。UE 成功回读会输出 `JC_VEIL_OK apply=0`。检查镜头见[美术复核](CharacterReview.md)。

## 1.9 存档与沿用部件

以下保留原模型数据，作为旧版的还原依据。当前版本使用其中的 SM_Throne、SM_Lock、SM_Petal 和清水材质。

### 旧版战斗信息与造型

沿用[原板解读](../JinCi-UE5-关卡解读.md)第 4 节与[终战设计](../Design/03-敌人与首领.md)第 5 节。敌对的异象来自黑水，金身手中的一滴清泉始终保留。冠上两只金凤相向而立，冠沿垂下青玉和珍珠，披帛在背光前展开。宽袖和交领将视线引向捧水的双手，再落到裙摆下的莲座。人物、服饰和器物采用本游戏的原创造型。

玩家靠近时，最先看到的是黑色的莲瓣外壁和朱红锁纹。开甲时锁纹消失，莲瓣向外翻开，露出浅青内壁和中央发光的水滴。黑水卷须、锁纹和活动莲瓣各自独立。铜楔可以去除污染，同时保留锁纹。龙柱可以让花瓣保持打开，同时保留黑水。两种效果允许叠加。

### 旧版模型与轴点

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

### 旧版复现与检查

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
