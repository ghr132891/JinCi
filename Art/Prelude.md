# 山门与水镜台

[组合源文件](JinCi_Prelude.blend)包含三件原创静态网格。脚下或树根处为原点，单位为厘米。纸偶与拓印台以 +X 为正面，沿本地 Y 展开。下表列出未缩放时的包围盒。

| 路径 | X × Y × Z | 源三角面 | LOD0 材质分区 |
| --- | --- | ---: | ---: |
| `/Game/Prelude/SM_Paper` | 8.84 × 167.04 × 195 | 25,632 | 3 |
| `/Game/Prelude/SM_Rubbing` | 54.87 × 91.72 × 86 | 9,926 | 4 |
| `/Game/Prelude/SM_Cypress` | 987.50 × 881.05 × 1600 | 6,984 | 2 |

## 1.183 彩枋 · 山门和水镜台的横枋

沿石道往水镜台走，旧版两层屋檐中间只剩几道细长的蓝绿色横线。走近后，匾额两边也只能看到被拉宽的金线和斑块。原有[彩绘贴图](../Tools/pigments.py)里每排有两朵八瓣花，整个立方体侧面只用了一张贴图。上层梁长 3,157 厘米、高 89 厘米，一朵花就被拉到了十几米宽。

沿用[庭院材质的取材范围](Surfaces.md#取材范围)，借鉴晋祠圣母殿的卷草、旋纹和花卉。花瓣形状、配色和间距按游戏里的构件与视距调整，未按水镜台现存彩画逐笔复原。

### 花纹尺度与木枋截面

[步道生成代码](../Source/JinCi/TempleWalk.cpp)中的 `FPaintedFascia` 以一排花纹覆盖一根梁的高度，按面宽选取最接近正方形的奇数个单元，使中间花心落在门轴。新截面上下各有凸线和凹槽，原有铜压边、匾额、柱头及其安装位置不变。长边、端头和底面使用同一套颜色与法线贴图。表中花纹数按每根横枋的外侧计，未扣除匾额和斗拱遮挡。

| 位置 | 根数 | 单根面宽 × 高，厘米 | 每根花纹数 | 花心间距，厘米 |
| --- | ---: | ---: | ---: | ---: |
| 山门前后 | 4 | 2,522 × 48 | 53 | 47.58 |
| 水镜台前后 | 4 | 3,422 × 48 | 71 | 48.20 |
| 水镜台上层 | 1 | 3,157 × 89 | 35 | 90.20 |

第一版修正了比例，但在戏台下仰看，漆面的一道裂痕每两朵花就出现一次。定稿把朝外的面按两至四朵为一段排布，尾段可短至一朵。沿用图集中四种不同的旧漆区域，以固定种子切换起点和行号。相邻两段共用边界处的明暗值，上下凸线与花心在同一处换段。花瓣仍是规则纹样，磨损变化来自有限的四个样本。

### 实机对照

2026 年 12 月 18 日，UE 5.9 Mac Development，Metal。开发参数 `-JinCiOldCaifang` 单独关闭此次替换。两个版本均保留 1.182 的匾额。每版用独立用户目录，固定 30 帧，1400 × 850。玩家视角两张、固定镜头十张，其中六个机位与云匾测试共用。新增镜头检查上层梁、戏台下枋、穿门后回看和山门下枋。

[图像检查](../Tools/caifang_check.py)沿用 1.182 的石道远景窗口，左上角为原点，x 320–1079、y 122–145。下表为该窗口及近景取样区内相邻像素的 RGB 平均绝对差，量程 0–255。

| 镜头 | 1.182 横向 | 1.183 横向 | 1.182 纵向 | 1.183 纵向 |
| --- | ---: | ---: | ---: | ---: |
| 石道远景上层梁 | 0.98 | 4.30 | 9.52 | 6.85 |
| 戏台下枋 | 0.67 | 8.11 | 18.44 | 8.35 |
| 穿门回看 | 0.71 | 5.09 | 10.18 | 5.68 |
| 山门下枋 | 0.89 | 10.25 | 16.87 | 9.75 |

远景上层梁逐行减去亮度均值，在 28 至 40 像素间平移取相关性。新版在 34 像素处出现峰值 0.884，符合这个机位投影的花心间距。相邻像素差本身不能说明图案是否准确。山门和水镜台玩家机位第 360 行至底部的两版逐通道平均绝对差分别为 0.0185 和 0.0037。

步道实例数从 4,312 减为 4,303，另有两个独立的程序网格组件。山门 2,626 面、水镜台 3,710 面，共 6,336 个三角面。两组均启用阴影，无碰撞、不参与导航。截面朝向和纹理坐标检查均未发现异常。136 处通行支撑、40 批植被、浅池铜边和倒字石板不变。其他院落和斗拱上的小垫木未纳入本次替换，水镜台水面的预制倒影没有重烘焙。

### 性能和流程

从水镜台前石道看向浅池，1920 × 1080，69°，Mac 开发版独立游戏进程，关闭截图、垂直同步与帧率上限。每次采集 520 帧，帧号从 0 开始，取第 120 至 519 帧，包含该区间全部慢帧。每组每版 800 帧，合并后每版 1,600 帧。P95 在合并采样中按最近秩计算。下表单位为毫秒。

| 启动顺序 | 1.182 均值 | 1.183 均值 | 1.182 P95 | 1.183 P95 | 超过 50 毫秒的帧数，旧版 / 新版 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 旧、新、新、旧 | 25.10 | 25.32 | 28.21 | 28.11 | 0 / 0 |
| 新、旧、旧、新 | 29.05 | 27.87 | 34.35 | 30.84 | 8 / 4 |
| 合并 | 27.08 | 26.60 | 32.90 | 29.86 | 8 / 4 |

两组的平均耗时差异方向相反，不能据此判断关卡整体提速。第一组第二次启动新版时，第 1 帧耗时 304.26 毫秒，渲染线程的资源初始化耗时 216.88 毫秒。其余七次启动的同帧均低于 90 毫秒。

反向复测中两版均有偶发长帧。第一个新版进程的第 252 帧耗时 353.42 毫秒，GPU 耗时 25.15 毫秒，渲染线程的 `RenderShadows` 记录 246.85 毫秒。第二个新版进程最慢一帧为 57.01 毫秒。旧版最慢为 128.06 毫秒。上述帧都计入表中。计数器只反映线程执行或等待的时间，无法据此定位到单件网格。后续可在同机位只切换两组彩枋投影，结合渲染资源初始化和可见性等待逐帧核对。

两条路线、独立进程存档写入与恢复、四种终战及 41 张全流程截图通过。首次拓印计数正常，重复拓印不增加数量。另通过 223 项 Python 测试及序章、量泉、树冠视距三组 C++ 测试。未制作发行包。

### 复现

先编译开发版并关闭已加载本工程的编辑器。每次测试使用新的目录名。图像检查需要 NumPy 和 Pillow。单独重放旧匾对照时，`yunbian` 分支会固定使用旧横枋。

```sh
bash Tools/jinci.sh build
bash Tools/quying_study.sh PairA caifang
python3 -B Tools/caifang_check.py Saved/Caifang/PairA
bash Tools/gate_sky.sh beams-bench BenchA
bash Tools/gate_sky.sh beams-reverse BenchB
for side in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Caifang/Bench{A,B}/Gate"$side"*.csv
done
```

## 1.182 云匾 · 山门与水镜台

从山门望向水镜台，两块匾上的笔画过去都是等粗的圆柱。现在从门前仰看，能看到“晋”字横画起笔收窄、末端挑起。走到戏台前，同一块匾上的“水镜台”三字横跨檐下阴影与日照，字面用暖白，倒角露出金色。

### 参考与取舍

[西安美术学院的晋祠考察记录](https://shilun.xafa.edu.cn/info/1036/6728.htm)介绍了戏台正额的题字。[《京、冀、晉翰墨文化攬勝（下）》图二五](https://cc.org.tw/ccorgtw/wp-content/uploads/pdf/86.pdf#page=63)记述了水镜台匾上浅色笔画与深底的对比及外围金龙。这里选用了深底白字，山门仍为金字。两块匾沿用游戏里的简体字和从左至右的读序，边饰改用与游戏水纹呼应的卷云和水滴。字形自行设计，未摹刻题字原迹。造型、尺寸和朝向均服从现有关卡。

### 模型与接入

[Blender 源文件](JinCi_Yunbian.blend)将两件模型上下错开放置供查看。每件模型的局部原点仍在原匾中心，面向 −X。宽 558、高 168、总厚约 44.31 厘米。[生成脚本](../Tools/yunbian.py)把笔路的中心与宽度一起插值，沿曲线扫出七点截面。笔画根部嵌进木板，字面中间微微隆起。木框沿四角折返，分层压住铜线，角部加折铜件和钉头。复用鱼沼的木纹和氧化铜材质，颜色写入顶点，每件两个材质分区。

| UE 静态网格 | 相对步道原点的中心，厘米 | LOD0 三角面 |
| --- | --- | ---: |
| [SM_YunbianGate](../Content/Yunbian/SM_YunbianGate.uasset) | (−29702, 0, 519) | 10,454 |
| [SM_YunbianStage](../Content/Yunbian/SM_YunbianStage.uasset) | (−19370, 0, 587) | 11,218 |

[步道生成](../Source/JinCi/TempleWalk.cpp)只改两个具名门口。新模型各投射自身阴影，无碰撞、不生成重叠事件、不参与导航。缺少模型或任一材质时沿用旧版几何。开发参数 `-JinCiOldYunbian` 可恢复旧匾。步道实例统计从 4,386 降到 4,312，另外新增两个独立静态网格组件。136 处支撑、40 批前院植被、教学浅池的铜边与倒字石板保留。水面的预制环境倒影没有重新烘焙。

### 实机对照

2026 年 12 月 18 日，UE 5.9 Mac Development，Metal。两版分别启动游戏，独立用户目录，1400 × 850 固定 30 帧。每版两张玩家画面和六张固定镜头。首版“水”的撇尖挨着云纹，细铜线的正面朝向也有误。定稿缩短戏台两侧云纹、收拢字距并反转铜线截面的绕序。从斜侧和框角近景复核。

[实机检查](../Tools/yunbian_check.py)对每个字的中央区域取 RGB 平均值，再取第 95 与第 25 百分位之差，量程 0–255。山门“晋、祠”分别为 160、172，水镜台“水、镜、台”分别为 199、180、187。只检查玩家机位下字面和底色的亮度区分，不能单凭此数判断字形。图像第 360 行至底部覆盖人物、纸偶和浅池等区域，两版逐通道平均绝对差在山门为 0.0400，水镜台为 0.0085。

完整流程另验收了 41 张截图、两条路线、写入与恢复两个独立存档进程及四种终战。220 项 Python 离线测试及序章、量泉和树冠视距三组 C++ 测试通过。资源导入和重启回读均为零错误、零警告。未制作发行包。

### 固定镜头帧耗时

从浅池前的石道向水镜台看，1920 × 1080，视场角 69°。使用 Mac 开发版独立游戏进程，关闭垂直同步和帧率上限，期间不截图、不写入存档。按旧、新、新、旧顺序各启动一次。每次采集 520 帧，从 0 编号，去掉前 120 帧。每版合并 800 帧计算均值及最近秩 P95，包含预热后所有慢帧。

| 版本 | 平均帧耗时 | P95 | 最慢帧 | 超过 30 毫秒 |
| --- | ---: | ---: | ---: | ---: |
| 1.181 | 24.97 毫秒 | 27.03 毫秒 | 56.03 毫秒 | 2 帧 |
| 1.182 | 24.67 毫秒 | 26.58 毫秒 | 33.11 毫秒 | 1 帧 |

四次启动的第 2 帧都超过 90 毫秒，仍需排查启动阶段。预热后平均差为 0.30 毫秒，和两次新版测量之间的波动相近。此处只验证水镜台固定镜头，不推断整个关卡提速。

### 1.182 记录的长梁彩绘问题（1.183 已处理）

沿石道向戏台看的 `BoardAvenue` 机位仍能看到两层屋檐之间的长梁彩绘呈横向色带。取画面左上为原点，截取 x 320–1079、y 122–145 的区域，比较相邻像素的 RGB 平均绝对差。两版均为横向 0.98、纵向 9.52。这个窗口比对的是同机位纹理方向，不能用作其他材质的质量阈值。后续应优先核对 `TempleWalk.cpp` 中长 3157 厘米的上层彩梁和门前横枋的贴图比例，保留柱头、铜边和匾额的安装位置。

### 复现

仓库已含网格和源文件。按需从源代码重建时，Blender 默认只写入 `Saved/Yunbian/mesh`。加 `-- --publish` 只在源文件缺失时写入 Art。UE 脚本默认只读核对，仅在补入缺失网格时追加 `-JinCiYunbianApply`，已存在的网格会保留。对照脚本使用未用过的目录名，Python 图像检查需要 NumPy 和 Pillow。

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/yunbian.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/yunbian_import.py" \
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/quying_study.sh PairA yunbian
python3 -B Tools/yunbian_check.py Saved/Yunbian/PairA
bash Tools/gate_sky.sh boards-bench BenchA
for side in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Yunbian/BenchA/Gate"$side"*.csv
done
```

## 1.162 渠铭 · 山门石尺

沿石道走到第一道浅渠，石尺立在左手边的拓印台旁。从石道正面能读到刻度，转到卷轴一侧仍能看见两道墨迹。它们相隔 13 厘米，与手记「渠尺没动。墨线向上多走了一格。」对应。石尺是围绕晋祠水系设计的游戏道具，尺寸与纹饰均为本作设定。

[源模型](JinCi_Quming.blend)与 [UE 网格](../Content/Quming/SM_Quming.uasset)均为 8,656 个三角面。石座、收分石檐和铜顶沿用泉灯的石灰岩与氧化铜材质。13 道刻度从地面上方 21 厘米起算。第 6 和第 7 道分别位于 86 和 99 厘米，用石面顶点色画出墨迹，经过切角时共用相同的采样位置。其余 11 道用浅嵌铜条表示。两侧的铜钉保留刻度中心。

[山门布置](../Source/JinCi/TempleWalk.cpp)保留原来的 46 × 74 × 198 厘米碰撞体。显示网格不参与碰撞和导航，120 米以外剔除。新旧实机分别记录 4,394 和 4,412 个批量实例，均有 136 个承托体。新网格另占一个组件和两个材质分区，实例数变化不能直接换算为帧率。若网格缺失，仍可显示旧渠尺。

### 渠尺复测

1. 在工程根目录运行 `Blender --background --factory-startup --python-exit-code 1 --python Tools/quming.py`。默认在 `Saved/Quming/mesh` 生成试稿、FBX 与尺寸清单。仅首次创建源文件时加 `-- --publish`，脚本拒绝覆盖已有源文件。
2. UE 5.9 使用经典 FBX 导入路径，启动参数包含 `-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False`。通过 `-ExecutePythonScript` 执行 [导入脚本](../Tools/quming_import.py)，仅补入缺失网格时加 `-JinCiQumingApply`。重启后不带写入参数，回读尺寸、三角面、材质与碰撞。
3. 编译后运行 `bash Tools/quming_study.sh Gate01`，每次选用新目录名。脚本分别运行默认版本与 `-JinCiOldQuming`，独立保存玩家视角、交互提示、首次拓印、回看及四张环境特写。
4. 安装 NumPy 和 Pillow 的 Python 环境中运行 `python3 -B Tools/quming_check.py Saved/Quming/Gate01`。检查新旧镜头、渠水、墨线的明暗和间距，确认首次收集与再次回看均为 1/6，卷轴只显墨一次。

## 1.161 留墨 · 六处泉纹拓片

原本靠近拓印台按 E，金环消失，纸上仍然空白。现在完成拓印，卷轴上会留下对应的墨迹。提示框显示地点、进度、印纹和[手记原句](../Source/JinCi/RiverNotes.h)，常规显示时间 4.2 秒。再按 E 可回看，不会重复增加进度。Tab 仍打开原有手记。后续战斗或谜题消息可以替换提示，避免上一句手记滞留。

| 观察点 | 印纹 |
| --- | --- |
| 山门渠尺 | 石尺、两道墨线和渠水 |
| 水镜台倒字 | 戏台檐口和「归」字 |
| 献殿铜盘 | 铜盘上的两道导水槽 |
| 飞梁桥墩 | 四向桥臂、石拱与水痕 |
| 前殿壁画 | 兽首和错位的倒影 |
| 上层风铃 | 铃身、铃舌和回声 |

图案为[游戏线索](../Design/02-关卡与谜题.md)创作。使用[矢量图案脚本](../Tools/liumo_plates.mjs)生成 2048 × 1024 透明图集，六个图格各为 512 × 512，墨迹的细小缺口使用固定种子。提示框用金色显示同一纹样。纸面沿用 `SM_Rubbing` 的原始网格、朱印、卷边和织纹，[新材质](../Content/Liumo/M_LiumoPaper.uasset)根据斜案局部坐标定位印纹。图集常驻内存，减少首次显示和远处读图时的小图模糊，代价是额外的常驻纹理内存。没有新增场景网格和碰撞。

[场景代码](../Source/JinCi/RiverNotes.cpp)在六个纸面预绑定材质实例。收集时只更新标量，避免首次切换材质时短暂出现占位格。六枚拓片使用既有手记位，无新增存档字段。读档、重开旅程、场景切换时，隐藏中的纸张也会跟随当前旅程。缺少印迹材质时仍可收集和读文字。开发版加 `-JinCiOldLiumo` 可对照原版。

### 复建与验证

先执行 `node Tools/liumo_plates.mjs`，需要 sharp。UE 5.9 的 Python 命令行以 `-JinCiDetail -JinCiLiumoApply` 运行 [liumo_import.py](../Tools/liumo_import.py)，仅创建缺失资产。独立重载时去掉 Apply 参数。复拍使用新目录名，图案检查依赖 NumPy 和 Pillow。

```sh
bash Tools/liumo_study.sh Pair02
python3 -B Tools/liumo_check.py Pair02
```

实机采集各 10 帧，1400 × 850。东南池底使用正式交互逻辑，检查空白、首次拓印、再次回看、恢复到空白记录。六张近景通过恢复完整手记观察各处卷轴。用新旧画面的明暗差提取墨迹，逐一与全部六幅源图案比较。实际跑图另由主线测试逐处完成，潜行路线允许跳过收集。

在 1400 × 850 的实机画面中，六处墨迹与对应源图的分块覆盖率相关系数为 0.91 至 0.96，每处的最高匹配均指向本地线索。飞梁桥墩两次交互的拓片数均为 1。独立存档进程从两枚拓片的自动档切换到一枚拓片的手动档，再按 F9，第二处印迹依次显示、消失、恢复。两条路线、四种终战组合、41 张实机截图与 189 项离线测试通过。

## 1.82 泉灯 · 石道和院门

从山门进来，先看门柱前的石灯，再朝左边的渠尺走。灯纸中心偏暖，边框较暗。靠近能看到铜花格上的氧化斑、檐下小铃和石柱上的水滴浮雕。走到第一道浅渠回望，影子从石座延伸到铺地。南院的两盏灯仍分列双杯两侧。灯具沿用原关卡的四角攒尖顶轮廓与拓印台水纹，属于游戏设计，未按晋祠实物测绘。

### 造型与光影

[建模源码](../Tools/quandeng.py)使用厘米坐标，原点在石座底部正中。灯顶高 171.3 厘米，檐角间宽约 80.8 厘米。最底层向铺石内延伸 0.9 厘米，避免贴地缝隙。四个方向各有一层内退的灯纸，外层为镂空铜花格。弯曲瓦垄沿四坡收向顶珠，四角各有一枚静态小铃。

- [材质](../Tools/quandeng_import.py)复用庭院石材颗粒，分别调节青瓦与石座的粗糙度、底部湿痕、铜绿和高光。每盏灯用独立相位改变纸面亮斑。灯纸为自发光材质，没有新增 51 个点光源。
- [步道实例](../Source/JinCi/TempleWalk.cpp)沿用原位置、朝向和比例。中轴 20 盏，山门及水镜台门前 4 盏，渠尺旁 1 盏，侧院沿线 24 盏，量泉案两侧 2 盏。保留步道的 136 处支撑，灯体与投影网格均无新增碰撞。地宫石灯仍用原资产。
- `SM_Quandeng` 按屏幕占比分四级。近景 14,792 个三角面，阈值 0.33、0.137、0.056 分别切换至 5,326、1,996、770 个三角面。灯体和投影沿用相同的 69 至 90 米裁剪设置。
- `SM_QuandengShade` 用 88 个三角面概括石座、灯室和攒尖顶，复用灯体的 51 个变换。花格、小铃和每一道瓦垄没有独立投影。若简化投影组件注册失败，保留详细网格投影。开发参数 `-JinCiOldQuandeng` 可恢复野菊版步道灯。

### 复查

```bash
bash Tools/jinci.sh build
bash Tools/quandeng_study.sh
```

使用 UE 5.9、macOS、Python 3、Node.js、sharp 和 Swift。采集结果在本机 `Saved/Quandeng/`。对比 `before/` 与 `after/` 的 1 组第三人称画面和 12 组固定机位。建议查看 `Play`、`Threshold`、`Paper`、`Shadow`、`Rubbing` 和 `Cups`。短片 `Quandeng.mp4` 以山门灯、灯罩和南院双杯为中心各环绕 32 度，长 9 秒，1280 × 800，每秒 30 帧。

[机位检查](../Tools/quandeng_check.py)核对灯具数量、阴影、屋顶、植被及浅池，逐帧检查 PNG 尺寸、校验和、重复帧与生成时间。[光影检查](../Tools/quandeng_light.mjs)比较 `Shadow` 画面中两块 160 × 40 像素的铺地。投影区平均灰度下降 52.06 级，对照区平均灰度不变。该数值只反映此机位的像素差。山门首段 90 帧都能识别出亮起的灯纸。

仓库包含已导入的模型和材质。需要从源码生成缺失的资产时，先用 Blender 导出，再执行 UE 导入。已有资产会保留。省略 `-JinCiQuandengApply` 可只读检查。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/quandeng.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiQuandengApply \
  -run=pythonscript -script="$PWD/Tools/quandeng_import.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 北院观景台

[山门关卡](../Source/JinCi/TempleWalk.cpp)在播放时生成。北院两侧各铺 18 级石阶，高差 222 厘米，水平长度 890 厘米。踏步由分块石面、压边、石柱和柱顶组成。角色胶囊沿连续斜面行走。栏柱使用独立碰撞体，平台前后的基座分段铺设压顶与石芯。山门、水镜台与两院共 5,321 个实例和 136 个碰撞体，另有树木、纸偶与拓片独立布置。

## 如何布置

**青衣纸偶**　薄片侧影与水袖构成戏台轮廓，侧脸、红花、凤冠、飘带、肘钉和六片扇裙分层。透光感来自空心花瓣、冠饰、裙片间隙以及 Ritual 的 Inlay 亮色。纸片本身使用不透明材质。为保留剪影，建议让 +X 朝向玩家主要来路，玩家沿世界 +X 方向行进时可取 Yaw 180°。腰间水滴扣位于约 z=95。动作按整件轻摆，关节没有单独骨骼。训练目标是水中倒影里游动的墨团。保持人物与目标的交互独立，避免误导玩家攻击纸偶。

**水纹拓印台**　斜案向 +X 下倾 16°，展开的素纸中心约 z=74。左右滚轴间留白，朱印只放角落。案前铜扣嵌水滴和三道波纹，左右分置拓包和印章。六个观察点可共用同一模型，各自保留拓片索引。建议交互提示置于 z=110 左右，给相邻谜题留出站位。

**柏树**　原点在根部，树冠略向 +X 倾，最远至 x=603.4。选用工程已有的 Detail 树皮和枝叶材质，628 张带中脊的折面承接柏叶遮罩。建议沿墙错开树位，转动朝向并略改比例，使枝叶避让水镜台视线。密集成片时优先减少树冠之间的遮罩重叠。树干碰撞可由关卡单独设置，避免树冠挡住镜头和走道。

三件均不包含自动碰撞体，不增加材质。由游戏层控制可见性、动作、交互和进度。

## 重建与复测

在工程根目录运行。Blender 5.2.2 脚本沿用 [几何工具](../Tools/pilgrim_shapes.py)。柏叶遮罩优先读取 `Saved/Detail/T_Spray.png`，也可从源文件内的打包数据读取。首次从零搭建时可用 [detail_patterns.py](../Tools/detail_patterns.py) 生成原始遮罩。

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/prelude.py -- --preview
```

每次导出三份 FBX 与 `Saved/Prelude/parts.json`。预览输出同目录下的 Prelude、Paper、Rubbing、Cypress 四张 PNG。脚本会将网格副本三角化，校验每个角点的切线和副法线。首次另行指定 `--publish` 才会创建 .blend，并重新打开检查网格数、UV、顶点色、材质和柏叶遮罩。已有艺术源文件受到覆盖保护。

UE 5.9 使用 [prelude_import.py](../Tools/prelude_import.py) 检查资产包。首次导入时三个目标必须均为空，将下方的 `-JinCiCheckPrelude` 改为 `-JinCiImportPrelude`。新进程运行原命令可只读复核包围盒、落地原点、材质路径和 LOD0 分区。

```sh
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiCheckPrelude -ModelContextProtocolPort=8625 \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/prelude_import.py" -nullrhi -unattended -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding
```

修订后的纸偶在眉眼处保留整片剪纸轮廓。三件模型均通过 Blender 三角化和切线检查。UE 5.9 重导纸偶及另进程读回三件资产均为 0 错误、0 警告，读回标记为 `JC_PRELUDE_READBACK`。
