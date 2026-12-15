# 行泉使沈汀 · 骨骼与动作

当前男主的可编辑源为 [JinCi_ShenTingYanqing.blend](JinCi_ShenTingYanqing.blend)，游戏加载 [SK_ShenTingYanqing](../Content/Yanqing/SK_ShenTingYanqing.uasset)。开发版加 `-JinCiOldZhaolin` 可切回 1.44 至 1.46 的[照临版](JinCi_ShenTingZhaolin.blend)与[对应 UE 网格](../Content/Zhaolin/SK_ShenTingZhaolin.uasset)。开发版加 `-JinCiOldQingheng` 可切回 1.41 至 1.43 的[清衡版](JinCi_ShenTingQingheng.blend)与[对应 UE 网格](../Content/Qingheng/SK_ShenTingQingheng.uasset)。开发版加 `-JinCiOldLingxiao` 可切回 1.38 至 1.40 的[凌霄版](JinCi_ShenTingLingxiao.blend)与[对应 UE 网格](../Content/Lingxiao/SK_ShenTingLingxiao.uasset)。开发版加 `-JinCiOldHuaijin` 可切回 1.35 至 1.37 的[怀瑾版](JinCi_ShenTingHuaijin.blend)与[对应 UE 网格](../Content/Huaijin/SK_ShenTingHuaijin.uasset)。开发版加 `-JinCiOldLangyu` 可切回 1.32 至 1.34 的[朗玉版](JinCi_ShenTingLangyu.blend)与[对应 UE 网格](../Content/Langyu/SK_ShenTingLangyu.uasset)。开发版加 `-JinCiOldJiyue` 可切回 1.29 至 1.31 的[霁月版](JinCi_ShenTingJiyue.blend)与[对应 UE 网格](../Content/Jiyue/SK_ShenTingJiyue.uasset)。开发版加 `-JinCiOldHeng` 可切回 1.26 至 1.28 的[佩珩源文件](JinCi_ShenTingHeng.blend)与[对应 UE 网格](../Content/Heng/SK_ShenTingHeng.uasset)。开发版启动加 `-JinCiOldLan` 可切回 1.23 至 1.25 的[岚影版](JinCi_ShenTingLan.blend)与[对应 UE 网格](../Content/Lan/SK_ShenTingLan.uasset)。加 `-JinCiOldYun` 可切回 1.20 至 1.22 的[云冠版](JinCi_ShenTingYun.blend)与[对应 UE 网格](../Content/Yun/SK_ShenTingYun.uasset)。保留 1.17 至 1.19 的[莲冠版](JinCi_ShenTingJade.blend)与[对应 UE 网格](../Content/Jade/SK_ShenTingJade.uasset)。1.14 至 1.16 的[表情版男主](JinCi_ShenTingHeron.blend)与[对应 UE 网格](../Content/Heron/SK_ShenTingHeron.uasset)仍在原处。保留 1.11 至 1.13 的[男主模型](JinCi_ShenTing.blend)与[对应 UE 网格](../Content/Willow/SK_ShenTingWillow.uasset)。1.8 至 1.10 的[男主模型](JinCi_ShenTingHero.blend)和[对应 UE 网格](../Content/Atelier/SK_ShenTingHero.uasset)保留在原处。打开 Blender，选中 Armature，在动作编辑器里切换九条 `A_ST_*` 动作。角色仍由十四件模型按中立姿态合并为一张蒙皮网格。原版的[十四件模型](JinCi_Pilgrim.blend)、[蒙皮与动作](JinCi_PilgrimRig.blend)和 [UE 资源](../Content/PilgrimRig)均已保留。如需回到原版，应同时恢复该版本的角色驱动与网格 `SK_ShenTing`，继续使用 `SK_ShenTing_Skeleton` 与同一套动画。UE 接入和游戏内近景复核见[角色美术复核](CharacterReview.md)。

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
| 1.26 SK_ShenTingHeng | 168,229 | 40,959 | 322,832 | 21 | 4 |
| 1.29 SK_ShenTingJiyue | 172,238 | 40,851 | 330,430 | 21 | 4 |
| 1.32 SK_ShenTingLangyu | 178,656 | 42,613 | 342,998 | 21 | 4 |
| 1.35 SK_ShenTingHuaijin | 179,382 | 43,825 | 343,958 | 21 | 4 |
| 1.38–1.40 SK_ShenTingLingxiao | 183,321 | 43,856 | 351,700 | 21 | 4 |
| 1.41–1.43 SK_ShenTingQingheng | 176,703 | 42,129 | 339,330 | 21 | 4 |
| 1.44–1.46 SK_ShenTingZhaolin | 178,207 | 44,016 | 342,314 | 21 | 4 |
| 1.47 SK_ShenTingYanqing | 180,112 | 43,999 | 346,044 | 21 | 4 |

用 Blender 5.2.2 在独立进程中重新导入男主 FBX，读回一张蒙皮网格、21 根骨骼、四个材质槽、顶点色和 UV。逐顶点检查权重总和与 1 的偏差小于 0.00001。Root 负责层级定位，其余 20 根骨骼直接驱动顶点。中立姿势的鞋底和束发最高点分别位于 Z = −90.00 和 94.953 厘米。原版与当前男主导出的 `bind.json` 逐字节一致，包含骨名、父骨和参考位置。

[复验脚本](../Tools/shenting_check.py)从源文件和重新导入的 FBX 各采样 9 条动作，每条 9 帧。Blender 会将腰骨推断为与根骨相连，验证时先检查骨位，再在内存中恢复源文件的非连接状态，以免过滤掉腰部位移。81 个姿态的逐顶点最大位置差为 0.0000335 厘米。另用 UE 独立进程加载已保存的网格和 9 条动画，每条取 11 帧，21 根骨骼共 2,079 个位置样本，与原骨架相差不到 0.000001 厘米。角色胶囊仍承担移动碰撞。蒙皮网格不参与碰撞，未做逐帧衣料自碰撞。

### 1.47 砚青

**正面和侧面**　[面部网格](../Tools/yanqing_face.py)保留从衣领到头顶的一张曲面，颧骨沿外眼角斜向上提，在颧弓下方收进一点。侧面让鼻背的转折更连贯，缩小鼻翼的外缘。上唇中央略收，唇角一侧比另一侧高。下唇向下翻转后留出一小段凹面，颏尖向前移，颌底弯回喉部。眉头的毛流较直，向眉峰收拢后分成细尖，两侧眉弓的高度略有差别。眉头压低时，眼尾和眉梢之间仍留一条亮面。上眼皮由自身的凹折形成眼褶，去掉原来在睫毛之上的独立细管。保留每侧 13 根短睫和 3 个瞳光体。

**束发与玉冠**　[发型](../Tools/yanqing_hair.py)保留原有马尾、冠簪和后颈的基础构件。在前额压低发团，形成长短两个方向的分缝。新增 18 绺发束，分布在额前、两鬓和耳上。莲冠中央另用两道金托、一颗倾斜的青玉和一处小亮点。鬓尾弯向颊侧，收束处以渐变代替截断。新增 22 件逐件检查未见自交，均能通过接触追溯到基础构件。原有冠饰的两处环形闭口有重合接缝，发绺之间允许交叠。

**修补耳上的露白**　首版 HeroTurn 里能从发束间看见两处浅色头皮。只加厚鬓角下的发根曲面，额前发际与发梢保留间隙。在绑定姿势下，从正前方向左、右各转 75° 至 89°，每隔 1° 一列。模型高度 74.0 到 76.9 厘米，每隔 1 毫米一行。正 Y 侧的 450 条水平射线中，先碰到头皮的从 59 条降到 0 条。最终源文件与回读 FBX 两侧各测 900 条，首个交点都在发束上。这组采样只覆盖出问题的耳上区域。

**肤色和材质**　[四件材质](../Tools/yanqing_materials.py)使用蒙皮前的位置，让眼窝的暗部、颧骨的暖色和唇峰的反光随面部转动。发丝的窄亮带顺头顶与鬓角分开，保留深色发束间的层次。衣袍沿用原版云肩、交领和披巾的几何与权重，调整织锦边缘的反光。游戏仍用一张蒙皮网格、四个材质槽。皮肤、发丝及青玉、织物、金饰分别为 84,576、123,452、99,308、38,708 个三角面。

**眨眼和凝神**　位移超过 0.002 厘米的顶点分别有 14,936 和 12,032 个。在 0.08 和 1.0 两档凝神下，从睁眼到合眼取九档表情，双眼可见的虹膜采样数均下降到零，闭合后没有再次露出。四档凝神、11 个观察方向检查完全闭眼，4,224 个虹膜与 680 个瞳光三角面的中心均被遮住。12 组额发与眉眼未检出交面，最近采样顶点相距约 5.73 毫米。运动中的眼睑另看[逐帧对照](CharacterReview.md)。

**动作和碰撞**　头颈由 138 圈、每圈 164 点构成。9 段动作各测 9 帧，颈颌采样带未见非相邻三角面交叉或翻面。沿轮廓检查的最大转角在闪避第 12 帧，源文件为 28.953°，FBX 为 28.955°。袖口与头颈、外领面与颈部各复查 162 组，未见交面。移动和落脚仍由原角色胶囊与足底逻辑控制。该检查不覆盖动作帧之间或发绺与整件衣物的所有接触。

### 1.44 照临

**颌底和颈侧**　清衡在侧光下从后颈到下颌出现一条硬线。旧版的颅面与颈部是两个相交的封闭网格，朝向在相交处突然改变。[照临的面部](../Tools/zhaolin_face.py)用 138 圈、每圈 164 点，从领口一直连到头顶。颏尖向前探，靠近喉部时向上收，耳下另行控制下颌角的高度。沿曲面分散方向变化，唇下保留较窄的凹面。颜色从领内的暖色逐渐转为面部肤色。沿用颈骨与头骨之间的权重曲线。

**眼神与束发**　上眼睑压住深褐色虹膜上沿，下方留一线琥珀色。内眼角稍收，眉峰高于眼尾。眉毛的短笔从眉头向外散开，眉梢变窄后微微回落。鼻梁两侧收窄，用两条弧分别刻出唇峰。[斜梳的发束](../Tools/zhaolin_hair.py)在冠下折回，额前碎发越过眉峰。左右鬓发长度不同，前绺向脸颊落，后绺收向耳前。[发丝材质](../Tools/zhaolin_materials.py)减弱蓝色轮廓光，按发根走向错开细小反光。[衣袍与交领](../Tools/qingheng_mantle.py)、青玉莲冠和马尾沿用清衡。

**造型取舍**　首版把两片皮肤连在了一起，但侧面颏下到后颈仍有一条平直的暗带。第二版抬起颈侧转折处，耳下凹陷过深。第三版将凹面的最大内收量从 0.351 厘米降至 0.181 厘米，减轻耳下着色。前两版草稿、三组同机位近景分别保存在本机 `Saved/Zhaolin/first`、`second` 和 `third`。第三版装配位于 `Saved/Zhaolin/mesh`，与正式源文件逐字节相同。正式网格含织物 99,308 面、金饰 38,404 面、头发与虹膜 119,074 面、皮肤 85,528 面。上身没有新增骨骼。

**连续曲面验证**　[颈颌复验脚本](../Tools/zhaolin_neck.py)从领口沿真实边线找至头顶，核对闭合、朝向以及每条边两侧的三角形。连续曲面有 22,632 个顶点、45,260 个三角面。按绑定姿势的三角形中心高度取 56 至 63 厘米的颈颌区域，包含 14,676 个三角面。源模型与回读 FBX 各检查绑定姿势和 81 个动画姿势，均未见分裂法线、翻面或无共同顶点的三角形相交。下表为采样区域内沿网格边的两端顶点法线最大夹角，单位为度。耳下两侧取较大值。不能用这些夹角推断其他部位的光照。

| 网格 | 耳下 | 后颈 | 颏下 | 相邻三角面法线最大夹角 |
| --- | ---: | ---: | ---: | ---: |
| 源文件 | 14.75 | 9.76 | 19.02 | 19.59 |
| 重新导入 FBX | 13.30 | 9.76 | 19.00 | 19.59 |

**表情与衣领**　眨眼和凝神分别带动 15,412 和 12,512 个顶点。四档凝神强度各取 11 个观察方向，闭眼时未见虹膜或眼部高光中心露出。12 组额发与眉眼检查未见交面，最近采样顶点间距约 5.94 毫米。袖口与头颈、外领面与颈部各核对 162 组，均未检出交面。这些抽检不覆盖动作帧之间、发梢与面颊或所有衣料自碰撞。

**快速合眼**　在 `Saved/Zhaolin/reel/Zhaolin_0042.png` 至 `0046` 之间，睑缘上方可见短暂的断线，尤其是 0043、0044。固定合眼图与离线遮挡测试没有复现。本轮保留项目默认抗锯齿模式，尚未消除这几帧的重影。

### 1.41 清衡

**眉眼和鼻唇**　[清衡面部](../Tools/qingheng_face.py)仍然使用厘米和朝向 +X 的头部坐标。加深眉弓下的眼窝，在内眼角把上睑收低。外眼角沿眼球向后卷，虹膜上半部藏入阴影，下方有一段琥珀色的细环。眉头留出几笔向上生长的短毛。两侧鼻翼绕着斜向的鼻孔回收，鼻中隔向下形成单独的轮廓。侧面略抬上唇，减小下唇向前的突出量。下颌从耳后起的斜度略大，颏尖两边收窄。

**表情边界**　第一稿把下睑外圈带到了局部高度 67 厘米以下，没通过表情范围检查。修正后把上下眼睑与静止皮肤相接的外缘固定住，让靠眼球的部分随闭眼和凝神移动。检查仍使用原来的 67 至 72 厘米范围。按位移超过 0.002 厘米计，Blink 移动 15,410 个顶点，Resolve 移动 12,512 个。取四种凝神强度和 11 个视角，双眼闭合时，4,224 个虹膜三角面及 680 个高光三角面的中心均被遮挡。另取 12 组姿态，额发与眉眼没有交面，所测最近顶点距离为 0.913 厘米。这是顶点到发束表面的采样距离。

**发冠与衣袍**　[发束](../Tools/qingheng_hair.py)从偏分发根斜向耳侧，较细的发梢在眉峰上方分开。两侧鬓发分出不同长度，横簪和冠叶向中间收拢。第一稿在回眸机位能看见冠下漏出一小块背景，第二稿补了六层贴根的扁束。[衣袍](../Tools/qingheng_mantle.py)的白边随外襟从肩头斜落，金线芦叶和飞鹭分处两侧。第一稿抬起的外领在肩上翘起，内领在胸前突然截断。第二稿在颈下补暗青衬面，把领边收进朱巾下方。衣袖与头颈、外露交领与颈部分别检查 162 组，均未检出相交。藏在外袍里的接缝和采样帧之间的变化不在此检查内。

**材质与网格**　[四个材质](../Tools/qingheng_materials.py)存入独立的 `/Game/Qingheng`。调整鼻翼、颧骨、眼窝和下颌的冷暖关系，发色和织物沿用凌霄的基础纹样，重新分配侧光。网格含织物 99,308 面、金饰 38,404 面、乌发与虹膜 118,510 面、皮肤 83,108 面。相对凌霄少 12,370 个三角面。绑定、胶囊与动画集不变。

**连续眨眼复拍**　保持项目默认时序抗锯齿，在第一段 30 Hz 实机运镜里对照 `Saved/Qingheng/reel/Qingheng_0042.png` 至 `0046`。第 43、44 帧的睑缘上方仍可见短暂浅痕。另拍的固定闭眼图 HeronBlink 中没有同样的残影。此处只记录本轮现象，切换抗锯齿方式的对照来自 1.38。

### 1.38 凌霄

**正侧脸**　[面部脚本](../Tools/lingxiao_face.py)用相同的头骨重新塑形。眉头向上生长，外侧顺着眉弓收窄。上睑的高处移向虹膜内侧，内眼角的弧线向下收，褐色虹膜上缘隐在睫下。鼻梁从眉间到鼻尖逐渐收窄，鼻翼独立转向鼻孔。两侧人中接到唇峰，唇线一侧微抬。首稿的下唇与颏尖之间有一道过深的暗沟，第二稿抬高沟底，放缓从下唇转向下巴的曲线，也减弱了颧骨下方的阴影。

**束发与衣装**　[发型脚本](../Tools/lingxiao_hair.py)在旧发根上提起偏分的发浪，短束贴向耳前。首稿在回眸时能从长束中间看见额头，第二稿在下层补四束衬发，细发末端仍有留白。莲冠中间嵌玉滴，金脉向两侧分开。马尾在束口收拢，发尾沿肩后展开。沿用[怀瑾交领和云肩](../Tools/huaijin_mantle.py)，[四种材质](../Tools/lingxiao_materials.py)分别控制肤色与眼睑、乌发与虹膜、织锦、金饰。面部颜色随蒙皮前的位置变化，服饰侧光和细纹随观察角度、画面尺度变化。

**形态与动作**　两版均沿用 21 根骨骼、9 段动作和同一套玩法碰撞。新网格含织物 110,212 面、金饰 38,958 面、乌发与虹膜 119,422 面、皮肤 83,108 面。以位移超过 0.002 厘米计，眨眼带动 15,613 个顶点，凝神带动 12,799 个。对 4 档凝神强度分别取 11 个视角，完全闭眼时看不到 4,224 个虹膜三角面和 680 个眼部高光三角面的中心。12 组额发和眉眼检测均无交面，所测最近顶点相距 0.760 厘米。该数值是顶点间距，不代表任意两面之间的净空。

**回读范围**　从 81 个姿态分别检查袖口与头颈、外露领面与颈部，两侧各计一组。每项 162 组，未检出相交。衣内接缝及动作采样之间的过渡仍需看实机。UE 导入后逐骨核对 2,079 次位移采样，与原绑定一致。没有增加新的毛发物理或口型动作。

**运动中的眼睑**　1280 × 800 的实机短片在第一段快速眨眼时有短暂重影。按相同相机、同一构建和 30 Hz 时间步复拍。对照编号 0043 和 0044，默认时序抗锯齿下能看见睑缘上方的浅痕。只在第二个测试进程设 `r.AntiAliasingMethod 1` 后，该痕迹消失，发丝和皮肤纹理的锯齿增加。静态 HeronBlink 与几何遮挡检查都通过。项目和演示片仍使用原有时序抗锯齿。两组原帧分别在本机 `Saved/Lingxiao/reel` 和 `Saved/Lingxiao/fxaa`。

### 1.35 怀瑾

[面部](../Tools/huaijin_face.py)重排眉头到眉峰的细毛，调整上睑、内眼角和虹膜。鼻根顺着眉弓展开，鼻翼收窄，上唇稍前伸，颏尖下方顺着下颌向后收。首轮正面眉头偏重，二稿减淡眉头和唇下阴影，细调鼻唇与下颌。

[发型](../Tools/huaijin_hair.py)从额角向侧面分梳，收拢发根缝隙，细鬓掠过耳前。保留莲冠，马尾末端分出细束。[衣袍](../Tools/huaijin_mantle.py)的内领抬高约 2.2 厘米，露出青瓷色的交领，肩袖和腰部重新理褶，袖口绣两道水纹。[四种材质](../Tools/huaijin_materials.py)放在 `/Game/Huaijin`。

**回读结果**　织物、金饰、发丝与虹膜、皮肤分别有 110,212、38,198、112,440、83,108 个三角面。以 0.002 厘米为位移阈值，眨眼带动 15,620 个顶点，凝神带动 12,806 个。两种表情各取九档眨眼，每眼正面采样 35 × 53 个点。四档凝神各看 11 个方向，闭眼后 4,224 个虹膜三角面和 680 个高光三角面的中心都已遮住。12 组眉眼与额发检测未相交，最近的顶点采样相距 0.659 厘米。

**交领和袖口**　每侧内领的网格有 46 × 14 个顶点。去掉向衣身内折的两列，单侧外露领面有 990 个三角面。对 81 个姿态逐侧检查，领面与颈部、衣袖与头颈各检查 162 次，均未发现相交。内折缝与衣身相接的区域不在检查范围。

### 1.32 朗玉

[面部](../Tools/langyu_face.py)在眉弓下加深眼窝，压薄上睑外缘，收细眉头，发梢停在眉峰上方。下睑的起伏在外眼角逐渐收平。鼻梁在眉间展开，鼻翼两侧的沟稍浅。上唇中部覆盖下唇，两边唇角高度略有差别。下唇到颏尖用连续的凹面过渡。首轮实机眼下有一条深弧，颧部红色太集中，二稿收薄下睑，减弱颧面和鼻翼的高光，降低唇色饱和度。

[发型](../Tools/langyu_hair.py)把原有分缝向一侧移。收起发根下方露出的黑角，分出十二束额际与太阳穴细发，后脑的发流汇到发冠下，马尾外缘分出较细的长束。[衣袍](../Tools/langyu_mantle.py)统一三层右衽的方向，让左襟压在右襟外面，内侧领缘向下翻折。压低云肩、延长前襟，保留飞鹭、盘扣和腰饰。发束和袍片仍由原骨架带动。四种[材质](../Tools/langyu_materials.py)独立保存在 `/Game/Langyu`。

**回读结果**　UE 网格的织物、金饰、发丝与虹膜、皮肤四个分区分别有 104,848、38,198、117,548、82,404 个三角面。总计比霁月多 12,568 面。以 0.002 厘米为位移阈值，眨眼影响 15,269 个顶点，凝神影响 12,439 个。两种神态各九档眨眼，正面每眼 35 × 53 个采样点看到的虹膜逐步缩小，合眼时全部遮住。另以四档凝神强度，从 11 个方向检查闭眼，4,224 个虹膜三角面与 680 个高光三角面的中心均被遮挡。

三档眨眼配四档凝神，12 组活动眉眼与额发检查未见相交，受检顶点到附近发束的最小采样距离为 0.961 厘米。9 段动作各 9 个姿态，两侧衣袖与头颈、马尾共 162 次检查，未见相交。仅覆盖这些采样时刻和部件。

### 1.29 霁月

[面部](../Tools/jiyue_face.py)调整了眉弓、眼睑和颧面的过渡。两侧眉毛分别铺了 102 根短毛，眉头疏、眉峰清楚、尾端渐细。眼尾向上收，虹膜被上睑遮住一部分，角膜上有冷白和暖色的小亮点。第一稿的嘴角有些紧，第二稿拉开唇缝、放平唇峰，末稿收了鼻尖与颏尖，耳轮向前转，让耳廓从正面也有厚度。

[发束](../Tools/jiyue_hair.py)分两侧从冠前斜梳。粗束下方另外铺了几绺细发，长的一侧从眉峰外掠过。耳前有长短不同的鬓发，后脑的发束沿头皮汇到发冠下。马尾根部仍跟随头骨，发尾和脊柱混合蒙皮。[交领](../Tools/jiyue_mantle.py)在原来较低的圆口处增加一对窄衣片，沿颈侧落到胸前，一片压住另一片，朱红色只露出一线。飞鹭、佩玉与云肩仍沿用佩珩版。四种[表面材质](../Tools/jiyue_materials.py)保存在 `/Game/Jiyue`，眼睑、虹膜、唇色和发丝都按蒙皮前的位置计算。

初稿在最大凝神与合眼同时出现时，左、右眼中有一只仍有两个正面采样点能看到虹膜。将合眼时的虹膜后退量从 0.237 厘米增至 0.302 厘米，同时调整眼白与高光，缩小两层眼睑在凝神时的交叠。最终模型按 0.002 厘米的位移阈值计，眨眼影响 15,270 个顶点，凝神影响 12,410 个。每眼 35 × 53 条正面射线、两种表情、九档合眼权重，虹膜可见采样随闭合程度递减到零。另在四档凝神权重下，从 11 个方向检查全闭时的 4,224 个虹膜面中心及 680 个高光面中心，未检测到外露。

[FBX 回读](../Tools/shenting_check.py)按三档眨眼、四档凝神组合测试，提取活动眉眼和附近不随表情移动的发束三角面。12 次检查未检出表面相交。受检活动顶点到附近发束的最小采样距离为 0.559 厘米。另对九段动作各取九帧，左右上臂与头颈区域做了 162 次检查，未检出交面。这些结果只覆盖采样区域和姿态。发尾、簪坠和衣料没有独立动力学，仍需在转身、披蓑和手势中看遮挡。

### 1.26 佩珩

[面部](../Tools/heng_face.py)在颧面、眼眶、眉弓与鼻根之间重新分配起伏。眼尾向上收，眉头用短毛打散，左右各有 88 根。瞳孔上方有一道冷色反光，褐色虹膜下缘留一小段亮弧。压低过重的唇峰，重塑人中、下唇与颏尖。耳屏、耳轮、对耳轮和耳垂用一张连续折回的曲面造型。第一轮檐下实拍中，下睑有一圈深阴影，唇色偏重。后两轮降低下睑的隆起，减淡眼白亮度与唇部饱和度，收短下睑参与形变的范围。详见[肤色与眼神材质](../Tools/heng_materials.py)。

[束发](../Tools/heng_hair.py)将额发改成两片偏分的弧面，大小不同的发绺斜过眉梢上方。后脑发纹由鬓角向冠后斜梳，在马尾外缘留出十二缕细发。横簪两端各有短坠。[交领和佩玉](../Tools/heng_mantle.py)把领口下移，压低肩顶，收窄腰身和肘部衣料。左襟旁的飞鹭朝盘扣伸颈。弧形佩玉由双绳悬在腰带下方，金线收住两端，红穗顺前襟垂下。玉簪坠跟随头骨，佩玉与穗子跟随前襟蒙皮，没有独立摆动或碰撞。

**眼睑复验**　以 0.002 厘米为位移阈值，Blink 影响 14,603 个顶点，Resolve 影响 11,834 个。第二轮仰视时，凝神闭眼仍能看到 6 个虹膜三角面的中心点。将闭眼时虹膜向内退让的距离从 0.159 厘米调到 0.216 厘米，眼白与高光随之调整。以上为头部比例变换前的造型尺寸。

从 FBX 回读取样，每只眼在自然和凝神两种状态下各取九档闭眼权重。正面每档投射 35 × 53 条射线，最先碰到虹膜的数量随合眼程度递减，完全遮住后一直为零。另取正面、左右 35° 和 50°、上下 22° 及左右 35° 配合上下 22° 的四个斜向，共 11 个方向。每个方向检查凝神权重 0、0.08、0.5、1。完全闭眼时，从 4,224 个虹膜和 680 个高光三角面中心向外发射的射线均受到遮挡。覆盖测试针对几何采样点，光照与抗锯齿仍以实机为准。

**姿态复验**　上臂与头颈分别按骨骼影响分区。对 9 段动作各取 9 帧，左右共 162 组相交测试均未发现交面。检查范围包括马尾，未覆盖所有帧间运动、手指或场景碰撞。鞋底、冠顶、胶囊与共用骨架保持原位。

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

### 1.47 的源模型与实机复拍

从工程根目录生成独立草稿与 FBX，再用归档源模型核对。保留 `--draft` 时不会写入正式源文件。导入、只读回查和 19 组对照见[实机复核记录](CharacterReview.md)。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --yanqing --draft
"$B" -b --factory-startup --python-exit-code 1 -P Tools/shenting_check.py -- \
    Art/JinCi_ShenTingYanqing.blend Saved/Yanqing/mesh/SK_ShenTingYanqing.fbx Saved/Yanqing/mesh/bind.json
"$B" -b --factory-startup --python-exit-code 1 -P Tools/zhaolin_neck.py -- \
    Art/JinCi_ShenTingYanqing.blend Saved/Yanqing/mesh/SK_ShenTingYanqing.fbx
bash Tools/yanqing_album.sh old Saved/Yanqing/retake
bash Tools/yanqing_album.sh new Saved/Yanqing/retake
bash Tools/jinci.sh portraits
bash Tools/jinci.sh proof
bash Tools/yanqing_reel.sh Saved/ArtReview/Yanqing-take2.mp4
```

改用清洁副本时先运行草稿命令生成 FBX 和绑定清单。颈颌复查沿用照临版脚本。已有 UE 包时用[导入与回读](CharacterReview.md)的只读命令。另拍短片需指定未占用的文件名。

### 1.44 的源模型与实机复拍

从工程根目录生成独立草稿与 FBX，再用归档源模型核对。保留 `--draft` 时不会写入正式源文件。导入、只读回查和 19 组对照见[实机复核记录](CharacterReview.md)。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --zhaolin --draft
"$B" -b --factory-startup --python-exit-code 1 -P Tools/shenting_check.py -- \
    Art/JinCi_ShenTingZhaolin.blend Saved/Zhaolin/mesh/SK_ShenTingZhaolin.fbx Saved/Rig/bind.json
"$B" -b --factory-startup --python-exit-code 1 -P Tools/zhaolin_neck.py -- \
    Art/JinCi_ShenTingZhaolin.blend Saved/Zhaolin/mesh/SK_ShenTingZhaolin.fbx
bash Tools/zhaolin_album.sh old Saved/Zhaolin/retake
bash Tools/zhaolin_album.sh new Saved/Zhaolin/retake
bash Tools/jinci.sh portraits
bash Tools/jinci.sh proof
bash Tools/zhaolin_reel.sh Saved/ArtReview/Zhaolin-take2.mp4
```

三张方形肖像使用 1800 × 1800，镜头水平视场角分别为 30.8°、30.0°、38.2°。12 秒短片以 30 Hz 录制 4 段运镜，包含待机、眨眼和两次手势。固定步长录制不能用于测量实际帧率。

### 1.41 的源模型与实机复拍

从工程根目录生成独立草稿与 FBX，再用归档源模型核对。保留 `--draft` 时不会写入正式源文件。导入、只读回查和 19 组对照见[实机复核记录](CharacterReview.md)。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --qingheng --draft
"$B" -b --factory-startup --python-exit-code 1 -P Tools/shenting_check.py -- \
    Art/JinCi_ShenTingQingheng.blend Saved/Qingheng/mesh/SK_ShenTingQingheng.fbx Saved/Rig/bind.json
bash Tools/qingheng_album.sh old
bash Tools/qingheng_album.sh new
bash Tools/jinci.sh portraits
bash Tools/jinci.sh proof
bash Tools/qingheng_reel.sh Saved/ArtReview/Qingheng-take2.mp4
```

三张方形肖像使用 1800 × 1800，镜头水平视场角分别为 30.8°、30.0°、38.2°。12 秒短片以 30 Hz 录制 4 段运镜，包含待机、眨眼和两次手势。固定步长录制不能用于测量实际帧率。

### 1.35 的源模型与实机复拍

从工程根目录执行以下命令。第一条 Blender 指令生成 `Saved/Huaijin/mesh/ShenTing.blend` 与新的 FBX，第二条对这份试作进行独立回读。已有正式源文件时保留 `--draft`，若要验证该源文件，可将第二条命令中的第一个路径换为 `Art/JinCi_ShenTingHuaijin.blend`。给空目录首次发布使用 `--publish` 代替 `--draft`。手工修改的源文件应另存副本。脚本按参数重新生成模型。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --huaijin --draft
"$B" -b --factory-startup --python-exit-code 1 -P Tools/shenting_check.py -- \
    Saved/Huaijin/mesh/ShenTing.blend Saved/Huaijin/mesh/SK_ShenTingHuaijin.fbx Saved/Rig/bind.json
```

本版使用 Blender 5.2.2。该版本为带形态键的蒙皮网格额外写入只含网格的绑定姿势。合并网格导出时仅保留包含完整骨架的那一份，此处理仅作用于本次导出。UE 日志需出现 `Valid bind pose`、`JC_HERON_IMPORT` 和 2,079 个骨位采样。导入参数见[角色美术复核](CharacterReview.md)。

在编译好的 Mac 开发版执行 `bash Tools/huaijin_reel.sh`，自动预热、录制、合成并解码验证 360 帧。默认文件位于 `Saved/ArtReview/JinCi-Huaijin-1.35.mp4`。四段运镜各 3 秒，使用实际角色时钟和两次测试触发的手势，展示正常眨眼与动作表情。`portraits` 的三张固定表情图用于看造型极值。两种方法均不测量实际帧率。

在同一份开发模块上先后运行 `bash Tools/huaijin_album.sh old` 和 `bash Tools/huaijin_album.sh new`，得到朗玉和怀瑾各三张 1800 × 1800 的方形肖像。三张分别使用 30.8°、30.0°、38.2° 的视场角，光圈设为 f/4.5，焦点落在眉眼附近。取景只在开发版启用，不改变游玩相机。

若要复验朗玉版，使用 `--langyu`、`Saved/Langyu/mesh/SK_ShenTingLangyu.fbx` 和 `Art/JinCi_ShenTingLangyu.blend`。复拍用 `Tools/langyu_album.sh` 和 `Tools/langyu_reel.sh`。若要复验霁月版，使用 `--jiyue`、`Saved/Jiyue/mesh/SK_ShenTingJiyue.fbx` 和 `Art/JinCi_ShenTingJiyue.blend`。若要复验佩珩版，使用 `--heng`、`Saved/Heng/mesh/SK_ShenTingHeng.fbx` 和 `Art/JinCi_ShenTingHeng.blend`。若要复验岚影版，使用 `--lan`、`Saved/Lan/mesh/SK_ShenTingLan.fbx` 和 `Art/JinCi_ShenTingLan.blend`。若要复验云冠版，使用 `--yun`、`Saved/Yun/mesh/SK_ShenTingYun.fbx` 和 `Art/JinCi_ShenTingYun.blend`。回读 1.17 至 1.19 的源模型，使用 `--jade`、`Saved/Jade/mesh/SK_ShenTingJade.fbx` 和 `Art/JinCi_ShenTingJade.blend`。回读 1.14 至 1.16 的源模型，使用 `--heron`、`Saved/Heron/mesh/SK_ShenTingHeron.fbx` 和 `Art/JinCi_ShenTingHeron.blend`。开发版用 `-JinCiOldYun` 或 `-JinCiYunReel` 加载云冠版，用 `-JinCiOldLan` 或 `-JinCiLanReel` 加载岚影版，默认使用佩珩版。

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
