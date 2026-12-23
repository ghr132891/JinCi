# 高梁戏台 · 木伶与三悬索

[Blender 源文件](JinCi_Rafters.blend)　·　[UE 资源目录](../Content/Rafters)　·　[造型与导出脚本](../Tools/rafters.py)　·　[导入和回读](../Tools/rafters_import.py)

## 1.294 丹彩 · 入廊彩绘与首轮预警

从地下水宫取得铜楔，乘升降台返回庭院，经风眼进入梁廊。进入时看木伶两侧的斗拱、彩绘栏板和窗格，转向北索，确认落雨倒计时与地面标记一起出现。入口处可以撤回，解索仍按原有规则进行。

此前构件数与碰撞检查全部通过时，墙面仍可能短暂显示灰格。Mac 上以 UE 5.9 编辑器的独立游戏模式运行时，在进入水宫深处或开放上层风眼后，[角色逻辑](../Source/JinCi/Court.cpp)会从已加载的[梁廊构件](../Source/JinCi/RafterGallery.cpp)中找出当前使用的材质。提前准备时每帧最多请求一个材质，跳过正在编译的网格和已经发出请求的材质。入廊时重新扫描全部构件，补齐在接近过程中尚未就绪的网格所用材质。没有新增网格、常驻场景或存档字段。

[首轮预警](../Source/JinCi/HighRoute.cpp)在原有转场结束后复查入口材质。只有人物仍在入口、脚下有支撑且没有开始解索时，才会为未就绪的材质暂缓首次巡逻和预警，最多 1.5 秒。恢复时最多扣除 1/30 秒。正常就绪、离开入口和后续回合沿用原计时。这个保护用于编辑器开发环境。打包游戏沿用原有逻辑。

### 丹彩复测

关闭编辑器，使用安装了 Pillow 的 Python 环境。在工程根目录串行执行，保留现有存档。检查 1400 × 850 的鱼沼开场门扇、梁廊入场斗拱、落雨栏板和初次预警日志。

```sh
bash Tools/jinci.sh build
for job in test sneak archive endings proof; do
    bash Tools/jinci.sh "$job" || break
done
python3 -B Tools/check_playtest.py --scene --paint
```

复查默认异步启动时，可用下列命令在独立目录重跑同一组机位。对照版本加 `-JinCiOldDancai`，使用不同的输出目录。日常的 `proof` 脚本会关闭异步着色器编译，两种启动条件要分别记录。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
out="$PWD/Saved/Dancai/Study$(date +%Y%m%d%H%M%S)"
mkdir -p "$out"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  /Game/Maps/L_JinCi_Detail -game -DisablePython -nosound -unattended -NoSplash \
  -NoLiveCoding -NoScreenMessages -stdout -FullStdOutLogOutput -ModelContextProtocolPort=8602 \
  -windowed -ResX=1400 -ResY=850 "-UserDir=$out" -JinCiProof > "$out/proof.txt" 2>&1
```

在同一台 Mac 上，集中请求 16 个材质的两次耗时分别为 11.103 和 55.456 毫秒。分帧后的默认异步回放在第 651 至 666 帧各提交一次请求，单帧请求最高耗时 4.642 毫秒，进入梁廊时复查用时 0.110 毫秒，已无待编译材质，未额外等待。这里只统计材质准备函数的用时，机器负载和缓存状态会影响结果。

对照版和分帧版在这次回放中都能看到彩绘。集中请求版曾在首个机位出现灰格，发生在梁廊预备之前。已增加鱼沼左右门扇颜色检查，分帧版复拍通过。尚未排除冷启动或重负载时首帧仍有占位材质的可能。

## 1.237 翎隙 · 穿过羽翼的视线

从南索按 S 退回转角时，羽人会经过镜头与角色之间。垂绶第 343–348 帧能看到羽人背部挡住角色的头和肩。借用[透林](../Tools/toulin_bark.py)的投影方法，以实时相机和角色胸口为两端，先把竖直躯干投影到与视线垂直的平面，再按深度缩放开口。只对前景羽人的局部像素做筛选，边缘逐渐过渡。镜头绕到正面、角色离开或切到独立机位后恢复。阴影深度通道保留完整轮廓。

[生成脚本](../Tools/lingxi_import.py)按原来 SM_Feather 的六个材质槽复制材质，给副本连接遮罩。保留原有网格、着色、预警和判定。[运行时](../Source/JinCi/RafterGallery.cpp)为两名羽人共用六个动态实例，按槽名绑定。任何一个副本缺失则保留整套原材质。开发参数 `-JinCiOldLingxi` 可恢复原有遮挡。

```sh
"$UE" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiLingxiCheck -run=pythonscript -script="$PWD/Tools/lingxi_import.py" -unattended -nullrhi -nosound -nop4 -NoShaderCompile -NoLiveCoding
bash Tools/guilian_study.sh --lingxi 新批次 views
python3 -B Tools/lingxi_check.py Saved/Lingxi/新批次 views
```

UE 指向 5.9 编辑器。缺少材质时先以 `-JinCiLingxiApply` 创建，再以 Check 读回。两处 views 同时换成 keys 或 timing 分别验证操作和帧耗。每次用新批次名，Python 环境同垂绶。

**同路线对照**　1280 × 800 各录制 480 帧。使用相同的 A、W、E、S、D 操作，新旧两版的位置、生命、蓄力、解扣和重进状态一致。第 343 帧，角色附近的矩形区域内有 30,753 个像素变化，两侧翼尖所在区域为 0 个。第 348 帧对应为 17,594 个和 0 个。第 370 帧羽人飞离后，场景区域只剩 9 个变化像素。阈值为任一 RGB 通道相差超过 12。实机回看可辨识角色头肩，仍能看到两翼和地面警示。筛选边缘在快速运动时能看到少量点状过渡。

**近身帧耗**　1920 × 1080 开发版固定视角，两名羽人中一名处在角色与相机之间。每次采集 220 帧，舍去前 60 帧。以毫秒为单位记录。两轮新版帧耗中位数的平均值比旧版高约 0.57 毫秒。这个近身场景仍未达到每帧 16.67 毫秒的目标。

| 顺序 | 帧耗中位数 | 帧耗 P95 | GPU 中位数 |
| --- | ---: | ---: | ---: |
| 垂绶 01 | 23.98 | 26.51 | 23.53 |
| 翎隙 02 | 25.31 | 29.72 | 25.02 |
| 翎隙 03 | 24.59 | 26.54 | 24.23 |
| 垂绶 04 | 24.79 | 28.05 | 24.35 |

**整版回归**　余铃、垂绶和翎隙一起构建。16 组 C++ 用例和 278 项 Python 测试通过。键鼠复测覆盖乘风、拓印、梁廊解索、莲心岔路、上下层石阶、退水和侧门。两条主线走法、独立存档写入与读回、四种终战、植被分区加载和 41 张独立实机截图检查通过。以上均为 UE 5.9 开发环境的结果，未测试发行包。

## 1.236 垂绶 · 梁廊的三枚铃穗

从风铃拓印案沿上层木台进入东廊，原版任务栏只有「沿回廊解开三索，顺序不限」。原来的铃穗升起 0.54 秒后消失，在对面的回廊看不清地面的小环。[三索设计](../Design/02-关卡与谜题.md)写到解扣后要留下垂带。保留原铃穗的眼孔、摆动和收索动画，将朱红短带挂在铃的上端。解扣 0.14 秒后，两条青绿长带开始从梁下垂落，0.63 秒展开。三处共 15,552 个三角形，包含两种状态。新网格不参与碰撞、导航或投影。

**织物**　沿用[风眼网格](../Source/JinCi/Fengsui.cpp)和本页廊枋的朱青配色。首轮复拍时风眼材质的流光扫过整条绶带，看起来像亮塑料。改用独立的[织锦材质](../Tools/chuishou_import.py)，按各自的长宽比铺设四瓣花、菱格暗纹和金线，近处以法线压出卷边和经纬。远处随像素覆盖面积淡去细线。两幅绢从同一铜扣垂下，长度、扭转角与风动相位不同。装饰和机关均为游戏设计。

**操作**　[转向判断](../Source/JinCi/Chuishou.h)沿东廊和南北两条实心木廊分别求方向。进门时按 D 往北、按 A 往南，镜头转过半圈后相反。与廊道夹角过大时不显示直行键。转角之后标出距离，站稳才提示长按 E。进入浊雨伤害范围优先提示退开。三处解索沿用原有判定，未新增存档字段。

**复测**　在工程根目录使用下列命令，UE 指向 5.9 编辑器。项目已带材质，缺失时改用 `-JinCiChuishouApply` 生成，再换回 Check 独立读回。检查脚本使用 NumPy 和 Pillow。将两处 views 一起换成 keys 或 timing 可分别验证键鼠和帧耗，每轮换新批次名。开发开关 `-JinCiOldChuishou` 恢复原有外观和提示。

```sh
"$UE" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiChuishouCheck -run=pythonscript -script="$PWD/Tools/chuishou_import.py" -unattended -nullrhi -nosound -nop4 -NoShaderCompile -NoLiveCoding
bash Tools/guilian_study.sh --chuishou 新批次 views
python3 -B Tools/chuishou_check.py Saved/Chuishou/新批次 views
```

同路线各 480 帧，1280 × 800，每秒 30 帧。第 87 帧从南侧转角看到 11.0 米的距离提示。第一次短按后松开，蓄力清零。第二次长按时第 195 帧被羽人击中，生命从 100 降至 85，蓄力从 0.333 秒归零。保持按住 E，第 226 帧解开南索。重复长按仍只有南索解开。第 440 帧撤回平台，第 462 帧重新进入，三处均恢复原状。两版位置、伤害和解扣时机一致，无写档。第 293 帧在中部区域核对，新增青色像素 19,279 个，解扣前第 225 帧为 43 个。按 RGB 任一通道变化超过 12、绿比红高出 21 以上、蓝比红高出 12 以上计数。

**南索帧耗**　1920 × 1080 南索固定机位，每轮从 220 帧中取末尾 160 帧。首批采集四次，第三次 P95 为 39.86 毫秒，采集脚本在最后一个进程退出后因运行中修改脚本报错。单独检查四份日志和 CSV 均完整。用最终脚本重新采集四次，结果如下，单位为毫秒。第二批未重现首批的高峰，尚不能排除偶发卡顿。

| 顺序 | 帧耗中位数 | 帧耗 P95 | GPU 中位数 |
| --- | ---: | ---: | ---: |
| 余铃 01 | 17.18 | 18.73 | 16.67 |
| 垂绶 02 | 17.36 | 19.83 | 17.10 |
| 垂绶 03 | 17.01 | 18.30 | 16.61 |
| 余铃 04 | 16.89 | 18.43 | 16.51 |

## 1.43　高梁戏台 · 廊影

[Blender 装配](JinCi_Langying.blend) · [UE 资产](../Content/Langying) · [拼板](../Tools/langying_boards.py) · [临井彩枋](../Tools/langying_fascia.py) · [柱础](../Tools/langying_plinth.py) · [材质与回读](../Tools/langying_import.py)

### 回廊取材

[水镜台周围的走廊](https://sc.people.com.cn/n2/2024/1008/c345167-41000017.html)和[戏台雕饰与彩画](https://m.fx361.com/news/2019/0313/4879053.html)给了回廊两条线索。穿行时视线要能越过柱间，近看要能辨出彩绘的层次。保持窗墙、灯位与梁架的节奏，在井口下沿做一层蓝绿卷叶，最亮的朱色仍留给窗前的红绳结。

[鱼沼飞梁石础的莲瓣纹](https://www.thepaper.cn/newsDetail_forward_17472317)借到戏台柱下。这里的十二瓣构图、铜件、廊板排布和中央深井均为游戏设计，不能当作水镜台的测绘复原。木伶依据及原图与演绎之间的界限见下节。

### 模型与材质

| UE 首级网格 | 单件三角面 | 件数 | 局部结构 |
| --- | ---: | ---: | --- |
| LangyingLong | 17,648 | 2 | 每面 102 块板，长廊两端包住转角 |
| LangyingShort | 8,828 | 2 | 每面 52 块板，端头接长廊 |
| LangyingFascia | 3,408 | 28 | 长边各八段，短边各六段 |
| LangyingBent | 11,464 | 22 | 保持上架与出檐位置，重做铜箍与莲瓣石础 |

四组按实际件数合计 400,584 个三角面。导出前以名义板宽校验覆盖与重叠，含 48 厘米宽的井沿，共 468 平方米。板缝和边角倒圆不计入平面划分。长板沿木纹展开纹理，每板错开起点，保留细缝、端钉与背光处的积灰。石材、漆木、铜饰和雕花使用原有工程纹理，按部位控制磨损和粗糙度。暗部用材质轻微提亮，未增加灯光或改变原有光照参数。

新增的装饰网格关闭碰撞。板缝不切割行走平面，井沿探出部分在踩踏面下方至少 12 厘米。距地 49 厘米内的柱脚保留在一米见方的投影内。沿用标高 4,600 厘米的走廊与原有 40 个实体碰撞盒、42 个相机阻挡盒。临井彩枋位于廊板阴影内，关闭自身投影。实测静态装配减少 636 件，平均帧时多 0.19 毫秒，见[性能记录](Performance.md)。

### 复拍与重建

开发版用 `-JinCiOldLangying` 单独恢复旧廊面和柱础。下列命令需指定空闲输出位置。版本对照图和影片的机位说明见[美术复核](CharacterReview.md)。

```bash
bash Tools/langying_study.sh Saved/Langying/check-old old
bash Tools/langying_study.sh Saved/Langying/check-new new
bash Tools/langying_reel.sh Saved/Langying/check.mp4
```

下列命令先在 `Saved/Langying/mesh` 导出临时装配，再只读核对项目中的四种网格和五种材质。首次补齐缺失资产时才给 UE 加 `-JinCiLangyingApply`。已存在的手改资产需另行保留。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/langying.py -- --draft
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/langying_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

## 1.42　千手木伶 · 弦音

[Blender 装配](JinCi_Xianyin.blend) · [UE 资产](../Content/Xianyin) · [面具](../Tools/xianyin_mask.py) · [臂掌](../Tools/xianyin_limb.py) · [木背与长幡](../Tools/xianyin_thorax.py) · [幡铃](../Tools/xianyin_votive.py) · [材质与回读](../Tools/xianyin_import.py)

### 对照原画

2026 年 12 月 15 日重新放大 [JinCi 白板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1)第 23 区木伶海报、面具、手臂、铃的局部小图和三索阶段图。结合第 25 区设定，在倒悬全身和扣梁近景之间往返核对。

| 原图可辨特征 | 在游戏中如何塑造 | 复核画面 |
| --- | --- | --- |
| 铜冠紧贴头部，眉眼斜挑，笑面残破 | 冠顶从局部高度 87 厘米降到 71 厘米。眼睑上翻，口角一高一低，缺粉处露出褐色木底。冠缘卷叶、玉饰、斜裂和眼下朱线另画 | Mask |
| 木背沿悬索弓起，木臂细长，指尖绕梁 | 露出顺着脊背转向的榆木肋条，四道窄箍下留暗缝。双槽臂杆套入木轮，关节加铜轴和缠绳。五个指根仍在原抓握位置 | Suspended、Hook、Unhook |
| 肘下有旧铃、圆坠和破幡，面下有一幅长幡 | 铃口做成高低起伏的喇叭形，悬方孔钱和青绿色水滴。长幡两面画眼纹、三枚掌印，断边偏向一侧。墨迹为自绘，未辨读原字 | Filigree、Mask、Puppet |
| 梁下攀行，解索后配重倾倒 | 游戏中保留六对手，上两手交替承重，余臂抬起提示浊雨。配重和后续设柱任务分开。木伶仍只在井上方短程换手 | Tension、Impact、Rain |

木纹沿臂杆的局部轴向延伸。近看有深色裂缝与细纤维，远看按像素覆盖范围削弱细纹。粉面叠加积灰与磨损，铜箍保留青锈和擦亮的窄边。赭黄幡布随褶皱变暗。四个材质共享模型局部坐标，只有幡布开启双面。沿用牵丝版灯位和照度。

### 装配和验证

| UE 首级网格 | 单件三角面 | 实例上限 |
| --- | ---: | ---: |
| XianyinBody | 61,642 | 1 |
| XianyinMask | 77,992 | 1 |
| XianyinLink | 4,484 | 24 |
| XianyinHand、XianyinLeft | 2,544 | 各 6 |
| XianyinPin | 276 | 126 |
| XianyinNail | 364 | 60 |
| XianyinSilk | 6,060 | 1 |
| XianyinVotive | 7,766 | 6 |
| XianyinDew | 92 | 12 |
| 复用 MulingWeight | 51,240 | 1 |

按 UE 回读的首级网格与全数水滴计，连配重由 455,572 减至 439,394 个三角面，减少 3.55%。面具在 Blender 源文件中为 78,000 面，UE 首级少 8 面。仍用原有的实例分组和[关节表](../Source/JinCi/TheatrePose.h)。装饰模型关闭碰撞，保留原 40 个实体碰撞盒和 42 个相机阻挡盒。

[挂件检测](../Tools/nuo_clearance.py)用静止 1 个、活动 288 个和坠落 336 个姿势，均未检出相交。检测的是颈下长幡与肘下挂件在挂点下方的表面，逐姿势与面具、臂杆、掌指和其他挂件比较。没有检查配重与场景、挂点、完全包裹和两帧之间的穿插。幡布由网格褶皱与整体摆动表现，尚无逐点布料模拟。

另用开发参数 `-JinCiPortraits -JinCiTheatreStudy -JinCiQiansiReach` 复查第 6.333 秒的极限抓点。侧倾 11.916°，左手承重系数 1.00，两腕误差均为 0.000000 厘米。这个开关会固定姿势，正式对照截图只使用常规拍摄模式。

**指尖和攀梁**　手腕到位时，首稿的第三指尖仍进入攀梁的外包圆柱 0.67 毫米。把末节末端中心的局部横坐标从 1.36 改到 1.26，保留指根、腕骨和换手时序。[掌指净空检查](../Tools/xianyin_grip.py)将手掌与全部指节的三角面投影到垂直于攀梁的平面，与半径 12 厘米的圆比较。每秒取 60 个样本，6 秒周期含起止点共 361 个时刻，两手最近处均距圆柱 1.66 毫米。只检查未坠落时无缠绳的梁中段，未模拟指面受力。

### 复拍与重建

1.43 起，复拍弦音版用 `-JinCiOldLangying`，复拍牵丝版用 `-JinCiOldQiansi`。两边均恢复 1.42 的回廊，井室、上层木构和光照保持一致。用 `bash Tools/jinci.sh rafters` 进高梁，`bash Tools/xianyin_reel.sh` 录四段实机短片，已有同名文件时传入新的输出路径。对照页与性能数据见[美术复核](CharacterReview.md)和[帧时记录](Performance.md)。

以下命令导出临时装配、做动态抽检并只读核对 UE 库内已有的十件网格和四种材质。仅在首次补齐缺失资源时加 `-JinCiXianyinApply`。不要用导出结果覆盖已有手工修改。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/xianyin.py -- --draft
"$B" -b Saved/Xianyin/mesh/Xianyin.blend --python-exit-code 1 -P Tools/nuo_clearance.py -- --xianyin
"$B" -b Saved/Xianyin/mesh/Xianyin.blend --python-exit-code 1 -P Tools/xianyin_grip.py -- --xianyin
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/xianyin_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

回读成功会输出 `JC_XIANYIN_OK apply=0`。

## 1.34　高梁戏台 · 棂下天光

[Blender 装配](JinCi_Lingguang.blend) · [UE 模型与材质](../Content/Lingguang) · [拼装和导出](../Tools/lingguang.py) · [材质图与回读](../Tools/lingguang_import.py) · [关卡装配](../Source/JinCi/RafterGallery.cpp)

### 从戏台望向井口

从梁廊入口看，旧版后墙的木板和暗色的木臂叠在一起。新版把菱花抬到窗上沿，中段的细直棂之间露出雾青色窗纸。原有十二只灯笼保留流苏和竹骨，另给灯罩一层有经纬纹的透光绢。绢面中心偏橙，上下缘逐渐转红。首轮近景里，灯罩下方和伸到井心的两道梁头出现白斑。将灯光移离绢面，把攀梁上方两盏补光向侧面移开，镜头里的梁端可以看清金线和木纹。

[广东工业大学的晋祠资料](https://jianzhushi.gdut.edu.cn/info/1182/1298.htm)说明献殿用直棂栅栏围合敞开的空间，这里借用它的疏密关系。[厦门大学的晋祠建筑记录](https://arch.xmu.edu.cn/info/1161/19204.htm)区分圣母殿斗拱各层构件的厚薄，柱头据此区分主拱、横拱和薄翼。[王新生对水镜台的研究](https://m.fx361.com/news/2019/0313/4879053.html)介绍了彩画和雕刻的搭配。高梁戏台为虚构关卡。雾青窗纸、额枋涡叶花心、两根攀梁与深井均为本作设计，未按文物尺寸复建。千手木伶沿用第 23 区原画对应的牵丝版。

| 网格 | 单件三角面 | 数量 | 从井口能见到的细节 |
| --- | ---: | ---: | --- |
| [Shutter](../Tools/lingguang_shutter.py) | 5,200 | 22 | 顶部菱花、直棂、下槛和镂空栏杆 |
| [Bent](../Tools/lingguang_bent.py) | 8,220 | 22 | 柱础、朱柱、层叠斗拱、彩绘梁头 |
| Rail | 12,920 | 2 | [榆木年轮、端面裂纹、钉箍、捻绳和吊索](../Tools/lingguang_rail.py) |
| Frieze | 3,284 | 22 | 额枋、起棱边框、三处花心、青绿卷叶 |

以上四件按首级网格展开共 393,328 个三角面，只统计新装配。长边六跨，短边五跨，每个转角共用一组柱架。上层连井室的静态装配由 5,352 件变成 3,448 件。六种材质分别表现木材、漆面、石材、铜件、透光窗纸和灯罩。木石等四种材质复用院落贴图，色差由顶点色和纹理控制。透光窗纸和绢灯靠自发光与原有点光配合，没有新增灯光或实时透射。侧窗重复使用同一跨，近看花纹仍有明显的重复。

### 攀梁与验收

两根攀梁在井心局部坐标（57，±214，459）厘米，第二件绕竖轴转半圈。握持段长 300 厘米，半径 12 厘米。挂绳和铜箍留在两端。[动作测试](../Prep/UE59/test_canopy.cpp)按 30、60、120、144 Hz 模拟六秒换手，将指根偏移和三段指骨沿梁轴的投影绝对值相加，再保留两倍指根半径。每一帧都在握持段以内。这里只约束攀梁时手指的活动范围，坠落中的全身和吊索没有逐三角面检测。

装饰网格关闭碰撞，沿用 40 个实体碰撞盒和 42 个镜头阻挡盒。红结、羽人的条纹和浊雨预警沿用原材质。启动时检查 `JC_LINGGUANG original=0 ready=1 bays=22 bents=22 rails=2 friezes=22 solid=40 camera=42`。开发版加 `-JinCiOldLoft` 恢复 1.33 的上层，保留当前木伶与下层井水。

从项目根目录重建临时装配并只读核对 UE 资源。仅在首次补入缺件时给导入命令追加 `-JinCiLingguangApply`。正式 Blender 文件已保存在 Art 目录。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/lingguang.py -- --draft
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/lingguang_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/lingguang_study.sh Saved/Lingguang/check-old old
bash Tools/lingguang_study.sh Saved/Lingguang/check-new new
bash Tools/lingguang_reel.sh Saved/Lingguang/check.mp4
```

复拍时请换用未占用的输出目录和影片名。四个近景为 1600 × 1000，影片为 1280 × 800、每秒 30 帧、共 12 秒。演示镜头由脚本控制，另在跟随视角检查玩法。[画面对照](CharacterReview.md) · [固定机位性能](Performance.md)

## 1.33　千手木伶 · 牵丝

[可编辑装配](JinCi_Qiansi.blend) · [十件网格和四种材质](../Content/Qiansi) · [导出](../Tools/qiansi.py) · [动作表](../Source/JinCi/TheatrePose.h) · [实机装配](../Source/JinCi/RafterGallery.cpp)

### 对照图板

在 [JinCi FigJam 第 23 区](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 放大第 25 区文字右侧的木伶海报。最醒目的是斜向下探的木身和从高处散开的细臂。额顶有带纹饰的高冠，暗眼窝两端向上翘，唇形很小。木伶下方，一幅长幡垂得比旁边的风铃更低。实机依照这些特征重做体态和比例。镜头仍能看到外廊的机关红结和地面落点。

| 实机部位 | 游戏中的设计 |
| --- | --- |
| [冠面](../Tools/qiansi_mask.py) | 眼睑向两侧收尖，颊面往内收，右侧唇角轻挑。粉底的裂痕从眉心斜过，边缘露出木胎。冠顶由局部高度 75 厘米提至 87 厘米，十片透空叶肋后倾。初稿的白粉延伸到冠内，复拍后收至额带下方。 |
| [木背与长幡](../Tools/qiansi_thorax.py) | 在弓背原有轴座上架起透空的胸腹铜肋。上手承重时，躯干多向一侧倾斜 7.4°，预警时再多倾至多 2.6°。总倾角超过 11.5° 时逐渐减缓，承重时保持在 12° 以内，坠落时过渡到原来的翻转。脸下长幡的挂点和图案为游戏演绎。四枚链环、方孔钱、横木与撕口布面组成一件摆动的网格。墨色眼纹和三道水纹跟随布褶，原画小字没有照抄。 |
| [手臂和掌指](../Tools/qiansi_limb.py) | 两片削薄的榆木在肘轴处合拢，掌骨中间留出狭缝，指节末端向内收成钩。抓梁的掌指沿用原有支点。其余十只手按层翻腕，侧幡分六种尺寸，铜铃和水滴仍在各自的末端。 |
| [材质](../Tools/qiansi_import.py) | 暗木、粉底、旧铜、双面织物用各自的表面响应。铜面斑驳处粗糙，棱边受磨处反光。井上保留原灯数，脸前暖光向侧面移，背光避开撑梁的上臂。 |

### 装配和验证

| 网格 | UE 单件三角面 | 实例或单件数 |
| --- | ---: | ---: |
| QiansiBody | 71,508 | 1 |
| QiansiMask | 79,928 | 1 |
| QiansiLink | 5,126 | 24 |
| QiansiHand、QiansiLeft | 2,360 | 各 6 |
| QiansiPin | 248 | 126 |
| QiansiNail | 336 | 60 |
| QiansiSilk | 5,876 | 1 |
| QiansiVotive | 7,194 | 6 |
| QiansiDew | 92 | 12 |
| 原有的 MulingWeight | 51,240 | 1 |

按首级网格和全数水滴计算，木伶连配重最多 455,572 个三角面，较悬铃版增加 57,460 面。七组实例保留前帧变换。长幡使用独立的转轴，跟随颈托移动，按时间和预警幅度调整摆角。造型件关闭碰撞，未改动梁廊的落脚、红结和浊雨判定。

**抓梁距离**　第一版将身体侧倾与抬臂预警相加，在第 6.333 秒的满预警姿态，左腕的目标超出双杆可达范围约 5 厘米。保留原双杆长度，改为总倾角在 11.5° 以上逐渐放缓。[离线回归](../Prep/UE59/test_canopy.cpp)按每秒 60 帧模拟一小时，三档抬臂幅度与两侧手掌共 1,296,000 个样本。最大肩腕距离 275.006 厘米，低于双杆可达上限 280.729 厘米。开发版组合 `-JinCiPortraits -JinCiTheatreStudy -JinCiQiansiReach` 可复现原本失去抓点的时刻，查阅 `JC_QIANSI_LEFT` 记录。在 UE 中复现该帧，躯干侧倾 11.916°，左手承重系数为 1，左右手腕与目标点的距离均为 0.000000 厘米。该开关仅用于指定姿势，常规拍摄不启用。

首版近景看不到链条与面具背面的交叉。[网格表面检测](../Tools/nuo_clearance.py)在 438 个姿势中检出相交。颈下悬点从（69，0，173）移到（43，0，152）厘米后，还剩 18 个坠落姿势出现侧幡扫过攀梁手臂。将高处短撑向外挪后只剩 1 个，再向外下方移开，最终静态 1 个、活动 288 个和坠落 336 个样本均未检出相交。检测范围包括侧幡铃局部 Z 低于 −24 厘米、长幡局部 Z 低于 −10 厘米的表面，比较面具、臂杆、掌指、撑件和其余挂件。未覆盖场景、配重、挂点、完全包裹或帧间穿插。长幡用预制褶皱，尚无逐点布料模拟。

在工程根目录生成临时装配，复测并只读回查已导入的网格。首次补齐缺失资产时才加 `-JinCiQiansiApply`。原始 `.blend` 存在时，导出器拒绝覆盖。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/qiansi.py -- --draft
"$B" -b Saved/Qiansi/mesh/Qiansi.blend --python-exit-code 1 -P Tools/nuo_clearance.py -- --qiansi
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/qiansi_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

确认 `JC_QIANSI_OK apply=0`。运行 `bash Tools/jinci.sh rafters` 进入高梁。`bash Tools/qiansi_reel.sh` 拍摄四段实机镜头，可传入新输出路径。开发构建中 `-JinCiOldNuo` 只还原悬铃版木伶和对应的光源，保留井室。更早的木偶和空井沿用旧开关。参看[实机画面](CharacterReview.md)和[帧时记录](Performance.md)。

## 1.25　梁下听泉

[井室组装源文件](JinCi_Well.blend)　·　[UE 资产](../Content/Well)　·　[场景组装](../Tools/well.py)　·　[柱灯位置与入水时间](../Source/JinCi/WellLayout.h)　·　[水面材质](../Tools/well_water.py)

### 从梁廊向下看

在 1.24 的梁下机位，横木到半空便中断，向井外还能看见远山。现在沿井沿俯视，能顺着斗拱的出挑看见石柱、莲瓣柱础和水上的灯影。玩家仍沿原来的木廊解索，井底只用于观看，踏空仍按高梁的原规则判定。

鱼沼飞梁下有 34 根小八角石柱，见[《人民日报海外版》晋祠博物馆采访](https://paper.people.com.cn/rmrbhwb/html/2024-10/08/content_26083990.htm)。梁头的层次参考[厦门大学建筑与土木工程学院对圣母殿斗拱的介绍](https://arch.xmu.edu.cn/info/1161/19204.htm)。这里取用两处实景的造型，按木伶的活动范围另行设计井室。十四组柱架、莲瓣、隔扇、方灯及落水节奏均属游戏演绎。木伶的原画依据见下节。

| 分件 | UE 首级三角面 × 件数 | 观察细节 |
| --- | ---: | --- |
| [围合井室](../Tools/well.py) | 88,016 × 1 | 上层用透光菱格、暗木裙板和石台，石台以下错缝砌石。[蕨叶](../Tools/well_fern.py)沿湿缝向水面伸展，部分石缝留空。 |
| [柱架](../Tools/well_bent.py) | 5,928 × 14 | 八角柱身削棱，柱础带莲瓣，青绿拱臂上叠朱木。水线以下的柱脚继续下探 50 厘米。 |
| [方灯](../Tools/well_light.py) | 3,764 × 14 | 折角石座、四面灯纸、铜框与翘角顶盖。每盏灯只照亮附近一段石台。 |
| 池面 | 2 × 1 | 水位低于梁廊 860 厘米，两层倒影与双向细波叠加，柱脚周围生成一圈碎波。 |

静态网格合计 223,706 个三角面，按四组实例提交。旧井下的 202 件装饰替换成 30 件，整座梁廊静态部件从 5,524 减到 5,352。新件关闭碰撞、重叠事件、导航影响及动态投影。14 盏局部暖光与 3 盏补光均关闭阴影。灯影、木纹、湿痕和图案的处理见[导入脚本](../Tools/well_import.py)。石面高光随水线变化，单面蕨叶朝向井心，从背面看会隐去。

### 井水和木伶

[烘焙脚本](../Tools/well_bake.py)从同一份 Blender 场景沿两个方向分别渲染墙面和前方一排柱子。四张 1024 × 512 贴图中，近层通过透明通道露出背后的灯和窗。水面按相机反射方向分别与两层矩形边界求交。贴图复用于对侧，柱列与远墙随视角错动。偏斜视角和转角处有近似误差，动态的沈汀、木伶及水珠不会出现在倒影里。

以第三索解开为零点，原有的 1.20 秒归静提示与回程条件保持不变。木伶继续下落，约 1.25 秒时第一道波纹从木臂附近展开。第二道按配重起点和重力求交，约 1.61 秒时从配重下方展开。两批水花共用 84 个水珠实例，落下后隐藏。1.86 秒收起水下的木身和配重，3.20 秒后恢复平水。首波按姿态估时，水花是定时演出，没有新伤害或奖励。读档后不重播。

### 复验

先在工程根目录运行 Blender，导出到 `Saved/Well/mesh`。下列 UE 命令默认回读，已有资产时无需再次生成。仅在独立工程副本首次补齐缺失资产时添加 `-JinCiWellApply`。检查回读日志 `JC_WELL_OK apply=0`。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b -t 5 --factory-startup --python-exit-code 1 -P Tools/well.py -- --draft
"$B" -b Saved/Well/mesh/Well.blend -t 5 --python-exit-code 1 -P Tools/well_bake.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/well_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

从未使用过的目录名开始，同一条命令不会覆盖原有对照图。

```bash
bash Tools/well_study.sh Saved/Well/compare-old old
bash Tools/well_study.sh Saved/Well/compare-new new
bash Tools/well_reel.sh Saved/ArtReview/Well-retake.mp4
```

开发版同时用 `-JinCiOldWell -JinCiOldNuo` 保留 1.24 木伶并恢复旧井。早期木伶演示沿用当时的井室。常规试玩用 `bash Tools/jinci.sh rafters`。[性能记录](Performance.md)分井沿俯视和梁廊平视两组。

## 1.24　千手木伶 · 悬铃

[木伶与配重的组装源文件](JinCi_Nuo.blend)　·　[九件 UE 网格与四种材质](../Content/Nuo)　·　[装配与导出](../Tools/nuo.py)　·　[动作采样](../Tools/nuo_clearance.py)　·　[插图与验收](CharacterReview.md)

### 从图板到梁廊

在 [JinCi FigJam](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23 区，先对照千手木伶海报里的整体姿态，再放大头部、肢体和附着物三张小图。低头偏向一侧的飞天木偶贴在暗梁下，多节长臂从拱背向外展开。幡和一高一低的旧铃垂在木臂之间。第 25 区说明其身世、倒挂行动、雨势和三索。实机仍在中井上方换手，暂未做到跨斗拱追逐。最后一索触发外配重下落，回平台另行布置主柱。

| 观察位置 | 本版处理 |
| --- | --- |
| [粉面和铜冠](../Tools/nuo_mask.py) | 压低冠沿，缩短眉心垂饰，重做弧形眼睑、鼻翼、颊面与笑口。粉层的缺口露出深色木胎，左右两侧裂线长短不同。头在颈后球窝上偏转，倾侧保持在 9° 至 17° 之间。花瓣耳坠、冠沿纹样与具体裂线为本作设计。 |
| [分节木臂](../Tools/nuo_limb.py) | 以两片弧木夹出能透光的狭缝，贯索从中通过。浅色磨痕沿木纤维延伸，轴头分出沉槽、铜绿与铆钉。保留 100 厘米双轴基准和原抓握解算。上手沿梁移动 112 厘米，其余十只手在预警时张开。 |
| [六幅残幡和十二只铃](../Tools/nuo_votive.py) | 做出断边、孔洞与双尾，保留原图的深色笔触。原图文字难以辨认，幡面用自绘水滴、浪纹和双涡。两铃分开悬挂，内腔、铃舌、穿孔铜钱和玉坠可从下方看见。机关红结仍在外廊。 |
| [木身和表面](../Tools/nuo_import.py) | 保留 1.16 的弓背结构。降低背甲红色，重新调配榆木、白粉、锈铜与双面麻布。纹理在网格本地计算。左侧补一盏无阴影冷光，把腕、肘和梁架分开。 |
| [运动与水珠](../Source/JinCi/RafterGallery.cpp) | 弯臂时让三层挂件错开，坠落时跟随躯干翻转。水珠聚在铃下坠尖，脱落时继承挂件速度，按每平方秒 980 厘米下落。井内水珠与地面浊雨判定相互独立。 |

### 组装预算

| 网格 | 数量 | UE 单件三角面 | 用途 |
| --- | ---: | ---: | --- |
| NuoBody | 1 | 60,056 | 弓背、胸甲、颈球与支座 |
| NuoMask | 1 | 72,052 | 面具、铜冠与耳坠 |
| NuoLink | 24 | 4,496 | 每臂两段 |
| NuoHand、NuoLeft | 各 6 | 1,692 | 左右掌 |
| NuoPin | 126 | 208 | 120 个指节、6 个带铜箍的短撑 |
| NuoNail | 60 | 268 | 每指一节弯钩 |
| NuoVotive | 6 | 7,194 | 每组一幡双铃 |
| NuoDew | 12 | 92 | 每只铜铃一滴水 |
| MulingWeight | 1 | 51,240 | 沿用原盘龙配重 |

按 UE 首级网格计，木伶连配重最多 398,112 个三角面，旧版 317,722。本版面具源网格 72,056 面，UE 中少 4 面。旧配重源网格 51,248 面，UE 中为 51,240 面，1.16 的记录也已按同一口径修正。七组实例合计 240 件，每组单独保留前一帧变换。坠落时收起水珠。整体不含绳索、雨区、房梁与提示环。造型部件不参与碰撞或导航。[运行帧时](Performance.md)另按固定机位测量。

### 复验

[动作表](../Source/JinCi/TheatrePose.h)同时供源模型、碰撞抽样与实机读取。每侧第一组挂件改从前臂中点引出短撑，另外两组从肘部引出。静态整装与 624 个动态样本中，未发现幡铃探测面与木臂、掌指、短撑、面具或其他幡铃相交。常态取 96 个时点和三档抬臂幅度，坠落取 12 个起始姿态、两档抬臂幅度与 14 个坠落时刻。检查限于幡铃局部 Z 低于 −24 厘米的面，排除挂点、水珠、场景和配重。该检查无法排除帧间穿插与完全包裹。

从工程根目录运行。Blender 将临时源文件、FBX 和清单写入 `Saved/Nuo/mesh`。另加 `--preview` 可渲染组装图。仅在尚无正式源文件时使用 `--publish`。UE 默认只读，首次导入缺失资产时添加 `-JinCiNuoApply`，保留已有材质与网格。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/nuo.py -- --draft
"$B" -b Saved/Nuo/mesh/Nuo.blend --python-exit-code 1 -P Tools/nuo_clearance.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/nuo_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

检查日志中的 `JC_NUO_OK apply=0`。用 `bash Tools/jinci.sh rafters` 进入高梁，`bash Tools/nuo_reel.sh` 录制四段实机镜头。开发版可加 `-JinCiOldTheatre` 切回 1.16 木伶。旧录制脚本沿用旧版造型。

## 1.16 存档　攀梁与坠落

[1.16 组装源文件](JinCi_Theatre.blend)　·　[新增网格](../Content/Theatre)　·　[指节与步幅](../Source/JinCi/TheatrePose.h)　·　[梁廊实机装配](../Source/JinCi/RafterGallery.cpp)

[JinCi 原板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23 区的海报与分镜用低角度表现贴梁的弓背、垂下的笑面、竹节长臂、残幡和风铃。第 25 区说明飞天木偶受水祟侵蚀后在梁上倒行。游戏把上面两只手交给两根圆梁，下面十只手留给浊雨预警。六对臂、双梁与每侧 112 厘米的短程换手是本作的动作设计。木伶仍在井口上方，尚不能跨越斗拱追逐玩家。

从进场机位看，面具压在贴额的铜冠下。偏向一侧的笑口边缘露出剥落的粉底，耳侧的小铃与远处的机关红结分色。后背用深色叠甲与铜钉勾出曲线。六幅幡的布边有破口与散线，幡面采用自绘水滴、回纹和水印。原图文字辨认不清，未据此推断经文。铃体有内腔和铃舌，随整组幡铃按重力方向摆动。

| UE 部件 | 数量 | 单件三角面 | 用途 |
| --- | ---: | ---: | --- |
| TheatreBody | 1 | 60,056 | 背甲、颈球与双悬耳 |
| TheatreMask | 1 | 58,292 | 裂漆面、贴额铜冠、垂铃 |
| TheatreHand、TheatreLeft | 各 6 | 1,692 | 掌骨、腕箍、掌心铆钉 |
| TheatrePin | 120 | 208 | 每指两节带横销的木节 |
| TheatreNail | 60 | 268 | 每指一节弯钩 |
| TheatreVotive | 6 | 3,697 | 链环、残幡与风铃 |
| MulingLink、MulingWeight | 24、1 | 2,692、51,240 | 沿用 1.9 的木臂和盘龙配重 |

按 UE 导入后计数，机关偶与配重合计 317,722 个三角面，未含房梁、绳与提示环。旧版同口径为 350,196。面具导入时剔除 12 个三角面。沿用 Loom 的旧榆木、裂漆、铜锈与双面幡布。六组实例共 222 件，单独记录上一帧变换。木臂由肩、肘、腕三点确定长度，抓握侧通过双段反向运动学求肘位。手腕扣住时固定在世界坐标，松开时四指舒展，拇指从下方后撤。三索全解才同时脱梁，配重先行 130 厘米后压入坠落段。视觉部件不参与碰撞，地面雨区与三索逻辑保持原样。

高阁外侧补木格、角部回板和顶棚。高阁单独压低天光与反弹光，用暖色照亮掌缘和脸，冷光勾出木甲。入口处的弹簧臂会在木格前缩短。新增四个阻挡盒只回应镜头通道，角色仍由原有围栏和地板阻挡。离开时恢复所在区域的照明。此版增加了两盏无阴影局部灯，几何量不能直接换算成运行帧率。

### 重建与复验

先保留 1.9 的 Loom 材质、臂杆和配重。用下列命令生成 `Saved/Theatre/mesh` 中的模型和清单。Blender 组装包括旧版两件，UE 导入清单只含七件新增网格。`--publish` 只供首次写入全新源文件。UE 命令默认只读，首次导入时加 `-JinCiTheatreApply`，不会替换现有网格。输出 `JC_THEATRE_OK apply=0` 表示只读回查成功。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/theatre.py -- --preview
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/theatre_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

用 `bash Tools/jinci.sh rafters` 进入高梁练习。用 `bash Tools/theatre_reel.sh` 录制 12 秒实机运镜，已有录像时传入另一输出文件名。演示预置了两索已松和第三索松开事件。实际解索和返回布柱由正面、绕后两条路线测试。

## 1.9 存档　倒悬在梁下的千手木伶

[木伶源文件](JinCi_Muling.blend)　·　[UE 网格与材质](../Content/Loom)　·　[分件与组装](../Tools/muling.py)　·　[解索与坠落](../Source/JinCi/MulingPose.h)

对照 [JinCi FigJam](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23、25 区，先把重心放回梁下。拱背在上，额头向前探出，开裂的面具垂向天井。细长木臂从背脊向两侧伸展，肘下悬着经幡与风铃。昏暗的眼缝、微笑的嘴角和青铜冠从玩家站立的高度也能看到。

游戏取六对臂，保留中庭两侧红色绳结的视线。经幡上的图案取自游戏的水滴、三道水纹与门框。配重采用较窄的立式盘龙鼓，和东侧设柱机关分开。1.9 的梁廊沿用日照场景，原画深暗的殿内气氛、倒爬换位和逐指抓握尚未实现。

### 网格与运动

| UE 资产 | LOD0 三角面／件 | 件数 | 动作与定位 |
| --- | ---: | ---: | --- |
| SM_MulingBody | 59,484 | 1 | 旧木拱背带锚耳，悬挂时上下浮动 |
| SM_MulingMask | 77,052 | 1 | 颈轴独立俯仰与偏头，冠叶、珠饰与耳坠随面具 |
| SM_MulingLink | 2,692 | 24 | 本地 Z 轴 0 至 100 厘米为两轴心，按肩、肘、腕定位 |
| SM_MulingHand、SM_MulingLeft | 6,202 | 各 6 | 分左右手，手腕可转，木指保持弯曲 |
| SM_MulingVotive | 3,898 | 6 | 每件含残幡与铜铃，绕肘下支点摆动，暂未使用布料模拟 |
| SM_MulingWeight | 51,240 | 1 | 底面为原点，高 240 厘米，倾角受未解悬索影响 |

放置合计 350,196 个三角面，未计绳索与提示环。原木伶与配重合计 185,898 个三角面。木臂、左右手和幡铃分四批更新 42 个实例，提供前一帧变换供 UE 计算速度。此处记录几何量，帧率仍需在目标设备上实测。旧榆木、开裂粉底、铜锈与幡布各用一套独立材质。全部造型部件禁用碰撞，梁面与既有雨区决定通行和受击。

原画未指定各关节尺寸。Blender 和 UE 共用 `MulingPose.h` 的六组轴点。预警将至时木臂抬起，经幡摆幅加大。第三索松开时配重先下落 130 厘米，约 0.45 秒后压到背脊。木身随后歪转、折臂并在 1.20 秒后退出画面。重进已完成的梁廊不重放坠落。UE 中相关镜头和检查方法见[美术复核](CharacterReview.md)。

### 复建与只读校验

从工程根目录执行。第一行生成预览、七件 FBX 和 `Saved/Loom/parts.json`。只有在新位置首次生成源文件时才加 `--publish`。之后的 UE 命令默认仅检查资源，输出 `JC_LOOM_OK apply=0`。如需在空目标首次导入，先生成 FBX，再在 UE 命令末尾追加 `-JinCiLoomApply`。导入后另起进程去掉该参数复核材质、分区、面数与包围盒。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/muling.py -- --preview
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportRafters \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/muling_import.py" -unattended -nullrhi \
  -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

## 1.8 存档　旧木伶与继续使用的羽人、绳结

以下为旧版源文件与 `Content/Rafters` 的说明。1.9 保留原件，仍使用其中的羽人和绳结。旧版木伶与配重仅供对照。

### 从梁廊辨认机关

木伶是游戏中的戏台机关偶。圆轮后的十四条木臂分两侧展开，胸前另有一双迎向水印的手。肘部以铜箍包住深色木轴，掌心和腕部有青绿嵌钉。垂眼戏妆、额心朱记和层叠羽冠构成脸部，朱绸与碧绸垂向裙侧。轮上光点、掌心和胸前的亮色水印把玩家视线引向中央。水滴和三道水纹沿用[地下水宫](Grotto.md)的图案。

飞天羽人的双翼由三层颜色相间的羽片构成，红色解缚结位于背部。三悬索共用同一个结绳模型，正反两面都有铜章，下方悬铃与流苏。配重保留相同的纹样，但轮廓更宽，双耳扣接悬点。如此在远处也能分辨玩家要靠近的悬索和中央落下的配重。配重与用于入殿准备的盘龙柱分别控制。

### 旧版网格约定

单位为厘米。所有原点位于包围盒底面中心，正脸朝向 UE 本地 +X。悬索顶端比放置点高 285 厘米，挂接绳索时按实例缩放换算。下列面数按各一份源网格计算，总计 264,928 个三角面。

| 资源名 | X × Y × Z | 三角面 | 形态 |
| --- | --- | ---: | --- |
| SM_Puppet | 185.3 × 600 × 465 | 144,570 | 十六手木伶与背轮 |
| SM_Feather | 63.3 × 235 × 165 | 31,384 | 展翼羽人 |
| SM_Tassel | 87.7 × 110 × 285 | 47,646 | 双面绳结、铜铃与流苏 |
| SM_Counterweight | 236.9 × 250 × 240 | 41,328 | 青铜配重与顶环 |

四件模型各为一件静态网格，未绑定独立手指、木臂、羽翼和流苏骨骼。运动由游戏变换驱动，关卡另行管理交互与碰撞。采用线性顶点色，复用 Pilgrim 的 Silk、Bronze 和 Lacquer，Ritual 的 Inlay 和 Carving，以及 Grotto 的 Radiance。导入时不新增材质或自动凸包。

### 旧版重建与校验

在工程根目录执行。预览命令将四个 FBX、尺寸清单、组合预览 Rafters.png 和木伶单体图 Puppet.png 写入 Saved/Rafters。若首次生成艺术源文件，可再附加 `--publish`。脚本保护已有的 .blend。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/rafters.py -- --preview
```

已有 UE 资产时使用下列命令只读复测。在独立空目标中首次导入前，确保已有 Content/Pilgrim、Content/Grotto、编译好的工程模块，以及上面的 FBX 和清单。将 `-JinCiCheckRafters` 换成 `-JinCiImportRafters` 即可首次导入，再用原命令回读。任何同名目标存在时，导入都会提前终止。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8625 -JinCiImportPilgrim \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/rafters_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -JinCiCheckRafters
```

在 Blender 5.2.2 重新打开 .blend，核对了四个模型的网格数、三角面、尺寸、UV、顶点色与材质槽。UE 5.9.0 独立进程分别导入和回读，日志通过标记为 JC_RAFTERS_IMPORTED 与 JC_RAFTERS_READBACK。回读检查包括位置、尺寸、材质引用和 LOD0 材质分区。
