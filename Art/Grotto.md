# 水宫 · 异象与机关

[可编辑模型](JinCi_Grotto.blend)　·　[UE 资源](../Content/Grotto)　·　[场景生成](../Tools/grotto.py)　·　[导入与复测](../Tools/grotto_import.py)

## 读图

门梁和浮雕采用上方的水滴、下方的三道涟漪作为共同标志。水轮正面使用同一图案，低处靠近的玩家可以看到发光的铜圈。盲渊巨鲵的背印将水纹翻转到朝上的水平面，供站在高台上的玩家辨认落印位置。铜与青绿的配色延续[钟楼机关](Pilgrim.md)。水宫中的雕饰、机关与异象为游戏原创。

远看时，盲影的眼部被布带完全遮住，面颊留两滴冷光。背钟水鬼有一顶朱色笠帽，背后有带橙光的铜钟和两条红绸。盲渊巨鲵的轮廓取扁头、宽躯与侧扁长尾，前足四趾、后足五趾。两侧的褶皱和背部的疣粒沿躯干横截面布置。

### 退水时的伏地姿态

盲渊巨鲵的脚掌底面在模型局部 Z=0。池底同样位于第三层原点的 Z=0。原先退水后仍有 1 至 15 厘米的上下漂动。1.7 中，水位离模型起浮高度不足 36 厘米时逐渐收小浮动，退水后脚掌落地。中水位和高水位沿用原有高度，背印的位置、净化判定和回响时机不变。1.7 的整件网格保留作对照。用[固定近景](CharacterReview.md)中的 NewtProfile 对照足底，以 NewtHead 检查面部细节。

## 1.48 盲渊巨鲵 · 伏潭

[可编辑模型](JinCi_Futan.blend)　·　[UE 资产](../Content/Futan)　·　[颈背与腹褶](../Tools/futan_body.py)　·　[趾蹼与前掌](../Tools/futan_limbs.py)　·　[短足与鼎口](../Tools/futan_relic.py)　·　[湿皮与铸铜](../Tools/futan_materials.py)

**从图板到模型**　[原图第 23 区](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 的三个水位连续表现同一只巨鲵。高水位只需从湿暗的脊背上辨认铜口。中水位能看清青铜沿与低矮的断足，外展的前掌从肩下探出。低水位下颌贴近池底。复核时将分镜中的圆口与海报上的方形铸壁做在同一件铜器上，保留海报的断口与回纹。十二片铜沿、三道落印水纹、前四后五趾及肌腱走向是游戏造型。三个阶段共用同一张蒙皮网格。

**比例**　绑定空间中沿 X 轴朝前。颈背与头顶分别在 X 为 103 和 164 厘米处向下投射 25 条竖直射线，取中位数。吻宽在 X 为 204 厘米处从左右对投 18 对水平射线，取宽度的中位数。单位为厘米。

| 源模型 | 颈背高 | 头顶高 | 吻宽 | 断足最高点 | 悬环净距 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 沉渊 | 116.70 | 73.62 | 120.66 | 204.26 | 19.64 |
| 伏潭 | 96.44 | 68.77 | 123.47 | 188.20 | 35.70 |

**细部**　将肩部皮肤收紧，让长褶从肘后而过，短褶在眼后分开。肩窝与鼎腹之间露出一段弧面。两侧前掌各有四根分开的趾，伸出时肌腱向指根散开，回划时外侧的蹼跟随腕部弯曲。趾垫与掌根各有一片平缓的着地面。后足向后外侧展开。眼膜上方留一段深色凸缘，浅斑贴着皮褶和腕窝分布。湿皮与铜锈取样自蒙皮前坐标，远处逐渐淡出细节。皮肤上的窗光用方向和扰动法线近似，不能反射场景里移动的角色。

**装配与动作**　首级皮肤 291,614 面，铜器 25,336 面，水纹 526 面，共 317,476 个三角面。源模型 161,620 个顶点，其中 57,723 个顶点受两根骨骼影响。独立骨架 25 根骨骼。UE 沿用涵光版听水潭、原来的退水和开颌时序。网格关闭碰撞，仍由水宫逻辑判定落印与净化。开发版加 `-JinCiOldChenyuan` 只换回沉渊版，灯光、水面、沈汀和相机保持不变。

**复验**　源模型和 FBX 在开颌、伸掌与回划时的最大顶点位移差为 0.0000551 厘米。四边面三角剖分方向不同，FBX 颈背射线中位数为 96.51 厘米。张口时下颌距地 5.05 厘米，17 档收颌里须尖最低 9.48 厘米。按每秒 30、60、120、144 帧检查两次退水时的掌底、18 个趾尖和趾垫。再从源模型和 FBX 中选取距地不足 0.001 厘米的掌趾顶点，按相连的边分组。每只脚只有一片掌底接触区，前足另有四处趾垫、后足五处。每片掌底 91 个顶点，每片趾垫 22 至 28 个顶点。各接触区在开颌时保持原位，在两种划水姿态间均有位移。沿用原有印纹的 275 个顶点与 526 个三角形中心，俯视、高水和中水三组射线保留 523、498 和 508 处可见点。射线只测模型遮挡。水光与悬环另看[实机对照](CharacterReview.md)。帧耗见[中水位记录](Performance.md)。

在工程根目录执行。首条 Blender 命令生成 `Saved/Futan/draft.blend` 和 `SK_Futan.fbx`，复验时优先读取正式模型。UE 在下方 1.13 的回读命令中增加 `-JinCiFutan`。仅补建缺件时另加 `-JinCiMireApply`。复拍九张近景可用 `-JinCiPortraits -JinCiAbyssStudy`。收录全部机位和影片前先存好旧图。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --futan
"$B" -b --factory-startup --python-exit-code 1 -P Tools/abyss_check.py -- --futan
bash Tools/futan_reel.sh
bash Tools/jinci.sh portraits
bash Tools/jinci.sh proof
```

## 1.40 听水潭 · 涵光

[可编辑源场景](JinCi_Hanguang.blend)　·　[UE 资产](../Content/Hanguang)　·　[台阶与高台](../Tools/hanguang_steps.py)　·　[莲柱和灯窗](../Tools/hanguang_frame.py)　·　[水面与材质](../Tools/hanguang_water.py)　·　[实机对照](CharacterReview.md)

**从晋祠到听水潭**　[《人民日报海外版》对晋祠博物馆的采访](https://paper.people.com.cn/rmrbhwb/html/2024-10/08/content_26083990.htm)记述，鱼沼飞梁横跨方形水面，桥下有 34 根小八角石柱，约 0.3 米见方。听水潭是虚构地宫。高台下四根小柱沿用这一尺度，柱身收分，莲瓣承接上面的漆木横梁。沿壁另有二十根大柱和十六组灯窗。水轮台、铜饰、垂蕨和悬灯根据游玩视线设计。

**落脚点与承托**　踏步前缘以深色石条和铜包角区分相邻两级。水轮灯座下压入切角垫石，侧沿用错缝石条和铜扣收边，旧水痕留在台壁上。沿墙的柱头有两层莲瓣，石筋间有垂下来的蕨叶。上一版 51 个支撑盒继续负责行走与碰撞查询，装饰网格关闭碰撞和重叠事件。两组实例沿四面墙按 756 厘米柱距排列。格窗内两扇偏冷，外两扇偏暖，每个开间中央吊一盏六棱纱灯。

| 模型 | 单件三角面 | 场景数量 | 材质 |
| --- | ---: | ---: | --- |
| SM_HanguangSteps | 85,084 | 1 | 石材、铜饰、漆木 |
| SM_HanguangPier | 8,890 | 20 | 石材、漆木、蕨叶 |
| SM_HanguangLight | 3,832 | 16 | 漆木、石材、透光绢纸 |

**倒影**　以潭心为坐标原点，反射方向分别与窗纸和灯心所在的竖直平面求交。两平面距中轴 1,757 和 1,686 厘米，灯心高 746 厘米。取交点在当前开间里的位置计算窗格与灯影，另用四盏平台灯和两盏池底灯的位置计算光斑。波纹在机座和柱脚旁打散高光。青色三道水纹和悬环仍由巨鲵与玩法组件绘制。水面采用材质近似，无法完整反映动态角色和遮挡关系。六棱灯沿用绢纸材质，未逐盏增加动态灯。

**石料**　石材随水位压暗，退水后保留两道浅色沉积带。池底按机座、两列台阶和高台下方柱脚的位置补近地阴影。石、木、铜、植被和池底共用五个动态材质实例，仅在水位变化时更新。首轮近景下灰石颗粒对比过强，水面亮斑太宽。第二版减淡斑点与叶尖，收窄灯影，并在远处保留柱间暗部。

**复验**　从 Blender 源场景和三个 FBX 分别量取 31 处原高程，包括两处与池底齐平的台阶。其余 29 处各向左右偏移 78 厘米，用宽 10 厘米的三个接触点检查脚下支撑。单条射线可能落入灰缝，要求至少一条命中踏面，第二条误差小于 1 毫米，最深处不超过 4.01 厘米，任一点都不得超出台面 0.01 厘米。原中心与两侧最高接触点的最大高程偏差为 0.000061 厘米。检查另核对高台四脚、沿墙柱础和 36 个链接副本。帧耗见[同机位记录](Performance.md)。

在工程根目录执行下列命令。生成的草稿与 FBX 位于 `Saved/Hanguang/mesh`。复验优先读取已发布的源文件。UE 用下方 1.31 的回读命令加 `-JinCiHanguang`，缺件时在开发副本另加 `-JinCiHanguangApply`。开发版用 `-JinCiOldHanguang` 切换到 1.39 听水潭，仍用沉渊巨鲵。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/tarn.py -- --draft --hanguang
"$B" -b --factory-startup --python-exit-code 1 -P Tools/tarn_check.py -- --hanguang
bash Tools/hanguang_study.sh old
bash Tools/hanguang_study.sh new
bash Tools/hanguang_reel.sh
```

## 1.39 溺泉守 · 沉渊

[可编辑模型](JinCi_Chenyuan.blend)　·　[UE 资产](../Content/Chenyuan)　·　[宽吻与退化眼](../Tools/chenyuan_face.py)　·　[肩背与侧腹](../Tools/chenyuan_body.py)　·　[残鼎](../Tools/chenyuan_relic.py)　·　[湿皮和铜锈](../Tools/deep_materials.py)

**从海报到实机**　[原板第 23 区](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1)海报里，吻尖与水面很近，湿黑的头颈连成一道缓坡。眼睛藏在小疣和皱褶之间。背上是斜出的青铜祭器，残缺的方足、铸壁上的回纹、绕过肩侧的缠结物在远处也看得见。三幅阶段图用水面遮住躯干的比例和张开的前掌区分水位。详细观察笔记见[美术复核](CharacterReview.md)。

**建模取舍**　眼膜用投射到颊面的不对称曲面收进眼眶，眉脊断成几段，眼窝周围长出细疣。上唇和下颌一起展宽，在吻端下压，头顶经肩峰向残鼎过渡。侧腹褶皱从肘后错开，上层向颈根分岔，腹侧向下垂。四截鼎足向外撇，残口接着原来的内外壁长出。两侧的锈蚀与断棱错位，根瘤从裂口垂进褶皱。具体眼膜颜色、十二根须的分布、细齿和破损形状由本作设计。皮肤和铜器共用绑定空间的颗粒场，温褐色斑驳、湿皮暗沟和铜绿在变形时随表面运动。三道水纹、圆口和悬环沿用现有落印提示。

**实机装配**　1.39 至 1.47 默认载入 `SK_Chenyuan`。使用专属骨架、三种材质和原有的 25 骨骼游姿。高水潜低，中水伸掌，低水收尾伏地。模型没有物理资产，关闭网格碰撞，沿用水宫逻辑判定。听水潭继续用 `M_TarnWater`。UE 首级共 324,640 个三角面，皮肤 301,754，铜器 22,360，印纹 526。源文件 165,784 个顶点，其中 55,210 个为双权重。

**离地与遮挡**　正式源模型与 FBX 在开颌、伸掌和回划时，逐顶点最大偏差 0.0000512 厘米。张口时下颌距地 6.17 厘米，17 档收颌中须尖最低距地 10.34 厘米。断足最高点 204.26 厘米，与悬环下缘相隔 19.64 厘米。用 1.21 的 275 个印纹顶点和 526 个三角形中心对齐两版。俯视原有的 523 个可见点全部保留。再把 NewtFlood 与 NewtHunt 的相机位置换算到模型局部空间，扣除潜深和初始朝向。由高水和中水镜头各投 526 条射线，蚀鼎版的 498 和 508 个可见点也都保留。此项只比较模型遮挡，水波、光照和提示叠加需看实机图。

**复验**　在工程根目录运行。第一行命令指定 Blender，后两行在 `Saved/Chenyuan` 生成草稿和 FBX，再用正式源文件复核。保留手工编辑时先从正式源文件导出。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --chenyuan
"$B" -b --factory-startup --python-exit-code 1 -P Tools/abyss_check.py -- --chenyuan
```

UE 回读沿用下方 1.13 命令，加 `-JinCiChenyuan -JinCiOldHanguang`。缺少这套资产时，保留原件并在开发副本中另加 `-JinCiMireApply` 创建。开发版用 `-JinCiOldHanguang -JinCiPortraits -JinCiAbyssStudy` 复拍九张，加 `-JinCiOldDeep` 在相同石岸和水面下切回蚀鼎。用 `bash Tools/chenyuan_reel.sh` 录制和解码 360 帧动作。另见[帧耗记录](Performance.md)。

## 1.31 听水潭 · 石岸水影

[Blender 源场景](JinCi_Tarn.blend) · [UE 模型和材质](../Content/Tarn) · [台阶](../Tools/tarn_steps.py) · [柱础](../Tools/tarn_pier.py) · [水面](../Tools/tarn_water.py) · [运行时装配](../Source/JinCi/WaterPalace.cpp)

**取材**　[《人民日报海外版》对晋祠博物馆的采访](https://paper.people.com.cn/rmrbhwb/html/2024-10/08/content_26083990.htm)记述鱼沼为方形，沼中有 34 根约 0.3 米见方的小八角石柱。本作取其柱身比例和石木承托关系。地下水宫是虚构场景。高台下四根八角小柱支起横梁，沿壁二十根大柱承接朱漆木构。莲瓣、蕨叶、金边踏步、十六扇格窗与轮机位置均按关卡视线设计。

**装配**　Blender 里保留三个独立原件，Listening pool 集合是沿墙排列的链接副本。UE 按下表装配。金边由踏步模型提供。旧场景中 51 个支撑盒隐藏并关闭投影，保留原本的碰撞查询。三组新模型不增加碰撞。检查脚本从上方量取台面和踏步高度，核对 31 个位置，其中两处最低踏步与池底齐平。源模型与 FBX 的高度偏差均小于 0.001 厘米。

| UE 模型 | 单件三角面 | 数量 | 材质 |
| --- | ---: | ---: | --- |
| SM_TarnSteps | 56,860 | 1 | 石材、铜饰、漆木 |
| SM_TarnPier | 6,458 | 20 | 石材、漆木、苔叶 |
| SM_TarnLight | 2,340 | 16 | 漆木、石材、窗光 |

**退水**　以池底为零，高水位 240 厘米，中水位 110 厘米，排尽时水面降到池底以下 30 厘米。池底和模型共用五个动态材质实例。仅在高度变化时更新 Waterline。近水处压暗底色，收窄高光。两道浅色旧水痕在水面离开后出现，退尽后停掉水光。根据反射方向与四壁交点取柱列和窗格颜色，另以六处灯位估算碎光。近岸按深度渐隐。这种近似不会反映动态角色或完整遮挡关系。

**复现**　在工程根目录执行。首行写入 Saved 下的草稿和三份 FBX。检查脚本优先读取正式源文件。UE 命令默认只读。仅在缺少新资产的开发副本中加 `-JinCiTarnApply` 生成缺件。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/tarn.py -- --draft
"$B" -b --factory-startup --python-exit-code 1 -P Tools/tarn_check.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -run=pythonscript \
  -script="$PWD/Tools/tarn_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/tarn_study.sh old
bash Tools/tarn_study.sh new
bash Tools/tarn_reel.sh
```

两次取景各生成五张 1600 × 1000 实机画面，保存在本机 `Saved/ArtReview/1.31/before` 和 `Saved/ArtReview/1.31`。用 `-JinCiOldTarn` 对照 1.30 场景，用 `-JinCiOldDeep` 复拍 1.31 场景。两者都保留蚀鼎模型与游姿。详见[同机位复核](CharacterReview.md)和[性能记录](Performance.md)。

## 1.30 溺泉守 · 蚀鼎

[Blender 蒙皮源文件](JinCi_Deep.blend) · [UE 资产](../Content/Deep) · [吻端与下颌](../Tools/deep_face.py) · [体侧](../Tools/deep_body.py) · [残鼎](../Tools/deep_relic.py) · [湿皮与铜锈](../Tools/deep_materials.py)

**对照图板**　2026 年 12 月 15 日再次打开 [JinCi FigJam](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23 区。海报里的背部高起，湿黑的颈背向宽吻连续倾斜。小眼窝深陷，细须垂到水面。倾斜的青铜断足、回纹和缠绕物与肩部连成一片。三档水位配图里的俯视鼎口呈圆形。项目保留方形铸壁上的圆口，以三道水纹和悬环标明落印位置。

**本作细化**　压低眉额，扩宽上下唇。用表面投射把残留眼膜嵌入颊侧，须根由上唇长出，两侧各六根，须尾下垂并向外弯。口角齿尖有长短差。两半鼎壁下沉错位，背上长出须根、锈片和腐败藻束。腹侧皮褶在前后肢之间交错起伏。细孔和斑驳颜色在绑定坐标采样，随蒙皮运动。用表面梯度打散模拟的洞顶亮带，这部分高光没有捕获实际屋顶。吻须每侧共用一根骨骼，藻束跟随蒙皮，尚无独立流体模拟。

**水位与姿态**　在 [NewtMotion.h](../Source/JinCi/NewtMotion.h) 单独计算显示高度。满水 240 厘米时平游下潜 38 厘米，开口预警时从该位置抬升最多 17 厘米。随水位平滑减弱，到 110 厘米完全消失。低水四足承重、受击判定和高台落印窗口保持原逻辑。旧模型仍走原高度。在 30、60、120、144 Hz 下用水声触发预警，跟踪上浮、波纹命中和两次排水。实机短片首镜为高水巡游，张口预警在退水后展示。高水预警上浮量来自离线动作测试。

**蒙皮复核**　160,240 个顶点，55,383 个双权重点，25 根骨骼。蒙皮、铜器、印纹各 293,062、20,520、526 个三角面。开颌、伸掌、回划中，源和 FBX 最大逐顶点差为 0.0000512 厘米。开颌时下颌最低离地 6.17 厘米。17 档收颌测试中，须尖最低离地 10.87 厘米。断足最高点 206.42 厘米，距悬环下边 17.48 厘米。背印 275 个顶点坐标与旧版相同。以 1.21 的 526 个印面三角形中心为采样点，旧版能看见的 523 个点全部保留。FBX 会改变四边形的剖分，对比时固定原印面三角形，只更换周围的遮挡几何。

在工程根目录用 Blender 5.2.2 复验。草稿放在 `Saved/Deep`，检查脚本读取已发布的源和导出的 FBX，并使用 `Art/JinCi_Abyss.blend` 作为印纹基准。

```bash
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --deep
"$BLENDER" -b --factory-startup --python-exit-code 1 -P Tools/abyss_check.py -- --deep
```

**UE 回读与复拍**　下方 1.13 的 UE 回读命令加 `-JinCiDeep` 检查新模型。需要在缺少该套资产的开发副本中创建时另加 `-JinCiMireApply`，保留 `/Game/Abyss` 的潭水和池底。开发版使用 `-JinCiOldTarn -JinCiPortraits -JinCiAbyssStudy` 在 1.30 场景单拍九张。加 `-JinCiOldAbyss` 复拍 1.29 的巨鲵和游姿。`bash Tools/deep_reel.sh` 录制四段镜头并逐帧解码验证，文件在 `Saved/ArtReview/JinCi-Deep-1.30.mp4`。详见[美术验收](CharacterReview.md)和[性能记录](Performance.md)。

## 1.21 溺泉守 · 盲渊巨鲵

[可编辑模型](JinCi_Abyss.blend)　·　[UE 资产](../Content/Abyss)　·　[面部](../Tools/abyss_face.py)　·　[肩背](../Tools/abyss_body.py)　·　[四肢](../Tools/abyss_limbs.py)　·　[残鼎](../Tools/abyss_relic.py)　·　[材质](../Tools/abyss_materials.py)

**从原画到游玩镜头**　重新对照 [JinCi 原板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1)第 23 区的大幅海报、三段水位配图和第 24 区设定。侧面最显眼的一条线从低伏的吻端经湿黑横褶连续升至背鼎。眼窝内的皮膜闭合，细齿从唇间露出，口须疏落在两侧。粗壮前肢向外撑，藻串贴着肩背垂下。方鼎朝上的残足高低不同，侧壁的回纹被裂口截断。

**游戏取舍**　阶段图俯视时器口呈圆形，保留海报的方身，用缺口铜箍围住圆口。四对须、具体褶皱、前四后五趾、趾蹼短甲、青色三道水纹和悬环都由本作细化。断足最高处 201.464 厘米。提示环中心从 186 升到 225 厘米，扣除环管半径后净距约 22.43 厘米。只抬高提示，不移动落印判定。背鼎和内印随根骨运动，沿用 25 根骨骼，模型不参与碰撞。

**表面和水位**　先看 240 厘米高水露出的鼎足，再看 110 厘米中水的掌趾，最后看退水后四足承重。第一轮冷色侧光在眼窝和趾间丢失细节，复拍时按表面朝向补了柔光。皮肤和铜锈在绑定坐标取样。两层法线叠加出短波，深度渐隐区分浅水与池心。屋顶亮带、波面高光和近水反光用材质模拟。错缝湿石和偏冷照明只在第三层生效。见[布光](Daylight.md)和[帧耗记录](Performance.md)。

**模型复验**　源模型 157,957 个顶点中 56,413 个受两根骨骼影响，三槽依次为皮肤 293,392、铜器 15,240、印纹 526 个三角面，UE 首级网格合计 309,158。用[检查脚本](../Tools/abyss_check.py)比较源文件和 FBX 的骨架、权重、顶点色、UV 与三组姿态。最大顶点偏差约 0.00005 厘米。开颌测试下颌最低点距池底 6.17 厘米。这是 Blender 的姿态检查，游戏内划水与收颌另看实拍。

在工程根目录生成独立草稿并核对。已有正式源文件时优先与它比较，生成器会保留已有正式文件。下方 1.13 的 UE 回读命令加 `-JinCiAbyss` 即检查本版。仅在缺少对应资产的开发副本中另加 `-JinCiMireApply` 创建，随后移除创建参数，独立启动复核。

```bash
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --abyss
"$BLENDER" -b --factory-startup --python-exit-code 1 -P Tools/abyss_check.py
```

**复拍**　精细地图的开发版使用 `-JinCiPortraits -JinCiAbyssStudy -JinCiOldAbyss` 单拍九张。用 `bash Tools/abyss_reel.sh` 录制高水巡游、中水追声、第二次排水与伏地预警四段，动作与水面随游戏更新，路径与时刻预设。用 `-JinCiOldMire` 可切回 1.20 的巨鲵、照明、悬环、池底和水面。两版资产分目录保存。

## 1.13 盲渊巨鲵 · 溺泉守

[可编辑模型](JinCi_Mire.blend)　·　[UE 资产](../Content/Mire)　·　[头部](../Tools/mire_face.py)　·　[四肢](../Tools/mire_limbs.py)　·　[残鼎与骨架](../Tools/mire_rig.py)

对照 [JinCi 图板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23 区的巨鲵海报及三段水位配图。主图里的头部宽扁，眼睛退化，口须下垂，黑褐色的湿皮裹着背部的青铜残鼎。配图从高处看，器口呈圆弧。游戏模型保留方形器身，在上缘叠一圈缺口铜箍，四根断足的高度各不相同。沿器身下缘布置湿润的筋络与铜绿，避免鼎像放在平背上的独立道具。铜器中央三道水纹、悬空的落印提示与前四后五的趾数是游戏演绎。

**蒙皮**　Blender 源网格有 156,248 个顶点，54,949 个有多重权重。UE 首级网格共 306,096 个三角面。25 根骨骼中，16 根控制四肢，每肢从上臂到趾端分四段。余下 9 根控制根部、胸腔、头、下颌、两组口须和三段尾部。趾端成组活动。原三件静态网格保留在 `/Game/Atelier`。运行时只显示当层的网格，移动、施印与碰撞继续使用原规则。

**游动与落地**　[关节驱动](../Source/JinCi/MireVisual.cpp)每帧从绑定姿势计算旋转，尾部每一节比上一节晚 0.137 秒。高水巡游时对角肢配对，中水追声时增大回划幅度。水位下降到 58 厘米时四肢回到伏地姿势。蓄力时抬头、张开下颌，预警结束前收口。[划水曲线](../Source/JinCi/NewtStroke.h)和[离线探针](../Prep/UE59/test_newtstroke.cpp)覆盖不同帧率、两次排水与前后脚趾端运动。探针检查关节和几何采样点，最终蒙皮还需看实机画面。

**皮肤与水线**　皮肤和铜器在蒙皮前的局部位置上采样三维斑纹，使手肘弯曲时色斑留在皮肤上。初次采图遇到着色器编译进程退出，旧采图已剔除。最终重拍检查了皮肤的高光和铜锈。B3 独用 `M_MireWater`，以两层法线、视向高光和深度渐隐表现波面。浅处能看到前掌，水深时压暗池底。高光是材质模拟。

### 复验与重建

在工程根目录运行。下方指令只读核对已导入的网格、骨架、材质和碰撞。有 `Saved/Mire/rig.json` 时另核对骨骼层级和绑定位置，允许偏差小于 0.025 厘米。成功时输出 `JC_MIRE_VERIFY`。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum \
  -run=pythonscript -script="$PWD/Tools/mire_import.py" -unattended -nullrhi -nosound \
  -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

若要从参数重新生成副本，可运行下列命令。输出在 `Saved/Mire/`，包括 `draft.blend`、`SK_Mire.fbx` 和 `rig.json`。保留人工修改时请从源文件单独导出。`--publish` 仅用于首次创建可编辑模型，已存在时会中止。仅在需要补齐缺失资产的开发副本中，给上面的指令加 `-JinCiMireApply`，再移除该参数，另起进程复验。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --mire
```

**动作复拍**　先编译开发版，在有 Xcode 的 Mac 上运行 `bash Tools/mire_reel.sh`。若已有影片，可在命令后指定新的 MP4 文件名。每段预热 24 帧，再拍 90 帧，依次展示高水、中水、第二次排水和干池预警。使用测试场景中的固定相机和预设运动路径，逐帧调用实际模型与水位更新。静音影片为 1280 × 800、30 帧每秒，共 12 秒，导出后逐帧解码复验。实际路线和存档由 `test` 与 `sneak` 单独检查。

## 1.8 盲渊巨鲵精修版

[可编辑源文件](JinCi_NewtDetail.blend)与[生成脚本](../Tools/newt_detail.py)独立保存。造型参考 [JinCi 图板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23、24 区的怪物海报。躯干以深褐斑纹、湿亮疣粒和横向皮褶表现伏在水底的巨鲵。头部有闭合的眼睑、鼻孔内缘、口角和垂须。四足带有弯曲的趾蹼，前四趾、后五趾，随躯干整体运动。

倒扣的残破方鼎深嵌于脊背。四只中空鼎足向上支出，倾角各异，破口与凸棱使侧影高低错落。鼎壁铸有成对的云雷回纹，深灰铜面散布青绿锈斑。鼎口周围的褐色沉积物与分枝筋络包住器壁，两侧垂下长短不同的残链。鼎、筋络与链条并入主体网格。鼎面中央留出一块菱形落印区，三道水纹约在局部 Z=132 厘米。高台俯视时以水纹辨认落点，最高的残足约在 Z=168.52 厘米。

### 三件装配

以下为 Blender 5.2.2 生成的静止尺寸，单位为厘米，坐标采用 UE 局部空间。三件合计 208,244 个三角面，装配后约 494.59 × 291.06 × 168.52。下文八件旧表保留原版数据，其中的 `SM_Newt` 与精修版分开使用。

| 网格 | X × Y × Z | 三角面 | 最低 Z | 材质槽 |
| --- | --- | ---: | ---: | --- |
| SM_NewtDetail | 395.59 × 291.06 × 168.52 | 165,110 | 0.00 | Lacquer、Carving、Bronze、Inlay、Radiance |
| SM_NewtJaw | 135.57 × 149.15 × 38.26 | 22,468 | 6.95 | Lacquer |
| SM_NewtTail | 160.00 × 72.65 × 77.03 | 20,666 | 3.58 | Lacquer |

UE 5.9 经典 FBX 导入器处理退化三角形后，主体、下颌和尾部分别为 165,058、22,467 和 20,666 面，合计 208,191 面。运行时使用[局部姿态计算](../Source/JinCi/NewtMotion.h)。落印提示环高 186 厘米。最大张颌角 5°，尾摆上限为干池 1.65°、游动 8.9°。预警最后 0.23 秒逐渐收颌，恢复期最后 1.8 秒加深呼吸。四种帧率的水位过渡、预警和恢复测试见[水宫离线测试](../Prep/UE59/test_undercurrent.cpp)。

三个原点同为 `(0, 0, 0)`，鼻尖朝 +X，足底贴 Z=0。装配时保持相同初始变换与统一缩放，保留颌和尾相对躯干的偏移。源文件的 `Hinge_UE_cm` 自定义属性及清单中的 `hinge` 记录局部铰点。给定铰点 H、局部旋转 R 和静止顶点 P，旋转后的顶点为 `H + R(P − H)`。直接旋转网格时可将相对平移设为 `H − R(H)`。

- 下颌绕 `(135, 0, 40)` 转动。UE 中负 Pitch 张口，建议常态在 0 至 −5° 之间变化。Blender 抽查对应的 0、−3、−5、−7、−9° 五个姿态。−5° 时离地约 6.23 厘米，−9° 时仍有 3.05 厘米。
- 尾部绕 `(−115, 0, 40)` 左右摆动。抽查 Yaw 为 0、±5°、±10° 的姿态，最低点均离地约 3.58 厘米。上述两组姿态均检查了关节处的网格重叠，基准为等比例原尺寸和平整池底。

### 材质和复现

FBX 保留 `Col` 线性顶点色与 `River` UV。三件的 Lacquer 槽统一绑定 `M_NewtSkin`，在静态网格自身的局部坐标上叠加斑纹、细孔和湿润高光。Bronze 槽绑定 `M_ChasedBronze`。Carving 与 Inlay 沿用原有 Ritual 材质，Radiance 沿用水宫发光材质。Blender 预览展示基础配色与造型，实际高光和发光以 UE 为准。

在工程根目录运行以下命令。脚本从几何参数重新构建，手工修改过的源文件需要另行保存并单件导出。命令生成 `Saved/Atelier/SM_NewtDetail.fbx`、`SM_NewtJaw.fbx`、`SM_NewtTail.fbx`。清单及四张预览保存在 `Saved/Atelier/newt/`。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --preview
```

`Newt.png` 查看整体与足底，`Face.png` 查看闭口细节，`Jaw.png` 和 `Open.png` 查看张口与摆尾。追加 `--quick` 可仅更新低采样预览。首次创建独立源文件时追加 `--publish`，脚本会保护已存在的同名 .blend。精修版 UE 导入和验收步骤见[角色近景复核](CharacterReview.md)。

## 原版八件的尺寸与约定

UE 单位为厘米。下表八件原始网格的原点都在包围盒底部中心，前向为本地 +X。门洞沿 Y 轴展开，净宽 460，高 420。水轮面朝 +X，轴心在本地 Z 126。下表按源网格各一份计算，总计 240,438 个三角面，未计关卡重复放置。

| 静态网格 | X × Y × Z | 三角面 | 识别特征 |
| --- | --- | ---: | --- |
| SM_Newt | 480.9 × 290.1 × 140.1 | 53,478 | 盲渊巨鲵，背印在原点上方 |
| SM_Shade | 74.5 × 97.9 × 169.8 | 12,606 | 盲影，蒙眼与水纹垂带 |
| SM_Chime | 118.5 × 114.4 × 184.7 | 19,326 | 背钟水鬼，朱笠与暖光 |
| SM_Pump | 118.2 × 191.3 × 221.7 | 43,676 | 双轮缘、十六叶斗、铜印轴心 |
| SM_Cup | 93.2 × 93.2 × 73.0 | 11,064 | 铜鎏金量杯，莲瓣边缘 |
| SM_Arch | 190.1 × 620.0 × 516.0 | 61,856 | 双面石门，深度包括两面挑灯 |
| SM_Lamp | 82.8 × 82.8 × 170.0 | 11,668 | 石灯与四角翘檐 |
| SM_Stele | 51.3 × 370.0 × 420.0 | 26,764 | 线刻云山与水纹浮雕 |

每个对象单独导出 FBX，使用线性顶点色。复用 Pilgrim 下的 Silk、Lacquer、Bronze、Carving、Stone、Inlay，新增 M_Grotto_Radiance 用于灯芯、钟缝和细小发光标志。网格没有自动凸包碰撞，门洞通行与交互判断交给关卡逻辑。当前为整件静态网格，异象的姿态、游动和转向可通过运行时对象变换表现。原始 SM_Pump 保留为合体参考，运转时使用下文拆出的两件。量杯的装饰水面固定，量水数值看交互界面。

## 从原版源文件复现

在工程根目录运行下列命令。预览会写入 Saved/Grotto，生成八个 FBX、parts.json、组合预览 Grotto.png 与巨鲵特写 Newt.png。仅首次生成新源文件时才加 `--publish`，脚本保护已存在的 .blend。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/grotto.py -- --preview
```

若已有 Content/Grotto，直接使用下列只读检查。若在空目标初始化，先准备好原有 Content/Pilgrim 和已编译的项目模块。将最后一行的 `-JinCiCheckGrotto` 改成 `-JinCiImportGrotto` 进行一次导入，然后用原命令重新加载验证。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -ModelContextProtocolPort=8625 \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/grotto_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -JinCiCheckGrotto
```

2026 年 12 月 14 日在 Blender 5.2.2 输出了两张预览。重新打开 .blend 后核对了 8 件模型的尺寸、三角面数、材质槽、顶点色和 UV。UE 5.9.0 独立导入后由另一进程回读。日志给出 JC_GROTTO_IMPORTED 和 JC_GROTTO_READBACK。两次都核对了 8 个网格、7 个材质引用、底部轴心和包围盒。回读还核对了 LOD0 的材质分区数量。

## 可运转的排水轮

[独立源文件](JinCi_Pump.blend)从原始 SM_Pump 拆出两件，保留线性顶点色、UV 与原材质。每台机器使用一套分件。原始合体留在资源目录，不在同一位置叠放。

| 网格 | 局部原点 | 三角面 | 用途 |
| --- | --- | ---: | --- |
| SM_Mount | (0, 0, 0) | 11,612 | 石基、支架、贯通轴与固定印记 |
| SM_Rotor | (0, 0, 126) | 32,064 | 双轮缘、叶斗、轮辐与铆钉。绕本地 X 旋转 |

以机身底面中心作基准，两者保持同一缩放和初始朝向。轮体枢轴沿机身局部 Z 轴抬高 126 厘米。若使用 1.16 倍统一缩放，世界空间抬升为 146.16 厘米。沿 X 轴的自转对应 UE 的 Roll。Blender 重新打开分件源文件后每隔 10° 旋转采样一圈。源尺寸下轮缘半径约 95.68 厘米，底座上表面高 29 厘米，最小间隙约 1.32 厘米。

用 [拆分脚本](../Tools/grotto_pump.py)从原始 .blend 重新生成 FBX 和材质清单。脚本按互相独立的几何岛划分旋转件与固定件，核对旋转半径和拆分前后的三角面总数。首次独立生成 .blend 时可追加 `--publish`。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/grotto_pump.py
```

先确保原始 SM_Pump 已存在。在上节 UE 命令中将脚本名改为 [grotto_pump_import.py](../Tools/grotto_pump_import.py)。导入开关只允许新增两个指定网格，目标已存在时会提前退出。核验开关检查两件的尺寸、原点与材质绑定。独立导入与复读均通过，日志分别为 JC_PUMP_IMPORTED 和 JC_PUMP_READBACK。
