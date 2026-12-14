# 行泉使沈汀 · 骨骼与动作

当前男主的可编辑源为 [JinCi_ShenTingLan.blend](JinCi_ShenTingLan.blend)，游戏加载 [SK_ShenTingLan](../Content/Lan/SK_ShenTingLan.uasset)。开发版启动加 `-JinCiOldYun` 可切回 1.20 至 1.22 的[云冠版](JinCi_ShenTingYun.blend)与[对应 UE 网格](../Content/Yun/SK_ShenTingYun.uasset)。保留 1.17 至 1.19 的[莲冠版](JinCi_ShenTingJade.blend)与[对应 UE 网格](../Content/Jade/SK_ShenTingJade.uasset)。1.14 至 1.16 的[表情版男主](JinCi_ShenTingHeron.blend)与[对应 UE 网格](../Content/Heron/SK_ShenTingHeron.uasset)仍在原处。保留 1.11 至 1.13 的[男主模型](JinCi_ShenTing.blend)与[对应 UE 网格](../Content/Willow/SK_ShenTingWillow.uasset)。1.8 至 1.10 的[男主模型](JinCi_ShenTingHero.blend)和[对应 UE 网格](../Content/Atelier/SK_ShenTingHero.uasset)保留在原处。打开 Blender，选中 Armature，在动作编辑器里切换九条 `A_ST_*` 动作。角色仍由十四件模型按中立姿态合并为一张蒙皮网格。原版的[十四件模型](JinCi_Pilgrim.blend)、[蒙皮与动作](JinCi_PilgrimRig.blend)和 [UE 资源](../Content/PilgrimRig)均已保留。如需回到原版，应同时恢复该版本的角色驱动与网格 `SK_ShenTing`，继续使用 `SK_ShenTing_Skeleton` 与同一套动画。UE 接入和游戏内近景复核见[角色美术复核](CharacterReview.md)。

## 青年男主建模与实测

- **面部。** 从眉弓到鼻尖按高度逐段控制鼻梁前伸量和宽度。下颌从耳前向下巴收拢，颏下曲面向颈部回收。上眼睑压住部分虹膜，内眼角略低。眉头、眉尾和瞳孔各有不同的着色。眼睑、鼻翼、颧骨和唇下的肤色随曲面渐变。
- **发冠和发束。** 额前偏分，长短不一的发绺分别从眉尾掠过和贴近颊侧，露出耳廓。金线莲叶围绕水滴形青玉。马尾从冠后翻起，与朱巾分落背扣两侧。发束保持头骨和脊背之间的权重过渡，没有额外发骨。
- **肩颈与衣领。** 朱巾在锁骨旁用玉扣收拢，露出交领。云肩顺上臂垂落，金线下压一道青绿。飞鹭分绣在正面与背面。云肩上缘与脊背共同转动，衣袖下缘过渡到前臂。
- **手型。** 掌根收进护腕，手背用缀水纹的半掌皮护手，拇指与四指分开，关节和甲床分别造型。指尖与手掌共用手骨，施印时随整手转动。目前手指没有独立曲伸。

| Blender 网格 | 顶点 | 双骨骼影响顶点 | 三角面 | 骨骼 | 材质槽 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原版 SK_ShenTing | 48,666 | 12,231 | 91,924 | 21 | 4 |
| 1.8–1.10 SK_ShenTingHero | 118,899 | 33,380 | 228,654 | 21 | 4 |
| 1.11–1.13 SK_ShenTingWillow | 119,119 | 33,465 | 228,004 | 21 | 4 |
| 1.14–1.16 SK_ShenTingHeron | 128,516 | 33,869 | 246,046 | 21 | 4 |
| 1.17–1.19 SK_ShenTingJade | 146,187 | 40,154 | 279,952 | 21 | 4 |
| 1.20 SK_ShenTingYun | 145,719 | 38,000 | 279,144 | 21 | 4 |
| 1.23 SK_ShenTingLan | 155,790 | 38,476 | 298,486 | 21 | 4 |

用 Blender 5.2.2 在独立进程中重新导入男主 FBX，读回一张蒙皮网格、21 根骨骼、四个材质槽、顶点色和 UV。逐顶点检查权重总和与 1 的偏差小于 0.00001。Root 负责层级定位，其余 20 根骨骼直接驱动顶点。中立姿势的鞋底和束发最高点分别位于 Z = −90.00 和 94.887 厘米。原版与当前男主导出的 `bind.json` 逐字节一致，包含骨名、父骨和参考位置。

[复验脚本](../Tools/shenting_check.py)从源文件和重新导入的 FBX 各采样 9 条动作，每条 9 帧。Blender 会将腰骨推断为与根骨相连，验证时先检查骨位，再在内存中恢复源文件的非连接状态，以免过滤掉腰部位移。81 个姿态的逐顶点最大位置差为 0.0000335 厘米。另用 UE 独立进程加载已保存的网格和 9 条动画，每条取 11 帧，21 根骨骼共 2,079 个位置样本，与原骨架相差不到 0.000001 厘米。角色胶囊仍承担移动碰撞。蒙皮网格不参与碰撞，未做逐帧衣料自碰撞。

### 1.23 岚影

[脸部](../Tools/lan_face.py)沿眉弓转折抬高眉峰，眉头用短毛打散，眼尾随上睑收尖。鼻尖、鼻翼和人中分别控制宽度，唇峰压低，嘴角略有高差。第一版正脸在下颌两侧有突出的折角，第二版将下颌角向内收，拉长颏下到耳后的过渡。第三版把下眼睑接入颧面的位置向下移，减弱眼下亮弧。[肤色与高光](../Tools/lan_materials.py)把角膜亮点的范围限制在眼区，下唇背光面更粗糙，皮肤细纹随画面尺寸淡出。

[发型](../Tools/lan_hair.py)在额前和太阳穴补入长短不同的发绺，发根沿着偏分弧线交错。耳侧保留两束长鬓，短鬓靠近发际。青玉莲冠两侧用小玉扣接住横簪，马尾从冠后向外旋开，束尾在背扣旁分成几缕。马尾沿用头骨和脊柱之间的蒙皮权重。

[衣袍](../Tools/lan_mantle.py)缩窄胸腰，交领前缘下移，肩头与飞鹭纹同步贴向上臂。袖子在肘上收出斜褶。前后中片沿长度渐进加长，末端最多延伸 4.14 厘米，腿侧衣摆最多延伸 5.4 厘米。背面两道原本离开衣身的短绳改为沿衣片曲面走向的缝线，两端收进布面。

[表情复验](../Tools/shenting_check.py)时，按 0.002 厘米阈值统计，Blink 移动 14,204 个顶点，Resolve 移动 11,370 个顶点。首轮凝神闭眼时仍能看到少量虹膜。调整上睑弧度及合眼时虹膜、眼白和高光的后退量后，按两种神态各取九个闭眼权重。两眼的正面可见虹膜采样数均递减至零，之后保持遮挡。

另从双眼 4,224 个虹膜三角面的中心向外投射，检查正前方、水平左右各 35° 和 50°、俯仰各 22°。凝神权重取 0、0.08、0.5 和 1。所有全闭眼样本均被遮挡，四档睁眼样本在七个方向均有过半的虹膜面中心可见。这个检查针对眼睑与虹膜的相对位置，发丝遮挡另看实机。

九段动作各取九个姿态。用顶点对头骨或颈骨的权重之和超过 1% 的三角面，与左右上臂权重分别超过 1% 的三角面做相交检查。三角面的三个顶点均须达到阈值。两侧共 162 次检查均无交叠。此检查覆盖了云肩与上臂、头颈及马尾的相对位置，仍须另看手、披巾、蓑衣和袍摆。

### 1.20 云冠、眉眼与飞鹭云肩

[面部](../Tools/yun_face.py)分开控制脸部前缘和颅后深度，颧面与颊侧的亮暗过渡拉长，鼻尖稍向内收，颏下向耳后提起。上唇沿唇峰起伏，口角有轻微高差。每侧 80 根眉毛从眉心向外铺开。上睑掩住虹膜上缘，冷色反光下方露出一小圈褐色。按 0.002 厘米位移阈值，Blink 影响 13,876 个顶点，Resolve 影响 11,024 个顶点。耳轮背后增加连续曲面，斜侧看远侧耳朵时可见。

回读 Yun 的 FBX 时，[复验脚本](../Tools/shenting_check.py)对左右眼各取 35 × 53 个正面采样点，沿视线求第一个命中的三角面。每只眼在自然与凝神两种状态下各取 9 个等距的 Blink 权重。合眼过程中可见虹膜的采样点逐步减少，自然状态到最后一级降到零。凝神的眼裂较窄，权重 0.75 时已降到零，之后保持遮挡。此项只测中央区域的几何遮挡，眼角、睫毛、反光及斜侧面仍看实机。

[额发和马尾](../Tools/yun_hair.py)沿不对称的发际生长。额发束从冠前分开，一股再斜掠过分缝。簪下的金线回卷，末端收一粒玉珠。发尾往朱巾方向偏，再折回背扣旁。发尾仍可能遮住背扣外缘，未增加独立发骨。

[衣袍](../Tools/yun_mantle.py)的外襟向下收，露出一道浅色内领。将原先叠放的甲片换成带飞鹭绣纹的云肩，再让肩头、袖子和绣线沿同一曲面一起收窄。这个处理保留了原来的肘部与袖口。四个[材质](../Tools/yun_materials.py)单独保存于 `/Game/Yun`。皮肤、眼角和唇色用头部缩放前的坐标定位，发丝反光顺头部弧度偏转。织锦与金饰保留原有纹理算法。

### 1.17 面容、发冠与袍服

[脸部曲面](../Tools/jade_face.py)将眼窝压入颧面，在上眼睑与眉弓之间留出转折。每侧铺设 74 根短眉毛，眉头略疏，眉尾顺着眼角挑起。鼻翼下的弧线、人中和唇峰分别控制。头、发、冠和两套形态键共同调整，头部宽度收至旧版约 94.4%，前后径收至 95.6%，颈根渐变回原比例。形态键仍名为 `Blink` 和 `Resolve`。按 0.002 厘米位移阈值，回读时分别影响 13,604 和 10,578 个顶点。

[偏分束发](../Tools/jade_hair.py)从两鬓向冠底梳拢，鬓发露出耳廓。镂空横簪穿过青玉莲冠，散开的发梢压在披巾外侧。[两层交领](../Tools/jade_mantle.py)沿胸前弧面交叠。内襟从后颈绕到胸前，外袍的柳纹伸到腰带下沿。前后袍片加长 4 厘米，两侧裙片加长 3.5 厘米。衣襟随躯干转动，侧片随腿运动。[四种材质](../Tools/jade_materials.py)使用中立姿势坐标、顶点色或织物 UV，分开处理眼下暖色、发丝反光、织物和金属。早期版本的材质不变。

### 1.14 面部与神态

[面部模型](../Tools/heron_face.py)按眉弓、鼻梁、颧面、口角与颏下分别控制曲率。下颌向耳侧抬起，颈部收窄。眼角略上挑，深褐虹膜外圈偏冷，睫毛和上眼睑贴在同一条弧线上。替换了[发际、鬓丝和玉冠](../Tools/heron_hair.py)以及[交领与水纹肩甲](../Tools/heron_mantle.py)。中立位的肩甲外缘总宽约从 65.6 厘米收至 61.1 厘米，便于看清领口。

在 Blender 中选中 `SK_ShenTingHeron`，切到网格数据的形态键。`Blink` 控制两侧上下眼睑与睫毛，`Resolve` 控制两侧眉头、眉弓和眼睑的紧张程度。两者都在基础网格上按相同拓扑重塑，没有替换头部。回读时位移超过 0.002 厘米的顶点分别为 11,710 和 8,714 个，均局限在眼眉。检查中间过渡时，让眼白比虹膜更快向内退去，避免眼睛将睁未睁时先露出白色空隙。

[表情时钟](../Source/JinCi/HeronExpression.h)在动作更新时推进。眨眼约 64 毫秒合拢、41 毫秒停留、145 毫秒睁开。间隔按 2.62 至 5.07 秒的序列变化，手势期间推迟下一次眨眼。施印和回响先收眉，受击迅速闭眼，饮泉半阖。暂停不推进计时。两种形态由 [UE 角色驱动](../Source/JinCi/PilgrimVisual.cpp)根据网格中名称查找实际顺序。[离线检查](../Prep/UE59/test_heron.cpp)覆盖四种更新频率、暂停和各动作的表情起落。视线方向仍随头部，没有独立的眼球追踪。

## 网格与绑定

- 角色面朝 +X，1 个场景单位等于 1 厘米。Blender 以 +Y 为左，进入 UE 时翻转 Y。角色胶囊中心为原点，鞋底高度 −90 厘米。
- 21 根骨骼包括根、腰、胸、背、颈、头、三节飘带，以及左右两组上臂、前臂、手、大腿、小腿和足。头、铜饰、腰扣等硬质区域保持形状。袖口、膝弯、衣襟、靴筒与飘带沿关节过渡。
- 男主 FBX 按 `Silk`、`Bronze`、`Lacquer`、`Skin` 导出四个材质槽。绑定材质时按槽名匹配，保留服饰顶点色和布纹 UV。
- 动作以 60 Hz 采样，UE 中由[角色动作组件](../Source/JinCi/PilgrimVisual.cpp)按游戏时钟混合。大位移由角色移动组件负责。动画中根位置固定，缓行和跑动共享摆腿相位。起跳和长风场使用同一条腾空动作，风场中保持收腿姿态。

| 动作 | 动画名 | 关键约束 |
| --- | --- | --- |
| 待机 | A_ST_Idle | 3 秒循环，肩背和巾尾随呼吸起伏 |
| 缓行、跑动 | A_ST_Walk、A_ST_Run | 每周期 168、258 厘米。用腿长与支撑、摆动两段足迹计算膝角 |
| 起跳 | A_ST_Jump | 非对称收腿、展臂，落地转回当前步态 |
| 闪避 | A_ST_Dodge | 降重心并侧倾，游戏位移由角色胶囊判定 |
| 施印、回响 | A_ST_Seal、A_ST_Echo | 右手前伸，左手迎波。施印约在动作三分之一处到达最大伸展 |
| 负伤、饮泉 | A_ST_Hurt、A_ST_Drink | 受击时躯干后仰，饮泉抬手。回复与次数消耗取决于游戏逻辑 |

1.8 复用原骨架和动作，每条动画等距抽查 11 个时刻。比较两张网格上 21 根骨骼共 2,079 个世界位置，最大偏差为 0.000000 厘米。该检查覆盖骨骼位置，衣料和头发仍需目视检查。

原版 UE 动作导入校验覆盖 21 个参考骨位和 9 段动画共 1,806 个关节位置样本。导入后与 Blender 世界坐标相比，最大偏差小于 0.01 厘米。

## 运行时动作修正

1. **步幅与支撑脚。** 逐帧测量胶囊的水平位移。缓行、过渡和跑动在稳定速度 240、420、600 厘米/秒时，每个完整步态周期分别前进 168、213、258 厘米。右脚在周期起点接地，左脚晚半个周期。缓行和跑动支撑期分别取自导出脚本的 49% 和 29.5%。支撑时保留脚的世界位置，横向修正最多 5 厘米。闪避、腾空、跨场景传送时释放足部约束。
2. **地面贴合。** 先扣除导入时的足骨参考旋转，沿靴子的实际朝向探测。鞋底在踝下 10 厘米，脚跟探点在踝后 4.7 厘米，前掌探点在踝前 15.3 厘米。支撑权重大于 0.25 时同时检查两端，低摆时只探随动作翘起的前掌，完全离开地面的高摆脚跳过探测。双脚着地时合计每帧最多四次短射线。大腿长 43 厘米，小腿长 38 厘米，膝盖沿原动作的弯曲方向求解。靴底向上最多修正 32 厘米。支撑权重从 0.52 过渡到 0.95 时，向下限幅从 19 厘米逐渐增加到 28 厘米，实际下探量仍乘以支撑权重。
3. **跳跃与落地。** 下降时每帧做一次地面探测，按落速、重力与剩余高度估计触地时间，提前伸腿。落地后约 0.066 秒达到最大缓冲，约 0.295 秒恢复。短暂离地和低速小台阶会衰减缓冲。移动施印和回响时保留腿部步态，技能命中与回响窗口仍由战斗时钟判定。
4. **披巾与黑鳞蓑衣。** 根据速度、转向和落地冲量计算两级阻尼。先在躯干坐标中求偏转，再换算到 Scarf、Ribbon、Hem 的父骨空间。蓑衣肩扣跟随脊背，衣身与垂边分别延迟响应。

### 坡面与跨阶

每个命中点沿碰撞面的坡度推算踝部应有的高度。连续斜坡的两端通常会得到相同结果，融合两端坡度即可贴合。跨越台阶时，两个结果相差超过 1 厘米，或纵横任一方向的坡度差超过 0.1，就选择较高的有效踏面，避免把两级阶梯连成陡坡。只有一端落在实体上时沿用该端的支撑面。落脚时会剔除墙面、起点穿入几何体的命中，以及相对胶囊底部过低或过高的表面。

支撑权重大于 0.95 且连续两帧测得的踏面世界高度相差不到 2 厘米时，踝部先抵消胶囊升降，再对剩余误差进行阻尼修正。比较高度时使用限幅和加权前的探测结果。圣母殿末级高 24 厘米，胶囊底部再离地 2.15 厘米时，低侧脚仍可下探到原踏面。腾空或传送会清除此状态。

双脚分站两级台阶时，先根据腿长和踝部水平位置算出每条腿还能向下伸多远。骨盆只下沉到足以补偿两腿中较大的缺口，膝盖已有足够弯曲余量时无需下沉。通常下沉量连同落地缓冲最多 17 厘米。只有承重脚需要下探更深时才允许超过此值，最多 28 厘米，此时不再叠加落地缓冲。

窄到仅能托住足弓的石条可能落在两个探点之间。两端都没有有效支撑时，脚会渐退到原动作。高差超出腿部伸展范围的临边仍可能悬脚。当前仍使用分层衣片和程序化摆动，未做布料碰撞，急转时衣片可能穿插。指骨表情和独立泉囊道具动画尚未制作。

## 复查与重建

### 1.23 的源模型与实机复拍

从工程根目录执行以下命令。第一条 Blender 指令生成 `Saved/Lan/mesh/ShenTing.blend` 与新的 FBX，第二条对这份试作进行独立回读。已有正式源文件时保留 `--draft`，若要验证该源文件，可将第二条命令中的第一个路径换为 `Art/JinCi_ShenTingLan.blend`。给空目录首次发布使用 `--publish` 代替 `--draft`。手工修改的源文件应另存副本。脚本按参数重新生成模型。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --lan --draft
"$B" -b --factory-startup --python-exit-code 1 -P Tools/shenting_check.py -- \
    Saved/Lan/mesh/ShenTing.blend Saved/Lan/mesh/SK_ShenTingLan.fbx Saved/Rig/bind.json
```

本版使用 Blender 5.2.2。该版本为带形态键的蒙皮网格额外写入只含网格的绑定姿势。合并网格导出时仅保留包含完整骨架的那一份，此处理仅作用于本次导出。UE 日志需出现 `Valid bind pose`、`JC_HERON_IMPORT` 和 2,079 个骨位采样。导入参数见[角色美术复核](CharacterReview.md)。

在编译好的 Mac 开发版执行 `bash Tools/lan_reel.sh`，自动预热、录制、合成并解码验证 360 帧。默认文件位于 `Saved/ArtReview/JinCi-Lan-1.23.mp4`。复拍可传入其他 MP4 文件名。四段运镜各 3 秒，使用实际角色时钟和两次测试触发的手势，展示正常眨眼与动作表情。`portraits` 的三张固定表情图用于看造型极值。两种方法均不测量实际帧率。

若要复验云冠版，使用 `--yun`、`Saved/Yun/mesh/SK_ShenTingYun.fbx` 和 `Art/JinCi_ShenTingYun.blend`。回读 1.17 至 1.19 的源模型，使用 `--jade`、`Saved/Jade/mesh/SK_ShenTingJade.fbx` 和 `Art/JinCi_ShenTingJade.blend`。回读 1.14 至 1.16 的源模型，使用 `--heron`、`Saved/Heron/mesh/SK_ShenTingHeron.fbx` 和 `Art/JinCi_ShenTingHeron.blend`。开发版用 `-JinCiOldYun` 或 `-JinCiYunReel` 加载云冠版，其余情况默认使用岚影版。

### 1.11 至 1.13 的男主 Blender 源与 FBX

从工程根目录运行[精修脚本](../Tools/pilgrim_detail.py)。脚本用[共用造型函数](../Tools/pilgrim_shapes.py)组合[面部](../Tools/shenting_face.py)、[束发与发冠](../Tools/shenting_hair.py)、[朱巾和护肩](../Tools/shenting_mantle.py)、[手部](../Tools/shenting_hand.py)，并从 `Art/JinCi_PilgrimRig.blend` 复制九条动作。脚本依据建模参数重新生成几何，手工修改男主源文件后应单独保存编辑成果。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --preview
```

在 `Saved/Willow/mesh/` 查看 `Face.png`、`Portrait.png`、`Front.png`、`Rear.png`。同目录还包含分件、`parts.json`、`bind.json` 与合并后的 `SK_ShenTingWillow.fbx`。该 FBX 只含网格和骨架，动画保存在可编辑源文件中。若已生成下文的原版骨位清单，执行 `cmp Saved/Willow/mesh/bind.json Saved/Rig/bind.json` 即可比较两套绑定。

仅在尚无同名源的副本中使用 `--publish`，它生成 `Art/JinCi_ShenTing.blend` 并保留上述 FBX。已有同名源时脚本会退出。使用 `--draft` 可将试作另存到 `Saved/Willow/mesh/ShenTing.blend`。以下命令复验已发布的源和同一版本的 FBX。

```bash
"$B" -b --factory-startup --python-exit-code 1 -P Tools/shenting_check.py -- \
    Art/JinCi_ShenTing.blend Saved/Willow/mesh/SK_ShenTingWillow.fbx Saved/Rig/bind.json
```

### 离线动作测试

可从工程根目录运行[动作数学测试](../Prep/UE59/test_pilgrim_motion.cpp)。测试在 24、30、60、90、120、144 帧/秒下模拟双脚分站高低两级，分别取 14 和 24 厘米台阶，以及 0、2.15、2.4 厘米胶囊离地间隙。胶囊瞬时升降时逐帧检查两只靴底的最终高度误差小于 0.05 厘米，并核对骨长和骨盆下沉量。另覆盖单端支撑、纵横坡面、远处无效地面、三种稳定步速、腾空与着地、衣摆回稳和 1,025 组腿部伸展距离。实机复查可在山门浅渠缓行、北院斜坡转向，再到圣母殿分别沿低阶和末级上下行，中途停步并施印，观察前后脚高度。离线测试不含 UE 地面碰撞或最终画面。

```bash
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic \
  Prep/UE59/test_pilgrim_motion.cpp -o /tmp/jinci-pilgrim-animation-test
/tmp/jinci-pilgrim-animation-test
```

### 原版骨架与动作复查

从工程根目录执行下列命令会在 Saved/Rig 生成原版 FBX、骨位采样与预览，并通过独立 UE 命令行进程检查原版资产。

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
