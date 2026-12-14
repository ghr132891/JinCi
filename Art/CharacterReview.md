# 沈汀与水宫异象 · 美术复核

## 1.39 造型依据

沈汀的造型依据是英俊、沉稳的古风青年男主。嵌玉莲冠、偏分碎发、飞鹭云肩和露指护手是本作的造型细化。重塑五官后补拍正侧脸，在檐下检查眼睑、发际、鼻梁和下颌，再以背面马尾、披巾与水纹扣核对游玩时的轮廓。建模、权重与复验步骤见[行泉使沈汀](PilgrimRig.md)。

[原始 FigJam](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 的第 23 区有首领海报和分阶段配图，图板分区号与项目逐节解读的编号不同。按下表从大轮廓查到近景细节。

| 图板 | 原图中可辨认的特征 | 工程处理 |
| --- | --- | --- |
| 24　盲渊巨鲵 | 低伏的宽头、退化眼部、口须、湿黑皮褶。破损的青铜祭器从背部突出，覆有腐败物 | 1.39 按海报放宽并压低吻端，重做眼膜、唇须、褶皱与斜出的断足。按阶段图把圆口嵌入方鼎，满水时潜低。前四趾、后五趾和三段尾摆为运动设计，中央三道发光水纹和悬环提示落印 |
| 25　千手木伶 | 悬于暗梁下的弓背、分节长臂、上挑黑眼和带斜裂的飞天面具。长幡与旧铃向下垂挂 | 1.33 重做[冠面、胸甲、长臂和掌指](Rafters.md)。上手扣梁，余臂随浊雨预警张开。长幡另设颈托和转轴，六组侧幡保留旧铃，幡文改用自绘纹样。 |
| 26　邑姜之影 | 闭目金身高冠端坐，双掌向两侧低垂，黑水与淤泥从腰下纠结成卷须 | 1.36 按第 23 区重塑[分枝高冠、垂掌、绕肘披帛和膝前黑水](Sanctum.md)。红芯额饰、青玉耳坠和泉滴灯为游戏设计。落柱后矮卷须先伏，高卷须跟随，净水后裙褶完整显露 |

## 先看实机近景，再看游玩视角

在 Mac 上编译当前 UE 5.9 工程后，从工程根目录执行以下命令。第一组用独立镜头观察鱼沼、角色和怪物，第二组检查玩家实际能看到的轮廓、动作与场景关系。两组采图都直接设置测试场景，不写旅程。

```bash
bash Tools/jinci.sh portraits
python3 -B Tools/check_playtest.py --portraits
bash Tools/jinci.sh proof
```

近景使用 Metal 离屏渲染，画幅 1600 × 1000，固定步长每秒 30 帧，保留地图光源和实时姿态，隐藏 HUD。相机位置、目标点和水平视场角记在 `Saved/DetailProof/portraits.txt` 的 `JC_ART_CAMERA` 行中。游玩图为 1400 × 850。截图在 `Saved/DetailProof`，文件名以 `JinCi_` 开头。复拍会更新同名图片，比较时将上一版图和日志另存。本机的 1.7 近景留在 `Saved/ArtReview/1.7`。1.8 的 Face 目标上移 8 厘米，NewtProfile 的视场角从 45° 改为 49°，给发冠与口须留出边距。两组采图使用同步着色器编译，避免首次载入显示灰色占位材质。

| 固定机位 | 同场景游玩图 | 1.39 复核要点 |
| --- | --- | --- |
| ChiGate、ChiOuter | Start、Bridge | 在同一排柱上辨认中间的分叉角枝和外侧无角的卷鬣。隔水看柱列能否衬出门洞。 |
| ChiHead、ChiFang | Shut、Ajar、Passage | 正面看眉眼、鼻孔和嘴角的木纹，侧面看长须、镂空的齿间和鬓须。门开合时不能带走龙柱。 |
| ChiClaw、ChiReach | Sluice、Bridge | 看曲爪、指间和鳞边的遮挡。对比北侧第二根柱上分开的两指，以及另一侧向下回收的手臂。 |
| Qinian、Furrow | Start、Bridge | 从殿前望向北侧，树干在两棵树之间留出空隙。近看木纹沿主干转折，树瘤下方没有树皮穿出。 |
| Buttress、Needles | NorthGarden、SouthGarden | 周柏盘根与树梢分别检查苔土、短蕨、鳞叶和透光。两院另看步道与树脚的明暗分界，避开听音砖、杯台和石阶。 |
| Reflection、Crossing | High、Low | 同机位检查殿前倒影、朱栏露出和桥下净空。满水时三组桥体隐藏，退水后浮叶应退尽。 |
| Reeds、Lattice、Corbel | Bridge、Cloak | 对照岸边叠石、水草、栏杆和柱础。检查行走视角的阵卫轮廓和角色肩颈是否与朱栏混在一起。 |
| Shut、Ajar、Passage | Gate | 对照板门、水封解除和渊将已净化三种状态。镜头位置、目标和视场角保持一致。 |
| Mullions、Treads | Sluice | 观察檐下光影与窗下石座，检查引水纹跨越台阶时能否连续读出边界。 |
| Dais、Votive | Portico、Offering | 从门内确认沈汀不会一直挡住泉滴，再近看渐变玉瓣、双供豆与帷幔。 |
| Glove、Invocation | Seal、ControllerLesson | 查看手背的水纹、拇指与四指间距和抬臂时的护肩。第二张在施印第 0.20 秒，动作进度 0.4762。 |
| Gaze、Profile | Start | 镜头与角色中心轴的水平距离均为 183 厘米，目标点高于胶囊中心 70 厘米，水平视场角 17°。对照上睑、鼻背、唇峰与颏下的转折。 |
| HeronRest、HeronBlink、HeronFocus | Invocation | 固定同一视角看自然、合眼和凝神。上睑覆盖虹膜，睫毛跟随眼皮，收眉时眉头低于眉尾。 |
| HeronSilk | Cloak、Bridge | 查看朱巾、浅色内领、水草绣、盘扣与云肩金边。披挂蓑衣后复核背扣与马尾。 |
| Face、Costume | Start、Seal | 检查发冠上缘、剑眉、鼻唇和下颌。全身检查交领、腰环、云肩、护臂与靴子比例。 |
| ThreeQuarter、Ponytail | Start、Cloak | 侧前方检查眼睑包覆与鼻梁，背面检查马尾、朱巾和水纹扣。转向和施印时检查肩部穿插。 |
| Step | Hall、Tide | 圣母殿最后两级相差 24 厘米，两只靴子分别落在低阶与平台。观察脚跟、靴边和膝盖弯曲，另在移动中复核承重切换。 |
| Bronze | Wardens、BellGuide | 面具和铜环轮廓清晰，金属表面过于均匀。区分凹槽积色、凸起磨痕和耳侧铜锈，检查流苏摆动。 |
| NewtProfile | Newt、Spell | 核对足底与池底、寄生残鼎与背部的衔接、落印提示环和鼎足的间隔。尾段低水收摆、中高水位摆幅加大。 |
| NewtHead、NewtCall | Newt、Spell | 相同机位捕捉静息与蓄力，检查眼睑、口须、下颌铰点和舌面。抬头时两侧须根跟随上唇。 |
| NewtRelic、NewtPalm | Newt | 从侧前方查看断裂鼎足、铜锈与颈背过渡，检查腕褶、趾蹼和四趾落地。 |
| NewtFlood、NewtHunt | Newt、Spell | 两次排水前的水线。检查背印、没入水下的前掌和青色预警环有无混淆。 |
| NewtReach、NewtPull | NewtHunt | 同一个中水位机位。只对这两张临时隐藏水面，比较第 0 秒与 0.96 秒的伸掌和收肘。 |
| Suspended、Mask | Puppet、Rain | 观察躯干倒悬、裂面垂眼和冠饰。对照红绳结，检查旧铜铃与机关铃在游玩距离下是否容易混淆。 |
| Hook、Unhook | Rafters | 同机位对比第 0 秒的扣梁与 0.75 秒的退掌。检查弯指、拇指、腕球和圆梁。 |
| Filigree | Puppet | 看左下方的幡头、铜铃和中间的肘轴。远景确认机关铃仍有醒目的红结。 |
| Tension、Impact | Rafters、Puppet | 北、西两索松开后检查悬点与配重倾角。第三索松开后 0.70 秒检查木身翻落、臂节和经幡，确认双环提示仍可辨。 |
| LotusDetail | Lotus、Bloom | 检查掌指、护腕、鎏金水滴座和莲瓣尖端是否相交。普通施印仍以莲瓣开合为准。 |
| Niche、Corbels、Shutters | Hall、Lotus | 看额枋的卷叶与柱头交接。两边的绢灯应远离中央的金冠与卷须。 |
| Spill | Tide、Clear | 核对淹水侧台的水帘、倒影和安全环，查看上方状态条是否挡住冠尖。 |
| Apparition、Diadem | Hall、Lotus | 检查坐姿、分枝冠峰、低垂眼睑和金叶额坠。对照 1.9，Apparition 的取景相同，Diadem 的目标点上移 19 厘米，水平视场角由 55° 增至 57°。 |
| Stillness、Brocade | Hall、Lotus | 正面看闭眼弧线和唇角。侧光下分辨耳坠、织金披帛、胸前叠叶与腕下手指。 |
| Undercurl、Descent | Lotus、Bloom | 核对泉滴与膝前黑水的间距。盘龙柱落下约 0.47 秒时看冠顶轮廓，金身俯首后回正。 |
| Undertow、Absolution | Bloom、Tide、Clear | 比较同一机位、同一潮高下的两种状态。盘龙柱落下，莲座敞开。再用铜楔，卷须消退。1.17 与 1.18 均用 55° 水平视场角。 |

1.9 用旧模型和新模型各拍一遍四个高梁固定机位，镜头位置、目标点、视场角一致。旧模型记录在 `Saved/ArtReview/1.8/loft.txt`。两次使用相同的测试状态，姿态由各自的运动逻辑决定。木伶的重建与只读回查见[高梁戏台](Rafters.md)。

1.10 对照基线在 `Saved/ArtReview/1.9/altar.txt`。普通视角的 Lotus、Tide、Clear 沿用前一版机位。Bloom 从同一个落脚点切入新版的锁定角度。两种净水状态的验收使用测试镜头把第二潮拨回同一时刻，完整对战另由四种准备组合验证。

1.11 的旧模型基线在本机 `Saved/ArtReview/1.10/shenting.txt`。旧模型也用本轮新增的 Gaze 与 Profile 拍摄。手部两张为新版补拍，检查垂手和施印两个状态。施印截图使用原动作和原水纹特效，快速运动的发尾和冠边可见少量重影。

1.15 的实机对照在本机 `Saved/ArtReview/JinCi-1.15.html`，六张改动前的新增近景与相机参数存于 `Saved/ArtReview/1.14/hall.txt` 同目录。`bash Tools/portico_reel.sh` 以四个三秒运镜记录直棂、铺首、沈汀和供台。各镜头预热 24 帧，后两段预置退水及桥上三名守卫净化状态。

1.14 的同机位对照在本机 `Saved/ArtReview/JinCi-1.14.html`，前一版角色镜头来自 `Saved/ArtReview/1.13/`。同高度正侧脸与头肩、全身、背面、手势、跨阶均可回看。三张表情特写以测试参数固定形态。另用 `bash Tools/heron_reel.sh` 在四段运镜中检查自然眨眼、施印、回响和披巾。不向玩家旅程写入测试数据。

1.13 以 `Saved/ArtReview/1.12/before_mire.txt` 核对九张巨鲵画面的相机。新版保存在本机 `Saved/ArtReview/1.13/`。近景对照应使用相同水位，注意区分隐藏水面的两张检查图与实际水下的颜色。另可用 `bash Tools/mire_reel.sh` 录制四段连续动作，详见[巨鲵源模型与复验](Grotto.md)。

1.12 在角色镜头前加入鱼沼五个画面。旧版参考保存在本机 `Saved/ArtReview/1.11/yuzhao.txt`，新版机位与图在 `Saved/ArtReview/1.12/`。对照旧版时以五个机位的位置、目标点和视场角为准。回到沈汀近景前恢复满水初始状态。

## 导入与回读

[可执行的 UE 导入脚本](../Tools/atelier_import.py)与[材质生成器](../Tools/atelier_materials.py)保留 `/Game/Atelier` 的原男主与巨鲵。当前[巨鲵](Grotto.md)在 `/Game/Deep`，水面和潭底在 `/Game/Tarn`，上一套水面、潭底和旧版巨鲵在 `/Game/Abyss`，更早一版保留在 `/Game/Mire`。当前男主存于 `/Game/Lingxiao`，面部、青丝、金饰和织锦使用[独立材质](../Tools/lingxiao_materials.py)。现有工程可直接运行。在工程根目录用以下命令只读复核。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiLingxiao -JinCiHeroOnly \
  -run=pythonscript -script="$PWD/Tools/atelier_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

仅在缺失精修资源的开发副本中，按[沈汀源模型](PilgrimRig.md)和[旧版巨鲵分件](Grotto.md)生成 FBX。新男主网格来自 `Saved/Lingxiao/mesh/SK_ShenTingLingxiao.fbx`。把 `-JinCiLingxiao` 换成 `-JinCiHuaijin` 可回读 1.35 至 1.37 的男主，换成 `-JinCiLangyu` 可回读 1.32 至 1.34 的男主，换成 `-JinCiJiyue` 可回读 1.29 至 1.31 的男主，换成 `-JinCiHeng` 可回读 1.26 至 1.28 的男主，换成 `-JinCiLan` 可回读 1.23 至 1.25 的男主，换成 `-JinCiYun` 可回读 1.20 至 1.22 的男主，换成 `-JinCiJade` 可回读 1.17 至 1.19 的男主，换成 `-JinCiHeron` 可回读 1.14 至 1.16 的男主，换成 `-JinCiWillow` 可回读 1.11 至 1.13 的男主。不指定版本时回读 1.8 的男主。去掉 `-JinCiHeroOnly` 可一并检查旧版巨鲵。在上述命令中加 `-JinCiAtelierApply` 只补缺失资产，再移除开关重新打开进程读回。已有资源只核验，避免覆盖美术手动编辑。核对 `JC_HERON_IMPORT`、`JC_ATELIER_RIG` 和 `JC_ATELIER_OK`。没有本地 FBX 清单时，回读仍核验网格、骨骼、动作和材质，跳过与生成清单的面数和尺寸比较。

## 接回工程时检查

- [沈汀](PilgrimRig.md)沿用 21 骨骼、9 段动作。精修蒙皮后核对骨架引用和休息姿态，同时看迎光、檐下阴影与背面逆光。
- [水宫怪物](Grotto.md)以局部 +X 为头部方向。先核对足底和地面，再看中高水位的游姿、背印与落印点。玩家判定和美术分件独立验证。
- [庭院与植被](Detail.md)复查树冠是否遮挡飞檐、柱影是否压住人物面部、暖灯是否与冷色机关混淆。同步检查 Start、High、Low、Overview 和山门两院的纵深。性能复测见[固定机位记录](Performance.md)。

脚本检测图像数量、分辨率、文件完整性、重复画面和生成时间。通过脚本后仍需目视检查轮廓、穿插和材质表现。

1.16 的对照页在本机 `Saved/ArtReview/JinCi-1.16.html`。沿用 1.15 的四个木伶固定机位与三个游玩视角，额外记录长指扣梁、退掌和幡铃。用 `bash Tools/theatre_reel.sh` 以每秒 30 帧录制 12 秒演示。最后一段通过预设解索状态展示配重落下。

### 1.39 盲渊巨鲵 · 沉渊

本机打开 `Saved/ArtReview/JinCi-1.39.html`。叠图左侧是 1.38 使用的蚀鼎模型，底图在 `Saved/ArtReview/1.39/before`。新版在上一级目录。14 组各有两张实机图，沿用凌霄版沈汀和石岸水影场景。下方 1.38 的原画笔记记录了海报和阶段图能辨认的细节。[源模型与复验](Grotto.md)列出哪些细节由本作补充。

1. **看吻部**　先放大 NewtHead 的眼窝与须根。旧版眼睑是一道黑缝，须根几乎齐平。新版从两侧断续的疣皮下露出一小块灰褐色眼膜，唇须各有弯向。初稿在近景下有两根须贴近画幅底边，复拍前收短下垂段，略提亮眼膜。切换 NewtCall，检查上唇抬起后细齿、须尖和下颌的间隔。
2. **看侧影**　以 NewtProfile 看低吻到颈背的坡度。侧腹褶皱从前后腿之间分出几道斜线，原本平行的横褶在肘后收窄。NewtRelic 看断足和回纹，NewtPalm 检查掌趾是否还贴地。
3. **看水位**　NewtFlood 先看露出的断足，NewtHunt 从圆口向下看到水下的掌趾。NewtReach 与 NewtPull 暂时隐藏水面以核对伸掌和回划。短片 `Saved/ArtReview/JinCi-Chenyuan-1.39.mp4` 从高水巡游切到中水划动、退水伏地和抬吻张口，四段各 3 秒。
4. **回到玩家视角**　Cistern、Wheel、Newt、Spell、Reward 依次记录入潭、操作水机、退水、地面施印和净化后的拾取点。两条路线分别检查地面净化和高台落印，再领取镇水铜楔与黑鳞蓑衣。

**实机验收**　2026 年 12 月 15 日，61 张固定画面和 41 张游玩画面通过复核。短片 1280 × 800，每秒 30 帧，逐帧解码 360 帧。两条通关路线、模拟手柄、存档迁移和四种终战组合通过。编辑器重新载入精细版地图，地图检查 0 错误、0 警告。新旧两次启动日志中仍各有 13 条 `LogAutomationTest: Error: Condition failed`，日志未指明对应的测试名。

**下一轮场景复核**　从西台望潭，水轮、石阶和墙上的水纹标记排在相近的亮度上。先看石阶长边和水面交界，再比较窗下灯影与实际灯位。用同一个高台视角看退水前后，确认湿石和反光没有盖过水轮与鼎心提示。

### 1.38 沈汀 · 凌霄

本机打开 `Saved/ArtReview/JinCi-1.38.html`。两版用相同的相机、光照和动作。旧版怀瑾保存在 `Saved/ArtReview/1.38/before`，新版凌霄保存在其上级目录。19 对图包括 13 组固定近景、3 组方形肖像和 3 组游玩画面。角色脸型、衣装和莲冠按古风青年男主的方向原创设计。怪物对照仍沿用上方的 FigJam 分区表。

1. **看轮廓**　先看 Gaze 的眉头与眼尾，再看 Profile 的鼻尖、上下唇和下颌。放大后可切换正面、侧面和回眸，对准同一处五官。第一稿下唇到下巴的转折过深，第二稿收浅唇下阴影，柔化颧骨到面颊的落差。
2. **看神态**　在 HeronRest、HeronBlink 和 HeronFocus 三张图里看眨眼、眼神与眉峰。再看短片 `Saved/ArtReview/JinCi-Lingxiao-1.38.mp4` 的第一段运镜。固定图展示三个表情端点，短片检查真实的表情过渡。
3. **看发型和衣装**　HeroBrow 看偏分与冠叶。HeroTurn 里额角的衬发盖住首稿较大的发缝，耳前仍能看见分开的细鬓。HeroCoat 看高马尾的弧线。Invocation、Step 核对抬臂与跨阶，在 Cloak、Seal 和 Start 里辨认披巾、发尾和背扣。

[模型和动作检查](PilgrimRig.md)记录了检查范围。复测新旧性能时只换角色，使用[同一机位](Performance.md)。

**1.38 复核时的盲渊巨鲵**　2026 年 12 月 15 日，放大[原板第 23 区](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1)的海报与三张水位配图。海报上巨鲵从湿黑的宽吻一直隆起到肩背，眼窝几乎埋进皮膜，吻端小齿和垂下的细须贴着水线。斜倚的青铜器有断口和向上翘起的角，铸壁有大块折线回纹，缠绕物顺着侧面垂到前腿。中水位和低水位配图里都能从上方看见圆形鼎口。正面高水位配图中，头和爪都更接近水面。

**1.38 留下的对照要点**　当时使用蚀鼎模型。NewtHead 的眼膜外轮廓像一道规则的黑缝，胡须根部多落在同一高度。NewtProfile 里侧腹褶皱在前肢上方堆成几条粗带，颈背朝吻端下降的过渡偏短。NewtRelic 里鼎壁正面的回纹较整齐，肩部的缠绕物和铸壁交界偏直。先按海报修这三处，再以 NewtFlood、NewtHunt、Newt 检查水位、前掌和鼎口的露出范围。悬空青环和鼎内水纹是游戏里的落印提示，保留其位置和辨识度。

### 1.37 圣母殿 · 照影

本机打开 `Saved/ArtReview/JinCi-1.37.html`。两版采用同一尊玄波金身和同一位怀瑾版沈汀。先看 4 组殿内细节、7 组金身与水位，再从 5 组带界面的游玩图确认落脚处。短片 `Saved/ArtReview/JinCi-Zhaoying-1.37.mp4` 从后龛、斗拱、绢灯移到侧台落水。见[场景制作与复拍](Sanctum.md)。

1. **从金冠看向两侧**　旧版 Apparition 里，右边的卷须顶端与红灯下沿相接。新灯退到柱列旁，卷须和灯之间能看见暗色木格。Shutters 近看十二瓣灯罩和灯下的细穗，Corbels 看卷叶的青绿和暗金边。
2. **从沈汀身后找退路**　Tide 左下的青环落在干台上，对侧可以看到落水。水里的窗光和橙色灯影随波纹移动。上方状态条由两行收为一行，冠尖与状态条之间露出一段梁架。Bloom 中锁定、破甲和潮次信息仍在。
3. **分辨净水和退水**　Undertow 与 Absolution 固定相机和第二潮水位，单看施楔前后的卷须、裙褶和水色。Tide 到 Clear 之间水位也在变化。水中金色轮廓只用来衬托莲座，不能逐一对应金身动作。

**1.37 留给沈汀的复核项**　Gaze 里眉形清楚，但眉头偏实，眉间到鼻梁两侧的暗线过直。Profile 中鼻尖偏尖，鼻下到上唇较平，颏尖与下颌转角短促。HeronFocus 转头时远侧眼白与内眼角的过渡生硬。下一轮保留抬起的眉峰、束发和交领，重点看眼神能否聚焦、低头和眨眼时眼皮能否贴合，再复核侧面鼻唇、下颌与颈侧的光影。

### 1.36 邑姜之影 · 玄波

本机打开 `Saved/ArtReview/JinCi-1.36.html`，切换 1.35 的浊水金身与本版玄波。9 组固定机位和 5 组带界面的游玩图采用同一套内殿、相机和沈汀模型。八件模型、材质与回读方法见[圣母殿制作记录](Sanctum.md)。

1. **冠与掌。** 对照图板第 23 区底部的邑姜分镜，用 Apparition 看金身两侧留出的空间，再切到 Diadem 和 Stillness。冠顶有一处透空，额坠落在眉心，眼睑向下收。Brocade 的圆肩与腕钏之间能分清绕肘的披帛和垂下的手指。
2. **腰下的黑水。** 首稿在灯座下露出了一大片暗裙，亮斑偏白。二稿加了含泥的暗流，但正中水面太平。三稿把主流从膝侧斜引到莲瓣前，背后另留一道回流。Undercurl 和 LotusDetail 分别看斜前方与灯座正面。画面右侧手指和高钩在特定角度仍会重叠，需结合 Brocade 看两者的间隙。
3. **破甲与净水。** 用 Descent 看俯首与冠尖。在 Undertow 与 Absolution 之间按 Q 切换，两图潮高相同。侧台的 Tide 与 Clear 另有自然退水，不能用来单独判断铜楔效果。短片 `Saved/ArtReview/JinCi-Xuanbo-1.36.mp4` 每段三秒，第四段跳到第二潮附近。四种终战组合和两种道具顺序另做流程复测。

**1.36 留给内殿的复核项**　先看 Hall。藻井下的横梁和金冠颜色接近，左右两排灯的明暗过于一致。Apparition 里画面右侧的高钩几乎碰到灯笼下缘。Tide 从侧台入镜，冠尖靠近顶部状态栏。下一轮对照晋祠圣母殿实景中的开敞空间、梁下进深和后龛明暗，优先检查高钩与红灯之间、冠尖与状态栏之间的空隙，再看两侧高台与水面反光。保留这一组旧机位作比较。

### 1.35 沈汀 · 怀瑾

打开本机的 `Saved/ArtReview/JinCi-1.35.html`，切换朗玉与怀瑾。19 组画面含 13 组固定近景、3 组方形肖像和 3 组游玩镜头。原图在 `Saved/ArtReview/1.35`，旧版在其下的 `before`。复拍方法见[行泉使沈汀](PilgrimRig.md)。

1. 先看 HeroBrow 和 HeroTurn。试作的眉头偏重，额角有几处黑缝，下唇下方像一道深线。二稿重新梳理眉毛、补齐发根，减轻唇下阴影，调整鼻根、鼻尖和颏尖的转折。对照 Gaze、Profile 和 ThreeQuarter 看日常光线下的眉弓与轮廓。耳后仍有较硬的阴影。
2. 对照 HeronRest、HeronFocus 和 HeronBlink。看褐色虹膜在凝神时露出多少，合眼时还有没有亮点。短片 `Saved/ArtReview/JinCi-Huaijin-1.35.mp4` 可看连续眨眼、转场和施印。四段各三秒，使用固定时间步长。
3. 用 HeroCoat 和 HeronSilk 看贴颈处。二稿把一圈暗边改成两片交叠的青瓷色内领。Invocation 能看到袖口水纹。用 Start、Cloak 和 Seal 看背面发冠、马尾和肩线，复核正常视距下的角色轮廓。披巾与发束仍由骨骼带动，近景保留风格化造型。

**1.35 复核时的邑姜之影**　2026 年 12 月 15 日，重新放大查看第 23 区下方海报并对读第 26 区。以屏幕方向为准，原画里右侧黑水升过手腕向内回钩，左侧低伏，膝前一股粗流扭成 S 形落向水面。闭眼和金冠见 Diadem、Stillness，披帛、露出的前臂和垂掌见 Brocade。当前 Undercurl 能看清高低钩，但膝前黑水分开过早，Lotus 正面暗裙与莲瓣占的面积较大，手指也较直。下一轮优先让黑水在膝前交叠，往下逐渐混入泥浆，留出垂指和泉滴的空隙。火焰冠芯、莲瓣与提示灯是游戏演绎。复拍落柱、第二潮和净水状态时，检查暗裙何时显露与施印提示是否清楚。模型本轮仍沿用 1.27。

### 1.34 高梁戏台 · 棂下天光

本机打开 `Saved/ArtReview/JinCi-1.34.html`。十四组对照共用朗玉版沈汀、牵丝版千手木伶和梁下井室。四组建筑和七组木伶近景比对相机位置、目标和视场角。三张游玩画面在对应阶段复拍，跟随镜头会有少量位移。

先放大 Shutter 左上角，看灯罩里最亮的一点如何过渡到橙色绢面。用 Capital 和 RailEnd 检查拱头曲线、额枋花心、铜钉和绳股。回到 Loft，看木臂能否从窗格前辨出。短片 `Saved/ArtReview/JinCi-Lingguang-1.34.mp4` 按这个顺序运镜。取景阶段不解索，动作另看 Hook、Unhook、Tension 和 Impact。参考依据、源模型及复验步骤见[高梁戏台](Rafters.md)。

### 1.33 千手木伶 · 牵丝

本机 `Saved/ArtReview/JinCi-1.33.html` 并列 1.32 的悬铃版和本轮牵丝版。七个固定镜头核对相机位置、目标和视场角。三个跟随视角按游玩阶段核对。两边都有 1.32 的沈汀和 1.25 的梁下井室。

先在 Mask 比较眉心斜裂、上挑的暗眼窝和露出暗木的冠叶。切到 Suspended 查看木背倾角、颈下长幡和各层臂展。转到 Hook 和 Unhook，原位切换两只手交替承重时同侧掌指的动作。最后从 Puppet 找到木伶下方的长幡和梁廊上的机关红结。解索进度看 Tension 与 Impact。

四段镜头保存在 `Saved/ArtReview/JinCi-Qiansi-1.33.mp4`。影片固定为每段 3 秒，末段预置已松两索并触发坠落。关卡路线、解索顺序和玩家视距另由试玩检查。源模型、材质和复验命令见[高梁戏台](Rafters.md)。

**1.33 留给戏台的复核项**　从沈汀身后的 Rafters 和 Puppet 看，梁端和悬索仍能看到平直的圆柱截面，后墙等距重复的窗格与深色木臂同色。下一轮先回看晋祠实景里的梁头、栏槛和窗棂，再调整高梁戏台的木构、透光与投影。保持井沿通行范围和两侧机关红结的辨识度。

**沈汀旧版近景**　1.33 复拍沿用朗玉。ThreeQuarter 里高马尾和青玉冠分得开，HeronRest 的虹膜上缘仍贴近眼皮，鼻梁两侧的阴影偏直。Profile 在耳后到颈侧有几条偏硬的竖向阴影。保留青年的眉峰与下颌线，重点看抬眼、侧转时的眼睑贴合、鼻唇转折和耳后发根。

### 1.32 沈汀 · 朗玉

打开本机 `Saved/ArtReview/JinCi-1.32.html` 对照霁月和朗玉。十九组中，十三组沿用原角色固定机位，三组是跟随视角，另三组是发冠和肩颈同框的方形肖像。固定机位比相机坐标、朝向和视场角，跟随视角按动作和游玩阶段对照。

第一稿的下睑在斜光下投出一道深弧，颧骨两侧的红色也太集中。调整下睑轮廓与颧面的衔接，拉长眼尾，减少眼白亮度和唇峰起伏。偏分发束下方原来能看见发根的尖角，复拍前收回发根并把额角短发拆成几组。用 HeronRest、HeronBlink 和 HeronFocus 同位复查。HeroTurn 检查耳廓、发冠与偏分，HeroCoat 检查长马尾、交领和抬肩线。

方形肖像为实机专用取景，独立设置焦距与景深。固定正侧脸和游玩画面保留原相机。短片 `Saved/ArtReview/JinCi-Langyu-1.32.mp4` 的四段运镜各三秒，动作由演示脚本触发。复拍与模型检查见[行泉使沈汀](PilgrimRig.md)。

**1.32 留给木伶的复核项**　回到 JinCi 原板第 23 区的千手木伶细节图，复查倒悬主体、裂面、木掌与指节、幡铃的比例和摆动。以 Mask、Hook、Unhook 和 Suspended 的同机位复查动作提示能否从木构背景里辨认。

### 1.31 听水潭 · 石岸水影

本机 `Saved/ArtReview/JinCi-1.31.html` 的前五组为潭岸专用镜头。先保持视角不动，切换满潭、半潭与干池，比较灯影、机座石缝和露出水面的金边。首版半潭的朱柱倒影接到灰石柱根，干池苔斑过密，旧水痕几乎不可见。复拍时把柱根单独着色，打散苔斑，在两档旧水线下补深色洇痕。第四组查看莲瓣旁的垂叶，第五组从阶下检查木梁及四处柱脚。

再看九组巨鲵近景与五组游玩镜头。巨鲵沿用 1.30 蚀鼎版，按第 23 区分镜检查满水潜游、半水追声和低水伏地。NewtReach 与 NewtPull 为观察划水动作临时隐藏潭面。四段实机短片保存在 `Saved/ArtReview/JinCi-Tarn-1.31.mp4`，每段三秒，镜头和水机进度由演示脚本控制。

**1.31 记录的沈汀问题**　正脸的下眼睑太平，嘴角与颧面缺少明暗层次。侧脸下唇到下颌的转折偏硬，额前主发束和颈侧马尾仍有大片相同的暗色。以 Gaze、Profile 和 ThreeQuarter 对照年轻男主的眉眼、唇峰、下颌与颈线。用眨眼、凝神和施印动作复查两侧眼睑与额发。

### 1.30 溺泉守 · 蚀鼎

本机 `Saved/ArtReview/JinCi-1.30.html` 比较 1.29 与 1.30 的九个独立机位和五个游玩镜头。先看 NewtRelic 与 NewtHead。原先几乎等距的须根像嵌在唇缘的铜钮，额头横棱过密。复拍时改成从上唇长出的细须，调整眼窝与颊褶的过渡，压低额头。侧面第一稿的两道腹褶起伏一致，终稿分开两道褶的转折位置，压暗褶底。

打开 `Saved/ArtReview/JinCi-Deep-1.30.mp4` 对比高水潜游、中水追声、排水和伏地预警。每段三秒，四个镜头沿用 1.21 时的相机和时序。排水由测试脚本驱动。复现入口见[听水潭](Grotto.md)。

1.30 复核时记录的场景重点是听水潭的石台、水线和柱脚。当前近景里，怪物身后的台阶和地砖过于整齐干净，满水到退水的湿痕缺乏连续变化。以晋祠鱼沼周边的石色、岸边反光和旧石接缝为材质参考，地下水宫延续原创设定。检查轮机与高台落印的视线。

### 1.29 沈汀 · 霁月

本机 `Saved/ArtReview/JinCi-1.29.html` 收录佩珩与霁月的 16 组新旧对照。Gaze 看瞳孔落点、眉头过渡和额发。Profile 看鼻尖、下唇、下颌与耳廓。HeronRest、HeronBlink 和 HeronFocus 保持同一机位，确认眼睑覆盖虹膜，斜发经过眉尾时不挡视线。HeronSilk 与 ThreeQuarter 看朱边内襟和肩颈，抬臂时检查飞鹭与下颌的位置。Ponytail 和 Cloak 检查马尾、披巾与背扣。

`Saved/ArtReview/JinCi-Jiyue-1.29.mp4` 收录四段实机运镜，每段 3 秒。第一段看额发和眼睛，第二段从侧面回到脸前，第三段施印和回响，末段看交领和侧脸。源模型、蒙皮、眉眼与发束检查见[行泉使](PilgrimRig.md)。

下轮怪物复核回到 [FigJam 第 23 区](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 的盲渊巨鲵图板。对照原画和 NewtHead、NewtRelic、NewtCall、NewtFlood，先确认退化眼窝、吻须、鳃褶与背部残鼎在不同水位下的轮廓，再决定要改的网格和材质。

### 1.28 圣母殿 · 帷影听潮

[内殿模型与材质](Sanctum.md)和 1.27 版金身一起复拍。Niche 看后龛和束帷，Corbels 看栌斗与出挑的拱臂，Shutters 看槛窗与灯笼，Spill 看第二潮溢流。旧版侧台水面留下一道垂直断面，初稿的瀑面中段也有一条横向分色线。复拍前将着色改为沿落差流动的细纹，泡沫随坡面与入水深度变化。窗纸在初稿里接近实墙，调整透光后能分清灯笼后的菱格和直棂。

回看沈汀的 Gaze、Profile、ThreeQuarter，眼神依旧偏直，眉峰到眉尾的粗细变化较小，嘴角左右过于一致。侧面从额顶到束发根的发束像一整片，正脸鬓发末端呈等距尖角。1.29 轮到角色时先看上睑包覆、虹膜视线、眉尾与唇角，再细分鬓发和后脑的发流。保留青年男主的利落下颌与肩线，用 HeronBlink、HeronFocus、Invocation 和转身动作复验。

### 1.27 邑姜之影 · 浊水金身

本机 `Saved/ArtReview/JinCi-1.27.html` 收录八组固定机位和四组带界面的游玩图。Apparition 核对冠尖、肩线和双手，Diadem 与 Stillness 看火焰分枝、额环和闭目表情，Brocade 放大指节、手镯和两侧回帛。Undercurl 看膝头和泉滴之间的暗流。Descent 检查落柱位置。用 Q 在 Undertow 与 Absolution 之间切换，比较同潮高下黑水与衣裙的变化。

`Saved/ArtReview/JinCi-Lotus-1.27.mp4` 从正面坐姿绕到金面，6.8 秒触发落柱，10 秒投入铜楔。画面按四段固定镜头录制，每段三秒。第四段跳到第二潮附近，完整交锋与两种道具顺序另行复测。[建模与复拍](Sanctum.md)中区分了图板可见细节和本作选择。

1.27 复核时，圣母殿内有几处干扰视线。金冠背后横梁的亮边与冠叶相接，远处壁板的水纹也会和高卷须重叠。Tide 画面中，侧台与中央水面交界处有一条笔直的高差，顶端提示条遮住部分冠尖。参考真实晋祠的室内进深和柱梁关系，在 Hall、Brocade、Undertow 和 Tide 四个视角确认明暗分层、人物轮廓与水线。

### 1.26 沈汀 · 佩珩

本机 `Saved/ArtReview/JinCi-1.26.html` 展示 1.25 和 1.26 的十个固定机位与两个游玩视角。先用 Gaze、Profile 和 ThreeQuarter 比较两侧眉峰、鼻唇与下颌。放大 HeronRest 后在合眼和凝神之间切换，留意虹膜和高光有没有从眼睑边缘透出。HeronSilk 看交领旁的鹭鸟和盘扣，Invocation 检查手臂抬起后的肩线。Ponytail 和 Cloak 看背后的发梢和朱巾，Costume 和 Start 看腰佩、下摆与背影。

四段连续动作见 `Saved/ArtReview/JinCi-Heng-1.26.mp4`。录制使用 1.23 的四段镜头路径，每段 3 秒。第一段贴近眉眼，第二段从侧面绕到脸前，第三段触发施印与回响，最后一段看衣襟、耳前碎发和发冠。录制与 FBX 复验见[角色源文件说明](PilgrimRig.md)。

这一轮在施印和收手时能看到鬓发、肩袖和下颌之间的间距。披蓑衣后，后视机位仍可辨认左侧朱巾和马尾。发尾与衣片沿用已有的骨骼混合，快速转身时仍需观察。腰佩在全身镜头中偏小，玉簪坠和腰佩尚无独立摆动。

1.26 复核时发现邑姜之影仍有两处待改。Apparition 中胸甲、袖缘与手掌在同一片金色里，Undertow 中膝前卷须的边缘也容易互相遮住。对照 FigJam 第 23 区的原图与第 26 区的阶段设定，核对垂掌手势、披帛的走向和黑水的形态，给莲前的提示保留空隙。

### 1.25 梁下听泉

打开本机 `Saved/ArtReview/JinCi-1.25.html`，在相同机位叠看 1.24 和 1.25。另有 12 秒的 `JinCi-Well-1.25.mp4`。前四组是独立的井下镜头，沿用上表的近景与游玩图总数。复拍命令见[高梁戏台](Rafters.md)。

| 镜头 | 比对位置 |
| --- | --- |
| WellHall、WellBent | 从臂下看石柱是否入水，转到柱头检查承梁、彩绘、隔扇和灯罩。 |
| WellPool、WellFall | 低机位看方灯与柱影的摆动。末段检查第三索松开 1.10 秒时木臂与水线的间距，再看连续镜头中的两次入水。 |
| Suspended、Tension、Impact | 检查旧铃、手指和配重能否从井壁前分离出来，保留原来的双环。 |
| Rafters、Puppet、Rain | 在实际视距找木伶和红结，确认井灯没有掩盖浊雨落区。 |

复查沈汀时，Gaze 里的眼白偏灰，虹膜高光很小，正面两边眉头和鼻梁之间的阴影连成一片。Profile 中下唇下方到颏尖转折较直，马尾根部和后脑有成排的大块发束。下一轮先在 Gaze、Profile、ThreeQuarter 调整眼神、唇颏和发束疏密，再用 HeronBlink、Invocation、Ponytail 检查眼睑、衣领、发束与肩颈。

### 1.24 千手木伶 · 悬铃

打开本机 `Saved/ArtReview/JinCi-1.24.html`，可切换 1.23 与 1.24 的七组特写和三组游玩图。先在 Suspended 中沿关节向外数手臂，再切到 Puppet 检查背后梁架能否与木臂分开。放大 Hook 后切换 Unhook，可保持倍率和中心位置不变，直接查看拇指与梁底的间隙。游玩图保留界面和角色，画面受角色移动与跟随镜头影响。

`Saved/ArtReview/JinCi-Nuo-1.24.mp4` 依次拍摄倒悬、攀梁、笑面与坠落。每段 3 秒，最后一段预置解索状态。触发顺序、实际解索与返程由正面和绕后路线另验。可用 `bash Tools/nuo_reel.sh Saved/ArtReview/Nuo-take2.mp4` 重新录制。

游玩机位里，偏白的笑面和浅色臂棱已经能从梁架中分辨出来，画面左侧的一组挂件仍会被沈汀的马尾局部遮住。第 347 帧前后能看到井内斜撑后方一片均匀的灰面，坠落深度较难判断。下一轮场景优先检查三层环廊下方的梁架衔接、水面倒影和远近明暗，避免妨碍地面红圈、悬索与角色的轮廓。以 Puppet、Rain、Impact 和坠落末帧为对照。梁廊的形制为玩法设计，参考晋祠实景时应标明史实与虚构部分。

### 1.23 沈汀 · 岚影

本机 `Saved/ArtReview/JinCi-1.23.html` 收录 1.22 和 1.23 共 15 组对照。先看 Gaze 的眉峰与颏部，再切到 Profile 和 ThreeQuarter 检查耳前发梢与颈侧的间距。放大 HeronRest 后直接切换合眼、凝神，核对眼睑和虹膜。回到 Costume 看腰线、袖宽与袍长，最后在 Bridge 与 Cloak 看游玩视角的轮廓。

四段实机镜头见 `Saved/ArtReview/JinCi-Lan-1.23.mp4`。用 `bash Tools/lan_reel.sh Saved/ArtReview/Lan-take2.mp4` 可录制另一条。第一段贴近眉眼，第二段从耳侧绕到脸前，第三段演示施印与回响，第四段看领口、侧鬓和束发。镜头按预设轨迹移动，表情和上肢动作由角色控制器驱动。复拍静帧用 `-JinCiPortraits -JinCiJadeStudy`，加 `-JinCiOldYun` 可在同一版本回看云冠。

**本轮观察**　Gaze 的额发与眉峰之间留出了空隙，Profile 能看到耳前渐短的发绺。HeronRest 下眼睑的过渡比试作柔和，侧面下唇的亮边缩小。肩袖与上臂一起抬起。蓑衣覆盖后背中段，朱巾仍向一侧垂下。急转中的袍摆和披巾仍需动态检查。

从 Rafters 与 Puppet 看，千手木伶的面具能与梁架区分，木臂和背后的木格都呈深棕色，远处较难辨认手臂的分节和肘下小铃。本机 1.23 目录保留七张木伶近景和三张游玩图。下次先对照第 23 区原画和第 25 区设定，核对木臂姿态、面具裂纹、幡铃与背景的明暗，再查红结和浊雨落点能否从角色身后看清。

### 1.22 圣母殿 · 八龙绕柱

本机 `Saved/ArtReview/JinCi-1.22.html` 可逐幅叠看 15 组画面。柱列全景和五张近景用本版的 `-JinCiOldColumns` 重拍旧模型，另九组取自先前的 1.21 实拍。两版门洞用同机位切换闭门、守门与通行。影片 `Saved/ArtReview/JinCi-ChiLong-1.22.mp4` 以四段镜头从鱼沼移到龙首、探爪和北侧仰首的木龙，运行 `bash Tools/chilong_reel.sh` 可复拍。柱雕本身固定，镜头由预设轨迹控制。[实景与游戏改编](Detail.md)另列柱位、材质和分级。

**本轮观察**　ChiHead 正面能看清鼻梁两侧的眼窝，ChiReach 能读出上仰的口鼻和分开的两指。Bridge 的守卫轮廓和 Sluice 的引流提示都可辨认。沈汀沿用云冠版。Profile 中耳前发际的边缘偏齐，下颌接入颈部的转折较硬。HeronRest 中双眼高光可见，眼睑和唇线粗细变化仍少。下轮同机位复核时，先看这几处，再用 Face 和 ThreeQuarter 检查从半身距离能否读出眼神。

### 1.21 溺泉守 · 盲渊巨鲵

本机 `Saved/ArtReview/JinCi-1.21.html` 对照 1.20 和 1.21 的九组近景、五组游玩画面。切换闭口和张口看眼窝、齿尖与须根。中水追声可切换正常水面、隐藏水面的前伸和回划。退水后将鼎足与悬环的间隔和地面施印提示一起检查。影片 `Saved/ArtReview/JinCi-Abyss-1.21.mp4` 为四段测试镜头，共 12 秒。使用 `bash Tools/abyss_reel.sh` 复拍。

### 1.20 沈汀 · 云冠

本机 `Saved/ArtReview/JinCi-1.20.html` 提供 15 组原图，可在同一画面左右拖动比较 1.19 与 1.20。Gaze 对照鬓角、剑眉和颧面，Profile 看鼻尖与颏下。三张神态照取自相同机位，先对照合眼边缘，再检查睁眼时瞳孔和反光。HeronSilk、Invocation 和 Ponytail 用于观察飞鹭云肩、交领、抬臂与马尾。穿蓑衣后另看 Cloak。

使用原有的 `-JinCiPortraits -JinCiJadeStudy` 可只拍 12 张角色特写，加载的是当前游戏网格。用 `bash Tools/yun_reel.sh Saved/ArtReview/Yun-take2.mp4` 录制 12 秒实机片段，传入未占用的文件名。1.17 的旧版影片保留在原位置。

### 1.19 周柏 · 殿北树影

本机 `Saved/ArtReview/JinCi-1.19.html` 提供 16 组对照。四个古柏镜头均用 1.19 的光照复拍，旧树加 `-JinCiOldCypress`。其余十二组跨版本对比包括日照、地被和树木的共同变化。用 `-JinCiPortraits -JinCiQinianStudy` 只拍满水鱼沼、南廊和殿北四张特写。完整复拍含 55 个美术机位、41 张游玩图。用 `bash Tools/qinian_reel.sh Saved/ArtReview/Qinian-take2.mp4` 录制四段独立运镜，指定未用过的输出路径。

### 1.18 邑姜之影 · 金身与黑水

本机 `Saved/ArtReview/JinCi-1.18.html` 提供 11 组新旧画面对照。完整复拍含 51 个美术机位和 41 张游玩图。单独在 `-JinCiPortraits` 后加 `-JinCiRegaliaStudy` 可快速检查八个邑姜镜头。用 `bash Tools/regalia_reel.sh` 复拍 12 秒演示，默认成片在 `Saved/ArtReview/JinCi-Regalia-1.18.mp4`。已有同名成片时，请在脚本名后指定新的输出路径，例如 `bash Tools/regalia_reel.sh Saved/ArtReview/Regalia-take2.mp4`。演示使用固定时间步长，最后一段跳至第二潮附近，用于观察净水过程。完整路线和终战组合另行测试。

### 1.17 沈汀 · 正侧脸与衣领

上一版的眉毛在近景里压成了色块，眼白过亮。对照 HeronRest 和 HeronFocus，检查眉毛根部的疏密、上睑投影和眉头收拢后的眼神。HeronBlink 用来检查闭眼时的内外眼角和睫毛。Gaze、Profile、ThreeQuarter 分别核对正面比例、唇下到颏部的转折和发冠轮廓。主角采用本作原创的古风青年造型，怪物仍按上表逐一对照 FigJam。

试装时额发有横向亮纹，领口在锁骨下截断。发丝高光改为沿头部弧度展开，白色内襟从后颈绕到胸前，外襟沿肩后收进朱巾。HeronSilk 检查领缘，Invocation 查看手臂抬起时的肩甲和下颌，Costume 核对全身比例，Ponytail 和 Cloak 核对披巾与背扣。马尾末梢部分搭在背扣上缘。未增加发丝或衣料的物理碰撞。

本机 `Saved/ArtReview/JinCi-1.17.html` 可拖动比较新旧造型。用 `bash Tools/jade_reel.sh` 复拍 12 秒连续运镜。需要快速核对 12 张角色特写时，在独立游戏的 `-JinCiPortraits` 后加 `-JinCiJadeStudy`，图像位于 `Saved/`。完整验收仍用 `bash Tools/jinci.sh portraits`。
