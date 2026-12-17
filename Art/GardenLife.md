# 山门与庭院植被

[AGardenLife](../Source/JinCi/GardenLife.cpp) 按山门至水镜台、两侧院落、主庭院三个区域布置植物，使用厘米坐标。每处种植带使用固定随机种子。树干、叶片和石块在创建时生成，读档和切换区域时保持相同位置。

- **山门与水镜台**　草束沿铺石外沿、渠边接缝和反照池两角生长。保留中间石道、渠尺、拓印台与倒字的视线。低矮松柏衬托原有大柏树，少量暖黄树冠标记转折。
- **北院**　水池角落有浮叶和菖蒲，蕨丛从台基与石缝向外伸。亭子两端坡道、听音砖和穿院石道留空。
- **南院**　草穗和浅色花灌木集中于水岸，三座小池外围用山石收边。两杯、石拱门与三块刻度碑前保留操作空间。
- **主庭院**　以既有古柏为主，只为献殿台脚、廊下与池沿补少量地被，避开桥面和退水区域。

## 1.153 沿阶 · 水镜台浅池石缝

从山门进水镜台，池边原有的小草在侧面只有几根细线。从拓印台回看教学池，这些草束的根部又直接贴着平整的石板。这一版针对两侧外沿的石缝补种，让叶片在逆光和低角度下也能看清轮廓。种植和花序的疏密按游戏镜头设计，未对现场物种作鉴定。

[沿阶地被](../Source/JinCi/GardenLife.cpp)在原有小草之间增加 12 处高低不同的植株，两岸错开排布。每处用一层埋入石面的土脊、七团苔土和低叶打底，三束草叶从内向外弯垂。长叶横截面有折起的中脉，中间一束沿叶长增加到十排顶点。五处高草抽出十根弯曲的细穗，每茎八段，叶和穗粒从实际茎节点伸出。沿用双面植被材质 `M_YejuLeaf`，每根茎及附着的叶、穗共用风动相位。从根部到穗尖按高度参数的平方增加摆幅。

### 位置与开销

- 沿池两侧的外缝布置，水域半宽 504 厘米。新增网格的最近静态顶点距池心横向 518.15 厘米，最高点 45.77 厘米。靠近“归”字板的一侧止于 X = −19610.60 厘米，距字板西沿还有约 68 厘米。边界数据不含顶点着色器的风动偏移。
- 复用步道第 4、16 号地被批次。两侧共增加 21348 个顶点和 25088 个三角面，步道总面数由 1683866 变为 1708954，增加约 1.49%。仍为 40 个批次，关闭植被碰撞。使用独立的固定随机序列，避免后续花木跟着移动。
- 继续使用已有的地被渲染距离和阴影设置。近景叶脉和苔土颜色来自共用材质，浅池远景环境图未重新采集，不包含新增细穗的动态倒影。

### 实机验收

Mac UE 5.9 开发版。通过 `-JinCiOldYanjie` 回看 1.152。两版使用独立的测试目录。`Pair02` 每版固定 30 帧每秒，1280 × 800，每镜头 90 帧，依次看玩家、走近右岸、右岸石缝、左岸穗头和隔池回望。用[实机检查脚本](../Tools/yanjie_check.py)比对相机、截图序号、纸偶动作、每批网格和碰撞状态。

两版各 450 帧均完成核对，只有预期的两批地被发生变化。玩家机位取纸偶和铜环所在区域，横坐标 213 至 471，纵坐标 318 至 502，前后平均绝对差为 0.011 灰度级。左岸近景用旧画面扣除静止的石板背景，追踪一根穗梢的差异像素中心。90 帧中横向移动范围 13.15 像素，纵向 4.25 像素，连续帧最大步长 1.34 像素。此项衡量屏幕上的运动，不能换算为实物风速。

右岸近景固定相机 (−20019, 626, 3655)，视野 58 度。1920 × 1080，关闭垂直同步，无截图、无操作、无存档。每组新开四次 UE 进程，按旧、新、新、旧交错采样。下表帧耗单位为毫秒。超过 50 毫秒的帧数按照分界帧前后分别计数。

| 采集 | 版本 | 中位数 | P95 | 最慢帧 | GPU 中位数 | 分界前慢帧 | 分界后慢帧 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 短测 1 | 纹金 | 16.42 | 21.00 | 105.02 | 16.15 | 4 | 1 |
| 短测 2 | 沿阶 | 15.93 | 26.19 | 100.32 | 15.76 | 4 | 2 |
| 短测 3 | 沿阶 | 16.54 | 22.05 | 129.33 | 16.16 | 6 | 2 |
| 短测 4 | 纹金 | 17.33 | 27.18 | 176.19 | 17.08 | 4 | 1 |
| 长测 1 | 纹金 | 15.70 | 18.13 | 21.95 | 15.25 | 4 | 0 |
| 长测 2 | 沿阶 | 15.73 | 17.99 | 22.53 | 15.30 | 5 | 0 |
| 长测 3 | 沿阶 | 15.74 | 18.62 | 45.32 | 15.35 | 5 | 0 |
| 长测 4 | 纹金 | 14.68 | 16.70 | 23.73 | 14.24 | 5 | 0 |

短测 `Profile01` 采 220 帧，前 60 帧作为预热。四轮都出现过百毫秒以上的慢帧，最慢帧的渲染线程耗时为 100.38 至 177.78 毫秒，同帧 GPU 耗时为 15.16 至 17.70 毫秒。渲染图执行和等待事件都出现过峰值。暂未确定根因。

长测 `Steady01` 采 720 帧，前 240 帧作为预热。其后每轮 480 帧中，沿阶的两轮中位数平均比纹金高约 0.55 毫秒，P95 平均高约 0.89 毫秒。两版预热后都没有超过 50 毫秒的帧。此结果仅覆盖本机右岸固定视角，进入场景时的卡顿仍需单独跟踪。

### 复拍

编译后在工程根目录执行。每次换用新目录名。图片检查需要 NumPy 和 Pillow。

```bash
bash Tools/yanjie_study.sh PairRepeat01
python3 -B Tools/yanjie_check.py PairRepeat01
bash Tools/yanjie_study.sh ProfileRepeat01 timing
python3 -B Tools/yanjie_check.py ProfileRepeat01 timing
bash Tools/yanjie_study.sh SteadyRepeat01 steady
python3 -B Tools/yanjie_check.py SteadyRepeat01 steady
```

## 1.150 层柏 · 圣母殿后的柏林

从献殿门内隔池看圣母殿，远坡柏树的叶簇原先容易连成宽片。移到院墙旁仰视时，几片朝向相近的叶簇会同时收成细线。沿用[晋祠周柏的枝展参考](Detail.md#119-殿北的周柏与撑天柏)，让侧梢长在弯曲的枝脊上，向两侧平展，再由短梢打散边缘。63 株树沿用游戏中的树位和高度关系。殿北单独建模的周柏、院内近树及玩家可走区域均未改动。

### 两次试作

[生成器](../Tools/cengbai.py)以原始枝杈为起点。第一版每簇有一支主梢和两支侧梢，近处的叶面仍然拥挤。第二版收窄近处的叶面，从第一支侧梢上再长一支短梢。靠墙 24 株每簇使用两支各 8 个三角面的长梢、两支各 4 个三角面的短梢。每支在中脊两侧下折，折角、偏转和颜色按固定种子变化。远坡 39 株的上部保留三支，下部减为两支，每支 4 个三角面。分层随树位固定，镜头移动时不切换网格。

| 区域 | 树木 | 原版三角面 | 第一版 | 采用版 |
|---|---:|---:|---:|---:|
| Ridge_E0 | 32 | 85,980 | 116,436 | 109,704 |
| Ridge_E1 | 31 | 73,536 | 102,642 | 93,930 |
| 合计 | 63 | 159,516 | 219,078 | 203,634 |

[导出时](../Tools/yunbai.py)用原树冠高度计算树形偏斜，保留根部位置。沿用院墙净空检查，共核对 157,887 个多边形，4 株树收拢低枝。[重新读入 FBX](../Tools/yinlin_verify.py)逐面比对，原有 59,346 个木质三角面的顶点、绕序、法线、颜色和纹理坐标均相符。检查所有重合的叶面顶点，风动权重一致。

[场景](../Source/JinCi/Court.cpp)使用 [E0](../Content/Cengbai/SM_Cengbai_Ridge_E0.uasset) 和 [E1](../Content/Cengbai/SM_Cengbai_Ridge_E1.uasset) 两组网格，沿用树皮材质和双面透光的 `M_BaixiTips`。叶缘细节仍用透明遮罩，极近处能看出折面。两组保持无碰撞、无动态投影。水面预先生成的庭院全景图没有重烘。开发版参数 `-JinCiOldCengbai` 切回东柏，隐林实验仍单独使用拆分网格。若新网格或叶材质校验失败，逐区回退到东柏。

### 复拍和性能

Mac UE 5.9，`Pair02`。以每秒 30 帧、1280 × 800 分辨率，对照新旧各 270 帧。前三秒保留玩家视角和任务提示。随后用两个验收机位仰看树冠、沿屋脊横移。逐帧核对机位、两组网格、投影、碰撞、鱼沼材质和截图唯一性。

- 入口取屋脊上方的 346 × 62 像素区域。按 0 至 255 灰度计，平均 35.56% 的像素相差至少 10 级。匾额与水面采样区最大差值分别为 3 和 1。沿屋脊横移时，全画面平均有 6.31% 的像素相差至少 10 级。
- 树冠近景每隔 5 帧与半秒后对照，变化至少 10 级的像素占比均值由 6.97% 增到 8.23%。这个值包含风动和渲染噪声。

另用 `Profile01` 交替运行 4 次 1920 × 1080 的入口固定镜头。关闭帧率上限和垂直同步，不锁步、不截图。每次采集 220 帧，统计后 160 帧，单位为毫秒。

| 顺序 | 版本 | 帧耗中位数 | 第 95 百分位 | 最大值 | GPU 中位数 |
|---|---|---:|---:|---:|---:|
| 01 | 东柏 | 17.76 | 18.41 | 19.23 | 17.32 |
| 02 | 层柏 | 18.01 | 18.57 | 19.06 | 17.56 |
| 03 | 层柏 | 17.99 | 18.65 | 24.85 | 17.58 |
| 04 | 东柏 | 17.76 | 18.81 | 20.47 | 17.33 |

新版两次的帧耗中位数平均增加 0.24 毫秒，约 1.35%。320 帧中，原版 2 帧、新版 3 帧达到或超过 20 毫秒。第三轮最高一帧的渲染线程耗时 24.77 毫秒，GPU 计时 19.83 毫秒，无法据此确定峰值原因。此处只测了本机入口，未测整条路线的帧耗。

### 重建与检查

先按[东柏重建步骤](#1121-东柏--圣母殿后的树梢)生成原版 FBX 供比对。在工程根目录执行下列命令。`-JinCiCengbai` 只读检查现有资产，首次创建缺失的资产时替换为 `-JinCiCengbaiApply`。实机复拍需要编译好的开发版，图像检查使用 Pillow 和 NumPy。每次运行选用新的输出目录名。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baixi.py -- --cengbai
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/yinlin_verify.py -- --cengbai
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiCengbai \
    -run=pythonscript -script="$PWD/Tools/yunbai_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/yingbo_study.sh --cengbai PairRepeat01
python3 -B Tools/dongbai_check.py --cengbai PairRepeat01
bash Tools/yingbo_study.sh --cengbai ProfileRepeat01 timing
python3 -B Tools/dongbai_check.py --cengbai ProfileRepeat01 timing
```

## 1.142 阶柏 · 北院登亭台阶

从听瓦碑向台阶看，旧版的树冠收在树干上方，下层几根短枝的末端孤立在墙前。沿用[晋祠周柏的低枝姿态参考](Detail.md)，给台阶旁第 18 号柏树添加四条斜出的侧枝。它们在向外伸展时略微下垂，末端上扬，枝条间留出能看见亭檐和瓦墙的空隙。枝展按游戏中的坡道和镜头设计。

- [原始模型](JinCi_BaiyinCypress.blend)的第 10、11、13、15 圈各有 46 个顶点。从各圈中心引出新枝。转换时反转 Blender 的 Y 轴，沿用[原树位置](../Source/JinCi/CypressSites.h)、实例旋转、缩放和下埋量。主干网格、其余 19 株柏树和原有根系不变。
- [生成代码](../Source/JinCi/GardenLife.cpp)的 `StairBoughs` 在每条大枝末端七个截面上各生出一条支枝。28 条支枝上共有 140 处分叉和 840 簇折弯的鳞叶，颜色从枝内向外逐渐变亮。用独立随机序列，新增网格并入第 34、35 组。沿用叶尖风动和远景简化。细叶边缘仍使用透明遮罩，木质侧枝自身不会随主冠大幅摆动。
- 近景增加 6,720 个叶面和 2,308 个枝干三角形，远景叶面减至 3,360 个，木枝保留。没有增加组件或碰撞。听瓦池水面、听音砖和碑位保持原样，水面中原有的远树倒影并未为新增枝条重烘。
- 在工程根目录执行 `bash Tools/pusui_study.sh --jiebai StairRepeat01`，每次换用空闲标签。开发版通过 `-JinCiOldJiebai` 恢复 1.141。两版各录制入口游玩、台阶全景、沿树冠横移和仰视低枝四个镜头，各 90 帧，另拍南院对照。结果位于 `Saved/Jiebai/StairRepeat01`。在 `compare.mp4` 中左侧为旧版，右侧为新版。

## 1.141 叶映 · 长叶、低芽和半浸卵石

上一版只有两道茎影从听瓦池的卵石间伸入水面。现在贴近石岸，能看见高叶和低芽在水中交叠，叶影间仍能看清池底。原来的茎秆和穗头继续单独计算，池心留给银杏与古柏的倒影。

- [导出网格](../Source/JinCi/GardenLife.cpp)从北池实际生成的八丛植物中取长叶、低芽和 96 块岸石，共 33,376 个三角面。数据以各丛水线为原点，跳过茎秆、穗头和浮叶。串行导出与正常游玩使用同一组坐标和随机序列。
- [生成覆盖图](../Tools/yeying_bake.mjs)按水平方向 −70° 至 70° 每隔 20° 取一组，仰角分别为 6°、22°、38°、54°。共生成 256 个视图。只保留水面以上离观察者最近的表面。每个视图先计算 512 × 256 个采样点，再缩至 256 × 128。红、绿通道分别记录叶片与石块的覆盖率，蓝通道记录亮度。整张[覆盖图](../Content/Xingying/T_YeyingBank.uasset)为 2048 × 4096，按线性遮罩读取。
- [反射计算](../Tools/yeying_rays.py)按水波偏转后的光线选择一丛，混合相邻两档方向和仰角共四个视图。按投影高度渐入风动，并让贴近水线的部分保持稳定。该方法近似整丛的轮廓，不能逐片还原叶间遮挡。沿岸擦过的光线、接近垂直俯视的光线以及远处过细的投影逐渐淡出。常规游玩视角的变化很小。
- [北池新材质](../Content/Xingying/M_YeyingWater.uasset)从穗波复制，将岸草节点放在水岸和蒲穗反射之间。首次生成时在开发构建中使用 `-JinCiCourt -JinCiQuantingBench -JinCiAnpuBench -JinCiBench -JinCiVerifyBeds -JinCiSerialBeds -JinCiYeyingBake` 导出八丛数据至 `Saved/Yeying/stands`。执行 `node Tools/yeying_bake.mjs` 生成缺失的覆盖图，追加 `--check` 可重新计算后逐字节核对。[UE 导入脚本](../Tools/yeying_import.py)仅在传入 `-JinCiYeyingApply` 且对应资产缺失时创建。复拍会核对第 28、29 组网格校验值，改动这两组时需复核覆盖图。
- 执行 `bash Tools/pusui_study.sh --yeying BankRepeat01`，使用未占用的标签。在 `Saved/Yeying/BankRepeat01` 查看 `Yeying.mp4` 和 `compare.mp4`。对照左侧用 `-JinCiOldYeying` 复现穗波版。两版水草网格、碰撞、岸石和浮叶均相同。

## 1.140 穗波 · 听瓦池蒲穗倒影

[北池水面](../Content/Xingying/M_SuiboWater.uasset)沿用莲脉版的银杏与古柏倒影、浮叶暗边和浅滩折射。贴近石岸时，两道茎影从卵石间向水中延伸。沿池边移动，视角降低时偶尔能从浮叶间看到穗头。水镜台、量水池、鱼沼和其他水域沿用原有材质。

- [反射计算](../Tools/suibo_rays.py)记录 UE 实际生成的九根蒲草的根部与穗底世界坐标，单位为厘米。着色器沿原水面的反射方向检查茎秆，先用半径 46 厘米的球排除射线不经过的植株，再取离射线最近的中心线位置。细茎逐步过渡到较粗的褐色穗头，重叠时取前方命中的一根。风动取穗底相位，根部钉住，沿高度线性近似。水面每像素覆盖范围从 1.2 增至 4.5 厘米时淡出。
- 茎秆、穗头以变宽的线段近似。没有逐叶追踪周围的长叶和低芽，也没有单独反射卵石。关掉水草显示时倒影一同关闭。北池无法加载新材质时尝试莲脉版。该处仍是玩法布景，沿用[晋祠水院的实景参考](Detail.md)。
- [导入脚本](../Tools/suibo_import.py)只在目标缺失且明确提供 `-JinCiSuiboApply` 时从莲脉复制资产，将新节点接在岸沿反射和水面光照之间。独立回读验证了新增节点、所有输入、输出连接和原纹理引用。后续改动植株坐标时应先核对 `-JinCiVerifyBeds` 下的 `JC_SEED_STALK` 记录，更新坐标并另存材质。实机检查会拒绝与材质记录不符的坐标。
- 在项目根目录执行 `bash Tools/pusui_study.sh --suibo BankRepeat01`，使用未占用的标签。输出位于 `Saved/Suibo/BankRepeat01`。两版均保留立体蒲穗，左侧加 `-JinCiOldSuibo` 关闭新增反射，右侧使用默认材质。四段镜头各 90 帧，加一帧南院对照。近岸实测见[性能记录](Performance.md)。

## 1.139 蒲穗 · 听瓦院北池

站在听瓦院的石岸向下看，原来的高叶几乎都以同样的尖端收尾。新版本让两岸的蒲草呈现不同的成熟程度。植株位置和数量为游戏布景设计，保留[晋祠水院参考](Detail.md)中开阔的水面和院墙前的树影。

- [WaterFringe](../Source/JinCi/GardenLife.cpp)沿用[八处植株坐标](../Source/JinCi/NorthBank.h)。高度参数达到 52 厘米的六丛各长一根主穗，其中三丛从邻根再长一根浅色侧穗。主穗较直，侧穗朝不同方向倾斜。两丛低草不长穗。每根茎穗由 16 个八边形截面和一个收尖顶点构成，根部固定，茎与穗在接缝处沿用相同的风动权重。
- 每丛五个叶丛，每个叶丛七片长叶。内侧新叶保持原状，向外的六片叶子按叶序和朝向逐渐枯黄。前四分之一保留原有曲线，之后逐步向侧下方弯曲，按新的切线重新计算叶面法线。位置随机序列不变，浮叶、石块与水面材质保持原位。新增穗头沿用原有植被投影，水面未单独模拟每根茎穗的倒影。
- 开发版加 `-JinCiOldPusui` 可复现首景版。执行 `bash Tools/pusui_study.sh BankRepeat01`，用未占用的标签保存两组机位。每组在独立用户目录运行，不覆盖原蒲矶对照。四段镜头分别经过玩家视角、听瓦碑近岸、对岸横移和跨池远望，再拍一帧南院。旧版相机的截图名仍为 `Puji_####.png`。

## 1.138 首景 · 九座水池的加载顺序

[步道](../Source/JinCi/TempleWalk.cpp)首次创建九座带石沿的池子时，先检查岸石，再读取 `M_QiuyingWater` 并创建 1281 × 3 的水岸距离纹理。成功后，北院听瓦池继续用 `M_LianmaiWater` 处理浮叶接触与倒影，南院三个量水池用 `M_QuanyiWater` 显示刻度。水镜台台前水面、沿途水渠与鱼沼各有独立材质。

- 当前材质或距离纹理不可用时，优先调用 `M_XiliWater`。它也不可用时调用 `Taigen/M_HanfangWater`。如果岸石不可用，直接走后一条路径。
- 开发模式在 `-JinCiEntryProbe` 下加 `-JinCiWaterFallback=1` 或 `=2` 可分别模拟两档降级。测试跳过对应加载，保留磁盘上的资产。两次独立启动都生成了 9 座水池与 45 组无碰撞浮叶实例，距离纹理为 0 × 0，未启用需要该纹理的北池和量水池特效。第一档保留 714 块分段岸石，第二档沿用含芳水面的旧岸边，不生成这层岸石。
- `JC_POOL_LOAD` 记录两种备用材质的请求次数和基础材质名。正常流程两项均为 0。加 `-JinCiOldShoujing` 可复测上一版先后读取两种备用材质的路径。耗时与验证方式见[进场实测](Performance.md)。

## 1.137 预荫 · 山门首次进场

[植被管理](../Source/JinCi/GardenLife.cpp)仍在首次显示步道时生成并注册全部 40 组无碰撞组件。此前高画质下先给 40 组打开投影，再由山门相机关闭其中 32 组。调整投影会触发渲染数据重建。新版在组件注册前使用同一套相机位置、包围盒和太阳方向计算投影范围，山门首次就只给 8 组打开投影。后续沿用原来的移动阈值、投影滞回和远近树冠切换。

- 只在高画质启用投影裁剪时延后显示远处组件。相机到组件中心的水平距离需超过原有剔除距离乘以视距倍率再加 14 米，同时这组植被的影子不能落在玩家附近。倍率取引擎视距设置和视场角曲线两端较大值的乘积，最低按 1 计算。
- 每次更新镜头会先检查还未显示的组件，再应用常规移动阈值。镜头跳转可以一次启用多组。已启用的组件继续交给 UE 做常规剔除，后退时不会反复重建。更换区域后重新进入、切换画质及关闭投影裁剪时使用原有完整显示路径。地表、树木和水面资产均未改动。
- 山门测试延后了 26 组渲染数据。常规和潜行路线到达献殿前均已启用全部 26 组。检查使用 `JC_YUYIN`、`JC_YUYIN_WAKE` 和 `JC_LIANJING` 记录，构建与进场时间分开报告。开发模式加 `-JinCiOldYuyin` 可切回 1.136 的显隐方式。

## 1.136 蒲矶 · 北池蒲草根部

从听瓦碑前转向池沿，几片高叶直接没入一整片水色，横向移动时尤其显得单薄。沿用[晋祠水院的实景参考](Detail.md)，在游戏里的八丛蒲草间加入小块卵石和石缝低芽，让根部、贴水叶片和高叶能相互遮挡。石块分布属于关卡设计。

- [RushFoot 与 WaterPebble](../Source/JinCi/GardenLife.cpp) 按每丛的宽度设置 2 至 5 处落点，共 32 处。每处布置一块偏心的主石和两块较低的伴石。每块石头用五圈截面和一个顶点构成，水线以下压暗，顶部向一侧缓倾。石面的苔色用顶点色混合，湿痕围绕静态水位分布，不随波纹升降。
- 石缝中新长出 160 片低叶，沿叶脊折起并向外弯曲，沿用蒲草的风动与根部约束。落点和短叶使用独立的固定随机序列，保留莲脉版的水草、浮叶和池心五组睡莲。卵石和低叶分别并入第 29、28 组，无新增组件或碰撞。水面继续使用莲脉材质，石块下方沿用蒲草根部的暗部，未单独烘焙卵石倒影。
- 执行 `bash Tools/qianjie_study.sh --puji`，以 `-JinCiOldPuji` 还原 1.135。按玩家路线、听瓦碑近岸、对岸横移和跨池远望各拍 90 帧，另拍南院对照。检查操作提示、听瓦碑、浮叶与池心倒影。录像写入 `Saved/Puji/compare.mp4` 和 `Saved/Puji/Puji.mp4`。

## 1.135 莲脉 · 听瓦院北池浮叶

沿听瓦碑一侧的石岸俯看，旧版三片浮叶共用一块暗斑，叶片间的水纹也随之变暗。新版保留两岸八丛水草和池中五组睡莲，只调整每丛内侧的三片小浮叶及叶下水色。池心仍留给银杏和建筑倒影。

- [浮叶网格](../Source/JinCi/GardenLife.cpp)从叶心向外布置六圈顶点，沿十二个扇区起脊，在两瓣之间留出开口。最外两圈先抬起再下卷，黄绿、青绿和深绿三种底色随叶片角度和叶缘起伏变化。每片 295 个顶点、528 个三角面，沿用地被组件和材质，无碰撞。岸草仍随风摆动，浮叶固定在水面，暂未模拟浮力。
- [位置表](../Source/JinCi/NorthBank.h)给出三片浮叶相对每丛水草的偏移与基准半径。北池专用材质 `/Game/Xingying/M_LianmaiWater` 在叶片附近取三个圆形轮廓的最短距离，分别淡出贴叶暗边和外圈软阴影。叶间重新露出池底和水纹。圆形近似未追踪叶片开口及卷边，近看开口内仍有暗色。
- [材质脚本](../Tools/lianmai_import.py)以岸蒲为源，在 UE Python 命令行传入 `-JinCiLianmaiApply` 时仅创建缺失的材质。再次运行会逐项比对自定义表达式和纹理引用。若更改位置表，需同步另存材质并更新场景引用。
- 执行 `bash Tools/qianjie_study.sh --lianmai`，分别从玩家路线、听瓦碑近岸、浮叶上方横移和池面全景拍摄。每个机位各取 90 帧，另拍南院对照。旧版加 `-JinCiOldLianmai`，两版均保留剪叶。对比录像在 `Saved/Lianmai/compare.mp4`，新版单片在 `Saved/Lianmai/Lianmai.mp4`。

## 1.134 剪叶 · 北院树冠

从听瓦碑看向银杏，常绿树与银杏的叶簇局部交叠。每簇的近景网格由三行三列顶点组成，八个三角面共用一张有透明边角的遮罩。剪叶把右下角沿叶根横向移向中点，把左上角沿叶尖横向移向中点。这两个顶点各只属于一个三角面。位置和纹理坐标按同一比例收缩，保留原有平面、叶脉位置、风动权重和枝条连接点。

- 常绿叶簇的两个角移到横向纹理坐标 0.72、0.36，银杏移到 0.94、0.23。两种叶簇的纹理坐标覆盖面积分别减少 16% 和 7.25%。屏幕上节省的像素量会随视角、叶片弯曲和遮挡改变。
- 先保存远景网格，再调整近景叶簇。十个步道分区共有 15,120 簇常绿叶、6,720 簇银杏叶，合计调整 43,680 个角。组件、碰撞、三角面数量和远近景切换距离保持不变。
- [遮罩检查](../Tools/jianye_masks.py)从原始生成脚本重建纹理，按面积平均检查 1024 到 1 像素共 11 级的纹素中心。它只检查源纹理。压缩、运动与采样过滤的影响另看 UE 复拍。
- 「杏幕」是另一项独立实验，用纹理数组替换双纹理采样。默认游玩使用林汀双纹理。实验版与原版都保留完整叶簇，以便单独测量采样变化。仅在开发版通过 `-JinCiXingmu` 启用实验。需要重建时运行 UE Python 脚本 [xingmu_import.py](../Tools/xingmu_import.py)，传入 `-JinCiDetail -JinCiXingmuApply` 并保持原始遮罩可用。

按以下顺序独立复拍。每项含 360 帧游玩视角、树冠近景、树下横移与隔池观察，另对照南院常绿树。对比录像分别保存在 `Saved/Jianye/compare.mp4` 和 `Saved/Xingmu/compare.mp4`。

```bash
/usr/bin/python3 -B Tools/jianye_masks.py
bash Tools/qianjie_study.sh --jianye
bash Tools/qianjie_study.sh --xingmu
```

## 1.133 岸蒲 · 听瓦院北池

从听瓦碑前向东南看，北池原有水草集中在四角，长边中间只有水面与石条。沿两条长边各补四组水草，在听瓦碑一侧留出较宽的水面，便于从对岸看银杏倒影。位置按游戏里的池沿和视线安排。原有五组睡莲、石岸与行走区域未移动。

- 每丛水草长出五束主叶和三束低芽。主叶从直立到下垂依次使用 5、7、10 道截面，沿中脊折起叶缘。低芽从主根旁错开，靠近水面。八丛共 376 片风动叶，另有 24 片静态浮叶。叶片直接并入第 28 号地被组件，与原有水草共用风动材质和远距剔除规则。
- [岸边位置表](../Source/JinCi/NorthBank.h)用相对池心的厘米坐标描述每丛的中心、宽度、高度和伸展方向。[网格生成](../Source/JinCi/GardenLife.cpp)与[水面材质生成](../Tools/anpu_import.py)共用此表。每个水面像素按两岸分区选取一丛，计算根部和浮叶下方的接触暗部、粗糙度和细波。遮蔽按簇估算，不能逐叶追踪移动的投影。
- 仅北池使用 `/Game/Xingying/M_AnpuWater`，复用原有银杏、远山和建筑反射。新材质未增加纹理采样。需要重建时，保留原始杏影资产，使用 UE Python 命令行运行 `Tools/anpu_import.py` 并传入 `-JinCiAnpuApply`。脚本仅创建缺失的资产。已有资产会核对材质中的位置和纹理引用，位置表变更时需另存新版本。
- 从工程根目录执行 `bash Tools/qianjie_study.sh --anpu`，按玩家视角、近岸、对岸横移和池面全景各拍摄 90 帧。旧版使用 `-JinCiOldAnpu`。检查 40 组植被中仅第 28 组变化，南院对照不受影响。录像写入 `Saved/Anpu/compare.mp4`，单独查看新版用 `Saved/Anpu/Anpu.mp4`。

## 1.132 杏梢 · 听瓦碑旁的银杏与北池倒影

树形与秋色继续参照「林汀」一节收录的晋祠王琼祠前古银杏资料。游戏中的银杏位于 (−15058, 4740) 厘米，树高参数为 706 厘米。保留主干、根系、14 条主枝和 70 根侧枝的位置，避免侵入听瓦与石灯间的通道。

### 银杏枝叶

- 每根侧枝有四处末梢。280 根新增细枝各承托两圈扇形叶，每圈三片。每根侧枝原有九片单叶中的八片改由末梢承托，仍在侧枝保留一片。全树单叶从 630 片增加到 1,750 片，仍采用带中央缺口和折起叶缘的立体扇形，叶柄的风动权重为零。
- 原有 840 簇带遮罩的叶片继续提供树冠体量。末端叶簇沿新枝伸出，两侧叶簇分别调整俯仰、宽度、弯曲和色相。保留原有随机采样顺序，树下落叶、地被和相邻花坛位置不变。
- 40 组步道植被中只有北院第 29、30、31 组改变，分别对应单叶所在的灌木层、叶簇和树皮。新增 15,680 个叶面三角形与 1,680 个枝干三角形，未增加组件、碰撞或导航。叶簇仍按远近选择简化网格，新增细枝和扇形单叶没有单独的远景简化。

### 北池映影

只在 (−12650, 3970) 厘米处的北池使用 `M_XingyingWater`。材质沿用原水面折射、水草、波纹、远山和建筑，换用两株北院银杏的独立倒影图集。原有八株树的图集保留给其他池塘。采样按观察方向在相邻角度之间混合。枝叶轮廓由 UE 实际网格预计算，水纹和树冠扰动实时计算，无法逐片还原叶尖的即时摆动。

在工程根目录用以下命令复拍。每组包含两版各 360 帧的实机录像，另有一对南院对照图。第一组固定水面，比较游玩视角、树冠、树下横移与隔池视角。第二组固定新树形，比较水面全景、倒影、横移与近景。分别在 `Saved/Xingshao` 和 `Saved/Xingying` 查看 `compare.mp4`。

```bash
bash Tools/qianjie_study.sh --xingshao
bash Tools/qianjie_study.sh --xingying
```

重建时在 `Saved/Xingying/trees` 导出两株树。运行开发版精细地图，使用 `-game -nullrhi -nosound -unattended -JinCiTest -JinCiSerialBeds -JinCiOldXingying -JinCiXingyingBake -benchmark -fps=60 -seconds=650`。然后运行以下命令，每株输出八个水平方向，合成 2048 × 512 的图集。

```bash
node Tools/qiuying_bake.mjs --xingying
node Tools/qiuying_bake.mjs --xingying --check
```

生成图集需要原有的 `Saved/Linting/T_LintingFans.png` 遮罩。UE Python 脚本 `Tools/xingying_import.py` 在 `-JinCiDetail -JinCiXingyingApply` 下只创建缺失的材质与贴图。去掉 `-JinCiXingyingApply` 并重启进程可回读核验。仓库中已含可直接使用的 UE 资产。

## 1.128 绒苔 · 南院小柏与石板的交界

沿用[柏梢的树形与种植位置](Detail.md)，只改动南院石灯旁小柏脚下的地被。原先低机位可以看到土坡与石板交界处一整段直边，几片宽草挡在树根前面。这次保留主根、树冠、土丘和铺地，从旧土坡与石板的交线取样，把地表细节放进[现有地被组件](../Source/JinCi/GardenLife.cpp)。

- 土坡外缘分布 36 组小斑块，共 144 团苔、108 颗砂砾和 252 片短草。苔团底缘埋入石面，苔与砂砾固定，短草随风动。采用独立随机序列，其他植株仍在原位。
- 10 丛长草由 70 片宽叶改成 210 片带中脊的窄叶。石旁另有两类草叶从同一根部朝两侧伸展，长度和弯曲幅度有差异。
- 三丛蕨类的每支叶轴由 6 段细化为 12 段。每支有 11 对侧生小叶和 1 片顶生小叶，叶柄随主轴收窄。

全步道近景植被由 1,559,688 增至 1,572,298 个三角面，仍为 40 个组件。新增部分共用原有材质，未加入碰撞或导航。极近处个别草尖和砂砾仍有折角。该处的苔色、疏密和种植范围为游戏美术设计。

在工程根目录运行 `bash Tools/qianjie_study.sh --rongtai`。依次录制入口游玩视角、池边全树、贴近树脚横移和石缝近景，每版 360 帧，另取北院静帧。检查第 24 号地被组件的网格数量及其余 39 组的校验值，核对树冠远近层级、机关和水池。结果位于 `Saved/Rongtai/Rongtai.mp4` 和 `Saved/Rongtai/compare.mp4`。开发版加 `-JinCiOldRongtai` 可恢复 1.127 的地被。

## 1.127 柏梢 · 南院石灯旁的小柏

从量泉池往石灯方向看，前景的小柏曾有几片宽叶簇叠成整块。沿用[周柏的树形参考](Detail.md)和现有的斜干、低枝，只调整南院入口坐标 (−15058, −4740) 厘米处这株小柏的梢部。树高参数为 405 厘米，尺寸和种植位置按游戏动线设计。

[步道植被生成代码](../Source/JinCi/GardenLife.cpp)在 14 条主枝上各取 5 条支枝，每条支枝有 4 处木质分叉。每处分叉从 4 簇改为 6 簇，收窄原有叶面，将新增的两支侧梢固定在木质末端。侧梢向两侧伸展，仰角和扭转随所在位置变化。外缘嫩梢偏黄绿，冠内保留较暗的灰绿。继续用林汀材质的鳞叶遮罩、双面透光和风动，叶根的风动权重为零。贴近枝叶时仍能看见遮罩边缘。

| 全步道树冠 | 1.126 | 1.127 |
| --- | ---: | ---: |
| 柏叶簇 | 14,560 | 15,120 |
| 金叶簇 | 6,720 | 6,720 |
| 近景三角面 | 170,240 | 174,720 |
| 远景三角面 | 85,120 | 87,360 |

两版均保留 40 个步道植被组件。UE 复查中，仅南院树冠组件 26 的顶点与索引校验值变化，其余 39 组一致，包含树皮、地被与其他院落。两个细节级别均无无效网格。静态池面倒影未随单簇枝叶的摆动更新。

在工程根目录运行 `bash Tools/qianjie_study.sh --baishao`。两版各录制 360 帧，依次为入口游玩视角、池边全树、沿树冠横移和从下往上看枝梢。另用北院静帧检查其他区域。输出在 `Saved/Baishao/Baishao.mp4` 和 `Saved/Baishao/compare.mp4`。开发版可用 `-JinCiOldBaishao` 单独恢复旧树冠。

## 1.122 隐林 · 殿后柏枝的遮挡实验

**正常游玩沿用东柏。** 开发版加 `-JinCiYinlin` 可启用实验。复拍和性能对照命令会自动启用。六轮对照中，分组版的平均帧时和 P95 均较高，因此未设为默认，未将实验目录加入强制打包列表。

献殿入口处，主殿和院墙挡住远坡的部分柏枝。两片东柏仍会提交这些枝条。本次实验将每一区分成两份。朝向庭院的部分常显，被墙挡住的整段小枝和叶簇可以按机位一起隐藏。树形、树位、叶片风动和材质沿用东柏。

| 分区 | 常显三角面 | 受遮挡三角面 | 两组之和 |
| --- | ---: | ---: | ---: |
| Ridge_E0 | 82,022 | 3,958 | 85,980 |
| Ridge_E1 | 69,486 | 4,050 | 73,536 |
| 合计 | 151,508 | 8,008 | 159,516 |

[分组脚本](../Tools/yinlin.py)从重建的东柏原始顶点出发。院墙内侧距中心 58.8 米，墙顶高 8.1 米。低于 7.8 米且整面位于 X 大于 59.3 米区域的枝叶，可以被四面围墙挡住。其余多边形按摄像机到顶点的连线，分别检查[圣母殿后墙和上层窗板](../Tools/jinci_art.py)的遮挡。一个面必须完整落在同一道遮挡物后方，且共用顶点的所有相邻面都满足遮挡条件，才允许隐藏。若以后调整院墙高度、窗板或殿身位置，需要重新核对这些范围。

[几何校验](../Tools/yinlin_verify.py)将两组 FBX 合并后与原东柏 FBX 逐面比对，保留重复面的数量和三角形绕序。159,516 个三角面的顶点位置、贴图坐标、颜色、风动权重、法线与材质索引全部匹配。

[机位判断](../Source/JinCi/PondRange.h)使用厘米。相机位于 X −5500 至 −1400、Y −1050 至 1050、Z 345 至 710 的范围内时，关闭两组低枝。离开稍大的范围（X −5600 至 −1300、Y −1150 至 1150、Z 245 至 760）后恢复。两次判断留出余量，减少边界附近反复切换。两组都关闭碰撞、导航影响和动态投影。[运行时](../Source/JinCi/Court.cpp)按区加载，任意半边缺失时回退到该区的完整东柏。开发参数 `-JinCiOldYinlin` 切回两区完整网格。

### 同机位观察

[验收脚本](../Tools/dongbai_check.py)对照前后各 270 帧。每版依次录制带界面的献殿入口、树冠近景和向圣母殿推进的镜头，每段 3 秒、30 帧每秒、1280 × 800。以 0 为首帧，入口两区低枝隐藏，树冠近景两区恢复。推近从 X −2400 开始，第 235 帧记录到两区低枝已恢复，镜头 X 约为 −1235。

按 0 至 255 的灰度逐帧对比。入口每帧最多有 1 个像素相差至少 10 级，近景和推近均为 0 个。第 234 至 236 帧的全画面平均绝对差依次为 0.00125、0.00120、0.00119。录像在本地 `Saved/Yinlin/Yinlin.mp4` 和 `Saved/Yinlin/compare.mp4`。这些镜头只覆盖本次选定的路径。[入口性能](Performance.md)另列。

### 复现

从工程根目录执行。首条命令生成对照所需的东柏中间文件。导入工具默认只读，缺少隐林网格时将 `-JinCiYinlin` 改为 `-JinCiYinlinApply`。

```bash
set -e
B="/Applications/Blender.app/Contents/MacOS/Blender"
for flag in --dongbai --yinlin
do
    "$B" -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baixi.py -- "$flag"
done
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/yinlin_verify.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiYinlin \
    -run=pythonscript -script="$PWD/Tools/yunbai_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --yinlin
```

## 1.121 东柏 · 圣母殿后的树梢

从献殿入口隔着鱼沼望向圣母殿，原先屋脊两侧有许多圆片状的树冠。侧向移动时，有些叶簇只剩一条薄线。沿用[原始场景](JinCi_Detail.blend)中的 63 个树位。这里的东侧指游戏坐标的正 X 方向，树位和高差按场景构图设计。

[网格生成脚本](../Tools/yunbai.py)保留每株树的树根、主干与 17 根主枝。在每根主枝上补 3 根逐渐变细的小枝，承接原来悬空的叶簇。按树的高度和位置调整树冠宽度及偏斜方向。材质沿用 `M_Bark` 和双面透光的 `M_BaixiTips`，枝梢的摆动从贴枝处向末端增强。

- 靠墙的 24 株在树冠上部展开多向侧梢，下部保留卷曲中脊。每株 3,624 个三角面。
- 树根 X 大于 80 米或 Y 绝对值大于 60 米的 39 株使用简化的折面叶簇。两翼绕中脊下折，斜向侧梢和主叶共用风动连接点。每株 1,860 个三角面。分区依据树位固定，镜头移动不切换模型。

| 分区 | 靠墙 | 远坡 | 原三角面 | 新三角面 |
| --- | ---: | ---: | ---: | ---: |
| Ridge_E0 | 15 | 17 | 39,936 | 85,980 |
| Ridge_E1 | 9 | 22 | 38,688 | 73,536 |
| 合计 | 24 | 39 | 78,624 | 159,516 |

[净空检查](../Tools/xiuzhi.py)收拢了 4 株低枝，逐面检查 106,425 个多边形。凡有顶点低于 9 米，整个多边形均在至少一面院墙的内表面以外 50 厘米以上。树根第一圈顶点保持原位。两区继续关闭碰撞、导航影响和动态投影。网格或叶材质校验失败时，[运行时](../Source/JinCi/Court.cpp)按区回退到修枝。开发参数 `-JinCiOldDongbai` 可以同时回退两区。

### 重建与核对

从工程根目录执行。首次创建缺失网格时，使用 `-JinCiDongbaiApply` 代替 `-JinCiDongbai`。导入工具会核对已有网格，保留源场景与旧网格。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baixi.py -- --dongbai
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiDongbai \
    -run=pythonscript -script="$PWD/Tools/yunbai_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --dongbai
```

[逐帧检查](../Tools/dongbai_check.py)对比新旧两版各 270 帧，1280 × 800，30 帧每秒。前三秒保留第三人称入口视角和任务提示，随后三秒从墙头上方观察树冠，最后三秒沿屋脊横移。后两个镜头是验收专用机位。视频在本地 `Saved/Dongbai/Dongbai.mp4` 和 `Saved/Dongbai/compare.mp4`。

### 本次复拍结果

在独立目录重建东、西两侧共 4 份 FBX，与原导出结果逐项比对。顶点位置、逐角顶点索引、面材质索引、贴图坐标和顶点色（含风动权重）全部相同。UE 独立进程回读两侧网格，材质、面数和碰撞检查通过。

使用 0 至 255 的灰度。入口连续 90 帧逐帧对照，屋脊上方区域（横坐标 438 至 783，纵坐标 78 至 139）平均有 41.93% 的像素相差至少 10 级。匾额和水面两个采样区的最大差值均为 0。屋脊横移时，全画面平均有 7.16% 的像素相差至少 10 级。

固定树冠近景每隔 5 帧取样，与本版半秒后的画面比较。灰度相差至少 10 级的像素占比由原来的 0.19% 增至 6.97%。这是该镜头中的运动量指标，包含风动、透光与抗锯齿变化。枝梢比原有圆片更疏透，靠得很近时仍能看到少数木枝的直线折角。[性能记录](Performance.md)另列。

## 1.116 云柏 · 西墙外的柏林

沿西廊向西望，墙头原来的柏叶像一团团圆片，侧面能看见薄边，部分叶簇与枝干之间还有空隙。这次更新西墙外的 18 株柏树，沿用两组种植位置和原来的树皮材质，其余 102 株外圈树木保持原样。

[外圈树冠脚本](../Tools/yunbai.py)在每株原有 17 根主枝上，各补 3 根锥形小枝，连接悬空叶簇与木质分叉。每株 153 组叶簇按高度分层。下部 99 组沿中脊卷起，长出一条侧梢，上部 54 组长出三条向不同方向展开的侧梢。复用[内圈柏树的叶面生成](../Tools/baixi.py)与 `M_BaixiTips`，将风动权重从主梢传给侧梢的连接点。按树调整上部高度、偏向和树冠中段宽度，保留树脚第一圈的全部顶点位置。

| 西墙分区 | 柏树 | 新增木质小枝 | 原三角面 | 新三角面 |
| --- | ---: | ---: | ---: | ---: |
| West_0 | 10 | 510 | 12,480 | 36,240 |
| West_1 | 8 | 408 | 9,984 | 28,992 |
| 合计 | 18 | 918 | 22,464 | 65,232 |

沿用[西墙净空检查](../Tools/xiuzhi.py)。重建后每区各收拢一株树的低枝，全部 39,834 个多边形逐面检查。只要有一个顶点低于 900 厘米，整个面就必须在某一面墙的内表面以外至少 50 厘米。[运行时](../Source/JinCi/Court.cpp)保留两个分区原有的投影设置，关闭碰撞和导航影响。单区网格或叶材质无效时，该区回退到修枝。开发参数 `-JinCiOldYunbai` 单独关闭本次改动。

### 重建与复拍

从工程根目录运行。首次创建缺失网格时，将第二条命令中的 `-JinCiYunbai` 改成 `-JinCiYunbaiApply`。已存在的网格只读检查。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baixi.py -- --yunbai
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiYunbai \
    -run=pythonscript -script="$PWD/Tools/yunbai_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --yunbai
```

[镜头检查脚本](../Tools/xibai_check.py)逐帧核对鱼沼转身、墙头固定近景和沿西廊横移的机位。每版 270 帧，1280 × 800，30 帧每秒。固定镜头每 5 帧取样，与半秒后的画面比较，灰度相差至少 10 级的像素平均占比从 0.118% 增至 6.467%。这是检查树冠运动的局部指标。沿廊横移 90 帧，白墙中央 135 × 156 像素区域内，两版均未检出灰度低于 44 的暗斑。极近处仍有几段木枝的转折偏硬。

本地实机视频在 `Saved/Yunbai/Yunbai.mp4`，左右对照在 `Saved/Yunbai/compare.mp4`。[墙头机位帧时](Performance.md)另列。

## 1.115 枝桠 · 献殿西廊的灌木枝梢

西廊原有 17 株灌木。每株有 12 根主枝，每根主枝长出 5 条三棱柱小枝，6 片叶子等距排在每条小枝上。固定镜头靠近柏树时，叶片已经有弧度，但枝条笔直，主枝顶端还有很明显的平切口。

[枝条生成脚本](../Tools/zhiya.py)从原始网格的截面和叶面索引中找回每一组枝条。用 9 个六边形截面连接主枝，入土端下沉 4 厘米，末端变细。每条侧枝由 7 个四边形截面连接，枝条从主枝向外弯曲，节间长短和垂度各异。6,120 片原有叶子随各自的节位移动，保留风动权重。侧枝尖端留在原位，与原有花朵相接。每根主枝末节增加 3 片朝向不同的嫩叶，越靠近顶部越短、越直立。

| 分区 | 主枝 | 侧枝 | 新增嫩叶 | 细叶三角面 | 枝桠三角面 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 西北 | 96 | 480 | 288 | 66,439 | 97,351 |
| 西侧中段 | 48 | 240 | 144 | 26,984 | 42,440 |
| 西南 | 60 | 300 | 180 | 49,980 | 69,300 |
| 合计 | 204 | 1,020 | 612 | 143,403 | 209,091 |

[叶面材质](../Tools/xiye_material.py)读取正反面方向，降低背面暖色和透射亮度。新旧版本各自保留材质。三个分区沿用五个材质槽，继续关闭碰撞和独立投影。缺少任意一块或专用叶材质绑定不符时，整组回退到细叶。开发参数 `-JinCiOldZhiya` 可单独关闭本次改动。

### 重建与复拍

在工程根目录执行。Blender 向 `Saved/Zhiya/mesh` 输出临时 FBX 和清单。首次创建缺失资产时把第二条命令的 `-JinCiZhiya` 改为 `-JinCiZhiyaApply`。已存在的资产只读核验。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/fenting.py -- --zhiya
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiZhiya \
    -run=pythonscript -script="$PWD/Tools/fenting_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --zhiya
```

实机视频在本地 `Saved/Zhiya/Zhiya.mp4`，左右对比在 `Saved/Zhiya/compare.mp4`。每版拍摄 270 帧，分辨率 1280 × 800。核对鱼沼转身、西廊灌木固定近景和沿廊横移三段镜头的逐帧机位。固定机位间隔半秒的画面中，灰度差至少 10 级的像素均值由 3.107% 变为 2.517%，两版都有叶面风动。

[复拍检查脚本](../Tools/xibai_check.py)从固定镜头第 90 帧至第 179 帧每隔三帧取样，共 30 帧。以左上角为原点，取横坐标 350 至 789、纵坐标 110 至 619 的灌木区域。按 8 位 RGB 计，暖色亮斑（R > 171，G > 154，G − B > 29）占比从 1.728% 降至 0.019%，绿色区域（G − R > 10，G − B > 12）占比从 34.55% 增至 38.46%。这些数值用于检查该机位下的高光变化，枝叶位置和材质都会影响结果。画面靠近树干处的枝条仍偏暗，沿廊横移时远景树冠轮廓仍有重复。

[近景性能实测](Performance.md)单列。

## 1.114 细叶 · 西廊灌木和草丛

柏树下的灌木原先没有独立的叶面风动，每片叶子由四个三角面组成。沿用根盘的三个地被分区，[叶片生成脚本](../Tools/xiye.py)在原母版中按拓扑和材质筛出灌木的绿叶，保留叶柄、叶尖和枝干位置。长叶沿叶脉排三段横截面，短叶用两段，改变左右边缘的卷曲、叶面拱高和从根到尖的扭角。导出前逐面检查投影方向，排除局部翻折。原有花瓣、蕨叶和落叶不参与这次重建。

| 位置 | 重建叶片 | 原分区三角面 | 新分区三角面 |
| --- | ---: | ---: | ---: |
| 西北 | 2,880 | 48,759 | 66,439 |
| 西侧中段 | 1,440 | 17,688 | 26,984 |
| 西南 | 1,800 | 38,372 | 49,980 |
| 总计 | 6,120 | 104,819 | 143,403 |

[双面叶材质](../Tools/xiye_material.py)复用各分区的 Leaf 槽。U 坐标 40 至 41 标记新灌木叶片，44 至 45 标记根际草叶。叶面主脉、侧脉和细齿按屏幕像素覆盖范围衰减。顶点色 Alpha 取沿叶长度比例的平方，叶柄和草根固定，叶尖随风摆动。风向和主频沿用树冠参数，草叶振幅更大。石头、树根与落叶保持静止。三个网格保持无碰撞、无独立投影。缺件或专用叶材质未正确绑定时，运行时整组回退到根盘。开发参数 `-JinCiOldXiye` 只关闭本次处理。

### 重建与复拍

在工程根目录执行。Blender 向 `Saved/Xiye/mesh` 输出临时 FBX 和清单。首次创建缺失资产时把第二条命令的 `-JinCiXiye` 改为 `-JinCiXiyeApply`。已存在的资产只读核验。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/fenting.py -- --xiye
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiXiye \
    -run=pythonscript -script="$PWD/Tools/fenting_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --xiye
```

每版各采集 270 帧，分辨率 1280 × 800。先带界面在鱼沼旁转身 39°，再固定镜头看灌木，最后沿西廊横移 5.3 米。脚本核对前后逐帧机位一致。固定镜头每隔 5 帧取样，将取样帧与半秒后的画面比较。灰度相差至少 10 级的像素比例均值从 0.088% 增至 3.107%。这个指标用于确认画面中存在运动，不能单独衡量真实感。

对比第 135 帧，原先迎光处连片发白的菱形叶片变成能看见叶脉与卷边的叶面。部分叶背仍偏亮，木质小枝过直，下一步可从分枝轮廓和叶背受光继续改善。复拍视频在本地 `Saved/Xiye/Xiye.mp4`，左右对比在 `Saved/Xiye/compare.mp4`。[固定机位帧时](Performance.md)另列。

## 1.113 根盘 · 献殿西廊的柏树根际

从献殿转向西廊，原来柏树脚下每隔 30° 就有一丛宽叶。靠近时叶片挡住树干与铺地的接缝。新版本处理西侧 16 株树，保留原始树干和树冠。参考[晋祠古柏与林下植被](Detail.md)的外展树根形态，按关卡里每棵树底部九个顶点的位置与半径生成 5 至 7 条有弯折的板根。根脊从树干内侧向外逐渐收低，末端没入地表。石块和草丛按不同方向聚集，露出一侧根系。地面高度取自[庭院铺地](../Tools/build_court.py)的 150 厘米标高。

[根盘生成](../Tools/genpan.py)从精细母版读取树干与原始草丛，并核对每株树与原来四块石头的中心位置。替换 16 组草圈，去掉 10 片与新土丘重叠的旧底面。48 块原有苔石保留几何形状，让石材纹理延伸到苔色覆盖的顶部，在相邻面之间共享顶点颜色。高草增加一段弧度，落叶沿凸起的中脉卷起，叶尖压进铺地。地被是静态网格，未增加独立风动、动态投影或碰撞。

| 地被分区 | 原三角面 | 新三角面 |
| --- | ---: | ---: |
| 西北 | 49,246 | 48,759 |
| 西侧中段 | 17,269 | 17,688 |
| 西南 | 39,382 | 38,372 |
| 合计 | 105,897 | 104,819 |

[庭院分区](../Tools/fenting.py)保留其余五块地被。三个新分区各用原来的五个材质槽。每组原始地被可能跨越分区边界，因此三块新网格一起启用，缺件时一起退回原版。开发版可用 `-JinCiOldGenpan` 仅关掉这次改动。

### 复现与验收

从工程根目录运行。第一条命令在 `Saved/Genpan/mesh` 生成临时 FBX 和清单，不写回母版。首次创建缺失资产时将第二条命令的 `-JinCiGenpan` 改成 `-JinCiGenpanApply`。已有资产只读核验。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/fenting.py -- --genpan
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiGenpan \
    -run=pythonscript -script="$PWD/Tools/fenting_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --genpan
```

[实机检查](../Tools/xibai_check.py)比对新旧两组各 270 帧。前 90 帧保留角色和界面，转向鱼沼左侧。中段用 52° 镜头横移约 2.55 米，观察树皮、根脊与地面。末段沿廊移动 5.3 米，检查树池轮廓和通道。首次录制出现开场明暗差异，两版在正式取景前都增加了 90 帧预热。最终三段灰度相差至少 10 级的像素平均占比分别为 0.00061%、53.48% 和 3.11%。这些数值用于检查变化范围，不能衡量美术品质。近景仍可看见旧灌木的折角。

在 `Saved/Genpan` 查看 `Genpan.mp4` 和左右并排的 `compare.mp4`。近景帧时见[性能记录](Performance.md)。

## 1.112 侧枝 · 献殿内侧八株柏树

沿廊走到柏树下再抬头，原先的侧梢从正面看很宽，转到侧面容易缩成一条线。现在保留每棵树原有的树干、木质分叉和 384 个梢根，把每束柏叶改成一条扭转的主梢和三条带中脊的侧梢。两条侧梢从主梢约三分之一处向不同方向伸出，第三条在接近三分之二处向下探出。主梢宽度收至原来的 52% 至 69%，枝间留出透光的空隙。

[生成脚本](../Tools/baixi.py)根据原模型面序给每束叶子分配固定种子。分叉对准鳞叶纹理的木质主脉，侧梢根连接主梢的中脊，两者使用相同的顶点坐标与风动权重。每条侧梢的左右边缘独立下弯。末梢保持双面植被材质，极近距离侧看仍可能辨出遮罩边缘。

南北各替换一组，每组 4 株。两组合计从 58,768 增至 89,488 个三角面。其余 25 株西柏沿用原网格。没有新增材质槽、投影网格或碰撞。正对圣母殿时，两组新包围盒分别在视锥南北两侧外约 7.42 米和 0.84 米。开发版的 `-JinCiOldCezhi` 只回退这两组，保留西柏分区。

### 复现

Blender 只向 `Saved/Cezhi/mesh` 导出，UE 先核对西柏再检查侧枝。首次创建缺失网格时将第二条命令的 `-JinCiCezhi` 改成 `-JinCiCezhiApply`，已有的资产只读检查。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baixi.py -- --cezhi
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiCezhi \
    -run=pythonscript -script="$PWD/Tools/xibai_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --cezhi
```

在 `Saved/Cezhi` 查看 `Cezhi.mp4` 与 `compare.mp4`。沿用西柏的玩家转身、固定枝梢与沿廊移动三个镜头，每个 90 帧。两版同帧灰度相差至少 10 级的像素平均占比分别为 0.03%、55.11% 和 6.25%。这些比例用于定位画面变化范围。检查时重点看风动过程中枝梢连接处，以及转身时左侧风场与廊道的可见性。近景开销见[性能记录](Performance.md)。

## 1.111 西柏 · 献殿两侧的古柏

从献殿往圣母殿望，廊边的古柏和身后的外墙柏树原先连在同一块网格里。现在南、北两片柏林各拆成三组，UE 可以分组判断可见性。树根距中轴不足 35 米的归入内侧，其余以 X = −37.4 米为界分组。每棵树的树干、枝、梢和叶始终在一起。

| 区域 | 内侧 | 外侧偏西 | 外侧偏东 | 三角面合计 |
| --- | ---: | ---: | ---: | ---: |
| 南侧 | 4 株 | 8 株 | 4 株 | 117,536 |
| 北侧 | 4 株 | 8 株 | 5 株 | 124,882 |

[生成脚本](../Tools/baixi.py)沿用柏隙的随机种子和生长顺序，保留枝梢风动权重、树皮与双面鳞叶材质。[导入检查](../Tools/xibai_import.py)回读 6 份独立网格，逐组核对材质槽、三角面与碰撞，合并后的包围盒各轴与原网格相差不到 1 毫米。庭院仍用原来 6 个独立网格投影，可见柏树不重复投影，也不参与碰撞。任何一侧缺件或材质槽不匹配时，该侧整组回退。开发版加 `-JinCiOldXibai` 可切回两片原网格。

### 复拍和检查

在工程根目录执行。Blender 只导出到 `Saved/Xibai/mesh`。首次创建缺失的 UE 资产时给第二条启动命令加 `-JinCiXibaiApply`，已有资产仅读取检查。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baixi.py -- --west
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/xibai_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --xibai
```

在 `Saved/Xibai` 查看 `Xibai.mp4` 和并排的 `compare.mp4`。前 3 秒保留角色和界面，从门内向左转 39°。中间 3 秒固定看枝梢风动，末 3 秒沿廊移动 5.3 米。[逐帧检查](../Tools/xibai_check.py)核对新旧两版各 270 帧的机位记录与灰度差。三段的平均绝对灰度差分别为 0.003、0.126 和 0.009，满量程为 255。差异最大的一帧位于枝梢近景，灰度相差至少 10 的像素占 0.712%。这次保留了树形，近看仍能辨出鳞叶薄边，廊边几处树池的轮廓也较相似。详见[同机位性能对照](Performance.md)。

## 1.110 分岸 · 鱼沼近岸的分段裁剪

从白阶附近看向拱脚时，身后和两侧的岸草大多在画面外。原来四面池壁合成一个包围盒，池内的相机很难排除其中任何一面。现在每面池壁分成两段，各自拥有独立包围盒，UE 可以对每段分别做视野、遮挡和投影裁剪。新旧版本的叶形、苔团和压顶石来自同一份[苔汀母版](JinCi_Taiting.blend)。晋祠实景依据与关卡调整见[鱼沼南岸与退水石壁](Detail.md)。

| 岸段编号 | 岸段方位 | 三角面 |
| --- | --- | ---: |
| 0、1 | 南岸西段、东段 | 42,292、26,634 |
| 2、3 | 北岸西段、东段 | 22,840、21,462 |
| 4、5 | 西岸南段、北段 | 22,610、22,978 |
| 6、7 | 东岸南段、北段 | 27,750、28,374 |

[Blender 脚本](../Tools/fenan.py)将共享顶点的整片几何分在一起，以几何中心判断方位。总计 214,940 个三角面。导出前按原始面角核对法线、顶点色和风动 UV。八段保留同一原点，各自使用石、叶和木三个材质槽。石面和远岸共用水位参数，水面继续使用原来的岸影图。网格不参与碰撞、导航和重叠检测。进入远景或离开庭院时整体隐藏八段。缺少任一段或所需材质槽时，整组退回苔汀。开发版可加 `-JinCiOldFenan` 切回原模型。

[UE 导入与回读](../Tools/fenan_import.py)对照原模型检查总面数、材质和碰撞。使用 Blender 后台执行生成脚本，临时 FBX 和清单位于 `Saved/Fenan/mesh`。UE Python 命令行执行导入脚本时加 `-JinCiDetail`，首次创建缺失资产再加 `-JinCiFenanApply`。已有资产仅读取检查。

运行 `bash Tools/qianjie_study.sh --fenan` 会输出玩家转身、白阶近景和南岸完整退水的同机位实拍，视频保存在 `Saved/Fenan`。两版各 270 帧，1280 × 800，固定 30 FPS。[机位检查](../Tools/tingpu_check.py)逐帧核对水位、视角和植被显隐。[画面对比](../Tools/fenan_check.py)按 0 至 255 灰度统计，三镜平均绝对差依次为 0.0121、0.00013 和 0.00338 级。玩家镜头中差值至少 10 级的像素单帧最多占 0.095%。这组复拍不用于测帧率，另见[同进程性能对照](Performance.md)。

## 1.109 浅痕 · 退水后的草根与卵石

从东南白阶看向拱脚，旧版泥面上的天光一直亮到叶柄下方。新版将四处水草和碎石的近地遮蔽写入池底材质。遮蔽区内，反光水膜的覆盖率最多降低 72%，泥面底色最多压暗 44%。水面高于池底时由原有水面遮住这层变化。退水后，水道中间仍有随视角和时间变化的天光与细波。

[生成脚本](../Tools/qianhen.py)在 Blender 后台只读打开[泽穗源模型](JinCi_Zesui.blend)，将四组共 64,604 个近地顶点投到原来的 60 米见方池底。取样范围是池底下 6 厘米到池底上 23 厘米，越高，遮蔽越淡、边缘越软。花穗和高叶仍由引擎处理实时光影。四处水草移动或重做时，需要重新生成这份数据。

| 1024 × 1024 线性 RGBA8 数据 | 用途 |
| --- | --- |
| 红 | 水道边缘的有符号距离，厘米 |
| 绿 | 局部浅洼 |
| 蓝 | 退水延迟的空间变化 |
| 透明度 | 根部及卵石的遮蔽强度 |

[材质图](../Tools/zemai_import.py)仍根据水位、砂砾和波纹法线计算残留水膜。原始池底的高度、碰撞和材质槽不变。仅当四组穗径或泽穗模型装配完毕时使用[浅痕材质](../Content/Qianhen)。缺少匹配的水草或新材质时回退到泽脉。开发版可加 `-JinCiOldQianhen` 切回原版。

运行 Blender 后台脚本生成 `Saved/Qianhen/T_Qianhen.tga`，再用 UE Python 命令行执行[导入脚本](../Tools/qianhen_import.py)，加 `-JinCiDetail`。首次创建加 `-JinCiQianhenApply`，已有资产仅读取检查。画面检查需要 NumPy 和 Pillow，可用 `JINCI_IMAGE_PYTHON` 指定已安装这两个包的 Python 3 解释器。运行 `bash Tools/qianjie_study.sh --qianhen` 可复拍两版各 270 帧。[逐帧检查](../Tools/tingpu_check.py)核对机位、水位、原碰撞和植被显隐。[画面检查](../Tools/qianhen_check.py)在 1280 × 800 实机画面上对比亮度。90 帧近景中，根部选区平均降低 8.38 级，前景水道选区平均绝对差为 0.025 级。水面仍覆盖池底时，退水镜头最初 25 帧的灰度差为零。随后 45 帧逐渐露出根部，最后 20 帧的全图平均亮度降低约 1.63 级。详见[性能对照](Performance.md)。

## 1.108 穗径 · 白阶水草的远近层次

四处水草各自根据屏幕占比选择细节。近景直接沿用 1.107 泽穗的网格，保留卷边、叶脊、花穗和基生叶鞘。中远景按叶柄、叶肩、弯折和叶尖选取截面，保留中央叶脊与各个分枝连接点。小石块省去埋在泥里的底面，远处再减少周向分段。沿用原来的湿石、双面植被材质和风动。三个级别各有两个材质槽。

| 单组模型 | 近景 | 中景 | 远景 |
| --- | ---: | ---: | ---: |
| 西南 | 27,808 | 15,454 | 9,672 |
| 西北 | 28,912 | 15,784 | 9,924 |
| 东南 | 29,068 | 15,960 | 10,064 |
| 东北 | 29,184 | 15,964 | 9,948 |
| 四组总三角面 | 114,972 | 63,162 | 39,608 |

UE 静态网格的屏幕尺寸阈值依次为 1、0.56、0.29。表格按四组都处在同一级别计算，实际视野内各组可以不同。近景包围盒与水下隐藏条件保持原样。四组需同时满足材质和三级网格检查，缺项则统一回退至泽穗。开发版使用 `-JinCiOldSuijing` 可回到 1.107。

运行 `bash Tools/qianjie_study.sh --suijing`，在 `Saved/Suijing` 查看实机视频和对照。前两镜为退水后的玩家转身和花穗近景，第三镜保持低水位，把视角从拱脚拉到飞梁上方。[机位检查](../Tools/tingpu_check.py)逐帧核对位置、水位和四组显隐。[画面对照](../Tools/suijing_motion.mjs)按 1280 × 800 画面取样，近景拱前花瓣亮区重心的最大水平差为 0.048 像素。最后 30 帧以目标点附近的固定选区比较，平均灰度绝对差为 0.141 级，差值达到 10 级的像素最多占选区的 0.175%。这是跨进程复拍结果。性能见[固定机位采集](Performance.md)。

[生成脚本](../Tools/suijing.py)从[原始源文件](JinCi_Zesui.blend)读取模型，输出八个临时 FBX 到 `Saved/Suijing/mesh`。在 Blender 后台运行脚本后，使用 UE 编辑器的 `-ExecutePythonScript` 执行[导入脚本](../Tools/suijing_import.py)。首次创建时加 `-JinCiSuijingApply`，同时使用 `-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False`。原来的包留在泽穗目录，新资产在[穗径目录](../Content/Suijing)。不带创建标记时仅读取检查。

## 1.107 泽穗 · 白阶下的花穗与卷叶

从东南「飞梁桥墩」拓印台向小拱看，原来成排的宽叶较平，几株长叶之间缺少低矮的过渡。现在四座白阶两侧共有 421 片有折痕的宽叶、24 支花穗、120 朵淡色小花、48 个花苞、168 片基生叶鞘和 47 丛幼株。拱口保留水痕，植株避开台阶与拓印台。造型沿用晋祠水院的湿石和浅水环境，花穗和退水后的植物分布依据游戏场景设计，未做现场物种鉴定。

[Blender 源文件](JinCi_Zesui.blend)和[建模脚本](../Tools/zesui.py)复用[汀蒲](../Tools/tingpu.py)的长叶、卵石和固定种子。宽叶有八道截面，每道由两边叶缘、两个侧面和中央叶脊控制。叶柄先向上生长，越靠外的老叶下垂越明显。花穗由有截面的主茎和分枝组成，花瓣绕金黄色花心向外卷。靠泥面的小叶包住花梗，侧芽穿插在原来较空的石隙中。

[材质与导入脚本](../Tools/zesui_import.py)用双面植被着色，叶缘透光，叶脉细节随像素覆盖率降低。靠地面的位置较暗，湿润处的粗糙度较低。花梗、苞片、花心与花瓣使用同一个基于世界位置和离地高度的风场。叶根在泥里保持固定。每组仍使用两个材质槽。四组共 114,972 个三角面，比汀蒲增加 31,704 个。[场景代码](../Source/JinCi/Court.cpp)检查四块网格和叶片材质全部就绪后才替换，遇到缺项时统一回退至汀蒲。开发版加 `-JinCiOldZesui` 查看上一版。

[源文件对照](../Tools/zesui_audit.py)按顶点位置和面序核对了原有卵石与长叶。新植株顶点距东南拓印台中心的最小水平距离为 209.39 厘米。无新增碰撞。执行 `bash Tools/qianjie_study.sh --zesui` 可复拍玩家转身、低机位花穗和退水末段。两版各 270 帧，30 FPS，1280 × 800。末镜沿固定水位序列采样，完整的绞盘交互另在主线中检查。

[日志检查](../Tools/tingpu_check.py)核对每组植物的包围盒和水位。帧号从 0 开始，末镜第 180 帧时四组均隐藏，第 187 帧三组开始绘制，第 188 帧四组均开始绘制。仍在水下的部分被不透明水面遮住。[画面检查](../Tools/zesui_motion.mjs)中，第 180 至 185 帧的两版灰度画面一致。近景拱前花瓣的亮区重心在 90 帧中水平移动范围为 4.54 像素，连续帧最大位移约 0.74 像素。此项用于检出明显停摆或跳动。性能见[固定机位采集](Performance.md)。

重建时先在 Blender 后台运行 `Tools/zesui.py`，默认输出至 `Saved/Zesui/mesh`。只有创建新源文件时才加 `-- --publish`。UE 导入工具默认只读核验，缺少资源时使用 `-JinCiZesuiApply`。已有工程可直接复拍。核对原始网格可执行以下命令。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/zesui_audit.py
```

## 1.102 石隙 · 鱼沼退水后的岸脚

从东北白阶走过水宫侧洞，原先池壁与池底交接处是一条直线。现在四面池壁各有两段[岸脚网格](../Content/Shixi)，八段按墙面分开裁剪。每段选五处，石块和水草在墙下聚散。池壁原有砌石、石柱与各处出入口保留。水草和石层按游戏中的低水位设计。

[Blender 源模型](JinCi_Shixi.blend)与[建模脚本](../Tools/shixi.py)共生成 122,740 个三角面。每块层石有七道不规则横截面，中段收进后再次外挑，石顶与浸水石脚使用不同的顶点色。石间宽叶从叶柄向上展开，叶脊、叶缘与下垂的叶尖分别建模。短芽、细长弯叶和碎石复用[汀蒲](../Tools/tingpu.py)的生成函数。以固定随机种子布置，所有顶点距水宫侧洞交互中心超过 6 米，距东南拓印台超过 7 米。

[运行时装配](../Source/JinCi/Court.cpp)沿用飞梁湿石动态材质和岸边双面薄叶材质。网格不参与碰撞、重叠事件和导航。水面高于一段网格的包围盒顶点时隐藏该段，退水越过叶尖后由实际水面遮挡尚未露出的部分。开发版参数 `-JinCiOldShixi` 可单独关闭八段岸脚。

在工程根目录运行下列命令。建模脚本默认将中间文件和复建母版写入 `Saved/Shixi/mesh`。[UE 导入脚本](../Tools/shixi_import.py)核对网格、两套材质槽和空碰撞体，首次缺失网格时才加 `-JinCiShixiApply`。已有工程资产时只需编译并复拍。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/shixi.py
bash Tools/jinci.sh build
bash Tools/qianjie_study.sh --shixi
```

[逐帧检查](../Tools/shixi_check.py)核对玩家转身、贴岸近景和退水末段三组镜头。按零起始帧号，八段网格从第 186 帧起陆续解除隐藏，到第 194 帧全部可见。新旧版各 270 帧，保存于 `Saved/Shixi`。[画面差异检查](../Tools/shixi_motion.mjs)和[固定机位性能](Performance.md)分别记录。

## 1.100 汀蒲 · 白阶两侧的水草

退水后，从飞梁沿东南白阶下到池底。在「飞梁桥墩」拓印台旁转向桥心，可看到长叶沿水痕弯下，短芽和杯状小叶散在卵石间。这个位置根据[关卡中的白阶回路与拓印线索](../Design/02-关卡与谜题.md)设计。植物分布和水位按游戏场景布置，未对真实鱼沼的水下植物做物种考证。

[Blender 源文件](JinCi_Tingpu.blend)包含四组阶脚模型，使用同一个庭院原点。每组在阶侧布置四片疏密不同的水草带。长叶用十二道横截面形成弯曲轮廓，每道分为两侧叶缘和中央叶脊。根部埋入淤泥，老叶弯向桥下。卵石由截面不规则的闭合网格构成，底部埋入池床。所有顶点与东南拓印台中心的水平距离大于 140 厘米。

[游戏接入](../Source/JinCi/Court.cpp)只在白阶四处全部就绪后加载水草。四组网格共 83,268 个三角面，单组两个材质槽。叶片复用岸边双面薄叶材质，以根部到叶尖的纹理坐标控制风动和脉络。石块复用飞梁湿石实例。引擎按各组包围盒判断水下隐藏和视野裁剪。四组都不生成碰撞和导航障碍。开发版加 `-JinCiOldTingpu` 可回看 1.99。

[建模脚本](../Tools/tingpu.py)默认只写入 `Saved/Tingpu/mesh`。重建时在 UE Python 命令行工具中执行[导入脚本](../Tools/tingpu_import.py)，只在缺少网格时加 `-JinCiTingpuApply`。已经有资源的工程可直接编译后执行最后一行。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/tingpu.py
bash Tools/qianjie_study.sh --tingpu
```

[复拍检查](../Tools/tingpu_check.py)对照 1.99 和 1.100 两组各 270 帧，输出 `Saved/Tingpu/compare.mp4`。前 3 秒在拓印台旁转动镜头，中间 3 秒贴近水草，末 3 秒俯看退水曲线最后 32%。逐帧核对镜头、水位、材质读数和各组可见状态，四组依次在第 187、190、191、193 帧解除隐藏（从 0 开始计数）。新旧版均保留 100 级原有踏步碰撞。

[画面检查](../Tools/tingpu_motion.mjs)在 0–255 灰度下比较对应选区。水面仍高于四组草叶时平均绝对差小于 0.01 级，露出后近景选区平均绝对差为 21.29 级。首次检查把流动的水面反光也计入叶片运动。复核时保留原大选区做画面对照，改用固定石材前的 80 × 120 像素选区测量风动。该区各帧相对近景首帧的平均绝对差峰值从 1.02 增至 2.86 级。该数值用于检测画面变化，不能换算为叶片位移。[阶脚近景性能](Performance.md)另列。

## 1.95 分庭 · 庭院地被的可见范围

献殿前的白花、墙边蕨丛和对岸树下的草原先分属两块覆盖整院的网格。镜头只看到一个角落时，整院网格的包围盒仍可能进入视野。现在将院坪沿 X、Y 各 ±24 米分开，中心留给鱼沼，其余八块分别由引擎判断可见性。保留相机附近的叶片密度和风动。

[导出脚本](../Tools/fenting.py)在 Blender 中读取原始组 `SM_Undergrowth` 和 `SM_Garden_Layers`。先按共享边和顶点找出相连的几何，再按每组首顶点确定分区，跨界的草叶和石块保持完整。导出前逐项核对坐标、角点法线、顶点色、材质和 UV，八块合计 277,691 个三角形。原场景文件不变。

[资产校验](../Tools/fenting_import.py)按材质槽名称绑定原材质，核对每块尺寸、三角形数与碰撞。新增的八个资产约占 17 MiB 磁盘。原网格仍由地图引用，此次未测显存峰值。[运行时](../Source/JinCi/Court.cpp)在两块原网格变换一致且八个分区都可加载时切换，沿用原有投影设置，不增加碰撞。开发版加 `-JinCiOldFenting` 使用原网格。

复拍包含献殿玩家机位、沿西侧花床平移和沿对岸回廊平移。每组 270 帧，分辨率 1280 × 800。[机位检查](../Tools/fenting_check.py)按逐帧位置核对两组镜头。[画面检查](../Tools/fenting_motion.mjs)对比每帧全图和 80 × 80 像素局部亮度。灰度范围 0 至 255，最大单帧平均绝对差为 0.088，局部最大平均绝对差为 3.604。复拍结果保存在本地 `Saved/Fenting/compare.mp4`。

重建时先导出，再在 UE 中校验。仅首次创建缺失资产时向引擎命令追加 `-JinCiFentingApply`。已安装八块网格并编译的工程可以直接执行最后一行复拍。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/fenting.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/fenting_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --fenting
```

## 1.93 苔径 · 献殿两侧花床

从鱼沼西侧风眼向左看，先看到白花脚下的草，向后是石板间的蕨丛和远处的矮灌木。旧花床中央原来有一整块平色土坡，边缘在斜光下能看见直线。现在苔丘下缘埋入铺石，叶片从根部向外弯，低处穿插枯叶。中轴、风眼和退水后的通行范围保持原样。

- 四处运行时花床沿原有椭圆土丘长轴布置苔丛。取朝向时复制原随机流，增加植物时使用独立种子，生成后恢复原流，避免移动原先的白花和石块。
- 三处旧花床来自 [detail_garden.py](../Tools/detail_garden.py) 的 `SM_Garden_Layers`。按原网格中心和外围半径估计坡高，沿坡补蕨、莲座状地被和石缝苔团。模型中心高 161 厘米，外圈高 148.2 厘米，新增根部略低于坡面。
- [GardenLife.cpp](../Source/JinCi/GardenLife.cpp) 复用原有草叶和地表材质、风动和距离剔除。主庭院运行时植被保持 8 批，由 75,156 增至 126,108 个三角形，未增加碰撞。开发版使用 `-JinCiOldTaijing` 单独回看 1.92 的花床。

编译后运行 `bash Tools/qianjie_study.sh --taijing`。两版都在高水位，先拍 90 帧玩家靠近西侧风眼的画面，再拍 90 帧斜俯视和 90 帧与 `CourtBed` 同机位的白花近景。复拍检查角色位置、交互、日照、相机和画面更新。亮度差仅用于识别漏拍和误切版本。对照视频保存在本地 `Saved/Taijing/compare.mp4`。

## 1.86 修枝 · 外圈与白墙

从回廊向西走，旧版白墙中央有一截枝叶。追溯到 `West_0` 第五株柏树，低枝抵达 X = −5782 厘米，比西墙内表面（X = −5880 厘米）向院内伸出约 98 厘米。修整后墙面连续，檐下可以看到完整的墙头和越过屋瓦的树冠。

[外圈导出](../Tools/grove_tiles.py)使用 [修枝算法](../Tools/xiuzhi.py)，按每面墙的朝向收拢低枝。西侧两个分区各调整 1 株，南侧 6 株，北侧 8 株，东侧两区分别 3 株和 1 株。120 株外圈柏树共调整 20 株，保留所有树根、纹理坐标、顶点色和 149,760 个三角形。对外圈全部 72,240 个原始多边形逐面检查，每个面要么整体高于 900 厘米，要么所有顶点在同一侧墙内表面以外至少 50 厘米。该检查针对静态网格，风动另用实机复拍检查。

[导入脚本](../Tools/xiuzhi_import.py)在独立目录核对三角形数、材质槽和碰撞，首次创建时追加 `-JinCiXiuzhiApply`。运行时保留西、南两侧原有投影，北、东侧 83 株远树仍关闭投影。开发参数 `-JinCiOldXiuzhi` 只关闭外圈修整，`-JinCiOldBaixi` 同时关闭内圈细化。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/grove_tiles.py -- --xiuzhi
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/xiuzhi_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/baixi_study.sh
```

在 `Saved/Baixi` 对照 `before/Walk.png` 和 `after/Walk.png`，再检查短片最后 90 帧。[图像检查](../Tools/baixi_motion.mjs)跟随镜头取白墙上 54 × 35 像素的区域。固定机位中灰度低于 44 的像素由 87 个降至 0 个，推进过程中单帧最多 0 个。这是当前机位和日照的局部检查。

## 1.85 柏隙 · 鱼沼柏林

从献殿向屋脊看，叶丛之间可以看到天光和粗枝。走进廊下，枝梢迎风，枝根留在木质分叉上。原场景的 191 株柏树中，这一版重做鱼沼内圈的 71 株，外圈 120 株沿用原有模型。

- [分区读取](../Tools/grove_source.py)按整树读取 [Blender 源场景](JinCi_Detail.blend) 的 `SM_Cypress_Grove`，保留树干、枝条、树皮纹理坐标和种植点。[网格生成](../Tools/baixi.py)从每组旧叶面的两条端边恢复生长轴。沿轴设置四处截面，叶翼向下卷，侧枝在轴长的 33% 处斜向伸出。共 27,264 组主梢和等量侧梢。
- [UE 材质](../Tools/baixi_import.py)用双面植被着色，保留 `T_BaiyinScales` 的鳞叶遮罩。顶点色的 Alpha 控制摆幅，主梢按长度比例的平方增加，侧枝根使用与分叉点相同的权重。细小鳞叶仍靠遮罩形成轮廓，极近距离能看到平面边缘。
- [运行时](../Source/JinCi/Court.cpp)在原地图的六个分区各挂一个可见网格和一个隐藏投影网格。可见面由 248,926 增至 521,566 个三角形。投影保留六圈主干、每树 24 根主枝和带空隙的枝梢轮廓，共 133,054 个不透明三角形。树影随院落显隐切换，细梢的风动不逐叶投影。两个新组件都关闭碰撞。原分区保留在关卡中，资源缺失时沿用原树。

### 复核与复拍

在工程根目录执行。第一条命令只向 `Saved/Baixi` 导出。第二条只读检查 UE 资产，首次生成缺失资产时在命令后追加 `-JinCiBaixiApply`。已存在的网格和材质不会被覆盖。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baixi.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/baixi_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/baixi_study.sh
```

[复拍脚本](../Tools/baixi_study.sh)使用开发版、Node.js 的 sharp 和 Xcode 的 Swift 编码工具。输出位于 `Saved/Baixi`。在 `before` 和 `after` 对照 15 组 1280 × 800 实机画面。先看 `Play` 的通路、`Top` 的屋脊轮廓和 `Floor` 的地面树影，再看 `Fork`、`Fan`、`Needles` 的近景分叉。`Baixi.mp4` 为 270 帧、30 帧每秒的 9 秒演示，依次看固定镜头下的风、屋顶上方和回廊行进。固定机位前 90 帧每隔 5 帧与首帧比较，灰度绝对差均值范围 1.73 至 8.16（满值 255）。画面差异只能排查静止或异常跳变，仍须检查枝根和遮挡。[性能记录](Performance.md)另列两个机位。

## 1.81 野菊 · 山门到两院的低花丛

沿山门石道看向灯座旁，主花迎光，侧蕾生在较低的分枝上。水镜台柱脚的两株朝向不同，能看见叶缘投在土石上的阴影。进南院，在石案前继续朝三座小池走，近看花苞和背光花瓣。沿用晋祠庭院的种植带和树下空间。野菊的颜色和尺寸按游戏镜头设计，未做现场物种鉴定。

### 花形与风动

[植被生成代码](../Source/JinCi/GardenLife.cpp)保留了 41 处树下种植点和 12 条种植带的随机序列。每处树下有两株，每条种植带有三株，共 118 株。变化限于山门、水镜台及两院，主庭院与鱼沼岸边的植物保持原样。

- 每朵主花有 15 片外瓣、10 片内瓣和 19 朵隆起的管状小花。花瓣沿长度分六排，边缘翻卷，末端有小缺口。侧蕾用 12 片较短的花瓣包住花心，开合随植株位置变化。
- 每株有三片裂叶，从叶柄到叶尖沿中脉展开。UV0 控制脉络和花瓣细纹。UV1 记录整株共用的风相位和各段的弯曲权重。叶柄、分枝和花头衔接处共用同一权重，708 个茎底顶点保持固定。
- [野菊材质脚本](../Tools/yeju_import.py)从蒲影材质建立独立的双面透光材质，水草、落叶和苔土继续使用原有分支。花头整体随梗摆动，没有单独模拟每片花瓣的受力。
- 植被从 1,453,256 增至 1,555,208 个三角面，保持 40 个批次和原有的距离裁剪。地被碰撞关闭。开发版启动参数 `-JinCiOldYeju` 可回到量泉版。

### 实机复核

```bash
bash Tools/jinci.sh build
bash Tools/yeju_study.sh
```

需要 macOS、UE 5.9、Node.js、sharp 和 Swift。脚本在同一精细关卡取 1 组第三人称画面和 12 组固定机位。查看本机 `Saved/Yeju/before/` 与 `Saved/Yeju/after/` 下的同名 PNG。推荐先看 `Play`、`Gilt`、`Pair` 和 `Reed`。短片保存在 `Saved/Yeju/Yeju.mp4`，1280 × 800，30 帧每秒，9 秒。

[场景复核](../Tools/yeju_check.py)校验机位、阴影、网格、碰撞、图像完整性与新鲜度。[风动复核](../Tools/yeju_motion.mjs)追踪山门镜头前 90 帧里黄色花冠的水平重心。主花横向跨度 60.66 像素，侧蕾 34.22 像素，相邻帧最大位移分别为 1.64 和 0.93 像素。该测量只覆盖固定近景，其他角度仍需目视检查。

仓库已包含 `/Game/Yeju/M_YejuLeaf`。以下命令只读校验材质。需要从蒲影材质创建缺失的副本时，加 `-JinCiYejuApply`。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/yeju_import.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.78 秋枝 · 北院树下到山门

在北院听音砖旁绕过水池，走到金叶树下看枝杈与叶片的连接。再退到对岸，看树冠边缘有没有挡住听音碑。从山门回望和从南院向殿檐抬头，能对照背光叶与向阳叶的变化。取材沿用下文「林汀」中晋祠王琼祠前古银杏的树冠和秋色参考。保留游戏中的树位、数量和高度。

### 主干、枝梢与扇叶

[步道植被生成](../Source/JinCi/GardenLife.cpp)在 UE 内生成八株金叶树，沿用原树皮和双面透光树冠材质。无需重导入关卡或在运行时加载外部模型。

- **树干和主枝**　树干从 8 段、每圈 13 边增加到 24 段、每圈 26 边。沿中心线累计木纹长度，树皮的纵向隆起从树根延续到上部。112 根主枝先向外伸，再逐渐上挑。靠近主干处的截面更密，分杈下侧向外鼓起。
- **枝梢和叶柄**　560 根末梢分别沿曲线生成，末端封口。每根末梢分三处长出独立扇叶，每处三片。先在实际枝段上插值得到叶柄根部，再绕枝分开。5,040 片独立扇叶各用 12 段外缘描出两瓣、裂口和细小起伏，保留叶柄和叶面明暗差。
- **叶簇和远景**　6,720 簇金叶的近景从两排顶点变为三排，中间一排控制弧度和扭转。相邻叶簇有不同的倾角和透光色。远处折回两排，固定中间叶柄与叶尖，外侧轮廓保留部分弯曲量。远近切换覆盖全部 10 组步道植被。全用远景时，小柏和金叶树的叶簇总计从 170,240 个三角面减至 85,120 个。
- **范围**　树冠仍混用扇形网格和带透明遮罩的叶簇，极近距离仍可见遮罩边缘。枝干本身保持静止，沿用现有叶片风动。阴影由原有场景光照产生。浅池的简化反射尚未包括金叶树。

### 验收

开发版加 `-JinCiOldQiuzhi` 回看 1.77。步道保持 40 批，近景合计从 1,359,704 增至 1,453,256 个三角面，树皮和树枝增加 36,432 个，折叠叶簇增加 26,880 个，独立扇叶增加 30,240 个。全部植被关闭碰撞。对照 40 批网格，10 批地被和两个纯常绿树分区保持原样。串行与并行生成的近景网格一致，远景校验值同为 `ac263584`。

离线对照页 `Saved/ArtReview/JinCi-Qiuzhi-1.78.html` 含 17 组 1600 × 1000 实拍，前六组为北院金叶、叶下仰望、树干近看、隔池望树、南院秋色和山门回望。按单个颜色通道差值大于 8 统计，新版串行与并行复拍在这六个机位的差异均不超过 0.00025%。[性能记录](Performance.md)使用北院金叶机位。

实机短片 `Saved/ArtReview/JinCi-Qiuzhi-1.78.mp4` 包含五个固定机位，每段 90 帧，共 15 秒。[风动检查](../Tools/qiuzhi_motion.mjs)对 1280 × 800 原帧抽样。五段树冠区域的邻帧平均绝对亮度差中位数为 0.545 至 0.661。能看到下部主干的四个机位，树冠变化均高于主干区域。此项检查用于识别画面停滞和邻帧突变，不能从亮度差推断树枝实际移动的距离。

两条路线都覆盖了树冠远近双向切换。独立存档的键盘写入与恢复、四种终战和 41 张实机截图通过检查。复看山门、北院和南院的玩家视角，通道、听音砖和两杯前的操作空间仍然留空。

### 复现

从工程根目录运行，画面比较和动态检查使用 sharp，交互页检查另需 Playwright。

```bash
set -e
bash Tools/jinci.sh build
python3 -B -m unittest discover -s Prep/UE59
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --qiuzhi
done
node Tools/qingbo_compare.mjs --qiuzhi --check
bash Tools/qingbo_reel.sh --qiuzhi
node Tools/qiuzhi_motion.mjs
```

## 1.74 蒲影 · 浅池沿岸的长叶和褐穗

从南院三池的岸边俯看，近处水草要能从水色中分出根脚，远处保留水碑、睡莲和池边通道的视线。沿用[晋祠水院的实景参考](Detail.md)和既有种植点。褐穗借用香蒲的形态，植株数量与品种属于场景设计。

[水草几何](../Source/JinCi/GardenLife.cpp) 只改九座浅池的湿生草束。225 丛共 2,475 片长叶、900 片短叶鞘与 165 支褐穗。每片长叶沿横向有五个采样点，中央起脊，边缘上卷。挺直内叶保留六排截面，向外垂落的长叶增加到十二排，短叶鞘包在根部。圆茎与穗头用八边截面，交界处两圈顶点共用位置和风动权重。

[双面叶材质](../Tools/puying_import.py) 从栖叶材质复制。UV0 的 U 在 2 至 3、4 至 5、6 至 7 时分别控制长叶及叶鞘、茎秆和褐穗。V 从根部的 1 过渡到尖端的 0。下部颜色压暗，叶缘透光，穗头保留较粗糙的表面。风场随世界坐标变化，根部保持静止。水面沿用溪砾版，根部没有随风新增动态涟漪。

步道植被保持 40 批，三角面由 1,173,524 增至 1,359,704。开发版加 `-JinCiOldPuying` 可回看溪砾版。23 组同机位复拍中，只有第 4、8、16、20、24、28、36 批地被的网格校验值改变。碰撞仍全部关闭。新版串行和并行生成的网格一致，581,355 个参与风动的顶点通过检查。新增四个近景在两种生成方式下均未发现任一 RGB 通道相差超过 8 级的像素。[固定机位性能记录](Performance.md)

### 复拍与检查

在工程根目录依次执行。材质脚本默认只读，缺失资产时在 `-JinCiDetail` 后加 `-JinCiPuyingApply` 创建副本。页面和风动检查使用 sharp，页面交互检查另需 Playwright。

```bash
set -e
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/puying_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --puying
done
node Tools/qingbo_compare.mjs --puying --check
bash Tools/qingbo_reel.sh --puying
node Tools/puying_motion.mjs
```

离线对照页 `Saved/ArtReview/JinCi-Puying-1.74.html` 从「隔叶看水」开始。切到「叶片折脊」查看侧面轮廓，切到「褐穗迎光」查看穗头与茎秆。短片 `Saved/ArtReview/JinCi-Puying-1.74.mp4` 共 15 秒，依次拍摄岸边草丛、褐穗、长叶、叶鞘和岸石。第二镜的 90 张原始帧中，近处褐穗的上缘与下缘分别上下移动了 4 和 6 像素。穗底与下方茎秆的横向相对偏移变化为 2 像素，未检测到超过 2 行像素的空隙。该检查只覆盖镜头中央偏右的一支褐穗。极近处仍可看出短叶鞘的弯折和穗头边缘的分段。

## 1.69 柏骨 · 池岸枝干与树皮

从南院池边走到小柏树下，先看草缝里外展的树根，再沿主干看向伸到水面上方的粗枝。形态参考沿用[晋祠古柏的实景记录](Detail.md)，取低枝平展、主干偏斜和树根外展的特点。场景里的小柏树按步道尺度设计，圣母殿北侧的周柏、撑天柏和沿线 20 株大柏树仍使用原模型。

### 木质结构

[GardenLife.cpp](../Source/JinCi/GardenLife.cpp) 对 13 株小柏使用跟随弯曲中心线的截面。每圈把上一个截面的轴投影到当前切面，在根部加强五条外展棱脊。主干纹理按中心线弧长排布，减少弯曲处的拉伸。182 条粗枝靠近主干的部分分段更密，下缘枝领厚于上侧，接缝处用顶点色压暗。原有分叉位置、910 条细枝、14,560 簇柏叶及风动保持不变。枝领和树干仍是相交的网格，近看有些接口能看到硬边。

| 步道几何 | 远翠 1.68 | 柏骨 1.69 |
| --- | ---: | ---: |
| 单株主干纵向分段 × 每圈边数 | 16 × 13 | 24 × 26 |
| 每条粗枝纵向分段 × 每圈边数 | 8 × 7 | 9 × 9 |
| 木质部分三角面 | 111,960 | 132,240 |
| 使用全精度柏叶时步道三角面 | 1,153,244 | 1,173,524 |
| 步道种植组件数 | 40 | 40 |

12 组同机位实拍检查了新旧版的 40 组原始网格。9 组含小柏的木质网格发生变化，纯黄叶树组和其余 30 组的位置、索引和属性校验值保持一致。新版串行和并行生成结果相同，远景叶冠位置与索引校验值仍为 `e20714bf`。木质部分检查覆盖非有限坐标、法线和三角面退化。种植带仍关闭碰撞和导航影响。

### 材质与复拍

[树皮材质](../Content/Baigu/M_BaiguBark.uasset) 由[材质脚本](../Tools/baigu_bark.py)建立，复用精细版的树皮颜色与法线贴图。沿枝条方向叠加两组间断纵裂，按屏幕像素覆盖宽度衰减细纹。裂缝两侧向相反方向扰动法线，风化棱脊偏灰，沟底保留暖褐色。靠近地面叠加潮痕与不连续的苔斑。小柏和黄叶树共用该材质，黄叶树只改变表面观感。独立的旧树皮材质仍保留，开发版加 `-JinCiOldBaigu` 可切回远翠。

在工程根目录按下列顺序复拍。只读检查材质时保留原命令。工程副本缺少新材质时，在 `-JinCiDetail` 后加 `-JinCiBaiguApply` 创建缺失资产。脚本不会覆盖已有材质。

```bash
set -e
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/baigu_bark.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --baigu
done
node Tools/qingbo_compare.mjs --baigu --check
bash Tools/qingbo_reel.sh --baigu
```

离线页 `Saved/ArtReview/JinCi-Baigu-1.69.html` 从池畔树根开始。切到「侧枝分岔」观察分枝根部，再用南北院和水镜台机位看游玩距离下的效果。短片 `Saved/ArtReview/JinCi-Baigu-1.69.mp4` 每个镜头 3 秒，第二段保持相机固定观察风动，第三段沿分枝转动 21°。短片按固定时间步长采集，实际帧耗见[性能记录](Performance.md)。

## 1.68 远翠 · 从水镜台远眺柏树

水镜台后的屋角和红墙前能看到两侧的柏树。远眺时要留住针叶间的空隙，沿池岸走近时要看清枝端分叉。用「走近戏台」看两侧树冠，再切到「柏叶近看」检查斜出的短梢。南北院的短提示随山门一起移到左上角生命条下方，给门匾和前进方向留出空间。

[叶冠生成](../Source/JinCi/GardenLife.cpp) 在步道种植带完成局部坐标转换后，给含柏叶的 9 组叶冠各增加一层远景网格。14,560 簇柏叶的根部中心、枝梢中心、风动坐标和叶材质都沿用近景。远景省去中排，两翼向原来的弯曲方向偏移，仍能从侧面看到折角。混生的黄叶沿用原始几何，纯黄叶组和大古柏不参与切换。每组同一时刻只显示一层，组件数量、投影范围算法和通行碰撞保持原样。

[视距判断](../Source/JinCi/CanopyRange.h) 取视点到整组包围盒最近边界的水平距离，乘以水平半视角的正切。视角为 90° 时，离开至 36 米外改用远景，回到 28 米以内恢复近景。首次入场、单次位移超过 12 米或视角变化超过 5° 时，按 32 米重新判断。长焦镜头因此保留更多细节。按组处理会让同一组内较远的树也保留高精度，快速移动时仍可能看出叶片轮廓切换。

| 步道统计 | 近景 | 远景 |
| --- | ---: | ---: |
| 单簇常绿叶顶点数 | 9 | 6 |
| 单簇常绿叶三角面 | 8 | 4 |
| 9 组叶冠三角面，含混生黄叶 | 140,000 | 81,760 |

12 个机位各以旧版、新版和新版串行方式拍摄。近景 40 组原始网格校验值不变。两条生成路径的远景顶点位置和索引校验值均为 `e20714bf`，未检出脱枝、退化面或非法索引。按任一 RGB 通道差值大于 8 统计，前后画面差异占比最高为纸偶前的 0.16181%，柏叶近看为 0.00013%。相同新版用串行与并行生成时的画面差异最高也有 0.01744%。静帧对照无法判断移动中的全部变化。

```bash
set -e
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --yuancui
done
node Tools/qingbo_compare.mjs --yuancui --check
clang++ -std=c++17 Prep/UE59/test_canopy_range.cpp -o Saved/canopy_range
Saved/canopy_range
```

离线页位于 `Saved/ArtReview/JinCi-Yuancui-1.68.html`。每个机位使用两张 1600 × 1000 的实机图。[性能记录](Performance.md) 列出同机位测试和新增网格内存。

## 1.67 翠羽 · 柏叶中脊、短梢与风动

南院池边的小柏树背后是水面、院墙和屋角。沿池岸走动时，旧版叶簇侧面会收成一条薄线，枝端的几片叶子也容易重叠在同一平面上。复拍「向光枝梢」能看到屋角前的叶隙，「柏叶近看」适合检查接近水面的枝条和叶尖是否连贯。

[GardenLife.cpp](../Source/JinCi/GardenLife.cpp) 在原有 13 株小柏树上保留疏影的主枝和分叉位置。每处木质分叉由三簇延伸叶和一簇斜出的短梢组成。中脊有根、中、梢三排顶点，沿枝条长向弓起。两翼的宽度、弯折和扭转由枝条位置决定。这样从叶簇侧面经过时，仍能看到第二层枝叶。新增短梢从木质末端长出，随原有中脊方向转动。

沿用 [林汀叶材质](../Tools/linting_grove.py) 和 [柏荫风动](../Tools/baiyin_import.py)。按材质纵向坐标从根部到尖端依次取 1、0.5、0，风动权重对应 0、0.25、1。中段的弯曲面会影响受光和遮阴。鳞叶细纹仍由原有遮罩提供，极近距离能看到网格边缘，静态池岸倒影也不会跟随单簇叶片摆动。

| 精细步道 | 疏影 1.66 | 翠羽 1.67 |
| --- | ---: | ---: |
| 常绿叶簇 | 10,920 | 14,560 |
| 单簇顶点 / 三角面 | 6 / 4 | 9 / 8 |
| 黄叶簇 | 6,720 | 6,720 |
| 树皮层三角面 | 111,960 | 111,960 |
| 步道植被三角面 | 1,080,444 | 1,153,244 |

12 个机位均在精细地图上采集。10 个种植区中，只有 9 组含小柏树的叶冠网格发生变化。其余 31 组的网格、位置与碰撞校验值保持一致，含主枝、地被及纯黄叶树冠。全部 40 组仍关闭碰撞。串行和并行生成的网格校验值相同。叶簇检查覆盖颜色通道、法线与切线、纹理坐标、跨簇连面、退化三角形及中脊弯曲幅度。

### 复拍与风动

开发版使用 `-JinCiOldCuiyu` 回看疏影。两版共用同一组相机和遮罩。按以下顺序生成本地对照页与视频。

```bash
bash Tools/quanting_study.sh before --cuiyu
bash Tools/quanting_study.sh after --cuiyu
bash Tools/quanting_study.sh serial --cuiyu
node Tools/qingbo_compare.mjs --cuiyu --check
bash Tools/qingbo_reel.sh --cuiyu
```

离线页 `Saved/ArtReview/JinCi-Cuiyu-1.67.html` 使用 1600 × 1000 实机截图。视频 `Saved/ArtReview/JinCi-Cuiyu-1.67.mp4` 从池边全树转至叶簇近景，再从侧枝、屋角与石路三个方位检查轮廓。每个镜头 3 秒，第二个镜头固定相机，便于观察枝叶与水面随时间的变化。视频由 UE 固定步长逐帧采集，实时帧率另见[性能记录](Performance.md)。

### 游玩视角复查

带界面的 41 张截图中，南院石灯旁的柏叶没有挡住石道，水镜台纸偶双环与匾额保持可见。山门入口的短时区域提示会压住「晋祠」匾额下沿，后续调整提示位置时应复查 `Saved/DetailProof/JinCi_Mountain.png`。

## 1.66 疏影 · 南院池柏与水镜台视线

从南院石灯旁看向池岸，小柏树的下层枝条轮廓直接落在亮水面上。原有侧枝只拐两次，外端接一段直的三棱细枝。低角度接近时，枝条和整排叶簇都显得生硬。

[GardenLife.cpp](../Source/JinCi/GardenLife.cpp) 在步道的 13 株小柏树上做了三处调整。

- 树干纵向分段从 8 增至 16。每株 14 条主枝沿连续曲线横伸，依树冠位置改变起伏。木纹按沿枝距离展开，枝条在分叉附近加粗，向梢端渐细。
- 182 条主枝各带 5 条弯曲细枝。分枝起点嵌入主枝，末端细枝顺主枝方向伸出后转向。主枝与细枝均封闭末端。首轮实拍在左下方细枝连接处能看见池水，修正后同机位复查了该处。
- 叶簇的两翼向主脉收拢，梢端错开俯仰和卷曲方向。保留原有风动材质、10,920 组常绿叶面与 6,720 组黄叶面。极近处仍可辨出部分叶片由折叠网格和透明遮罩组成。

步道植被从 1,041,522 增至 1,080,444 个三角面，多 38,922 个，约 3.74%。批次仍是 40 组，全部关闭碰撞。10 个种植区中的 9 个更新枝叶和树皮，共 18 组。其余 22 组的网格、位置和碰撞校验保持一致。原有 20 株独立古柏与主庭院沿用原模型。新版本的树皮层共 111,960 个三角面，实机检查未发现无效法线、非数值坐标或退化三角形。串行和并行生成的 40 组校验值一致。

### 水镜台教学

[庭院界面](../Source/JinCi/Court.cpp) 将纸偶锁定状态、当前操作提示和回响倒计时移到右侧目标栏下方。倒计时出现时以青色侧线标记。按 F 锁定、左键施印、右键回响、闪避、重新锁定及跳过教学的逻辑保持原样。回访低水位场景时，提示向下留出铜楔与龙柱状态行的位置。

### 同机位复查

开发版加 `-JinCiOldShuying` 可回看 1.65。复拍使用同一张精细地图、同样的日光、水面和投影范围。

```bash
bash Tools/quanting_study.sh before --shuying
bash Tools/quanting_study.sh after --shuying
bash Tools/quanting_study.sh serial --shuying
node Tools/qingbo_compare.mjs --shuying --check
```

打开 `Saved/ArtReview/JinCi-Shuying-1.66.html`。从「柏叶近看」开始拖动分隔线，沿左下水面上方查分叉，再切换「侧枝分岔」「池畔小柏」和「南院石路」检查近远景过渡。带界面的试玩图另由 `bash Tools/jinci.sh proof` 生成，重点看 `Saved/DetailProof/JinCi_Paper.png` 的匾额、提示文字与双环。近景帧耗见[性能记录](Performance.md)。

## 1.65 敛景 · 山门至水镜台的植被投影

从正对水镜台的游玩机位看，纸偶前的树影需要压住石路，台柱、池水和远墙上的亮部仍要能读清。精细模式下，山门、两院和戏台沿线保留 40 组植被的原始网格与材质，按相机到树影的距离决定哪些组参与动态投影。20 株独立古柏仍按原设定投影。主庭院、地下水宫和性能模式沿用原有设置。

[GardenLife.cpp](../Source/JinCi/GardenLife.cpp) 按 [Daylight.cpp](../Source/JinCi/Daylight.cpp) 的太阳俯角 20°、偏航 34° 和路面高度 3,600 厘米，将每组包围盒向投影方向展开。每米高差在水平两轴上约延伸 2.28 米、1.54 米。以镜头到展开范围最近点的水平距离判定，树根在远处、树影接近石道时仍能保留投影。日后若改变太阳方向或路面标高，需要一起复核这组参数。

| 植被层 | 靠近时恢复投影 | 离开时停止投影 |
| --- | ---: | ---: |
| 草、苔与落叶 | 23 米 | 27.8 米 |
| 灌木 | 33.5 米 | 38.3 米 |
| 枝叶和树皮 | 61 米 | 65.8 米 |

正常行走约每米检查一次。若有多组待切换，每帧只调整一组，直到完成。重进区域、切换对照版本或镜头跨越 12 米时一次更新。第三人称镜头在恢复旅程首帧可能仍停留在旧地图位置。超过角色水平距离 6 米时，先用角色当前位置选取投影，独立美术相机仍按实际镜位选取。

### 同机位复拍

开发版使用 `-JinCiOldLianjing` 回看 1.64 的完整投影。以下命令均使用鉴波水面，分别采集新旧画面，并用串行种植复查并行结果。

```bash
bash Tools/quanting_study.sh before --lianjing
bash Tools/quanting_study.sh after --lianjing
bash Tools/quanting_study.sh serial --lianjing
node Tools/qingbo_compare.mjs --lianjing --check
```

离线页位于 `Saved/ArtReview/JinCi-Lianjing-1.65.html`。重点看走近戏台时远墙树影、纸偶脚下的金环、回望山门时的石路阴影和南北院树根。移动镜头的数据见[性能记录](Performance.md)。

### 游玩视角和读档

`bash Tools/jinci.sh proof` 的 41 张带界面截图中，优先看 `Saved/DetailProof` 下的 `JinCi_Paper.png`、`JinCi_NorthGarden.png` 与 `JinCi_SouthGarden.png`。纸偶的青色教学环与金色内圈、听音砖和南院水池入口仍可分辨。锁定纸偶时，顶部中央的教学进度条会遮住部分水镜台匾额，后续需要调整提示布局。南院近处柏树的枝簇轮廓还有明显棱角。

首次跑完整路线时，尾声恢复旅程的第一个画面沿用上一场景的相机坐标，40 组植被投影曾全部关闭。修正后同一帧按角色位置保留 20 组。`python3 -B Tools/check_playtest.py --scene` 同时检查普通和潜行路线，防止进场时投影数归零或正常行走时一帧批量重建多组投影。

## 1.63 栖叶 · 石板落叶与池岸碎苔

从山门柏根贴近地面看，青露版几片落叶的边线组成了明显的菱形。南院东池的花丛下也能看见小土丘的多边形底边。栖叶保留原有树位、花丛、机关、池沿和石道碰撞，只处理地被。

- **落叶**　山门至水镜台和两院共 1,148 片。按原有位置与方向生成叶柄、五道叶身截面和微翘叶尖。叶脊和两侧卷边的高低随位置变化。每片共 22 个三角面，其中叶柄占两个。落叶不随风移动。
- **叶脉与枯边**　[栖叶材质](../Content/Qiye/M_QiyeLeaf.uasset) 在青露版基础上为枯叶保留负值的 U 坐标段，沿叶片长度生成主脉和斜向分支。利用像素覆盖范围淡化远处细线，以原有的石料纹理为枯斑增加细微变化。活草保留原风场。
- **土丘边缘**　沿 36 处小土丘外圈网格与铺石平面的交线布置 1,980 个大小不同的苔点和砂砾。每处使用独立随机种子，不挪动花朵、树冠或灌木。所有新增几何复用原有的 10 组地被，不参与碰撞和导航。

山门和两院的程序化植被共 1,041,522 个三角面，较青露增加 29,392 个，仍为 40 组。庭院保持 8 组、75,156 个三角面。[同机位性能记录](Performance.md)

### 实机复拍与风动检查

开发版加 `-JinCiOldQiye` 回看青露。下列命令在项目根目录依次运行。

```bash
bash Tools/quanting_study.sh before --qiye
bash Tools/quanting_study.sh after --qiye
bash Tools/quanting_study.sh serial --qiye
node Tools/qingbo_compare.mjs --qiye --check
bash Tools/qingbo_reel.sh --qiye
node Tools/suhen_motion.mjs --qiye
python3 -B Prep/UE59/test_garden.py
```

在 `Saved/ArtReview` 打开 `JinCi-Qiye-1.63.html` 与 `JinCi-Qiye-1.63.mp4`。16 组同机位画面中，`Litter` 看向阳石板上的两片落叶，`PoolEdge` 看花丛下的碎苔，再用 `Verge` 和 `South` 复核池沿与水面。池边蕨叶近看仍有几处硬折，苔点之间也有短段土边露出。

并行和串行生成的 40 组网格记录一致，新旧版只有地被的网格发生改变。短片的第 90 至 179 帧为固定的 `Fibres` 机位。按每秒 30 帧比较 60 对相隔一秒的无损帧，落叶、草尖、石板区域的平均灰度绝对差分别为 0.599、3.166、0.533（范围 0 至 255）。这项检查可提示落叶滑动和草尖停摆，也会受动态阴影与抗锯齿影响。

### 游玩视角复核

`Mountain`、`NorthGarden`、`SouthGarden` 的主路、听音砖和量泉机关仍清楚可见。`WaterStage` 的纸偶脚下有一块颜色均匀的浅水。检查 [TempleWalk.cpp](../Source/JinCi/TempleWalk.cpp) 后确认，中心在 (−19695, 0, 3.9) 的 796 × 1008 厘米浅池沿用基础泉水材质，没有三道浅渠的刻痕参数，也没有九座镶边池使用的水域参数。后续复拍可对照 `WaterStage` 和 `Paper` 两个机位，保留纸偶、金色提示圈、池边倒字及石道路面碰撞。

### 材质重建

[材质脚本](../Tools/qiye_leaf.py) 默认只读检查。若工程副本缺失栖叶材质，确认已存在青露版的 `/Game/Qinglu/M_QingluGrass` 后，在 `-JinCiDetail` 后加 `-JinCiQiyeApply` 创建材质。脚本保留已存在的资产。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/qiye_leaf.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.62 青露 · 柏下长草与苔缘

山门、北院和南院的 41 处树下种植带共有 2,870 片长叶。保留原来的叶根、叶尖和种植种子，每片长叶从两道中间截面增加到六道。叶脊略微隆起，叶片沿生长方向逐渐侧转，向外伸出的部分弯向石面。狭长的水边蒲草也调整了弧线和收尖方式，保留原来的分段数。

沿原土坡与石面的交线取样，每处种植带生成一圈高低、宽窄不一的苔缘和 12 小簇细草。苔缘两侧压进地面，苔面固定。细草的分布用独立随机种子，读档时不改变树木和花丛的位置。新增网格不参与碰撞和导航。

[地被材质](../Content/Qinglu/M_QingluGrass.uasset) 从泉庭的双面叶材质单独生成。叶面细纹沿叶脊走向排列，在远处逐渐淡出。叶身提高粗糙度，叶尖轻微泛黄，风动按距叶根的权重平方衰减。只给山门和两院的 10 组地被换材质，主庭院、灌木与树冠保持原样。程序化植被总计 40 组，增加 73,472 个三角面。[同机位性能记录](Performance.md)

### 实机对照

开发版加 `-JinCiOldQinglu` 可回看苔根版。按以下顺序复拍，避免同时运行多个编辑器实例。

```bash
bash Tools/quanting_study.sh before --qinglu
bash Tools/quanting_study.sh after --qinglu
bash Tools/quanting_study.sh serial --qinglu
node Tools/qingbo_compare.mjs --qinglu --check
bash Tools/qingbo_reel.sh --qinglu
node Tools/suhen_motion.mjs --qinglu
python3 -B Prep/UE59/test_garden.py
```

在 `Saved/ArtReview` 打开 `JinCi-Qinglu-1.62.html` 和 `JinCi-Qinglu-1.62.mp4`。14 组画面中，先看 `Fibres` 的向阳草叶、`Moss` 的背光苔面和 `Slate` 的蒲草，再看两院通行视线。串行与并行生成的 40 组网格记录一致。新旧版之间只有地被网格发生变化。第 90 至 179 帧为固定机位，检查画面连续性时使用压缩前的帧序列。这个检查无法区分叶尖风动与其他画面变化。向阳根部的几片落叶仍有尖角，`Verge` 的独立土斑边缘仍较规则。

### 重建材质

[材质脚本](../Tools/qinglu_grass.py) 默认只读核验。若工程副本缺失青露材质，确认已有 `/Game/Quanting/M_QuantingLeaf`，在 `-JinCiDetail` 后加 `-JinCiQingluApply` 创建缺失副本。已有材质不会自动改写。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/qinglu_grass.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.61 苔根 · 浅渠与两院古柏

从山门左侧走向第二道浅渠，沿水面朝墙看，石沿与树根之间露出了一段铺石。在南院沿三座浅池走到最东侧，可以看到另一株古柏与水池压顶之间的间隔。此前两处旧模型的粗根都穿过了石沿。新位置是按游戏建筑和树冠比例调整的，未按晋祠现场测绘复原。

### 树位与地被

[古柏坐标](../Source/JinCi/CypressSites.h) 供 [树干布置](../Source/JinCi/RiverNotes.cpp) 和 [地被生成](../Source/JinCi/GardenLife.cpp) 共用。20 株古柏沿用原有旋转和缩放，第二道渠旁的 1 号树向 X 正向平移 188 厘米，南院 9 号树平移 211 厘米。其余 18 株未移动。两株临水柏树的细根偏向陆地生长。

每株沿根部生成六组主根和侧根，在根尖附近安排低矮的苔垫、碎石、拱形草片和卷曲落叶。主根和分叉共用原有树皮材质，苔垫边缘埋进石面，草叶参加风动，落叶固定。新增 23,280 个三角面，复用原有的地被、灌木和树皮网格，山门和两院仍是 40 个批次。新几何不参与碰撞和导航。小松柏沿用原有种植带，不参与古柏的编号分配。

[新材质](../Content/Taigen) 保留原资产副本的名称，位于独立目录。更新了地坪接触阴影、树冠遮蔽，以及浅渠与浅池中两株古柏的倒影位置。水面仍然使用八向静态树冠图集，不能逐根反映新长出的根须和动态草叶。若再次移动柏树，要同步调整坐标表、[地面遮罩生成器](../Tools/qingjie_mask.py) 和 [倒影材质导入器](../Tools/taigen_import.py)。

### 复拍与重建

开发版加 `-JinCiOldTaigen` 回看溯痕版。以下命令在项目根目录运行，依次采集两版和串行生成的参考帧。检查脚本对比 40 组网格的哈希、边界、位置和碰撞，确认两种生成方式结果相同。新旧版之间只有地被、灌木和树皮批次的网格变化，程序化树冠批次保持原样。另有两株独立静态网格古柏的位置调整。

```bash
bash Tools/quanting_study.sh before --taigen
bash Tools/quanting_study.sh after --taigen
bash Tools/quanting_study.sh serial --taigen
node Tools/qingbo_compare.mjs --taigen --check
bash Tools/qingbo_reel.sh --taigen
python3 -B Prep/UE59/test_garden.py
```

在 `Saved/ArtReview` 查看 `JinCi-Taigen-1.61.html` 和 `JinCi-Taigen-1.61.mp4`。优先复核 `Trough` 和 `Creek` 两处临水根部，再从 `North` 和 `South` 观察两院机关和路径。近看部分宽叶轮廓仍有直折，树根与石板之间仍能看到几处规则的土带边缘。

工程已包含苔根材质。从缺少这些资产的副本重建时，先准备原有青阶、含芳和溯痕资产。命令默认只读检查 UE 资产，在 `-JinCiDetail` 后添加 `-JinCiTaigenApply` 可创建缺失副本。已有资产不会自动重写。

```bash
python3 -B Tools/qingjie_mask.py --taigen
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/taigen_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.58 含芳 · 院落花枝与浅池波纹

[灌木网格](../Source/JinCi/GardenLife.cpp) · [浅池水面](../Tools/hanfang_water.py) · [游戏资产](../Content/Hanfang) · [性能记录](Performance.md)

从山门经水镜台进入北院，沿台阶下缘看花丛。向阳面能看到花丝和花药，花瓣由靠近花心的浅红转向乳白。在献殿旁的阴影里，观察宽叶中脉两侧的弯曲和叶尖的摆动。走到南院三座刻度池旁，贴着浮叶看水面，再退到长廊下看树影。沿用之前参照晋祠古柏与庭院布置的种植带。花色、疏密与浅池位置服务于关卡，未对照现场做植物种类鉴定。

### 网格与风动

- 在原有 125 株灌木上重建 11,000 片宽叶。每片叶按在枝条上的高度分配三、四或六道截面，叶柄端固定，左右叶缘独立起伏。沿用泉汀双面叶材质与同一阵风，顶点沿叶脉的坐标控制叶尖位移。
- 49 株开花灌木各有四对主枝花和侧枝花。392 朵花的花萼接到原花梗，五片花瓣向外张开，主枝花有十枚花药，侧枝花有六枚。花瓣与花丝固定在枝头，风动仅作用于叶片。林下小黄花沿用原模型。
- 运行时直接在 [GardenLife.cpp](../Source/JinCi/GardenLife.cpp) 生成网格。旧版和新版仍是 40 个山门及两院批次、8 个主庭院批次，其中 14 个灌木批次发生变化。其余 34 个批次的几何、顶点颜色、中心和包围半径一致。串行与并行生成的 48 组网格摘要逐一相同。未新增碰撞、导航障碍和逐株组件。

### 水面

[九池水材质](../Tools/hanfang_water.py)沿用林汀的岸石倒影、浅滩底色和柏树方向图。45 簇睡莲分别根据朝向和缩放确定起波相位与周期。每簇的波纹在相邻簇的分界线前逐渐消失，避免切换最近花簇时出现横断。近处从四片浮叶、花心和花苞的接水范围求最近边缘，在水面平面上恢复边缘方向，叠加弯月面和短波。模型的实际叶缘有缺口，水面用近似圆形计算接触范围。

远处一个像素覆盖较大水面时，先减弱贴叶碎波，再减小反射方向受细波影响的幅度。浅池使用材质近似反射，移动角色没有实时倒影。主鱼沼沿用苔汀，三条水渠和纸偶教学水面保持原样。

### 复拍

开发版加 `-JinCiOldHanfang` 回看苔汀。保留林汀、柏荫、泉汀和苔汀原有资产。UE 导入脚本默认只读，首次创建缺失的含芳材质时，在 `-JinCiDetail` 后加 `-JinCiHanfangApply`。以下命令从项目根目录执行，复拍会替换同名本地产物。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum \
  -ModelContextProtocolPort=8611 -run=pythonscript -script="$PWD/Tools/hanfang_water.py" \
  -nullrhi -unattended -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/quanting_study.sh before --hanfang
bash Tools/quanting_study.sh after --hanfang
bash Tools/quanting_study.sh serial --hanfang
node Tools/qingbo_compare.mjs --hanfang --check
bash Tools/qingbo_reel.sh --hanfang
```

在 `Saved/ArtReview` 打开 `JinCi-Hanfang-1.58.html`，可对照 16 组实机画面。短片 `JinCi-Hanfang-1.58.mp4` 从主庭院转到北院，最后三秒记录南院的睡莲涟漪。

## 1.57 苔汀 · 鱼沼近岸的藤叶与石苔

沿压顶石表面生成贴石苔层，蕨叶和藤叶各有独立的弯曲轮廓和风动幅度。远岸继续使用澄汀网格。[近岸建模与复拍](Detail.md) · [可编辑模型](JinCi_Taiting.blend)

## 1.56 澄汀 · 鱼沼植被远景

主鱼沼新增两组远景模型，保留原有近景、轴线净空和接水位置。[网格、切换距离和实机复拍](Detail.md) · [性能记录](Performance.md)

## 1.55 漪荷 · 鱼沼南岸

本轮调整精细地图的主鱼沼，沿用两院和山门的林汀植被。岸草、睡莲、水面、模型重建和同机位复拍见[鱼沼的睡莲与南岸](Detail.md)。

## 1.54 林汀 · 小柏、金叶树与浅池石岸

在北院的石道上向西看，金叶树的细枝会从树冠下缘露出来。走到南院，沿小柏的根部向上看，可以看到圆弧状根脊、分叉和枝梢的折叶。沿西池水线横移，石栏倒影会被短波切开，近岸浅底逐渐过渡到池心的深绿色。

### 取景与造型

[晋祠博物馆王琼祠前古银杏的实景报道](https://sx.people.com.cn/n2/2026/1105/c189132-41742362.html)记录了两株银杏树冠开合和转黄进度的差异。[晋祠周柏资料](Detail.md)提供树干倾斜、低枝伸展的参照。游戏中保留原有的 13 株小柏和 8 株金叶树，利用灰绿、黄绿和赭黄区分转角。树种分布、树高、院落和水池均按游戏空间设计。殿北周柏和山门的 20 株大柏继续使用原模型。

- [枝干与树冠生成](../Source/JinCi/GardenLife.cpp)沿树身共用九圈截面，木纹跟随树干转折。主枝、根脊各沿四圈截面逐渐收细。最细的木质枝梢分出三簇卷折方向不同的叶片。13 株小柏合计 10,920 簇，8 株金叶树合计 6,720 簇。金叶树枝间另有 5,040 片带短柄与中央裂口的独立扇形网格叶。
- [树冠材质](../Tools/linting_grove.py)用顶点色的透明度通道区分两种叶形。小柏沿用柏荫鳞叶，[金叶遮罩](../Tools/linting_fan.py)在一张 1024 × 1024 纹理内绘制 100 枚扇叶和相连的木枝。叶片基部固定，叶尖随风摆动。极近看仍能辨认部分叶簇的折面和细枝棱角。
- [树皮材质](../Tools/linting_bark.py)沿树身叠加两种尺度的纹理和法线。根部苔色按离地高度逐渐变淡。石缝与池边草丛收拢根部，同丛叶片受风倾向、弯曲程度和叶色都有变化。
- [石岸材质](../Tools/linting_water.py)沿九座浅池的石栏内缘计算水线。石栏的倒影使用与实物相同的纹理和投影比例。近岸约 69 厘米内叠加回波。水下碎石的颜色来自已有池底纹理，随离岸距离和观察角度衰减。睡莲、碑影、柏树倒影和鱼沼退水机制保留。水底深浅由材质近似，水面不会逐个映出运动的人物或岸边小树。

### 生成与性能检查

[进入山门时](../Source/JinCi/FirstSteps.cpp)，十个任务与建筑、水池组件的创建并行。任务只生成各自的网格数据。首次显示山门时，游戏线程按固定顺序收取网格、安装材质并注册组件。若提前离开，剩余任务只持有自己的数据，不会访问角色或场景。回访复用已注册的组件。

山门与两院的 40 组程序化植被合计 822,994 个三角面，主庭院 8 组合计 62,932 个。大柏和睡莲是单独的静态网格。开发版加 `-JinCiOldLinting` 可回看 1.53，单独加 `-JinCiSerialBeds` 可检查 1.54 的串行生成结果。[性能记录](Performance.md)分别列出进入场景与固定机位的测量范围。

### 复拍和资源检查

```bash
for side in before after serial; do
  bash Tools/quanting_study.sh "$side" --linting
done
node Tools/qingbo_compare.mjs --linting --check
bash Tools/qingbo_reel.sh --linting
```

14 组同机位对照保存在 `Saved/ArtReview/JinCi-Linting-1.54.html`，短片保存在 `Saved/ArtReview/JinCi-Linting-1.54.mp4`。对照工具检查旧版与新版每个种植带的总三角面数，再对照新版预生成和串行的 40 组网格、位置与碰撞记录。用 `-JinCiVerifyBeds` 额外检查叶簇的材质标记、法线和纹理坐标。

[UE 资产](../Content/Linting)可直接运行。以下命令只读检查树冠、树皮和水面资源。首次创建缺失文件时，在命令的 `-JinCiDetail` 后加 `-JinCiLintingApply`。这三份脚本会复用已有资源。金叶纹理随树冠脚本生成，单独重建纹理可执行 `python3 -B Tools/linting_fan.py`。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for stage in grove bark water; do
  "$ED" "$PWD/JinCi.uproject" -JinCiDetail -JinCiImportPilgrim -JinCiImportGrotto \
    -JinCiImportSanctum -nullrhi -run=pythonscript -script="$PWD/Tools/linting_$stage.py" \
    -unattended -nosound -nop4 -NoSplash -NoLiveCoding
done
```

## 1.53 柏荫 · 柏树与临水树影

从水镜台到两座侧院，先看石墙前小柏的背光面，再走到南院最西边的浅池。沿柏树根部向上看，粗枝的转折、细枝分叉和鳞叶间的空隙会依次显出来。面向池西岸俯看，树干的倒影从岸边向脚下伸展，睡莲浮在树影上。树形沿用[晋祠古柏资料与实景记录](Detail.md)中的低弯枝、根部外展和枝梢上扬，殿北周柏和撑天柏仍使用原模型。

### 枝干、鳞叶与风

- [大柏源模型](JinCi_BaiyinCypress.blend)高 16 米。山门与两院的 20 处树位沿用原坐标、朝向和比例，根部与旧模型重合。每株保留 10 条根脊、28 根主枝，侧枝转折处用连续截面收窄。294 个木叉又分出 882 根细枝，托住 4,704 簇有独立弯曲与扭转的鳞叶。
- [叶簇生成脚本](../Tools/baiyin_cypress.py)根据相邻叶簇的密度把遮光程度写入顶点色。每簇沿主轴卷折，根部贴在木枝上。最细的鳞片仍由[程序生成的镂空遮罩](../Tools/baiyin_scales.py)裁出。四个通道分别表示木质部分、亮度、叶脊和覆盖率。树冠有真实的前后分层，近看仍能辨认个别叶簇的薄面。
- [双面植被材质](../Tools/baiyin_import.py)给嫩梢和枝根不同的透光量，背光处加入天空散射。大柏的木枝和叶根共用世界坐标风场，梢端追加小幅摆动。程序化小树只有叶尖摆动。主干用两层顺纹理方向的树皮法线，根部颜色随离地高度和苔斑改变。
- [中远景网格](../Tools/baiyin_lod.py)保留每一簇的根点、染色与纹理方向。近景叶簇从根到梢有三排顶点，沿中脊对折，共四个四边面。中景保留中脊，合并成两个四边面。远景每簇保留一个四边面，最细的枝梢也相应简化。近、中、远景单株分别有 69,038、34,014 和 17,310 个三角面。三档通过 [UE 网格导入脚本](../Tools/baiyin_ranges.py)装在同一资源中，屏幕尺寸阈值分别为 1.00、0.46 和 0.23。树皮和鳞叶始终使用各自的材质槽，树木不参与碰撞。见[性能记录](Performance.md)。

### 九座浅池

[树影烘焙与水面脚本](../Tools/baiyin_water.py)从柏树源模型生成一张 1024 × 1024 的八向图集。每池选同排左右两株大柏，按[山门的实际树位](../Source/JinCi/RiverNotes.cpp)、高度、朝向和相机方位，在相邻两个角度间插值。水波改变采样位置，镜头方位决定混合权重。刻度碑倒影只绘制通用的铜环、山形和波纹，保留解谜内容的可读性。

树影使用静态剪影，细枝的实时风动、其他树木与经过的人物不会逐一倒映。近乎平视水面或多株树木重叠时，倒影轮廓和实物会有偏差。修改树位或缩放序列时，同步核对脚本内的坐标。鱼沼退水、池岸碰撞和机关位置沿用前版。

### 复拍

开发版加 `-JinCiOldBaiyin` 回看 1.52。切换版本时，大柏、小树的鳞叶材质与浅池倒影一同切换。以下命令在工程根目录运行。

```bash
bash Tools/quanting_study.sh before --baiyin
bash Tools/quanting_study.sh after --baiyin
node Tools/qingbo_compare.mjs --baiyin --check
bash Tools/qingbo_reel.sh --baiyin
```

12 组对照保存在 `Saved/ArtReview/JinCi-Baiyin-1.53.html`。两版的 40 组程序化种植带几何、位置与碰撞校验值相同，检查范围不包括替换的大柏静态网格。短片 `Saved/ArtReview/JinCi-Baiyin-1.53.mp4` 用五个三秒镜头展示南院池柏、侧枝、树下仰视、刻度碑影与临水树影。

### 模型重建与导入

工程已包含 [UE 资产](../Content/Baiyin)。在工程根目录按以下顺序导出并验证源模型。原始 FBX、中远景和树影图集写到 `Saved/Baiyin/mesh`。鳞叶遮罩自动写到 `Saved/Baiyin/T_BaiyinScales.png` 并打包进 Blender 模型。第一条 Blender 命令默认把可编辑副本存到同目录，随后的检查、减面和烘焙都从 Art 目录的正式模型读取。主文件不存在时，可在生成命令末尾加 `-- --publish` 创建。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
for stage in cypress check lod water; do
  "$B" -b --factory-startup --python-exit-code 1 -P "Tools/baiyin_$stage.py"
done
```

`baiyin_import.py` 和 `baiyin_water.py` 分别负责树木与水面。UE 脚本默认只读。首次补建缺失资源时，先以 `-JinCiBaiyinApply` 导入树和水，再用编辑器运行 `baiyin_ranges.py` 添加中远景。脚本只会为单级的柏荫柏树添加两个层级。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
args=('-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False'
      -JinCiDetail -unattended -nosound -nop4 -NoSplash -NoLiveCoding)
for stage in import water; do
  "$ED" "$PWD/JinCi.uproject" "${args[@]}" -JinCiImportPilgrim -JinCiImportGrotto \
    -JinCiImportSanctum -nullrhi -run=pythonscript -script="$PWD/Tools/baiyin_$stage.py"
done
"$ED" "$PWD/JinCi.uproject" "${args[@]}" -RenderOffscreen \
  -ExecutePythonScript="$PWD/Tools/baiyin_ranges.py"
```

## 1.52 泉汀 · 九座浅池

从水镜台沿石道向东走，先看两侧狭长反照池，再转到北院看亭柱与台基。走到南院三块刻度碑前，沿池边斜看睡莲。九座镶石边的池子使用各自的池心与长宽计算水色和倒影。三条水渠、纸上教学、献殿前的鱼沼和退水路线沿用原来的表现与规则。

- **花和浮叶**　每池五组，保留原花标中心。每组有四片开裂的浮叶、六片萼、三十瓣主花、十八根花蕊和一枚侧苞。45 组共用[一个网格](JinCi_QuantingLily.blend)和一个材质槽，按池位与序号改变旋转和尺寸。单组 3,964 个三角面，使用一个实例化组件。叶面单独展开，压低逆光下的硬亮折线，保留放射状叶脉。花茎从水下伸出，无导航、重叠事件或碰撞。
- **水面**　[浅池材质](../Tools/quanting_water.py)用两层不同方向的法线带动水纹。池岸附近的水色能看到泥沙纹理，浮叶边和水草根部有局部压暗。近处花冠、花苞用简化的椭球估算倒影。调整[摆放](../Source/JinCi/TempleWalk.cpp)或[叶盘](../Tools/quanting_lily.py)的中心和尺寸时，需要同步更新材质里的位置。墙、池唇、刻度碑和亭柱用简化轮廓，远处借用庭院环境图。不会映出移动人物、碑文字形或所有建筑细节。
- **岸边**　[地被材质](../Tools/quanting_leaf.py)将草叶、苔土、石面、花瓣分开处理。叶脉和卷边按像素覆盖范围淡出，叶尖受风，茎、石头与地面固定。两院大柏的枝叶模型沿用清波版。

### 实机复拍

在工程根目录执行。开发版加 `-JinCiOldQuanting` 可回看 1.51。单独加 `-JinCiSerialBeds` 保持新版外观并切回串行生成，供排查首次构建时间。两项控制均不写入存档。

```bash
bash Tools/quanting_study.sh before
bash Tools/quanting_study.sh after
node Tools/qingbo_compare.mjs --quanting --start=Bloom --focus=Bloom,Marker,Fern,Pavilion,Pool --check
bash Tools/qingbo_reel.sh --quanting
```

对照页在 `Saved/ArtReview/JinCi-Quanting-1.52.html`，短片在 `Saved/ArtReview/JinCi-Quanting-1.52.mp4`。14 组画面均从精细地图拍摄，复核机位、水位和 48 组种植带的网格、包围球与碰撞记录。校验将负值 UV 统一为固定表面，不比较材质分类编码。短片每镜 90 帧，每秒 30 帧，按固定步长录制。[性能记录](Performance.md)另用不限帧率的固定机位采样。

### 重建与回读

工程已含 [UE 资源](../Content/Quanting)。下列 Blender 命令将 FBX 和清单写入 `Saved/Quanting/mesh`，保留 Art 中的主文件。UE 命令默认只读，需生成缺失的资产时添加 `-JinCiQuantingApply`。输出文件存在时会检查已有资源。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/quanting_lily.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
for part in leaf water lily_import; do
  "$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/quanting_$part.py" -unattended -nullrhi -nosound -nop4
done
```

## 1.51 清波 · 山门与两院

从山门进场，先沿石道看柏树间透出的天空，再进北院看阶前花丛，最后绕到南院，贴近三座水池观察蒲穗。树位、台阶、听音砖与渠尺没有移动。殿北的周柏和撑天柏仍沿用原模型。

- **大柏**　[柏树源模型](JinCi_QingboCypress.blend)供 20 处树位共用。树身从 10 条根脊起势，28 根主枝逐次分出 140 根侧枝和 294 个末梢木叉。1,764 簇弧形鳞叶朝不同方向伸展。树高 16 米，摆放时按树位旋转并缩放。单株 30,370 个三角面，树皮和枝梢沿用殿北周柏的两种材质。最细的鳞叶边缘仍由透明遮罩裁出。
- **小树和灌木**　其余 21 株由 [GardenLife](../Source/JinCi/GardenLife.cpp) 分枝生成。树下有苔土、短草和零落的枯叶。灌木的枝条分别入土，主花和侧花落在不同高度。每朵花有弯曲的花瓣、花萼和花心。
- **草叶**　长水草、旱草和灌木叶分别沿长度分成 9、6、7 段，叶脊抬起，两边向外卷。叶根固定，末梢随风偏移约一厘米。叶片背光处透出黄绿色，近看能见叶脉，远处淡出细纹以减轻闪动。地被仅在精细阴影下投影。

### 复拍与重建

在精细地图运行 `bash Tools/jinci.sh play`，进入游戏后查看动态种植带。对照上一版可在开发版命令行加 `-JinCiOldQingbo`。同一开关同时切换树木、草花和[鱼沼水面](Detail.md)。两个版本都使用相同的水位和镜头。开发机可在工程根目录执行以下命令。

```bash
bash Tools/qingbo_study.sh before
bash Tools/qingbo_study.sh after
node Tools/qingbo_compare.mjs --start=Avenue --focus=Avenue,Flowers,Pool,Glint,BankHalf --check
bash Tools/qingbo_reel.sh
```

对照页在 `Saved/ArtReview/JinCi-Qingbo-1.51.html`，需要 sharp，自动检查还使用 Playwright。短片在 `Saved/ArtReview/JinCi-Qingbo-1.51.mp4`，由 macOS 上的 Swift 和 AVFoundation 编码，含 5 个 3 秒镜头。输出保存在本机。重新生成前请另存需要保留的同名文件。

工程已包含 [UE 资产](../Content/Qingbo)。下面的 Blender 命令可重新导出 FBX。UE 脚本默认只读，首次建立缺失资产时才加 `-JinCiQingboApply`。脚本会保留已经存在的同名资源。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/qingbo_cypress.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
for part in leaf water cypress_import; do
  "$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/qingbo_$part.py" -unattended -nullrhi -nosound -nop4
done
```

## 1.19　树脚、石沿与门前

保留原来 41 处树位和树冠的随机序列。在主干周围加断续的苔土、短蕨和落叶。另在山门、水镜台、北院亭台和南院石沿布置 12 条种植带，靠石道一侧留矮草，后方成簇长出高蕨和小花。每处树根增 692 个三角面，每条种植带增 1,099 个，共增加 41,560 个三角面，仍合并在原来的 40 组里。主庭院地被不变。殿北的[周柏与撑天柏](Detail.md)是另一套静态网格，由精细地图中的老树位置确定。

## 接入和性能

工程模块与项目启用 `ProceduralMeshComponent`。生成 `AGardenLife` 后调用一次 `Build()` 检查共享材质，此时没有种植网格。`Ready()` 在初始化成功且所有已请求区域的组件数、注册、材质、分段与无碰撞状态都符合预期时返回 true。尚未进入的区域不参与检查。

游戏层通过 `Refresh(Approach, Enabled, Fast)` 控制显示。首次显示某一区域时在该帧完成网格生成与注册，后续切换保留组件、复用网格。状态不变时直接返回。

| 场景 | Approach | Enabled | 首次显示时生成 |
| --- | --- | --- | --- |
| 山门、水镜台和南北两院 | true | true | `walk`，10 片种植带，40 组 |
| 直达献殿或从序章进入主庭院 | false | true | `court`，4 片种植带，8 组 |
| 室内等关闭时段 | 任意 | false | 无，隐藏所有已生成组件 |

每片种植带按近景草叶、中景石丛、枝叶遮罩、树皮合并，每类至多一个网格组件。主庭院已有大树，只生成前两类。四类中心裁剪距离分别以 49、76、127、127 米为基准，半径超过 20 米的长条批次增加相应余量。地被使用 `/Game/Quanting/M_QuantingLeaf`，小树树梢使用 `/Game/Baiyin/M_BaiyinGrove`，树皮沿用 `/Game/Detail/Materials/M_Bark`。枝叶遮罩沿 UV 从根部向梢端展开。外层颜色较亮，根部与石底用深色顶点模拟遮蔽。

山门区域给每片种植带分配独立的随机种子和网格数组。十个任务并行生成顶点、索引和局部边界，不访问场景对象。游戏线程按原顺序等待各带完成，用 `SetProcMeshSection` 设置可见性与边界，在注册组件前转移两个数组的所有权。已完成的种植带可以在其余任务仍运行时开始注册。主庭院四片小种植带仍串行生成，复用临时数组并复制到各组件。叶片各段按弯曲方向和卷边计算法线。

不启用 Tick、碰撞、重叠事件、导航或距离场光照。精细档开启种植带投影，流畅档（`Fast=true`）关闭程序化植被投影。枝叶不会阻断移动、镜头和敌人视线检测。叶根 UV 的 V 为 1，叶尖为 0。负 UV 标明石块、花茎等固定部分。

## 核验

每个 `AGardenLife` 实例在首次创建各区时各记一条 `JC_GARDEN_ZONE`。从山门到献殿再返回的路线应依次仅出现 `zone=walk batches=40 triangles=822994`、`zone=court batches=8 triangles=62932`。直达献殿并停留时只应出现后者。`-JinCiBare` 跳过整层创建。两条日志都应有 `ready=1`。

`build_ms` 记录游戏线程本次构建的总耗时。紧随其后的 `JC_GARDEN_COST` 按种植带和网格分段累计，单位为毫秒。下列四项合计与总耗时可能有末位舍入差。

| 字段 | 计时范围 |
| --- | --- |
| `generate_ms` | 串行模式统计网格生成。并行模式统计提交任务与等待完成的游戏线程耗时，后台执行与注册可以重叠 |
| `copy_ms` | 写入组件的耗时。山门并行模式转移数组所有权，其余模式复制网格 |
| `register_ms` | `RegisterComponent` 在游戏线程的同步耗时 |
| `other_ms` | 网格重新定中心、组件创建与配置、临时数组释放、注册校验等剩余工作 |

评估首次进入时的停顿，应单独启动相同模式的进程，比较首次显示的帧。窗口渲染与 `-nullrhi` 分开统计，以上计时不包含后续独立渲染线程或 GPU 的执行时间。重访与切换画质不会重新生成。两区都访问过后，所有组件保留到该实例销毁。评估稳定帧时应预热后在同一机位对照。


## 1.7 采样

Apple M4、UE 5.9 Development、Metal 离屏 1280 × 720。前后各独立运行两次手柄路线，使用同一山门出生位置与 60 Hz 固定步长，记录首次创建的游戏线程耗时。

| 山门首次生成 | 第一次 ms | 第二次 ms |
| --- | ---: | ---: |
| 1.6 | 20.155 | 23.487 |
| 1.7 | 23.194 | 19.127 |

新版两轮的几何生成分别为 6.261 和 5.972 ms，分段拷贝为 5.026 和 3.289 ms，组件注册为 10.422 和 8.514 ms。两组总耗时区间重叠，样本不足以证明稳定提速。40 组植被的数量和 249,658 个三角面均未改变。
