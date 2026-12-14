# 邑姜之影 · 浊水莲座

[Blender 源文件](JinCi_Sanctum.blend)　·　[UE 资产](../Content/Sanctum)　·　[建模与导出](../Tools/sanctum.py)　·　[UE 导入与回读](../Tools/sanctum_import.py)

## 1.46　圣母殿 · 砌光

[Blender 源模型](JinCi_Qiguang.blend)　·　[UE 资源](../Content/Qiguang)　·　[青石柱础与墙脚](../Tools/qiguang_base.py)　·　[石阶](../Tools/qiguang_steps.py)　·　[朱柱](../Tools/qiguang_post.py)　·　[材质和导入](../Tools/qiguang_import.py)

### 参考与取舍

圣母殿的[立面、平面和剖面](https://icomoschina.org.cn/Upload/File/202108/20210804181048_6645.pdf#page=60)用来核对外廊的柱列与台基的相对位置。柱脚取自[晋祠石作资料](https://m.sohu.com/a/358621898_526303)记录的青石素面覆盆。由下往上能分出承重的础盘、略外挑的盆唇与弧面收进柱身的覆盆。没有套用梁上回廊的莲瓣柱础。

游戏保留两侧各九根柱、八个开间的布置，给第三人称视角和换台留出空间。高台的五级踏步、铜线、墙脚高度、环箍彩绘和水患痕迹按玩法设计。殿内尺寸与水位均指游戏坐标。没有使用现场扫描或套用照片贴图。邑姜之影仍用下节按 FigJam 绘制的澄漪版。

### 可见表面与脚下碰撞

所有位置以莲座中心（15000，0，7000）为原点，单位为厘米。镜像一侧转 180° 放置，保留正缩放。五种网格各有一个材质槽。

| 构件 | 首级三角面 | 场内件数 | 接缝位置 |
| --- | ---: | ---: | --- |
| Step | 636 | 80 | 每级沿殿长拼十段，每段 310 厘米，三块石料有独立倒角 |
| Landing | 780 | 20 | 台唇深 30 厘米，背后接原有高台，台面标高 80 |
| Dado | 604 | 18 | 每跨一段，下沿埋进高台，顶面标高 145 |
| Base | 2,680 | 18 | 底盘切角，圆形盆唇托住覆盆，柱脚标高 217 |
| Post | 3,340 | 18 | 柱身与三道柱箍连续成形，从 216 到 620，上接斗拱 |

共 8,040 个原型三角面，154 件展开后 185,712 面。Blender 重新打开源模型，核对摆位、边界和 18 个闭合壳体。每个壳体独立检查均未见自交，榫接处允许邻件相互嵌入。UE 实例由 [SanctumHall.cpp](../Source/JinCi/SanctumHall.cpp) 在运行时组装，精细地图文件保持原样。保留 32 组斗拱、16 片格窗、28 件彩枋与 14 盏绢灯。后龛在横向和竖向分别扩大 4.4% 和 4.6%，让帷幔金边与高卷须顶端错开。斜视机位 Undertow 里仍能从高钩中间看到细窄的金线。

五级阶沿距中线 230、285、340、395、450 厘米，表面高度分别为 14、28、42、56、80。鼻口前探 0.79 厘米，约 1.8 厘米宽的旧铜嵌线略低于石面。第二潮中央水面 60 厘米，退路一侧还有 20 厘米高差，漫水侧水面最高 110 厘米。墙脚与柱础止于通行边界之外。新网格不增加阻挡，原有 24 个碰撞体继续负责人物与镜头。殿内从 962 件、24 组变成 834 件、28 组。见[固定机位性能实测](Performance.md)。

### 从窗棂到水面

青石沿用工程石灰岩的底色和法线，低处压暗并留苔色。64、109 厘米附近的浅白水痕随石纹起伏，退潮后仍在。柱面按局部极角展开金线卷草，纵向木纹穿过斑驳朱漆。材质里的窗格光按同一个世界坐标投到铺地、踏步与墙脚，远处淡化细线。两边四盏侧灯往阶沿下移，环境遮蔽半径参数从 67 缩至 43，减弱石缝和柱脚积黑。未增加光源、场景捕获或后处理通道。

清水与浊水使用两层流动法线，把视线反射到简化的柱脚、窗格、绢灯和金身。石阶外沿另加一线碎光。水面是近似反射，不能照出移动中的沈汀。窗格亮斑固定在石材上，人物经过时不会像真实投影那样逐格遮挡。

同一相机的 1600 × 1000 原始截图，左上角为零，右下边界不包含在内。以 0.2126 R + 0.7152 G + 0.0722 B 计算 8 位截图的亮度均值。AltarSteps 区域（350，345）到（1220，625）从 26.78 提至 52.73。Plinth 区域（640，300）到（1170，650）从 13.86 提至 36.72。只用于复核同位置暗部，不代表现场光照强度。

### 复查与重建

从工程根目录运行。第一组只读检查现有源文件和 UE 包。第二组在独立开发副本中重新生成中间文件，再用同一条 UE 命令补上 `-JinCiQiguangApply` 创建缺失资源。脚本保留已有同名包。重拍会更新对应图和日志，先保存要比较的版本。旧内殿开关 `-JinCiOldQiguang` 仅适用于开发构建。

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/qiguang.py -- --check Art/JinCi_Qiguang.blend
"$ED" "$PWD/JinCi.uproject" '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum -JinCiQiguang -run=pythonscript -script="$PWD/Tools/qiguang_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

```sh
"$B" -b --factory-startup --python-exit-code 1 -P Tools/qiguang.py -- --draft
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/qiguang.py -- --check Saved/Qiguang/mesh/Qiguang.blend
```

拍摄步骤和各镜头的看点见[实机复核](CharacterReview.md)。

## 1.45　邑姜之影 · 澄漪

[Blender 源模型](JinCi_YiJiangChengyi.blend)　·　[UE 资产](../Content/Chengyi)　·　[面部与冠饰](../Tools/chengyi_head.py)　·　[衣袍和双手](../Tools/chengyi_robe.py)　·　[水流](../Tools/chengyi_silt.py)　·　[材质](../Tools/chengyi_materials.py)

### 从原画到第三人称视角

打开 [JinCi FigJam](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1)，看第 23 区下面横图左下的「浊水圣母」和相邻第 26 区文字。原画的视角略偏，左手附近叠有文字。以下左右按观者方向。

| 核对位置 | 原画中能看清的轮廓 | 澄漪版的处理 |
| --- | --- | --- |
| 冠下 | 中间冠峰直立，枝叶向两侧张开。合眼，眉心和耳侧有垂饰 | 加宽下颌转折，降低眼睑内侧，收窄鼻翼。外簪补上反卷金叶，耳侧用细链挂青玉。叶片卷法、珠数与玉色为补绘 |
| 手臂 | 圆肩，披帛随上臂落到肘弯。观者右侧的一手摊开，指尖斜垂 | 掌根转向前方，拇指与另外四指分开。左掌参照右手补全。深色披帛露出一截金色前臂。掌纹、戒指、两层绣边与胸口交叠的细带为游戏细化 |
| 黑水 | 一侧回钩高过手腕，另一侧贴近水面。粗流在膝前折返，泥和水交缠 | 右侧高钩内收，左侧低弧向外摊开。正面主流向左弯再向右回，后面留深色泥流。原图没有可逐一对应的水流条数，泉滴、锁环与开合莲瓣用于提示机关 |
| 阶段 | 第 26 区分别写明黑水与盘龙柱的作用 | 落柱时俯首开瓣，仍有黑水时两侧卷须会重新抬起。投入铜楔后水流沉没，裙褶露出。没有改变潮位、作用距离、阶段判定或动作时序 |

金面保留贴金接缝，眼周减弱磨损与强反光。披帛底布的粗糙度以 0.624 为基准，织花用更窄的亮纹。黑水以移动截面成形，主流的蓝色顶点通道控制湿润程度。窗光和灯列高光按观察方向近似计算，波纹随时间移动，不依赖额外灯或实时场景捕获。

前两稿各保留八个独立实机镜头。第一稿的两股亮水近乎平行，一股被正面莲瓣打断。第二稿改成一股主流，转弯处遮住了部分锁环。第三稿把折返点向观者左侧移，正面能同时读到泉滴和下方两枚锁环。右手和高钩在斜视角下仍会局部重叠。

### 资产与动作检查

| 部件 | Blender 三角面 | UE 首级三角面 |
| --- | ---: | ---: |
| 面部与冠饰 | 146,192 | 145,932 |
| 身躯与衣袍 | 127,364 | 127,364 |
| 左臂 | 40,278 | 40,254 |
| 右臂 | 40,278 | 40,254 |
| 膝前水流 | 48,748 | 48,748 |
| 矮卷须 | 19,666 | 19,666 |
| 高回钩 | 28,532 | 28,532 |
| 泉滴灯 | 5,662 | 5,652 |
| 合计 | 456,720 | 456,402 |

UE 回读比源模型少 318 面，差异分布在头部、双臂和泉滴灯。与玄波相比，膝前水流减少 30,216 面，整组减少 22,467 面。八件沿用原有轴心与 205 厘米阻挡胶囊。五种材质保存在 `/Game/Chengyi`，泉滴发光沿用 Grotto。内殿沿用照影版。

- [整体验证脚本](../Tools/yijiang_check.py)按转动范围和抬升量估算，冠顶最高 528.72 厘米，距落柱的最低位置至少 19.28 厘米。两手与三组黑水的六个组合都达到 12 厘米的检测上限。三组水流的最大水平半径为 192.22 厘米，完全收起后最高的一处低于地面 18.49 厘米。
- 对正面投影相交的三角面做保守估算，水流与泉滴灯最小深度差为 8.85 厘米。取 19 个水平角、3 个俯仰角和 3 个发光点高度，叠加黑水偏转、伸缩和下沉，17,955 条采样射线均未击中黑水。范围为左右各 45°、上下各 12°，不涵盖任意视角或其他物件。

### 连续画面里的发光点

[泉滴跟踪](../Tools/chengyi_check.py)在短片编码前的 1280 × 800 PNG 中寻找最大的浅青色连通区。前景、落柱和施楔各 90 帧，三个镜头的最小面积分别为 331、211 和 500 像素。单个镜头内相邻帧的质心位移最大为 1.46 像素。270 帧中都能辨认出这处亮点。镜头转向面部的 90 帧没有拍泉滴，单独检查耳饰与冠尖。

另用 1600 × 1000 的 Apparition 对比第二稿和第三稿。以左上角为原点，取横坐标 840 至 919、纵坐标 857 至 936 的区域，筛出 R > 165、G > 70、B < 113 的像素。右侧锁环附近的橙色像素从 229 增到 713。这个数字仅用来辅助判读同光照、同取景下的遮挡，不能换算成任意角度的可见比例。

### 复验

Blender 5.2.2 在 `Saved/Chengyi/mesh` 写入草稿、清单和八份 FBX。脚本用同版清单比对已保存的源文件。逐帧检查需要 NumPy 和 Pillow。UE 的命令默认只读。在需要补齐缺失资产的开发副本中，再加 `-JinCiChengyiApply`。开发版用 `-JinCiOldXuanbo` 切回玄波，保留照影内殿和照临版沈汀。

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/yijiang.py -- --chengyi
"$B" -b --factory-startup --disable-autoexec Art/JinCi_YiJiangChengyi.blend --python-exit-code 1 -P Tools/yijiang_check.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum -JinCiChengyi \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/yijiang_import.py" -nullrhi -unattended -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/regalia_reel.sh --chengyi Saved/ArtReview/Chengyi-take2.mp4
python3 -B Tools/chengyi_check.py
```

[同机位复核与操作说明](CharacterReview.md)　·　[性能数据](Performance.md)

## 1.37　圣母殿 · 照影

[额枋与绢灯源模型](JinCi_Zhaoying.blend)　·　[UE 资产](../Content/Zhaoying)　·　[额枋彩绘](../Tools/zhaoying_beam.py)　·　[绢灯](../Tools/zhaoying_lamp.py)　·　[材质与导入](../Tools/zhaoying_import.py)

### 梁下留出金冠的轮廓

参考[厦门大学建筑与土木工程学院的圣母殿记录](https://arch.xmu.edu.cn/info/1161/19204.htm)，从柱头向上看木构的层次与残留的彩色。游戏沿用开敞殿心和后龛。暗金缠枝莲、绢灯的盏数与悬挂位置、水淹侧台均为游戏设计。邑姜沿用 1.36 的玄波模型与动作，依据见下节。

- 两面侧墙各八间，前后各六间。横枋向内的一面刻出浅槽和两道木边，青绿卷叶露出赭色底，花心收在开间中部。按开间转动纹理方向，避免把横向木纹竖贴到端面。
- 单盏绢灯以十二道筋撑开灯腹，两端由铜箍收口，底下垂青珠与九束流苏。左右各四盏，入口四盏，后龛两盏。共用一份网格，悬挂时改变朝向和尺度。所有绳顶接到离地 624 厘米的支杆，穗尖高于 425 厘米，后龛正中留暗。
- 光源数量不变。朝向金身的暖光来自左前，冷色补光勾出肩臂和卷须。重新分配龛旁灯光的强度，在两侧石板上投出断续窗格。石缝按 166 × 83 厘米错开，靠近水边时加深颜色、减小粗糙度。
- 清水和浊水各用两层波纹扰动视线，再按殿壁和挂灯的空间位置估算反射。水里的金身用近似轮廓，无法呈现逐根冠枝或移动的沈汀。灯影、水帘和石板上的窗光都不参与水位、伤害或落脚判定。

| 源网格 | 三角面 | 闭合实体 | 材质槽 | 实例 | 装配后三角面 |
| --- | ---: | ---: | ---: | ---: | ---: |
| SM_ZhaoyingBeam | 2,842 | 38 | 3 | 28 | 79,576 |
| SM_ZhaoyingLamp | 4,380 | 74 | 4 | 14 | 61,320 |

Blender 回读核对了 42 个实例的共享关系、位置、转角和尺寸。112 个实体各自闭合，未发现单个实体内不相邻面的自交。不同构件在接榫和套箍处允许搭接。UE 内殿共 962 件，分 24 批，沿用 24 个碰撞支撑体。新额枋与灯不投射独立阴影，不加碰撞。详见[固定视角性能](Performance.md)。

### 复拍与回读

在工程根目录用 Blender 5.2.2 生成草稿、两份 FBX 和校验清单。默认回读 UE 已有资产。在尚未导入的开发副本中，给 UE 命令加 `-JinCiZhaoyingApply` 可补建缺失项。保留旧内殿的开发参数为 `-JinCiOldZhaoying`，更早的空殿使用 `-JinCiOldAltar`。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/zhaoying.py -- --draft
"$B" -b --factory-startup --python-exit-code 1 -P Tools/zhaoying.py -- --check Art/JinCi_Zhaoying.blend
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiZhaoying \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/zhaoying_import.py" -nullrhi -unattended -nop4 -nosound \
  -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/zhaoying_study.sh old
bash Tools/zhaoying_study.sh new
bash Tools/jinci.sh portraits
bash Tools/jinci.sh proof
bash Tools/zhaoying_reel.sh Saved/ArtReview/Zhaoying-take2.mp4
```

## 1.36　邑姜之影 · 玄波

[Blender 源模型](JinCi_YiJiangXuanbo.blend)　·　[UE 资产](../Content/Xuanbo)　·　[金面与分枝冠](../Tools/xuanbo_head.py)　·　[披帛与手](../Tools/xuanbo_robe.py)　·　[黑水](../Tools/xuanbo_silt.py)　·　[材质](../Tools/xuanbo_materials.py)

### 从原画到实机

重新放大 [JinCi FigJam 第 23 区下方的邑姜之影](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1)，按第 26 区的文字核对护体黑水和净化的顺序。原画的上半身闭目端坐，额头与耳侧有垂饰，肩部圆润，指尖松弛下垂。腰下黑水和淤泥纠缠。以观者为准，右面有高过手腕的回钩，左面低伏，较粗的一股在膝前弯成 S 形。

金面重新调整眉弓、眼睑、下颌和鬓边的发流。冠枝错落地分开，后面有一道支撑弧。肩部露出，双层披帛在肘弯处翻折。两腕倾角不同，指尖分级内收，指甲随末节弯曲。红芯悬叶、青玉耳饰、缠带、莲纹扣和泉滴灯是游戏细化。手指、耳坠与披帛仍随各自的刚性分件运动。

从膝前看，近处水流从高钩一侧斜过莲瓣，另一股从背后穿过。水线随截面扭转，低处掺入褐色泥层。高钩收细，左侧短流下压，落柱时仍按原先的顺序回落。材质按局部高度调节泥色和粗糙度，表面细波比泥层移动得快。殿内柱影与顶光用程序近似，黑水采用三件动态网格，未运行流体模拟。

### 网格和动作范围

| 构件 | Blender 三角面 | UE 首级三角面 |
| --- | ---: | ---: |
| 金面与冠饰 | 138,720 | 138,507 |
| 身躯与衣袍 | 122,060 | 122,060 |
| 左臂 | 42,744 | 42,744 |
| 右臂 | 42,744 | 42,744 |
| 膝前水流 | 78,964 | 78,964 |
| 矮卷须 | 19,666 | 19,666 |
| 高回钩 | 28,532 | 28,532 |
| 泉滴灯 | 5,662 | 5,652 |
| 合计 | 479,092 | 478,869 |

头部与泉滴灯导入后合计少 223 个三角面。检查了材质分区、包围盒和实机近景。八件均关闭碰撞，沿用半径 205 厘米的角色与相机阻挡。五种材质位于 `/Game/Xuanbo`，发光水滴沿用 Grotto 的 Radiance。室内仍使用 1.28 的水面、照明与后龛。

- 计入转动和抬升后，冠顶最高 528.72 厘米，离落柱最低端至少 19.28 厘米。以屏幕左右为准，左掌与黑水至少相隔 12.00 厘米，右掌至少相隔 11.33 厘米，检测上限为 12 厘米。高钩最大水平半径 192.79 厘米，完全隐去时最高点已在地面以下约 7.15 厘米。
- [检查脚本](../Tools/yijiang_check.py)计入泉滴起伏与放大，计算正面投影相交处的深度差，最小 10.10 厘米。另从水平正负 45 度的 19 个方向、3 种俯仰和 3 个发光点高度向外投射，组合三组水流的偏转、起伏和下沉，17,955 条采样射线均未遇到黑水。这项检查只覆盖所取视线和水流，不能推断画面中所有部件都不会互相遮挡。

### 重建、回读与实拍

使用 Blender 5.2.2。首次执行在 `Saved/Xuanbo/mesh` 生成草稿和八份 FBX。若只校验已保存源文件，保留同版的 `parts.json` 作为核对基准。UE 默认只读，只有在目标资产缺失的开发副本中才加 `-JinCiXuanboApply`。开发开关 `-JinCiOldLotus` 保留上一套金身，`-JinCiOldRegalia` 回看 1.18。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/yijiang.py -- --xuanbo
"$B" -b --factory-startup --disable-autoexec Art/JinCi_YiJiangXuanbo.blend --python-exit-code 1 -P Tools/yijiang_check.py
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiXuanbo \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/yijiang_import.py" -nullrhi -unattended -nop4 -nosound \
  -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/jinci.sh portraits
bash Tools/jinci.sh proof
bash Tools/regalia_reel.sh --xuanbo Saved/ArtReview/Xuanbo-take2.mp4
```

对照时使用[固定机位及游玩画面](CharacterReview.md)。短片按每秒 30 帧的固定步长录制。独立帧率见[性能记录](Performance.md)。

## 1.28　圣母殿 · 帷影听潮

[Blender 源文件](JinCi_Altar.blend)　·　[UE 资产](../Content/Altar)　·　[内殿装配](../Source/JinCi/SanctumHall.cpp)　·　[潮水与莲座](../Source/JinCi/LotusStage.cpp)　·　[九种材质](../Tools/altar_import.py)　·　[性能记录](Performance.md)

### 从实景到终战

[人民网的晋祠介绍](https://culture.people.com.cn/n1/2020/0718/c1013-31788263.html)和[厦门大学建筑与土木工程学院的记录](https://arch.xmu.edu.cn/info/1161/19204.htm)帮助确定殿中央开敞、抬头能看清梁架、后方有神龛这三层空间关系。[山西画报的殿内图文](https://sxhbw.com.cn/web/c/a/content_314.shtml)可对照龛旁塑像与周边陈设。游戏保留通向莲座的空地，左右以朱柱、木格和灯笼引导视线。后龛中央留暗，让一高一低的黑水和金冠都落在帷幔前。

[晋祠圣母殿相关研究](https://icomoschina.org.cn/Upload/File/202108/20210804181048_6645.pdf#page=60)中的外檐出挑给了柱顶做法的参考。内殿的彩绘斗拱按游戏柱距重新排布。束起的帷幔、窗光、莲座、配重与台阶溢流均是本作演绎。没有按测绘比例重建古建，也没有把真实塑像置入战斗。金身和腰下水祟沿用 1.27 对 [FigJam](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23 和 26 区的解读。

### 四件源模型

| 模型 | 单件三角面 | 布置数 | 在殿内的作用 |
| --- | ---: | ---: | --- |
| [后龛](../Tools/altar_shrine.py) | 63,968 | 1 | 八扇木格围合暗红帷幔，束带、帷顶和绦穗保留立体轮廓 |
| [柱顶斗拱](../Tools/altar_bent.py) | 9,016 | 32 | 两侧各九组，两端各七组，柱头标高 610 厘米 |
| [槛窗](../Tools/altar.py) | 3,436 | 16 | 上部菱花与铜钉，下部直棂与冷色窗纸 |
| [溢流水帘](../Tools/altar.py) | 46,034 | 2 | 左右各备一件，第二潮仅淹水侧显示，视觉网格不参与碰撞 |

Blender 重新打开源文件后，四件合计 122,454 个三角面，按 51 个对象全部展开为 499,524 个三角面。源文件同时摆出两侧水帘，便于逐侧检查。四件原型分成 1,294 个闭合实体，检查各实体有向体积、同一实体内不相邻三角面的相交、材质槽、顶点色、位置和方向。构件搭接允许在转角、龛顶及墙后水线处相交。检查范围不含角色运动。

中央水面宽 900 厘米。高台面为 80 厘米，第二潮淹水侧最高 110 厘米，低处最高 60 厘米。用 621 个横向采样点检查水帘的上下缘，初涨时下缘先被台阶挡住，满潮时沉入中央水面。单独测试左右两侧和五种水位。帷幔为静态布面，窗光是石板材质上的斜向投影，灯笼、柱子和金身采用简化的反射计算。水面不追踪移动的沈汀，也不模拟流体碰撞。

### 生成与验收

在仓库根目录执行。已有源文件时先用只读检查。生成脚本的 `--draft` 只把草稿、FBX 与清单输出到 `Saved/Altar/mesh`。仅在没有正式文件时使用 `--publish`。导入脚本默认只读，另加 `-JinCiAltarApply` 才会补建缺失资产，保留已有同名资源。

```bash
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b --disable-autoexec Art/JinCi_Altar.blend --python-exit-code 1 -P Tools/altar_check.py -- --strict
"$BLENDER" -b --factory-startup --python-exit-code 1 -P Tools/altar.py -- --draft
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiImportRafters -JinCiAltar \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/altar_import.py" -nullrhi -unattended -nop4 -nosound \
  -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/altar_study.sh old
bash Tools/altar_study.sh new
bash Tools/altar_reel.sh
```

两轮以同一版金身、同一台相机和相同水位拍摄。开发参数 `-JinCiOldAltar` 切回 1.27 的内殿、灯光、水面与提示位置。新旧静帧分别写入 `Saved/ArtReview/1.28` 及其 `before` 子目录。四段连续移动镜头输出到 `Saved/ArtReview/JinCi-Altar-1.28.mp4`。实机对照再看 Hall、Lotus、Bloom、Tide 和 Clear，确认提示不会遮住冠尖与面部。

## 1.27　邑姜之影 · 浊水金身

[可编辑源文件](JinCi_YiJiangLotus.blend)　·　[UE 资产](../Content/Lotus)　·　[金身与冠饰](../Tools/lotus_head.py)　·　[衣袍与手部](../Tools/lotus_robe.py)　·　[黑水](../Tools/lotus_silt.py)　·　[表面材质](../Tools/lotus_materials.py)

### 原画中的形态

2026 年 12 月 15 日重新放大查看 [JinCi FigJam 第 23 区](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 下方分镜，并核对第 26 区的正常和困难流程。图中的金身双眼闭合，额上有金饰，冠峰从两侧的细枝间升起，耳饰沿两颊垂下。肩头圆润，披帛沿上臂绕向肘后，前臂露出，手指松垂。腰下的水祟和淤泥几乎融为一体，画面右侧有一道高过手腕的内钩，左侧的弧线向水面铺开。

这版把冠峰做成层叠火焰，耳下挂七瓣金坠，叠叶胸饰和腰带各嵌一枚莲纹扣。金箔按局部坐标错缝排列，浮雕凹处有铜锈，黑水中混入粗糙的褐色沉积物。两股水绕开膝头，在中央留出泉滴的位置。火焰、莲扣、暗裙、可动莲瓣和提示灯属于游戏细化。高钩下方是透空的，绕到一侧仍可能看到指尖与水流在画面中重合。

### 机关与动作

盘龙柱在触发后 0.45 秒降到最低。矮卷须先收，高卷须晚 0.16 秒跟上，各用 0.21 秒压低、0.71 秒回升。黑水是否退尽只由净水或胜利状态决定。回落曲线只改动竖向尺度，不增加判定。第 26 区写的常规顺序是先净水再落柱，游戏也允许先落柱观察护体黑水。短片采用后者，并在第四段切到第二潮附近。莲瓣张开才是普通施印的提示，金身的手势和水流都不改变命中窗口。双手和披帛随各自的肩轴转动，耳坠随头部转动，卷须按三组变换和材质流动表现。

### 模型与净空

八个 Blender 网格共 445,572 个三角面。UE LOD0 回读 445,435 个，面冠 132,115、衣身 115,568、双臂各 41,272、中央水流 62,956、左右卷须 19,756 和 26,844、泉滴 5,652。面冠和泉滴分别有 127、10 个微小三角面在导入时合并或剔除。新目录内有五种材质。泉滴发光沿用 Grotto，殿灯与墨潮水面沿用 Regalia。八件网格均关闭碰撞与重叠事件，半径 205 厘米的阻挡胶囊与殿内 24 处承托保持原位。

- 低机位全身图中，初版冠尖贴着图像上缘。缩短冠带上方的枝叶后，静置冠顶高约 521.30 厘米。按颈轴任意转动并计入升降，保守上界 530.427 厘米，距离柱底至少 17.57 厘米。
- 将腕、掌和指尖的 7,792 与 8,063 个三角面分区。滚转分段后按转角弧长扩大包围盒，同时计入肩轴俯仰、左右摆动和全身转动。再用三组黑水的最大偏转、潮高和全下沉行程核对。压低两膝外侧的水流并外移高钩后，左手区域保守间距约 6.71 厘米，右手约 2.02 厘米。这个检测不覆盖披帛与躯干的所有接触。
- 泉滴含灯座按放大 8% 与上下浮动 1.1 厘米计算，正面投影重叠处沿前轴至少相隔 10.10 厘米。三组黑水半径最大 190.85 厘米。收水进度 99.9% 时，高钩最高点仍在基面以下 4.31 厘米。

### 复建与复拍

Blender 先输出临时文件到 `Saved/Lotus/mesh`。已发布的源文件保持只读。要从空目录创建该源文件时，给第一条 Blender 命令增加 `--publish`。UE 命令默认只回读，只有在缺少新版资产时才另加 `-JinCiLotusApply`。保留了旧版 Veil 和 Regalia。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/yijiang.py -- --lotus --preview
"$BL" -b --factory-startup --disable-autoexec Art/JinCi_YiJiangLotus.blend --python-exit-code 1 -P Tools/yijiang_check.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiLotus \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/yijiang_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/regalia_reel.sh --lotus Saved/ArtReview/Lotus-take2.mp4
```

用 `-JinCiPortraits -JinCiRegaliaStudy` 单独复拍八个机位，加 `-JinCiOldRegalia` 切回旧版造型、灯光和卷须动作。对照页与短片见[美术复核](CharacterReview.md)，第二潮采样见[性能记录](Performance.md)。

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
