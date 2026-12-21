# 晋祠圣母殿与鱼沼庭院 · 精细版

UE 5.9 直接打开 `/Game/Maps/L_JinCi_Detail`。建筑、美术材质和新增贴图在 `/Game/Detail`，沿用的青瓦、木纹、石材等贴图在 `/Game/Courtyard/Textures`。保留这两个目录。初版建筑、材质版和白盒地图可以单独打开。

## 1.218 过榫 · 南廊跳跃与开桥

[实景参考与改编范围](#实景依据与关卡取舍)保留圣母殿前方的殿池关系。高廊断口、铜羽和铜包角是游戏设计。沿[原木廊](../Tools/jinci_art.py)与[碰撞面](../Tools/build_court.py)核对两侧木梁。乘风后角色中心落在 Y = −3162 cm，离助跑道临水边线约 2 cm，旧目标只提示助跑跳跃，越过断口后仍在提示跳跃。

- [铜饰与落叶](../Source/JinCi/Fengsui.cpp)复用风穗铜材、折面生成器和原有木纹。在两端装配 20 块分段铜板与 8 处折边，铆钉和铜绿沿接缝变化。起跳区有两道弯曲铜羽，对面以短羽呼应。沿板边放置钉头、细裂和 81 片有卷边、叶脉与叶柄的静态银杏叶。单个网格共 26,016 个三角形，41 米剔除，不投影，无碰撞和导航影响，不覆盖水面。
- [起跳判断](../Source/JinCi/Guosun.h)按高廊的位置、方向和实际水平速度给出提示。先移入中心线两侧 155 cm 范围，按当前镜头给出方向。到断口前 250 cm 内，向前速度至少 565 cm/s，且按 1.02 秒估计的横向落点仍留有边距，才提示按空格。这是假定继续保持方向的估算，急转或松键仍可能失足。未加自动跳跃、吸附或碰撞辅助。
- [目标和恢复](../Source/JinCi/Court.cpp)在空中提示保持方向，落地后显示到南机关中心的水平距离。附近沿用 E 交互，开桥后切到北钟楼。慢速走到边缘时提醒退回。失足标志只在从断口跌落时记入内存，到下方岸石仍可看到 R 提示。离开局部范围或返回重生点即清除，正常从岸边路过不会触发。修正了乘风起步一帧的深水误报。

### 过榫复测

在 Mac UE 5.9 开发版项目根目录依次执行，检查脚本需要 NumPy 与 Pillow。每轮更换空目录标签。加 `-JinCiOldGuosun` 可回到引蒲的画面和键鼠提示。引蒲的独立复测已固定这一开关。

```bash
bash Tools/jinci.sh build
bash Tools/guosun_study.sh Keys02 keys
python3 -B Tools/guosun_check.py Saved/Guosun/Keys02 keys
bash Tools/guosun_study.sh Pair01 views
python3 -B Tools/guosun_check.py Saved/Guosun/Pair01 views
bash Tools/guosun_study.sh Time01 timing
python3 -B Tools/guosun_check.py Saved/Guosun/Time01 timing
```

### 过榫实测

用 30 Hz 固定步长向 UE 玩家控制器发送键盘事件，前后两版各采集 345 张 1280 × 800 画面。以每秒 15 张回放共 23 秒，包括连续乘风、助跑、开桥，沿断口移动的近景和一次失足。逐步比对相机、角色位置、速度、离地与机关状态，前后轨迹一致。

1. 第 35 步按 E 乘风，104 步落地。按 A 向廊心移动，松开后按住 W。第 199 步提示起跳，此时到断口 2.49 米，按当前跑速约余 0.41 秒。
2. 第 202 步按空格，第 234 步在对面落地。提示更新为「南机关 20.6 m」。第 353 步在铜盘前按 E，下一步进入通桥状态，目标改为北钟楼。
3. 另从南廊中线按住 Ctrl 和 W，出现缓行和退回提示。故意不跳，第 179 步开始显示失足提示，落到下方岸石后仍在。第 217 步按 R，下一步回到献殿，机关仍未开启。

[独立检查](../Prep/UE59/test_guosun.cpp)覆盖 18,360 个满足提示条件的速度和位置组合，按无转向的抛体轨迹估算净空，不等于在引擎内跳跃 18,360 次。

关闭截图与垂直同步，按旧、新、新、旧运行四个进程。落地横移取第 104 至 175 步，越隙取第 176 至 247 步，近景取该段第 40 至 111 步。每格给出 GPU 帧时中位数、第 95 百分位与游戏线程 TickActors 耗时中位数，单位为毫秒。

| 版本与顺序 | 落地横移 | 助跑越隙 | 断口近景 |
|---|---|---|---|
| 1.217 第 1 次 | 17.841 / 19.395 / 0.177 | 17.475 / 18.951 / 0.196 | 10.018 / 10.927 / 0.176 |
| 1.218 第 2 次 | 18.125 / 19.444 / 0.185 | 17.354 / 18.781 / 0.188 | 9.896 / 11.076 / 0.175 |
| 1.218 第 3 次 | 17.741 / 19.116 / 0.173 | 17.590 / 18.781 / 0.198 | 10.501 / 11.306 / 0.172 |
| 1.217 第 4 次 | 17.917 / 19.183 / 0.173 | 17.252 / 18.483 / 0.185 | 9.937 / 11.070 / 0.178 |

按各版两次 GPU 中位数的平均值，落地横移、越隙、近景分别增加约 0.05、0.11、0.22 ms。两组样本仍有波动。跑跳视角的 GPU 帧时中位数高于 16.67 ms，尚未达到稳定 60 帧。仅测本机开发版。

## 1.217 引蒲 · 西阶与风眼

从献殿沿青带走到鱼沼西阶，朝向圣母殿时左方是首个风眼。原来的目标固定提示左转，镜头转回献殿后会指向反方向。西阶转角还缺少能区分两岸的近景植物。沿用[庭院资料](#实景依据与关卡取舍)中的殿池空间和项目已有的鱼沼南岸菖蒲意象。石缝里的植物分布按游戏动线布置，不作实景种群测绘。

- [植被生成](../Source/JinCi/GardenLife.cpp)在 14 处石缝安排 35 个叶丛。南侧向风眼延伸，以高低错落的穗和垂叶辨认方向，另一角留下低矮草丛。复用 Sedge 的折面、纵脊、弯垂和扭转，加入齿缘基叶、苔土垫和立体穗。复用 M_YejuLeaf 的双面叶色和风动。350 片主叶的根部固定，往叶尖按长度比例的平方增大摆幅。独立随机流保留原有庭院的种植顺序。
- [实机装配](../Source/JinCi/Court.cpp)在精细地图创建一个程序网格，共 27,424 个三角形。远距剔除设为 31 米，高画质投影，性能模式关闭这组投影。网格不碰撞、不参与导航，地下和室内不显示。水面沿用原岸影，未单独计算每根叶尖的实时倒影。
- [方向判断](../Source/JinCi/Yinpu.h)在西侧干台根据镜头朝向选取八方向键，先留出转角距离，再指向风眼。数字是到风眼中心的水平直线距离。涉水优先返阶，转身背向鱼沼或沿岸平行移动时收起错误的「前方深水」提示。靠近风眼沿用原有 E 交互，落地后继续提示南机关。未改风眼位置、飞行力、存档和任务进度。
- 实机逐帧检查发现第一次靠岸产生提醒波时，整片鱼沼曾出现一帧灰色。预先加载材质和切换两个网格仍能复现。最终保留单个水面网格，持续绑定已有 M_YingboWake。最后一道波结束或救援复位时将四处波源的年龄清回负值，空闲期间跳过波纹分支和参数写入。原静水材质和旧交替路径均保留。

### 引蒲复测

在 Mac UE 5.9 项目根目录依次执行，Python 需要 Pillow 和 NumPy。测试使用独立目录和新标签。开发版加 `-JinCiOldYinpu` 同时回退岸草、方向和水面处理。照阶复拍固定旧版以隔离水面变化。

```bash
bash Tools/jinci.sh build
bash Tools/yinpu_study.sh Keys04 keys
python3 -B Tools/yinpu_check.py Saved/Yinpu/Keys04 keys
bash Tools/yinpu_study.sh Pair04 views
python3 -B Tools/yinpu_check.py Saved/Yinpu/Pair04 views
bash Tools/yinpu_study.sh Time01 timing
python3 -B Tools/yinpu_check.py Saved/Yinpu/Time01 timing
```

### 引蒲实测

在 Mac UE 5.9 开发版按 30 Hz 运行两版相同路线，每两步截取一帧，得到两组各 300 张 1280 × 800 画面。用[复测脚本](../Tools/yinpu_check.py)核对相机、角色位置、浸水时间和飞行状态。近景固定机位，另三段保留玩家视角与界面。

- **首次触水**　从第 2 至第 9 帧，取主池区域 x = 220–949、y = 190–376。旧版第 5 帧丢失倒影，相邻帧 RGB 平均绝对差的峰值为 38.7，新版为 9.6，按 8 位通道计。上岸后核对材质里的有效波源数归零。
- **岸草**　固定机位下对同一区域每隔 9 帧作差，十次取中位数，旧版为 0.189，新版为 4.296。结合画面可见叶尖随风摆动，根部贴住岸石。着陆后连续六帧比对廊顶视野，最大通道差超过 18 的像素数中位值为零。
- **路线**　先按 W 下阶再按 S 后退，第 58 至 91 步处于深水，脱险后转向南廊，提示从 A 经 W+A 变为 W。另从两个方向接近风眼，一次中途转身 180°，从 A 改按 D，一次直接按 W。两次都在第 104 步按 E，第 173 步落到廊顶，目标更新为南机关。另有 27,720 条每步 20 cm 的方向算法采样，只验证绕开水角的几何路径。

关闭截图与垂直同步，旧、新、新、旧各启一个进程。每个机位取第 30 至 101 步，共 72 帧。下表每格依次为 GPU 帧时中位数、GPU 帧时第 95 百分位和游戏线程 TickActors 耗时中位数，单位为毫秒。

| 版本与顺序 | 西阶涉水 | 岸草近景 | 转身接近风眼 |
|---|---|---|---|
| 1.216 第 1 次 | 16.556 / 17.549 / 0.191 | 9.405 / 10.038 / 0.190 | 10.071 / 17.193 / 0.193 |
| 1.217 第 2 次 | 16.821 / 17.927 / 0.192 | 10.059 / 10.669 / 0.197 | 10.225 / 17.171 / 0.205 |
| 1.217 第 3 次 | 16.652 / 17.651 / 0.193 | 9.595 / 10.092 / 0.187 | 10.333 / 16.625 / 0.206 |
| 1.216 第 4 次 | 16.877 / 18.108 / 0.197 | 9.267 / 9.846 / 0.179 | 10.182 / 17.413 / 0.201 |

两次中位数取平均，岸草近景 GPU 帧时增加约 0.49 ms，转身增加约 0.15 ms，西阶增加约 0.02 ms。测量包含草丛、提示与水面整组变化。西阶的第 95 百分位仍高于 60 帧对应的 16.67 ms，其他设备和打包版本尚未测量。

回归通过两条通关路线、两次独立存读档进程、四种终战和 41 张场景截图检查。另复测了两侧石阶、湿脚印、超时救援、Ctrl 缓行和退水。独立 C++ 水域检查通过 500 项，Python 单元测试通过 274 项。

## 1.216 照阶 · 鱼沼水下石阶

沿用[庭院实景参考](#实景依据与关卡取舍)中的献殿、鱼沼与圣母殿位置关系。水下台阶和三秒遇险规则属于游戏设计。上一版侧看西阶时，池水和水下踏面颜色接近。正面跑下台阶，深水警告从第 40 步出现，第 58 步开始计时。玩家停在浅水再转身上岸时，还会误报「已离开深水」。

- [照阶材质](../Content/Yingbo/M_HuitanSteps_Zhaojie.uasset)复用[浅阶](../Tools/qianjie_import.py)的透光、折射、四道交互波和岸边遮挡。保持鱼沼主池倒影及远景材质，在近处两块 840 × 250 cm 水面切入新材质。复用已有网格与动态实例，无新增投影、导航、碰撞或水面绘制层。
- [透光与焦散](../Tools/zhaojie_import.py)沿相机视线用已有的 200 cm 深度渐变估计水下落点，调节可见踏面和立面的透光量。棱线以 50 cm 间距为依据，亮斑随水面法线和时间变化，墙脚增加碎光和接触暗部。东阶和西阶强度分别按向阳、背阴调节。焦散是程序近似，未追踪真实太阳光路。遇到深度截断或退水时淡出，出水后沿用原石材。
- [预警距离](../Source/JinCi/Zhaojie.h)仅对高水位两侧石阶生效。干岸最多提前 7 米，按当前速度方向判断是否会走进阶口。进入已有警戒带后，停步仍可查看距离。数字为到深水边界的垂直距离，向下取到 0.1 米，不足 10 cm 显示「<0.1 m」。这是当前位置到池口的距离，松键后角色还有惯性。深水内继续显示[沿建议按键方向的返阶距离](#1215-分水--鱼沼深水返阶)。
- [折返状态](../Source/JinCi/Shiyin.h)区分曾进入深水和只踩到浅水。浅水掉头显示「浅水折返」，回到干岸显示「已回到岸上」。真从深水上岸才提示计时解除。沿用 Ctrl 缓行、R 救援、三秒倒计时、湿脚印与原来的碰撞。新增状态仅在内存中维护。退出高水位或转场后清除对应提示。

### 照阶复测

在项目根目录使用 Mac UE 5.9 开发版和带 NumPy、Pillow 的 Python。每轮新建标签。先用第一条编辑器命令检查材质。若缺件，给命令追加 `-JinCiZhaojieApply` 创建新资产，随后去掉参数重新回读。开发版加 `-JinCiOldZhaojie` 回到 1.215 的水面和提示。保留原洄滩近阶、远阶和主池资产。

```bash
ed="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/zhaojie_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
bash Tools/feimo_study.sh Keys03 keys Zhaojie
python3 -B Tools/feimo_check.py Saved/Zhaojie/Keys03 keys --zhaojie
bash Tools/feimo_study.sh Pair02 views Zhaojie
python3 -B Tools/feimo_check.py Saved/Zhaojie/Pair02 views --zhaojie
bash Tools/feimo_study.sh Time02 timing Zhaojie
python3 -B Tools/feimo_check.py Saved/Zhaojie/Time02 timing --zhaojie
```

### 照阶实测

两组分别以 30 Hz 模拟键鼠输入，每隔一帧记录一次 1280 × 800 画面，合计 720 张。逐步核对相机、角色位置、入水时间和原飞沫。西阶、东阶和侧视三段的预警均从第 40 步提前到第 33 步，首次显示 4.3 米，进入深水仍在第 58 步。按 30 Hz 计算，提示时间从 0.60 秒增加至约 0.83 秒。首次试拍时，Ctrl 提示会挤掉三秒说明，最终版从首次预警就保留时限。

另从较远的西阶起步，第 31 步按 W，第 42 步按住左 Ctrl，速度降到 240 cm/s。第 78 步松开 W，停在西侧 X = −3119.84 cm，距离提示为 1.1 米，全程深水计时为零。随后松开 Ctrl 并按 S 返回。原版此时显示「已离开深水」，新版显示「浅水折返」。正常入深水再返回、超时救援和 R 主动返回均走原有逻辑。测试末段直接触发 3.5 秒退水，另用完整通关路线覆盖前置机关。

[检查脚本](../Tools/feimo_check.py)在第 211 至 216 帧取侧视窗口 x = 694 至 841、y = 376 至 509。以 8 位灰度计算，六帧中位值如下。水下的局部亮纹更明显，横跨台阶的明暗渐变也变缓。此处数值只描述该机位。退水后第 338 至 343 帧，排除 HUD 后最大通道差超过 18 的像素数中位为零。

| 西阶水下区域 | 原版 | 照阶 |
| --- | ---: | ---: |
| 平均灰度 | 74.66 | 75.22 |
| 每列灰度均值的 P90 与 P10 之差 | 22.77 | 13.48 |
| 水平相隔 8 像素的平均绝对灰度差 | 4.82 | 7.28 |

同机型关闭截图和垂直同步，用四个独立进程计时。西阶和近景各取第 36 至 109 步，共 74 帧，包含入水前和上岸后。与上一版只取水中片段的采样范围不同。下表单位为毫秒。

| 次序 | 西阶 GPU 中位 / P95 | 西阶 TickActors 中位 | 近景 GPU 中位 / P95 | 近景 TickActors 中位 |
| --- | ---: | ---: | ---: | ---: |
| 原版 1 | 18.543 / 20.123 | 0.204 | 11.908 / 12.872 | 0.237 |
| 照阶 2 | 18.260 / 19.847 | 0.208 | 12.146 / 13.181 | 0.239 |
| 照阶 3 | 18.967 / 20.614 | 0.209 | 12.246 / 13.569 | 0.244 |
| 原版 4 | 18.524 / 20.000 | 0.215 | 12.012 / 13.432 | 0.253 |

西阶正常游玩视角的两次新版结果分列原版两侧。近景 GPU 耗时的两次中位数取平均后增加约 0.24 ms。只在本机开发版验证，未覆盖发行包和其他硬件。[离线状态测试](../Prep/UE59/test_zhaojie.cpp)检查距离取整、偏航、转身、暂停和折返状态，[资产测试](../Prep/UE59/test_zhaojie.py)检查新旧图和打包目录。

## 1.215 分水 · 鱼沼深水返阶

从献殿下西阶，朝圣母殿走进水里，再转身回岸。原先飞沫落下、步波散尽后，肩膀和池面交界处只剩一条硬边。现在迎水方向会起一道亮弧，折返时旧波继续留在水面，停步后收成一圈起伏较小的水线。沿用[庭院实景参考](#实景依据与关卡取舍)里的殿前空间和原有建筑倒影。鱼沼水深、台阶位置和遇险时间均为关卡设定。

- [水线状态](../Source/JinCi/Fenshui.h)随现有涉水判定启停。水位高于 120 cm、角色进入浅阶积水或深水时生效。每走 22 cm 记录一次波源，最多保留五处，每处持续 0.57 秒。波源按世界坐标扩散，转身时不会一起掉头。单次位移超过 96 cm 重新采样。离水、退水和救援清除，旅程存档不增字段。
- [飞沫组件](../Source/JinCi/Feimo.cpp)新增两个三角形，半宽 175 cm，停步时只更新材质参数。关闭碰撞、导航和投影。[半透明材质](../Tools/fenshui_import.py)按水深和朝向近似身体接触暗部、天光及浪尖，在池沿和踏面边界渐隐。贴身水线不做场景折射，未改变整池反射算法。
- [深水提示](../Source/JinCi/Court.cpp)沿用[八方向返阶判定](../Source/JinCi/Feimo.h)。距离沿当前建议的按键方向计算，到浅水边界向上取整至 0.1 米，不包含继续走上干岸的路程。可达时显示方向和米数，到不了时直接提示 R。三秒超时规则、移动速度、石阶碰撞和原有离水反馈保持不变。

### 分水复测

Mac UE 5.9 开发版，从项目根目录顺序运行。先用编辑器回读[材质](../Content/Yingbo/M_FenshuiEdge.uasset)，缺件时追加 `-JinCiFenshuiApply` 创建，再去掉参数回读。Python 需要 NumPy 和 Pillow。每次复测更换目录名。

```bash
ed="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/fenshui_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
bash Tools/feimo_study.sh Keys01 keys Fenshui
python3 -B Tools/feimo_check.py Saved/Fenshui/Keys01 keys --fenshui
bash Tools/feimo_study.sh Pair01 views Fenshui
python3 -B Tools/feimo_check.py Saved/Fenshui/Pair01 views --fenshui
bash Tools/feimo_study.sh Time01 timing Fenshui
python3 -B Tools/feimo_check.py Saved/Fenshui/Time01 timing --fenshui
```

开发版加 `-JinCiOldFenshui` 可同时关闭水线与米数，保留飞沫和方向提示。新旧两组均使用独立用户目录。西阶按 S，东阶按 W，西阶镜头转至 90° 后按 D。固定 30 Hz 模拟，隔帧截取 1280 × 800 画面。两组各 240 帧，依次覆盖西阶、近景、东阶、停步与侧视。另用逐帧日志检查超时和主动 R 救援。

### 分水计时

新旧两组机位、角色位置、飞沫和进出深水时间一致。排除 HUD 后，以每像素最大通道差值超过 18 计，西阶、近景、东阶、停步和侧视各取六帧，中位变化像素分别为 2374、6413.5、2646、598.5、2195。各段干岸基准中位数均为 0。差异只用来确认实际渲染，水线亮度、遮挡和波纹方向另看原图及连续画面。

在同一台 Mac 上关闭截图与垂直同步。每组四个独立进程，各取西阶及近景第 53 至 104 步，每个机位 52 帧。单位为毫秒。第一组近景曾出现较高的 GPU P95，另用新目录 `Time02` 重跑全组。

| 组别与次序 | 西阶 GPU 中位 / P95 | 西阶 TickActors 中位 | 近景 GPU 中位 / P95 | 近景 TickActors 中位 |
| --- | ---: | ---: | ---: | ---: |
| 1 · 原版1 | 18.929 / 21.412 | 0.204 | 11.792 / 13.601 | 0.242 |
| 1 · 分水2 | 17.584 / 19.084 | 0.201 | 12.41 / 19.675 | 0.266 |
| 1 · 分水3 | 18.083 / 19.967 | 0.211 | 12.379 / 14.118 | 0.252 |
| 1 · 原版4 | 17.882 / 19.787 | 0.211 | 12.051 / 13.342 | 0.252 |
| 2 · 原版1 | 21.627 / 25.53 | 0.24 | 12.778 / 14.815 | 0.265 |
| 2 · 分水2 | 19.904 / 22.515 | 0.218 | 11.882 / 13.182 | 0.253 |
| 2 · 分水3 | 18.224 / 20.258 | 0.21 | 13.038 / 15.996 | 0.264 |
| 2 · 原版4 | 17.979 / 19.36 | 0.215 | 11.587 / 12.834 | 0.241 |

四次新版近景的 GPU 中位耗时为 11.88 至 13.04 ms，原版为 11.59 至 12.78 ms。首次新版近景 P95 为 19.68 ms，复测两次分别为 13.18 和 16.00 ms。高值没有稳定复现，仍需关注贴近水面转身时的波动。西阶各组也有波动，不能据此认定整体帧率提高。

[离线状态测试](../Prep/UE59/test_fenshui.cpp)覆盖 30、60、120、144 Hz 的轨迹采样、反向、停步、传送和水位回落，另对两侧不同深度逐度检查键位投影。[材质检查](../Prep/UE59/test_fenshui.py)核对着色代码、七个参数和打包目录。UE 另跑旧飞沫、石阶湿印、正面及潜行路线、跨进程存读档、四种终战和 41 张实机场景检查。测试未覆盖其他硬件和发行包。

## 1.208 湿印 · 鱼沼返阶

原来从深水退到石阶时，即使计时已经清零，玩家还会短暂看到「前方深水」。现在西阶和东阶分两步提示。回到浅阶时显示「已离开深水」，踏上干石后显示「已上岸」。折返朝水面移动立即恢复警告。仍按原来的三秒规则处理深水，机关交互优先于岸边提示。

- [返阶状态](../Source/JinCi/Shiyin.h)沿用鱼沼的深浅水判定。鞋底离水约两秒后不再留下新痕迹。复用退水泥地的六枚足迹槽，水印最多保留 3.6 秒，泥地仍为 1.48 秒。暂停冻结，重置清除，不写入旅程。
- [踏面投射](../Source/JinCi/Shiyin.cpp)读取左右脚动画的落点与朝向，向下检测水线以上的平整石面。遇到台阶高差沿 X 轴二分五次，把水印限制在同一级踏面。仅适用于当前朝向的两处石阶。静止、腾空和闪避时不盖新印。
- [水印材质](../Tools/shiyin_import.py)以鞋跟、足弓和前掌的轮廓计算局部压暗、边缘碎光和水珠。一个半透明无光照网格最多 12 个三角形，不参与投影、碰撞或导航。亮边近似反光，未改变石面粗糙度、摩擦或角色衣料。

### 湿印复测

在项目根目录用 UE 5.9 Mac 开发版和带 NumPy、Pillow 的 Python 顺序运行。每次换新目录名。第一条编辑器命令只读检查[材质](../Content/Yingbo/M_ShiyinStep.uasset)，仅在缺件时追加 `-JinCiShiyinApply` 创建，随后去掉参数回读。开发版加 `-JinCiOldShiyin` 可恢复原提示并关闭水印，保留飞沫。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/shiyin_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
bash Tools/shiyin_study.sh Keys01 keys
python3 -B Tools/shiyin_check.py Saved/Shiyin/Keys01 keys
bash Tools/shiyin_study.sh Pair01 views
python3 -B Tools/shiyin_check.py Saved/Shiyin/Pair01 views
bash Tools/shiyin_study.sh Time01 timing
python3 -B Tools/shiyin_check.py Saved/Shiyin/Time01 timing
```

每版录制 600 帧，1280 × 800，每秒模拟 30 帧。依次从西阶退回、按 Ctrl 慢行看近景、从东阶上岸、停下再向水边折返。两版的角色位置、镜头、深浅水状态与计时逐帧一致。四次均在第 92 步脱离深水。西阶正常速度第 103 步踏上干石。四段各记录 8、3、2、3 次落印。西阶在游玩画面和近景都能看到水印，东阶跟随镜头朝向殿门，印迹在身后，东阶以落点日志和屏幕提示验收。最后一段继续模拟至第 280 步，水印已消退。

Mac Metal 另测四次，关闭截图与垂直同步。每次采集 356 帧，两个镜头各比较水印可见的第 128 至 169 步。下表单位为毫秒，Tick 为游戏线程上全部 Actor 的 Tick 独占耗时中位数。两次近景 GPU P95 一高一低，短路线内未见持续回退，无法据此推断其他设备或发行包的性能。

| 顺序 | 西阶 GPU 中位数 / P95 | 西阶 Tick | 近景 GPU 中位数 / P95 | 近景 Tick |
| --- | ---: | ---: | ---: | ---: |
| 原版 1 | 20.32 / 22.19 | 0.229 | 13.09 / 14.60 | 0.211 |
| 湿印 2 | 20.06 / 21.34 | 0.235 | 12.82 / 14.73 | 0.215 |
| 湿印 3 | 19.43 / 20.73 | 0.202 | 12.67 / 14.55 | 0.211 |
| 原版 4 | 20.60 / 22.46 | 0.187 | 13.89 / 15.73 | 0.205 |

## 1.201 飞沫 · 高水位返阶

从献殿走向鱼沼，水面倒映着圣母殿。以前角色从浅阶迈进深水时只有向外扩散的波纹，肩膀旁几乎看不出水被推开。沿用[鱼沼水位和岸线设计](#157-苔汀--鱼沼南岸与退水石壁)，给高水位下的东西两段石阶加上水花和返阶引导。石阶尺度和浸水限时服务于关卡。

- [水面接触](../Source/JinCi/PondWake.h)仍负责第一圈入水波纹和三组步波。[飞溅网格](../Source/JinCi/Feimo.cpp)读取同一次接触的位置、速度和朝向。干岸的提醒波没有水花。第一次入水用 136 个角向采样点组成连续水膜，边缘按不同的初速度升起、破开，68 颗水珠沿速度方向拉长。浅阶和涉水步波各用 56 个采样点与 19 颗水珠。水珠按每秒平方 980 厘米的重力加速度下落。水位变化达到 5 厘米后停止显示旧水面的飞沫。
- [半透明材质](../Tools/feimo_import.py)按视线、曲面法线与顶点密度近似天光反射、泡沫和亮边。原有水面照常计算建筑倒影。飞沫自身不采样场景倒影，不参与碰撞、导航或投影。沿用项目已有的涉水音效。材质缺失时仍有原水面波纹和键鼠提示。
- [返阶指引](../Source/JinCi/Feimo.h)把镜头朝向换算为八种移动方向，排除落点不在阶面内或预计时间不足的方向。按入水速度上限每秒 240 厘米估算，留出 0.16 秒余量。若当前方向不适合返阶，玩家可按 R 回到安全处。提示不会接管移动。落水计时、池壁碰撞和存档格式不变。

### 飞沫复测

在工程根目录运行，使用 UE 5.9 Mac 开发版和带 NumPy、Pillow 的 Python。每次使用新标签。每个 UE 进程使用独立用户目录，禁用旅程写入。开发参数 `-JinCiOldFeimo` 可切回原波纹与原倒计时。已有[材质](../Content/Yingbo/M_FeimoSplash.uasset)只读检查。重建缺件时在第一条 UE 命令追加 `-JinCiFeimoApply`，再去掉该参数重新检查。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/feimo_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
bash Tools/feimo_study.sh Keys01 keys
python3 -B Tools/feimo_check.py Saved/Feimo/Keys01 keys
bash Tools/feimo_study.sh Walk01 views
python3 -B Tools/feimo_check.py Saved/Feimo/Walk01 views
bash Tools/feimo_study.sh Time01 timing
python3 -B Tools/feimo_check.py Saved/Feimo/Time01 timing
```

两组各 270 帧，1280 × 800，每秒模拟 30 帧。西阶朝圣母殿按 W 入水，跟随提示按 S 退回。近景重跑相同路线。东阶面向殿门按 S 退入鱼沼，按 W 回阶。两版的角色坐标、浅水状态与深水计时逐帧一致。两侧均在第 58 个模拟步进入深水，第 92 步回到水阶。另测两次滞留，在第 147 步满三秒，下一步自动回到献殿。另一次按提示在第 140 步按 R，下一步已回到献殿，计时与水花均已清空。测试禁用声音，未验收混音。

Mac Metal 同路线测试关闭截图与垂直同步，每次记录 236 帧。西阶跟随镜头和近景分别取第 53 至 104 个模拟步。下表单位为毫秒，角色更新列为游戏线程上全部 Actor 的 Tick 独占耗时中位数。

| 启动顺序 | 西阶 GPU 中位数 / P95 | 西阶角色更新 | 近景 GPU 中位数 / P95 | 近景角色更新 |
| --- | ---: | ---: | ---: | ---: |
| 原版 1 | 20.41 / 22.70 | 0.182 | 13.21 / 14.76 | 0.207 |
| 飞沫 2 | 18.67 / 21.23 | 0.204 | 12.01 / 13.35 | 0.255 |
| 飞沫 3 | 18.91 / 20.79 | 0.221 | 13.14 / 14.36 | 0.269 |
| 原版 4 | 17.62 / 19.08 | 0.163 | 11.87 / 12.82 | 0.205 |

同一版本两次中位数取平均，西阶和近景的 Actor 更新分别增加约 0.040 和 0.056 毫秒。两轮新版 GPU 耗时都在原版两轮的波动范围内。首次进入水阶和持续涉水的负载不同，数据只覆盖本次短路线。

## 1.200 归莲 · 飞梁莲心

从献殿一侧走向飞梁，原来桥心的铜圈几乎是平的，长短交错的十六片嵌石各有一道直线。原版能在桥心手动保存，但地面旅程只识别献殿等旧落点。现在退水后在莲心脱战站稳，莲实和铜圈会逐渐亮起，提示返回点已更新。莲纹为游戏中的指路与存档标志，形制沿用[鱼沼飞梁](#112-鱼沼飞梁)的游戏模型，未按文物复制。

- [飞梁装饰](../Source/JinCi/Fengsui.cpp)沿用[桥面模型](../Tools/yuzhao.py)里长短交错的十六片嵌石。每片增加三对渐细的侧脉。内圈用低浮雕小瓣围住九颗莲实，外圈菱纹中心嵌入十六枚铜钉。共增加一个可见网格段、13,552 个三角形。退水前不显示浮雕。
- [青铜材质](../Tools/guilian_import.py)复用石材的细颗粒和大尺度斑驳，分别控制氧化、磨亮的凸缘与车刻细纹。只替换桥面铜槽并与浮雕共享一个动态材质实例。护栏和桥墩的金属材质未改动。
- 旧桥心的莲台顶面高于平直的行走面。另建一块平滑凸面承托角色，外沿高度 4 厘米，莲心 15.5 厘米。角色不会踩着铜钉逐个起伏。原桥面仍在，摄像机忽略承托面。
- [站位判定](../Source/JinCi/BridgeGuide.h)要求低水位、桥面高度、距莲心不超过 240 厘米，并通过原有脱战和站稳检查。位于正下方的池底或上方横桥无法激活。返回点亮起代表当前旅程已经记住位置，写盘失败仍会单独提示。

### 归莲存档兼容

[旅程记录](../Source/JinCi/Expedition.cpp)保留旧版 1 至 4 的读取规则。只有保存到莲心的记录采用版本 5，地表位置编号为 3，保留版本 4 的总长度、时间、序号、校验和与双份轮换。读取时仅接受低水位、地表楼层的莲心标志。旧档没有这个标志时沿用原落点。旧版游戏不识别版本 5，会保护新档并提示升级。开发开关 `-JinCiOldGuilian` 可回看原铜面和原平直行走面，仍保留安全点逻辑与存档读取能力。

### 归莲复测

UE 5.9 开发版，Mac Metal。图像检查使用 NumPy 和 Pillow，以下命令均从工程根目录运行。每次换新目录名。读写测试使用随机旅程前缀和独立用户目录，不读取玩家旅程。已提交[材质](../Content/Yurun/M_GuilianBronze.uasset)默认只读检查。仅在材质缺失时给 UE Python 命令行追加 `-JinCiGuilianApply` 生成，再去掉该参数回读。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/guilian_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
bash Tools/guilian_study.sh Walk01 views
python3 -B Tools/guilian_check.py Saved/Guilian/Walk01 views
bash Tools/guilian_study.sh Journal01 archive
python3 -B Tools/guilian_check.py Saved/Guilian/Journal01 archive
bash Tools/guilian_study.sh Time01 timing
python3 -B Tools/guilian_check.py Saved/Guilian/Time01 timing
```

实机对照使用 1280 × 800 分辨率，每秒模拟 30 帧，两组各录制 270 帧。前 90 帧从离桥心 7.8 米处按 W 走上莲台，两组都在编号 48 的帧激活。按 D 横移 213 厘米后按 R 回到中心，角色胶囊中心稳定高度从 92.15 厘米变为 107.65 厘米。两组水平路线的逐帧偏差均在 2 厘米内，跟随镜头随踏面抬高。后两段分别使用相同的近景环绕轨迹和俯视机位，检查铜纹与桥面接缝。

独立旅程先检查池底无法触发桥心返回点，再站到莲台上按 F5 保存一份拓印，取得第二份拓印后自动保存。重启游戏按 E 继续、F8 读手动档、F9 读自动档，依次恢复两份、一份、两份拓印。三次均落在桥心，读档期间没有写回自动档。另核对旧档迁移、两条游玩路线与四种终战分支。

在飞梁中心用跟随镜头采样，1920 × 1080，关闭垂直同步与帧率上限，不截图。每次独立启动记录 220 帧，舍弃前 60 帧。表中耗时单位为毫秒。

| 启动顺序 | 镜头高度（厘米） | 帧耗时中位数 | 帧耗时 P95 | GPU 耗时中位数 |
| --- | ---: | ---: | ---: | ---: |
| 旧踏面 1 | 263.61 | 27.01 | 30.90 | 26.61 |
| 新踏面 2 | 279.11 | 27.30 | 31.50 | 26.86 |
| 新踏面 3 | 279.11 | 27.27 | 30.79 | 26.60 |
| 旧踏面 4 | 263.61 | 26.80 | 30.26 | 26.32 |

两次中位数取平均，新版帧耗时增加约 0.38 毫秒，GPU 耗时增加约 0.27 毫秒。镜头随角色抬高 15.5 厘米，取景范围略有变化。数据只反映本机桥心站立时的综合开销，无法单独归因于材质或模型。

## 实景依据与关卡取舍

- [厦门大学建筑与土木工程学院对圣母殿的分析](https://arch.xmu.edu.cn/info/1161/19204.htm)和[中国古迹遗址保护协会图录](https://icomoschina.org.cn/Upload/File/202108/20210804181048_6645.pdf#page=60)用于核对重檐、柱列和铺作的关系。沿用七开间的正面轮廓，上下檐分开建模。柱头与补间的出挑、昂头轮廓及着色有所区别。
- [北京日报的现场观察](https://xinwen.bjd.com.cn/content/s67a2ce23e4b08edd28f4a862.html)记录了殿前八根木雕盘龙柱。游戏中按四对布置，改变龙首朝向、角枝、须髯、绕柱方向和躯干粗细，最外一对采用无角造型。
- [国家林草局的晋祠周柏记录](https://www.forestry.gov.cn/lyj/1/dfdt/20260225/660506.html)用于参考殿北古柏南倾、低枝平展的姿态。按游戏空间移动了树根和支撑树的位置，避开屋面跳跃路线。植被不参与碰撞。
- 灯笼、檐角陶饰的样式和数量是游戏美术设计。建筑尺寸、庭院水位、可开合横桥及两翼高架通道为玩法做过调整。此版采用手工设定的几何和程序纹理，未做现场测绘或文物扫描。

## 1.131 铜沁 · 北院听瓦的磨损与远景

在玩家走向北院石碑时，先用青釉的轮廓和深色外缘标出可踏的瓦格。走近后能看见铜钉和花瓣的亮部，以及沿铜圈和边框分布的氧化斑。斑纹按庭院坐标连续采样，跨过瓦缝时不会从同一个图案起点重复。造型和风化程度均为游戏设计。上版听瓦网格、敲击声和导入脚本仍保留。

`SM_Tongqin` 的顶点颜色保留底色，Alpha 分三个区间记录石材、釉面和金属，每个区间内再记录边缘受磨损程度。材质 `M_Tongqin` 使用 46 和 148 厘米两种尺度的石材纹理。氧化程度同时影响底色、金属度和粗糙度。20 格共用一个实例组件，仍投射阴影，保持原行走支撑与音效触发区域。

| 层级 | 每块三角面 | 屏幕尺寸阈值 | 材质分段 |
| --- | ---: | ---: | ---: |
| 近 | 2,088 | 1.000 | 1 |
| 中 | 982 | 0.098 | 1 |
| 远 | 376 | 0.048 | 1 |

按 UE 的屏幕尺寸选择细节层级。具体切换位置随视野和渲染设置变化。若新网格缺失则加载三槽版听瓦。开发版使用 `-JinCiOldTongqin` 可回到 1.130，使用 `-JinCiOldTingwa` 可回到原版石砖。

运行 `bash Tools/qianjie_study.sh --tongqin` 生成 `Saved/Tongqin/Tongqin.mp4` 和 `Saved/Tongqin/compare.mp4`。录像检查庭院入口、正常行走、缓行、俯视和近景。校验旧版铜色区域在新版仍能看到铜色与氧化色，对照远山、任务提示、落脚顺序、两次穿行终点和音量。离屏录像关闭音频。

重建时用 Blender 执行 `--factory-startup --python-exit-code 1 --python Tools/tingwa.py -- --tongqin`，新网格和清单写到 `Saved/Tongqin/mesh`。以 `-JinCiDetail -JinCiTongqinApply` 运行 UE Python 脚本 `Tools/tongqin_import.py` 创建缺失的资产，再移除 `-JinCiTongqinApply` 重开 UE，检查材质、包围盒、简化层级和碰撞。

## 1.130 听瓦 · 北院碑前

北院用一小段可以反复走过的瓦路提示缓行。八瓣莲纹和敲击声均为游戏原创，未依据晋祠出土器物或现场录音复原。沿用石碑前原有的五列四排位置，灰石外缘做出切角和斜面，青釉嵌入铜圈，四角布置铜钉。每块瓦宽 68.8 厘米、长 95.6 厘米，最高处高出地面约 4.4 厘米。实例略微转动、下沉以打破齐平的边缘。

`/Game/Tingwa/SM_Tingwa` 共有 2,088 个三角面，材质按灰石、青釉、铜饰分为三槽。20 块瓦共用一个实例组件，开启投影，禁用碰撞、重叠事件和导航。原有 136 个行走支撑保持不变。缺少网格或声音时，回退到旧版石砖。

角色落地移动时，按角色中心所在的瓦格触发 `S_Tingwa`，同一格内停留和跨入砖缝不重响。快速来回时两次触发至少间隔 90 毫秒。音高随行列变化，正常和缓行的增益分别为 0.78 和 0.16，再乘以玩家设置的音效音量。触发依据角色位置，脚部骨骼没有参与判定。进入北院时仍可直接取得手记线索，不增加通关条件或存档字段。

运行 `bash Tools/qianjie_study.sh --tingwa` 复拍新旧北院。依次拍入口、按 W 走过第二排、按 Ctrl 加 W 走过同一排、俯视全阵，每组 90 帧，另拍一张莲纹近景。检查机位、行走终点、触发顺序、增益与音高。输出到 `Saved/Tingwa/Tingwa.mp4` 和 `Saved/Tingwa/compare.mp4`。离屏拍摄关闭声音，触发日志只能验证播放请求。

重建时用 Blender 后台执行 `--factory-startup --python-exit-code 1 --python Tools/tingwa.py`。程序以厘米为单位生成独立网格、清单和 48 kHz 单声道敲击声。UE Python 脚本 `Tools/tingwa_import.py` 加 `-JinCiTingwaApply` 时仅导入缺失资产，去掉参数并重启后可核对网格边界、材质、碰撞和声音时长。开发版加 `-JinCiOldTingwa` 可还原旧版地砖和提示。

## 1.126 承檐 · 南院池边与回廊

沿南院量泉池望向院墙，原先能透过斗拱上方看见一条天空和远山。原模型的斗拱肩部在局部高度 622 厘米附近，上方瓦底约 706 厘米。保留瓦面、梁柱和院墙的位置，在柱头以上补齐梁架。构件比例与配色依照游戏回廊设计，未经晋祠实物测绘。

每段廊沿原有 15 对柱位排布横梁、短柱与斜撑，两侧各设 14 组柱间铺作。正脊、两道中檩和两道檐檩承接双坡共 342 根椽子。木纹顺构件长轴展开，横截面按周长连续取样，避免在倒角处反复出现同一条木纹。山面另有收边和内衬。

`/Game/Chengyan/SM_Chengyan` 含 12,804 个三角面和一个 `M_Timber` 材质槽。四段回廊复用原屋面的变换，合用一个实例组件。沿用原屋面的阴影轮廓，细椽不单独投影，不参与碰撞、重叠检测或导航。开发版加 `-JinCiOldChengyan` 可单独关闭梁架。

在工程根目录运行 `bash Tools/qianjie_study.sh --chengyan`。每版依次录制南院入口、三池斜望、檐口横移和廊内仰视，各 90 帧，另取一张北院对照。前两组检查原亮缝的遮盖范围及画面下部的水池、铜盏和石路，后两组检查新增木作的覆盖范围。输出位于 `Saved/Chengyan/Chengyan.mp4` 和 `Saved/Chengyan/compare.mp4`。

重建时用 Blender 打开 `Saved/Detail/JinCi_Detail.blend`，在后台执行 `Tools/chengyan.py`，生成独立的 FBX 和清单。UE Python 脚本 `Tools/chengyan_import.py` 仅在加上 `-JinCiChengyanApply` 且目标网格缺失时导入。去掉该参数，重开进程可回读网格、材质、边界和碰撞数据。

## 1.124 层麓 · 南廊升空视角

原来从风眼起飞，左侧柏树后面有一处深色三角形山头。原网格每隔 3.9 米采一个横向点，侧坡由一条脊线向两边等距展开。新版在南、北两侧分别设前后两道起伏错开的支脉，每道沿山势取 673 个断面，靠近中轴的采样间隔约 73 厘米。近坡脚衔接园外地面，背坡加入更多蓝灰色。沟壑的明暗用顶点颜色表现，沿坡展开原有岚岫材质。近坡属游戏地形，未按实地高程测绘。

- `Tools/cenglu.py` 从 `Saved/Detail/JinCi_Detail.blend` 读取原 `SM_Hills`，保留西侧 28,536 个四边面与底面、顶点色和 UV。两侧共 26,880 个三角面，新网格总计 83,954 个，原版 84,850 个。材质槽从一个增加到两个。
- `Tools/cenglu_import.py` 默认只读，由 UE Python 搭配 `-JinCiCengluApply` 导入缺失的静态网格。新资产保存在 `/Game/Cenglu/SM_Cenglu`，精细关卡在运行时挂接到原山体，保留原碰撞。仅在新材质匹配时隐藏旧网格。更远的三层山脊、高空云层和九池倒影使用原方案，侧坡未加进反射轮廓纹理。
- 编译后执行 `bash Tools/qianjie_study.sh --cenglu`。每版 360 帧，依次为献殿、侧坡横移、风眼交互、按 E 起飞到南廊落地。第 308 帧可复查旧版折面，第 358 帧可复查跳跃路线。单版与并排录像保存在 `Saved/Cenglu/Cenglu.mp4` 和 `Saved/Cenglu/compare.mp4`。开发版可加 `-JinCiOldCenglu` 单独回看原侧坡。

横移机位的第 109 帧和 172 帧在画面下部取同一块 177 × 110 像素的样区。将红色通道比蓝色通道高 26 以上的像素作为浅黄地面的近似指标，两帧分别由 69.8% 降至 1.6%、由 34.2% 降至 0.3%。该指标只用于检查特定位置的旧地面是否重新露出。左下角的柏枝之间仍能看到少量地面。

最后 90 帧检查按键、乘风状态、离地和落点。角色衣摆与头发可能有逐帧差异，木台左右两侧与中间的角色区域分开验收，另比对角色逐帧坐标。

## 1.123 青带 · 献殿见桥

[关卡 04 和 05](../Design/02-关卡与谜题.md)之间，玩家在献殿里能望见圣母殿，却看不见左侧柱后的风眼。现在朝向鱼沼时，左窗柱有一枚八瓣铜扣，垂环上的青、金、深青三条布带朝南廊飘。颜色呼应岸上的风眼，空出门洞中央的水面、台基和殿顶。这是游戏的引路道具，没有对应的实景文物。

高水位、当前目标为风眼时，殿内提示“循青带出门，向左乘风”。出门后改回风场方向，进入可交互范围后改为“乘风登上南廊”，操作键仍为 E。启动南机关后回访会沿用当前进度。缺少布带材质或风眼组件时沿用原有文字。没有修改风场触发范围、跳跃参数和存档格式。

- 精细地图运行时由 `Fengsui.cpp` 生成一个网格区段，共 6,768 个三角面。柱箍、铜座、嵌石、垂环和束箍与三条布带共用双面材质。布带各长 133、142、114 厘米，沿长度有 56 段，横向有 8 段。织边和菱纹随距离淡出。
- 布带根部固定，阵风沿带身传到分叉末端。材质顶点位移模拟摆动，不计算布料碰撞。网格关闭阴影投射、碰撞、重叠事件与导航影响，进入其他区域时隐藏。
- 材质在 `/Game/Qingdai/M_Qingdai`。UE Python 脚本 `Tools/qingdai_import.py` 默认只读验证材质，传入 `-JinCiQingdaiApply` 时才会创建缺失的材质。
- 编译后运行 `bash Tools/qianjie_study.sh --qingdai`。依次检查带界面的入口、移动近景和风眼操作提示。前后两组各 360 帧，30 帧每秒，输出到 `Saved/Qingdai/Qingdai.mp4` 和 `Saved/Qingdai/compare.mp4`。入口、近景和风眼之间按预设切换。最后 90 帧从风眼连续录制，使用控制器的模拟键盘事件按下和释放 E，让角色按原有物理参数飞到南廊，逐帧比对两组移动状态和位置。离开庭院与回访另由两条游玩路线验证。

层麓版的地形对照沿用 `Qingdai_0308.png`。从风眼升空后，画面左上角露出近山的直线折面，背后是雾中的远山。落地后的 `Qingdai_0358.png` 可检查南廊跳跃缺口与圣母殿的视线。

## 1.119 望池 · 高水位远岸

从献殿望向圣母殿时，旧的远景网格包含九层砌石、苔团和全部岸草，水面下也提交整组几何。[远岸生成脚本](../Tools/fenan.py)读取原有[澄汀母版](JinCi_Chengting.blend)，沿网格边找出互相连接的顶点。只要一组中有顶点达到 101 厘米，就保留整组。省去的 16,592 个顶点最高约为 100.87 厘米。岸线由 101,956 个三角面减至 75,896 个，减少 25.56%。保留部分逐角核对法线、纹理坐标和顶点色。UE 回读核对三个材质槽和无碰撞设置。

[运行时切换](../Source/JinCi/PondRange.h)首先判断距离和视场角。仅当使用远岸、水位达到 124 厘米、相机高出水面 35 厘米以上且没有踩水涟漪时，启用高水位模型。退水低于 117 厘米、相机过低或出现踩水事件时，恢复完整远岸。贴近池壁时切到八段垂蔓。三者使用相同的池壁水位参数。新资源缺失时仍可使用完整远岸。开发参数 `-JinCiOldWangchi` 可关闭这一层切换。

### 复拍

[检查脚本](../Tools/xilan_check.py)核对两组各 270 帧的机位、水位、材质和岸线可见性。0 至 89 帧从献殿转身，90 至 179 帧匀速推近南岸，两版都在第 132 帧切到近岸。第 180 帧切到退水镜头，第 185 帧水位降到 116.30 厘米，新版恢复完整远岸。三段中单帧全画面灰度平均绝对差的最大值分别为 0.00445、0.00237 和 0.00084，灰度范围为 0 至 255。复拍未发现可见断层。结果只覆盖这些机位和水位变化。实机与对照视频分别保存在本地 `Saved/Wangchi/Wangchi.mp4` 和 `Saved/Wangchi/compare.mp4`。

### 重建

在工程根目录依次运行。缺少 UE 网格时将 `-JinCiWangchi` 改为 `-JinCiWangchiApply`。导入工具保留已有资产。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/fenan.py -- --wangchi
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiWangchi \
    -run=pythonscript -script="$PWD/Tools/wangchi_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --wangchi
```

## 1.118 垂蔓 · 鱼沼南岸藤叶

沿南廊俯身看鱼沼，先看菖蒲下方垂到水边的叶片，再看水位下降后贴着石缝伸展的藤梢。旧版藤叶的肩部和叶尖轮廓相近。新版沿用原有 105 条藤茎和 1,050 个叶柄端点。每株有一组主要叶形，越靠近梢端，叶片越窄。359 片心形叶、273 片浅裂叶和 418 片窄叶各自有不同的叶肩、扭转角度、中脉拱度和卷边。幼叶偏浅，成熟叶较深，部分老叶呈黄褐色。这些形态是关卡美术设计。

[建模脚本](../Tools/chuiman.py)沿用苔汀的石壁、菖蒲、蕨叶和苔团生成过程，新的随机序列只作用于藤叶。[可编辑母版](JinCi_Chuiman.blend)与回读 FBX 均为 225,074 个三角面，较分岸增加 10,134 个。石材仍占 32,884 个三角面。72 处池壁检查通过，未发现退化三角形，最近顶点离通行中轴约 8.41 米。

双面材质沿中脉和侧脉加强叶色变化，在叶缘加入小块褐斑。细脉随距离淡出。叶柄保持固定，叶尖沿风向摆动并轻微上下翻动。沿用原有的八段近岸、三种材质槽和远岸切换距离，无新增碰撞。运行时缺少任一近岸网格会整组回退到分岸。开发版可用 `-JinCiOldChuiman` 查看旧版。沿用细澜水面和苔汀静态岸影，倒影中的植被轮廓不会逐叶跟随摆动。

### 重建与复拍

按顺序运行。已有母版时将 `--publish` 改为 `--check`，仅检查草稿。分段脚本读取 `Art` 下的母版。缺少 UE 资产时将 `-JinCiChuiman` 改为 `-JinCiChuimanApply` 只补建缺件。

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/chuiman.py
"$B" -b --factory-startup --python-exit-code 1 -P Tools/chuiman.py -- --publish
"$B" -b --factory-startup --python-exit-code 1 -P Tools/fenan.py -- --chuiman
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiChuiman \
    -run=pythonscript -script="$PWD/Tools/fenan_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --chuiman
```

[复拍脚本](../Tools/xilan_check.py)核对新旧版本的帧序、实机镜头、八段近岸、池壁水线和水面材质。每版 270 帧，1280 × 800、30 帧每秒。鱼沼转身时全画面灰度平均绝对差为 0.0017，高水位镜头左下角藤叶区域为 6.43。退水时，上方 315 行的平均差为 2.22，下方 265 行为 0.024。上述数值基于 0 至 255 灰度，只反映变化范围。录像保存在本地 `Saved/Chuiman/Chuiman.mp4` 和 `Saved/Chuiman/compare.mp4`。详见[性能记录](Performance.md)。

## 1.117 细澜 · 鱼沼石岸回波

从鱼沼南岸看红柱倒影，旧版近岸波纹沿整面墙使用相似的节奏，石块接缝和凸出的压顶石很少影响水线。这次沿用关卡的砌石和退水尺寸，让回波随每层石块的铺法改变。晋祠实景参考和游戏空间调整见下文的「鱼沼南岸与退水石壁」。

### 水线和倒影

[轮廓生成脚本](../Tools/xilan.py)复用[原池壁模型](../Tools/tingying_shore.py)的随机种子和截面，读取四面池壁九层共 705 块砌石。压顶石在靠近高水位的截面取样，下方各层读取石块正面。生成 4096 × 64 的数据纹理，每面墙占 16 行，其中 9 行记录从上至下的石层。红通道记录石面伸出距离，绿通道记录与石缝的接近程度，蓝通道为各块石头设置波纹相位。沿岸方向每个样本约 1.46 厘米。

[两套水面材质](../Tools/xilan_import.py)根据水面高度选择石层，在层间 8 厘米的范围内平滑过渡。迎岸波、回波和沿墙流动的短波共同影响倒影法线。贴岸约 37 厘米内增加断续亮边，石缝附近的波纹横向偏转。离开岸边 218 厘米后，新增法线扰动归零。阶梯开口、墙角、远景和退水末段逐渐恢复原有表现。亮边来自材质计算，水面几何与碰撞不变。

静水和脚步涟漪共享这份轮廓。保留原来的四个入水事件、睡莲滴水和近远两套阶梯材质。若静水或涟漪材质缺失，[运行时](../Source/JinCi/Court.cpp)成对回退到洄滩。开发参数 `-JinCiOldXilan` 可单独关闭这次调整。

### 重建与复拍

在工程根目录执行。首次创建缺失资产时将 `-JinCiXilan` 改为 `-JinCiXilanApply`，已有资产仅读取核验。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiXilan \
    -run=pythonscript -script="$PWD/Tools/xilan_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --xilan
```

[复拍检查脚本](../Tools/xilan_check.py)逐帧核对新旧机位、水位、池壁材质的水线和实际水面材质。每版 270 帧，1280 × 800，30 帧每秒。依次拍摄带界面的鱼沼转身、南岸红柱倒影和斜俯视退水。水位从 125 厘米降至 −830 厘米。实机视频和左右对比保存在本地 `Saved/Xilan/Xilan.mp4` 和 `Saved/Xilan/compare.mp4`。

南岸高水位镜头共 90 帧。按 0 至 255 的灰度计算，新旧画面上方 315 行的平均绝对差为 0.00056，下方 265 行为 1.428。在下方区域每 5 帧取一次样，与半秒后的画面比较，平均绝对差从 3.505 增至 4.027。变化主要落在近岸的倒影，远处转身镜头变化很小。该指标只衡量画面变化幅度。斜看石岸时，部分石块前的水线仍较直。性能测量见[南岸帧时](Performance.md)。

## 1.106 拱基 · 鱼沼白阶的侧面和阶脚

退水后，从东南池底的「飞梁桥墩」拓印台看向白阶，旧版每一级踏步下面都能直接看见后面的地面。四座[新白阶](../Content/Gongji/SM_GongjiFlight.uasset)在低处用分层石基承托，靠近水痕的位置留有一孔小拱。十一块楔形拱石沿圆弧排列，拱顶的石块略向外凸。拱内横向贯通，能看到另一侧的湿地和石壁。原来的两道短边条换成顺坡分段的石线，与拱基上沿相接。沿用飞梁的湿石材质，水草、拓印台和桥下通路保持原位。

造型参考庭院已有的梁柱、苔石和池岸比例。小拱服务于游戏中的[白阶回访与水痕线索](../Design/02-关卡与谜题.md)，属于关卡创作，未按文物实测。孔宽约 88 厘米，拱顶离池底约 60 厘米，只表现泄水空间。原有退水逻辑和水位曲线不变，孔内没有新增流体模拟。

[源模型](JinCi_Gongji.blend)由[拱基脚本](../Tools/gongji.py)调用[白阶生成函数](../Tools/baijie.py)制作。旧模型保留。单座从 20,616 个三角面降至 18,196 个，四座合计减少 9,680 个三角面。每座仍是一件网格和一个材质槽。[场景接入](../Source/JinCi/Court.cpp)保持原来的 100 个碰撞体，逐级检查位置和角色阻挡通道。新增石基只放在前七级下方，这里的最大净高为 126 厘米，角色胶囊高 180 厘米。新模型不生成额外碰撞、重叠事件或导航障碍。

用 `bash Tools/qianjie_study.sh --gongji` 复拍，开发版单独加 `-JinCiOldGongji` 可以回看旧白阶。两版各 270 帧，30 FPS，1280 × 800。第一镜从东南池底转向白阶，第二镜正对小拱，第三镜俯视退水的最后一段。第三镜按相同的水位进度取样，完整机关流程另由主线回归验证。两版水位、草丛显隐和视角序列一致。[画面检查](../Tools/gongji_motion.mjs)中，游玩镜头与拱口近景的指定区域分别有 5.85% 和 73.31% 的像素灰度变化至少 10 级，近景桥柱对照区平均差小于 0.001 级。拱口内与拱顶的亮度差保持在约 33 级。帧时见[性能记录](Performance.md)。

[玩法日志检查](../Tools/check_playtest.py)还验证了「飞梁桥墩」定点回访。角色在距拓印台约 95 厘米处着地，位于 175 厘米交互范围内。第一次拓印让收集数增至四，再次使用后仍为四。

用 Blender 后台执行 `Tools/gongji.py` 在 `Saved/Gongji/mesh` 生成临时模型与 FBX。仅当新的源文件不存在时才可加 `-- --publish`。用 UE 的[导入脚本](../Tools/gongji_import.py)回读网格。仅在缺失时加 `-JinCiGongjiApply` 导入。[网格检查](../Tools/gongji_audit.py)直接读取新旧两份 Blender 源文件。1,950 处踏面采样的高差均小于 0.01 厘米，246 条横向射线穿过拱口，从第九级下方开始的通行区另有 7,344 条净空射线通过。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/gongji_audit.py
```

## 1.103 出澜 · 水宫侧洞瓦顶与退水

旧版把侧洞门楼、地宫和入口双圈一起隐藏，绞盘完成退水后整座门楼才出现。1.102 的岸脚复拍预设了机关已开，再单独移动水面，因而没能暴露这个问题。现在[入口外观](../Source/JinCi/WaterPalace.cpp)独立于地宫，庭院水位降到脊端时开始显示，由实际水面遮住余下部分。门楼不需要在退水结束时更换模型。

[新瓦顶](JinCi_Chulan.blend)为游戏侧洞设计，沿用院内灰瓦和起翘屋脊的轮廓。两坡各有 35 道筒瓦，与板瓦分开造型。每道沿坡分三段，相邻瓦片搭接。檐口逐个制作瓦当与中心凸饰，正脊向两端弯起。瓦顶长约 5.43 米、深约 1.45 米，复用飞梁湿石材质和庭院水位参数。[UE 网格](../Content/Chulan/SM_Chulan.uasset)有 60,572 个三角面、一个材质槽，不参与角色碰撞或导航。保留原门楣和门柱的镜头阻挡体。

三处局部补光分别在光源出水后的 40 厘米内渐亮。地宫、双圈、镜头阻挡与 E 键交互仍等退水完成后才开启。返回池底时沿用 1.101 的落点和朝向。开发版可加 `-JinCiOldChulan` 复现原门楼和原显隐时机。

运行 `bash Tools/qianjie_study.sh --chulan`，输出 `Saved/Chulan/compare.mp4` 与 `Saved/Chulan/Chulan.mp4`。两版各 270 帧，前两镜为白阶游玩视角和瓦顶近景。末镜以横桥已开、守卫已清为起点，调用北绞盘动作，由正常游戏时钟完成退水。帧号从 0 开始，新版第 199 帧开始露出瓦脊，第 225 帧青色补光启动，第 227 帧两侧暖光启动。第 262 帧机关完成，入口双圈与通行权限同步开启。旧版在这一帧才出现门楼。详见[状态检查](../Tools/chulan_check.py)、[画面对照](../Tools/chulan_motion.mjs)和[固定机位性能](Performance.md)。

[建模脚本](../Tools/chulan.py)默认写入 `Saved/Chulan/mesh`。用 Blender 后台重建后，在 UE Python 命令行工具中执行[导入脚本](../Tools/chulan_import.py)，只在缺少网格时加 `-JinCiChulanApply`。完整检出时直接编译并复拍即可。

## 1.101 引归 · 东北白阶与水宫侧洞

退水后从东北白阶往下看，原先横在右侧的门柱会遮住交互双圈。由镇水前殿返回时，角色中心与右侧灯座中心的水平间距只有 30 厘米，石灯与角色轮廓重叠。

[侧洞布置](../Source/JinCi/WaterPalace.cpp)沿用水宫的门楼与石灯。门楼转过 90°，与白阶共用中线。两灯外移，分别压在两层座石上。门槛前用三块石板铺出落脚区，边条收口。暖灯照亮两侧，青色补光留在门下。这是游戏中通往水宫的入口设计。

[侧洞交互](../Source/JinCi/DepthGameplay.cpp)与地面双圈使用同一位置。新版落点距两灯中心各约 2.88 米，距入口中心 2.40 米，离开 1.74 米交互范围后还有 66 厘米余量。保留原有四路踏步碰撞。缺少完整四段白阶时沿用原布局。

运行 `bash Tools/qianjie_study.sh --yingui`，在 `Saved/Yingui` 生成两段 9 秒视频。前两镜分别从台阶上转动视角和从侧前方观察门楼，两版共用机位。第三镜从返回池底后开始，跟随角色上阶。旧版与新版落点横向相差 5 厘米，第三镜只检查各自的回程。

[路线复核](../Tools/yingui_check.py)在退水状态把角色置于侧洞入口，向 UE 发送 E 键进入前殿，转向后用 W 靠近返回点，再按 E 离开。回程落地时没有再次触发入洞提示。持续按 W 后，角色在桥面落地，胶囊中心高 92.2 厘米。两版各检查 270 帧。

视频结束后继续模拟按键。角色在桥面转身，沿阶直走，经过中段，在池底 Y = 1,990.3 厘米处停稳。新版沿中线走到距双圈中心约 1.40 米处，出现入洞交互。旧版沿同一方向走到相同纵深时，与旧入口相距约 2.28 米，超出原有的 1.94 米交互范围。下行验证记录在两份日志中。[画面检查](../Tools/yingui_motion.mjs)与[近景性能](Performance.md)分开记录。

## 1.99 白阶 · 鱼沼四路回桥

[关卡策划](../Design/02-关卡与谜题.md)安排了四处从池底返回飞梁的白石阶。退水后站在东南拓印台旁，朝桥心看，浅色石板的前缘在阴影下勾出逐级上升的路线。每五级的侧石带一对低浮雕莲纹，呼应桥心铜嵌。石阶尺寸、莲纹与磨损根据游戏视距设计，未取用文物测绘数据。

[可编辑源模型](JinCi_Baijie.blend)沿本地 Y 正向上升，25 级各高 28 厘米、进深 60 厘米。踏面以三块和四块石板交替铺设。每块石板前缘有独立倒角和小缺口，边缘压石与侧面分层收口。四处共用[一段楼梯网格](../Content/Baijie/SM_BaijieFlight.uasset)，单段 20,616 个三角面、一个材质槽。沿用[飞梁石材](Surfaces.md)和同一份水位参数。水面高于楼梯最高点时整段隐藏。

原关卡还在走廊网格中合并了 100 块盖板，顶面高于可行走面 3.5 厘米。第一次复拍时这些盖板挡住了石缝。[去重脚本](../Tools/baijie_walkways.py)只读取原场景，在内存副本中按顶点坐标识别 800 个顶点和 600 个四边面，逐面核对保留部分的坐标、法线、颜色、材质和 UV。导入后的[走廊副本](../Content/Baijie/SM_BaijieWalkways.uasset)从 13,860 减至 12,660 个三角面，保留原来六个材质槽。原始场景和原网格均保留。

[运行时装配](../Source/JinCi/Court.cpp)沿用原有踏步的碰撞，仅替换显示。要求四段的 100 个踏步中心与可行走面的高度和位置逐一吻合，且原碰撞阻挡角色。网格缺失或校验失败时沿用原外观。开发版加 `-JinCiOldBaijie` 可以回看旧版。

复建时先导出两份网格，再由 UE Python 命令行运行[资产校验脚本](../Tools/baijie_import.py)。仅在缺少网格时加 `-JinCiBaijieApply`。下列 Blender 命令在 `Saved` 中生成草稿，不覆盖已提交的源模型。已有网格的工程编译后可直接运行最后一行复拍。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/baijie.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baijie_walkways.py
bash Tools/qianjie_study.sh --baijie
```

[机位与水位检查](../Tools/baijie_check.py)核对两组各 270 帧的截图、视角和材质参数。视频 `Saved/Baijie/compare.mp4` 左为 1.98，右为 1.99。前 3 秒是拓印台旁的玩家视角，中间 3 秒观察踏面和石缝，末 3 秒从上方复拍完整水位曲线，未改变游戏里的实际退水时长。

[逐帧画面对照](../Tools/baijie_motion.mjs)在 0–255 灰度上计算选区内相邻像素行的平均绝对差。新旧版相比，玩家镜头、石阶近景、退水末段的踏步选区分别增加 1.28、1.03、3.25 级。满水阶段所测区域与旧版的平均绝对差低于 0.01 级。该检查只衡量局部边缘变化。[实机帧时](Performance.md)另列。

## 1.96 指津 · 飞梁桥心三岔

[关卡策划第 07 段](../Design/02-关卡与谜题.md)安排了三条出路。之前的方向提示只适用于面朝正殿的玩家。现在靠近桥心时，右上角任务栏按相机朝向显示三枚方向针。转动镜头时方向针跟着变，桥面铜嵌固定在各自的出口。

| 桥面铜嵌 | 去向 | 未完成 | 完成后 |
| --- | --- | --- | --- |
| 八瓣莲 | 正殿 | 直入正殿，净泉 | 净泉后恢复回访目标 |
| 铜楔与水纹 | 水宫 | 下水宫，止浊流 | 铜楔已取 |
| 三道风纹 | 高梁 | 登高梁，备龙柱 | 龙柱已布 |

- [铜嵌几何](../Source/JinCi/Fengsui.cpp)复用风眼的铜饰材质。三枚纹章共 2,728 个三角形，合用一个网格段，各自距桥心 5.24 米，位于原莲纹以外。它们是为游戏设计的方向标记。没有新增交互、碰撞或落脚面。
- [方位计算](../Source/JinCi/BridgeGuide.h)使用玩家到各桥口的向量，随相机水平转角换算屏幕方向。按玩家距桥心 6.2 米以内、桥面角色高度和退水状态判断显示范围。离开桥心后[任务栏](../Source/JinCi/Court.cpp)恢复常规目标。已准备的支路用青色箭头及完成文字区分，没取铜楔或没布柱仍能直入正殿。
- 读取原存档中的铜楔和龙柱标记。仅完成梁廊挑战、尚未在平台布柱时，高梁一行仍显示「备龙柱」。进入水宫、梁廊和正殿时隐藏桥面铜嵌，回桥后再显示。

编译后运行 `bash Tools/qianjie_study.sh --zhijin`，在 `Saved/Zhijin/compare.mp4` 查看同机位对照。每版 270 帧，先从桥心看向正殿，再模拟取得铜楔后从水宫转向风眼，最后俯看三枚铜嵌。开发参数 `-JinCiOldZhijin` 用于关闭本轮桥心提示和铜嵌。

[实机记录检查](../Tools/zhijin_check.py)核对两组机位、准备标记和可见性。[画面检查](../Tools/zhijin_guide.mjs)读取前 180 帧中箭头的颜色和指向，共 540 次，另查三个俯视时刻的地面纹章。[独立测试](../Prep/UE59/test_pond.cpp)覆盖四种支线组合、背向正殿、偏离中心和退水期间读档。

## 1.94 引灯 · 鱼沼退水后的水宫入口

从桥心沿左侧石阶下行，入口两侧的石灯和门楣上的水纹指向镇水前殿。门套内仍能看见机关。这里是[地下水宫支线](../Design/02-关卡与谜题.md)的游戏场景，装饰沿用前殿的设计，未按现实晋祠遗构复原。

[原关卡](../Tools/build_court.py)的入口和过道各有一盏强度为 650 的无阴影白色点光源。退水后亮斑越过女儿墙，从俯视机位能看到一圈白光，玩家下阶时墙面和踏步的纹理也被冲淡。

- [水宫照明](../Source/JinCi/WaterPalace.cpp)仅在精细版匹配到两盏可移动光源后才生效。入口改为暖色，强度 39，半径 532 厘米。过道改为冷色，强度 178，半径 581 厘米。前殿深处的两盏原灯保留。
- 第 21 级踏步上摆放两座石灯，朝通道内侧偏移灯芯的局部光源，半径 327 厘米。两道门框沿用 [SM_Arch 和 SM_Lamp 的原始模型](../Tools/grotto.py)，石灯和门套随水宫显示，均不增加角色或相机碰撞。门扇仍由原来的水位机关控制。
- 开发版参数 `-JinCiOldYindeng` 保留原入口。编译后运行 `bash Tools/qianjie_study.sh --yindeng`，按玩家下阶、退水俯视、近看门套的顺序复拍，每版 270 帧。视频写入本地 `Saved/Yindeng/compare.mp4`。
- [亮度检查](../Tools/yindeng_light.mjs)每个镜头抽查 6 对画面。1280 × 800 玩家视角里，入口选区灰度达到 225 的像素从 8,147–8,279 个降至 422–529 个。另查右侧受光石墙、桥心和前殿机关，避免整幅压暗。该检测用于发现过亮区域回归，不能代替实机观感判断。

## 1.92 风穗 · 献殿和桥头的上升风场

[关卡设计](../Design/02-关卡与谜题.md)中有两处乘风点。第一处在献殿前阶左侧，通往南廊。第二处在鱼沼退水后开启，通往上层。铜盘、飘带和升起的银杏叶是为提示玩法设计的装饰，未依据晋祠文物复刻。

[风眼几何](../Source/JinCi/Fengsui.cpp)在精细版启动时生成。每座铜盘带有 16 片弧形叶片、8 瓣莲心、48 枚铜钉和两只系带环。两条青色主带和两条较短金带从铜环向上展开。39 枚带折痕的扇叶和 10 道细线围绕中段上升。在献殿侧另有七对嵌叶标记，从石阶指向铜盘。每个风眼各用一个网格组件和一个材质槽，献殿侧 15,816 个三角形，桥头 14,976 个。

[材质源码](../Tools/fengsui_import.py)复用庭院石灰岩纹理，以顶点色区分石面、氧化铜、金边、青色嵌饰和丝带。顶点偏移按带长和风相位改变弯曲，保留系带端的位置。扇叶到达顶部时缩小，再从下方进入下一轮。动画使用周期函数，未做布料碰撞或流体模拟，角色可以穿过飘带。精细光照下投影，性能模式关闭这两处投影。

### 装配和交互

[场景代码](../Source/JinCi/Court.cpp)核对精细地图的 6 层旧盘、5 对上升箭头和 3 块路径标记。仅隐藏符合形状、位置、大小和无碰撞条件的旧组件。保留原关卡、原演员标签和 13 个机关关联对象。缺失材质或旧标记数量不匹配时沿用旧版。新组件不碰撞，不影响寻路，离开庭院时隐藏。

| 风眼 | 坐标（厘米） | 启用条件 | 按 E 后的目标（厘米） | 弹道计算时长 |
| --- | --- | --- | --- | --- |
| 献殿 | −3210，−910，150 | 地面可交互时 | −3300，−3150，900 | 2.25 秒 |
| 桥头 | 0，2180，0 | 退水后 | 2200，2350，1400 | 2.65 秒 |

交互要求角色脚下到风眼的水平距离小于 240 厘米，高差小于 120 厘米。保留原有乘风、落地与旅程逻辑。两条键鼠流程均检查先从献殿乘风，再开闸、退水和开启桥头风眼的顺序。

### 实机复拍

在本机 UE 5.9 开发版构建完成后关闭编辑器。第一条 UE 命令只读核对材质。仅在资源缺失时加入 `-JinCiFengsuiApply` 创建。复拍依赖 Python 3、Node.js 的 sharp 和 Xcode 的 Swift 编译器。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/fengsui_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --fengsui
```

[复拍脚本](../Tools/qianjie_study.sh)以 1280 × 800、每秒 30 帧拍摄两版。第 0 至 89 帧保留第三人称镜头和乘风提示，第 90 至 179 帧从水侧观察铜盘与飘带，第 180 至 269 帧切到退水后的桥头。后两段使用固定机位，桥头镜头由复拍程序设置退水和角色位置。实际乘风流程另用键鼠路线验证。

[记录检查](../Tools/fengsui_check.py)逐帧核对两版的角色位置和交互状态。[画面检查](../Tools/fengsui_motion.mjs)在每个镜头抽取六帧，核对动画变化和左上角 HUD。单画面 `Fengsui.mp4`、并排对照 `compare.mp4` 和两组原图都在本地 `Saved/Fengsui` 目录。入口渲染成本见[性能记录](Performance.md)。

## 1.75 岚岫 · 从院内看西山

[中国古迹遗址保护协会图录](https://icomoschina.org.cn/Upload/File/202108/20210804181048_6645.pdf#page=60)记载晋祠位于悬瓮山麓。[《山西太原晋祠园林艺术赏析》](https://article.xuexi.cn/articles/index.html?art_id=3407884347933194674&item_id=3407884347933194674&ptype=-1&share_to=copylink&showmenu=false&source=share&study_style_id=feeds_default&t=1593679561880)提供了坐西朝东的总平面参考。游戏从东向西沿正 X 轴行进。山门步道比鱼沼高 36 米，原有山脚大多隐在院墙后。现在沿中轴走向献殿时，远处山谷在屋脊上方展开。转身朝东，山势向两侧下降，保留日轮和门楼之间的天空。山势、比例与植被颜色按关卡视线设计，未使用实测高程。

[远山生成](../Source/JinCi/DistantRange.cpp) 在精细地图进入游戏时找到原有 `SM_Hills`，给它的场景对象附加两个无碰撞、无投影的组件。旧山脚保持原位。近、中、远三层山体在不同半径上起伏，合计 53,760 个三角面。山脊角度与坡面高度共同控制纹理采样，避免侧坡被拉成斜条。近坡偏青绿，远坡偏蓝灰，沿用各区域的指数高度雾。山体用自发光颜色近似固定日照下的亮坡与阴坡，改变太阳方向时需要重调。

[云场生成](../Tools/lanxiu_field.mjs) 输出可平铺的 1024 × 1024 线性数据，三个通道分别储存密度、迎光侧起伏和小尺度扰动。[材质脚本](../Tools/lanxiu_import.py) 将两组采样按不同速度平移，叠加到原有天空上。越接近地平线，薄云越淡。云层采用有深度测试的高空透明平面，不投射移动云影。岚岫版浅池仍使用原有环境全景。[云波版](Surfaces.md)已接入同一套山脊和云场。

### 同机位验收

开发版加 `-JinCiOldLanxiu` 可回看蒲影版。离线页 `Saved/ArtReview/JinCi-Lanxiu-1.75.html` 提供 15 组 1600 × 1000 的同机位画面。从「南院远山」看池岸到山顶的纵深，切换「中轴望山」检查屋顶轮廓，再从「回望东门」观察逆光。五个新增机位检查上部天空和下部通道，仰拍「岭上薄云」时只在底部 100 行检查墙体，避免把门洞后的远山当作近景。步道 40 个植被批次的网格校验值、位置和碰撞均与蒲影版一致。[南院性能记录](Performance.md)

在工程根目录执行下列命令。材质脚本默认只读。工程副本缺少岚岫资产时，先执行 `node Tools/lanxiu_field.mjs`，再给下面的材质命令追加 `-JinCiLanxiuApply`。离线页面检查使用 sharp 和 Playwright。

```bash
set -e
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/lanxiu_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --lanxiu
done
node Tools/qingbo_compare.mjs --lanxiu --check
```

## 1.58 含芳 · 花枝与浅池

主庭院和山门至两院的灌木长出弯曲的宽叶，主枝与侧枝上的花冠开合各异。九座浅池的睡莲各自起波，主鱼沼沿用苔汀版。[网格、水面与实机复拍](GardenLife.md) · [性能实测](Performance.md)

## 1.57 苔汀 · 鱼沼南岸与退水石壁

[可编辑近岸模型](JinCi_Taiting.blend) · [UE 资产](../Content/Taiting) · [生成与检查](../Tools/taiting.py) · [材质与导入](../Tools/taiting_import.py) · [近岸性能](Performance.md)

在南廊西侧靠近池沿，沿石缝看向水面。菖蒲下方可以看到短藤的叶肩向两侧翻卷，蕨叶沿中脉弯曲。退水时观察水面上方的一段石壁，贴着水线的暗边跟随水位下降，旧水位的浅色沉积和更长的渗痕留在原处。保留 1.49 版参照晋祠鱼沼布置的方池和十字飞梁。植物种类、分布和退水幅度按游戏空间设计。

**近岸网格**　保留原有 32,884 个石面三角形和 2,065 片长叶。重新生成 1,204 片蕨叶和 1,050 片藤叶，分别用五道和九道截面控制叶缘起伏，较大的藤叶在中脉两侧各多一列顶点。沿 91 块压顶石采样，在部分石缝生成 507 处主苔团和 1,014 处小苔团。植株根部原有的 60 个扁椭球换成 300 片贴合石面坡度的苔层。所有细节合并进一个近岸网格，仍用石、叶和木三个材质槽，不增加碰撞。

**叶色与风动**　独立的 UV 区间区分长叶、藤叶、蕨叶和苔层。双面叶材质按叶脉分布调色，边缘保留局部枯斑和透光。距离增加时减弱细脉。以叶柄为固定端，叶尖随同一阵风按不同幅度摆动。苔层保持静止。

**水与石**　近远岸共用水位参数和石材质。新水面从近岸 FBX 投影出四面岸影，沿用澄汀的远处细波过滤和漪荷的睡莲接触图。岸影使用静态投影，不能反映每帧叶尖的摆动和移动角色。沿用澄汀远岸、两档睡莲和切换距离，近远网格直接切换。开发版加 `-JinCiOldTaiting` 回看澄汀。

**验证与复拍**　Blender 母版和回读 FBX 都有 214,940 个三角面，检查通过 72 处池壁，未发现退化三角形。最近的顶点距通行中轴 8.41 米。独立目录重建后，顶点坐标、面索引、材质槽分配、纹理坐标、顶点色和岸影 PNG 与原稿一致。由项目根目录运行下列命令，保留漪荷与澄汀目录。Blender 默认在 `Saved/Taiting/mesh` 生成草稿，`--check` 回读并输出岸影，`--publish` 只在母版缺失时创建母版。UE 首次补建缺失资产时在 `-JinCiDetail` 之后加 `-JinCiTaitingApply`。复拍会替换本地同名对照和影片。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/taiting.py
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/taiting.py -- --check
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' -ModelContextProtocolPort=8611 \
  -run=pythonscript -script="$PWD/Tools/taiting_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/qingbo_study.sh before --taiting
bash Tools/qingbo_study.sh after --taiting
node Tools/qingbo_compare.mjs --taiting --check
bash Tools/qingbo_reel.sh --taiting
```

在 `Saved/ArtReview` 打开 `JinCi-Taiting-1.57.html` 可拖动查看 20 组同机位实机图。建议先看「石缝藤叶」和「临水垂叶」的叶片转折，再看「石缘苔簇」里的接缝，最后对照「退水中」与「退水石壁」里的湿痕。短片 `JinCi-Taiting-1.57.mp4` 前 9 秒依次展示垂藤、蕨叶和石缝，随后 3 秒移向睡莲，最后 3 秒记录退水。

## 1.56 澄汀 · 从献殿望向水面

[远景母版](JinCi_Chengting.blend) · [近景母版](JinCi_Yihe.blend) · [UE 资产](../Content/Chengting) · [网格生成](../Tools/chengting.py) · [水面与导入](../Tools/chengting_import.py) · [切换规则](../Source/JinCi/PondRange.h) · [性能记录](Performance.md)

从献殿门内望向圣母殿，鱼沼里的睡莲只占画面很小一部分。拉近后才逐渐能分辨花丝、叶脉和翻卷的边缘。岸草和水上的睡莲分别选择模型精度。比如在低角度全景中，眼前的岸草保留原模型，对岸的睡莲使用远景模型。开发版使用 `-JinCiOldChengting` 回看漪荷，使用 `-JinCiOldYihe` 回看林汀。

| 可见模型 | 岸景三角面 | 睡莲三角面 | 合计 |
| --- | ---: | ---: | ---: |
| 全近景 | 144,546 | 125,970 | 270,516 |
| 近岸与远处睡莲 | 144,546 | 23,422 | 167,968 |
| 远岸与近处睡莲 | 101,956 | 125,970 | 227,926 |
| 全远景 | 101,956 | 23,422 | 125,378 |

面数取自 UE 导入后回读的两个网格，不含水面、桥体、阴影或其他渲染通道。两个远景网格与近景网格一起加载，因此增加了约 5.6 MiB 的磁盘资产和相应的常驻开销。每组同时只显示一个模型。全部退水后两组睡莲都隐藏。近远景共用湿石材质实例，水线跟随同一条曲线。新网格不参与碰撞和导航。

**建模**　按原始种子重新采样，没有改动漪荷母版。远处的芦苇、蕨叶和挂藤减少纵向分段，仍保留根部、中脉折面和叶尖。睡莲保留各层花瓣与花蕊，沿径向抽取叶片轮廓和内部支撑环，保留叶片开口和穿水茎段。石岸仍有 32,884 个三角面。回读 FBX 检查了 72 处池壁和 135 个接水点，茎根最大水平偏差约 0.55 厘米。

**切换**　用镜头到岸边植被带、六个包围十簇睡莲的区域的最近距离，乘以水平视野半角的正切。用改变后的距离判断应显示的模型，拉近视野时能看到更多细节。岸草超过 780 厘米切远，回到 660 厘米内切近。睡莲使用 650 和 530 厘米。中间区间保持原状态。两组整体切换，任何一簇近处睡莲都会使整池睡莲恢复高精度。切换没有淡入淡出。

**水面**　根据一个像素覆盖的水面尺寸，逐步减弱远处倒影受细波法线的扰动。近景高光和叶缘波纹仍用原法线。反射射线落在岸景图有效高度以上时，直接跳过岸图采样和湿石计算。沿用漪荷的岸影、接触图和庭院全景，移动角色仍不会出现在水面倒影中。

**复拍**　从仓库根目录运行以下命令，先准备好漪荷版的资产。Blender 的 `--check` 只核验草稿，`--publish` 仅创建尚不存在的母版。UE 默认只读，首次补建资产才在 `-JinCiDetail` 后加 `-JinCiChengtingApply`。重新生成对照或视频会替换本地同名产物。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/chengting.py
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/chengting.py -- --check
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' -ModelContextProtocolPort=8611 \
  -run=pythonscript -script="$PWD/Tools/chengting_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/qingbo_study.sh before --chengting
bash Tools/qingbo_study.sh after --chengting
node Tools/qingbo_compare.mjs --chengting --check
bash Tools/qingbo_reel.sh --chengting
```

在 `Saved/ArtReview` 打开 `JinCi-Chengting-1.56.html` 对照 17 组同机位截图。脚本检查机位、两组模型的可见状态、退水高度和庭院八批植被摘要。短片 `JinCi-Chengting-1.56.mp4` 的第 6 至 9 秒连续移向西南角的花簇。这 90 帧内，睡莲在第 25 帧、岸草在第 68 帧分别切近一次。后续回看时可在两处检查叶片轮廓和水面交界。最后 3 秒记录完整退水过程。

## 1.55 漪荷 · 鱼沼的睡莲与南岸

[可编辑网格](JinCi_Yihe.blend) · [游戏资产](../Content/Yihe) · [睡莲](../Tools/yihe_lilies.py) · [岸草](../Tools/yihe_shore.py) · [叶片材质](../Tools/yihe_import.py) · [水面材质](../Tools/yihe_water.py) · [性能记录](Performance.md)

**看哪里**　从飞梁向南廊看朱柱和草丛的倒影，低头看西南角的睡莲。退水后沿南岸观察石缝里的根茎。开花的睡莲有四轮花瓣、外萼和三圈花蕊。叶片的主脉随半径分为 7、10、13 道，近处的侧脉带有起伏，叶缘向下翻卷。采用双面透光、顶点色和全精度睡莲 UV。南岸的长叶沿中脉折起，风只带动岸边的叶片，叶根固定。十簇睡莲沿用原有 122 片浮叶、6 朵花和 7 个花苞的位置。山门和两院的九座浅池保持林汀版。

**贴水与退水**　实机近景中，部分浮叶内部穿过水面，出现三角形黑斑。现在将叶片内侧托到水面上方约 1.2 毫米以上，外缘仍可没水。关闭漂浮网格的投射阴影，消除叶缘外侧的第二道黑边。沿实际叶片与花瓣轮廓生成 2048 × 2048 的距离场，控制近水遮光、亮边和涟漪。岸草与石壁仍投射阴影。四岸倒影来自导出网格的 2048 × 1024 投影，随视角和水位查找石壁与植物，也会显示湿痕。倒影使用静态岸景，无法反映实时摆动的草尖、玩家或怪物。

**关卡约束**　保留原有台阶、桥体、碰撞和水位曲线。水面在满水、半程和退尽时分别位于 125、−352.5、−830 厘米。退尽时花簇最高处约为 −807.8 厘米，低于 −700 厘米的池底。浮叶随水面移动，岸草固定在石岸。两个新网格均不参与导航、碰撞或重叠检测。开发版加 `-JinCiOldYihe` 可整组回看林汀版的石岸、睡莲和水面。

**复核与重建**　从仓库根目录运行下列命令。Blender 写入 `Saved/Yihe/mesh`。第二条命令回读源文件与两份 FBX，检查 72 处石壁、135 处接水点、两条轴线的净空、UV、材质槽及退化面，并由回读的岸景烘焙倒影图。首次保存母版可把 `--check` 换为 `--publish`，不会覆盖已有母版。FBX 总计 270,536 个三角面，UE 回读岸景 144,546 面、睡莲 125,970 面。导入时睡莲少了 20 个三角面，近景已复查。FBX 中茎根与水面交线的最大偏差为 0.55 厘米。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/yihe.py
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/yihe.py -- --check
python3 -B Prep/UE59/test_garden.py PondArtTest -v
```

UE 脚本默认只读。首次导入时，在 UE 命令的 `-JinCiDetail` 后加 `-JinCiYiheApply`，会补建缺失资产并为漪荷睡莲开启全精度 UV。已有材质与网格不会被替换。运行复拍前如需保留旧的同名图片和视频，请先另存。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for step in import water; do
  "$ED" "$PWD/JinCi.uproject" -JinCiDetail -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum \
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' -ModelContextProtocolPort=8611 \
    -run=pythonscript -script="$PWD/Tools/yihe_$step.py" -nullrhi -unattended \
    -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
done
bash Tools/qingbo_study.sh before --yihe
bash Tools/qingbo_study.sh after --yihe
node Tools/qingbo_compare.mjs --yihe --check
bash Tools/qingbo_reel.sh --yihe
```

在 `Saved/ArtReview` 打开 `JinCi-Yihe-1.55.html` 可逐张比较 14 组同机位截图。生成网页前，脚本会校验两版相机参数、三档水位、模型、材质以及庭院八批植被的网格摘要。五段镜头保存在 `JinCi-Yihe-1.55.mp4`，最后三秒为完整退水过程。

## 1.51 清波 · 鱼沼的岸影

[水面材质](../Tools/qingbo_water.py) · [四岸投影](../Tools/qingbo_bank.py) · [山门植被、复拍和重建步骤](GardenLife.md)

站在献殿前向南廊看，近水处有从岸边折返的细波，朱柱倒影随波横向错开。水位降到一半时，露出的石壁沿着水线继续映在水里。睡莲边缘有轻微的反光，叶片下方保留接触暗部。远处的波纹随像素覆盖范围减弱，减轻游玩时的闪动。

四段岸景从汀影原有的石岸和植物几何投影成一张 2048 × 1024 图。着色器根据当前水高和观察方向求出岸面交点，按前后顺序叠加近岸、两侧廊柱和庭院远景。两组流动法线叠加局部泉纹和回波，莲叶周围减弱扰动。这个方法能跟随水位和视角改变，移动中的玩家和怪物不会出现在倒影里。山门和两院的小池继续使用各自的水材质。

主庭院仍使用汀影的石岸、睡莲、桥面、栏杆和桥柱。满水、半水、退尽三张图使用固定机位，水位依次为 125、−352.5、−830 厘米。旧版开关 `-JinCiOldQingbo` 恢复汀影水面和上一版植被，`-JinCiOldTingying` 可回看更早的鱼沼。

## 1.49 鱼沼飞梁 · 汀影

[晋祠博物馆访谈](https://paper.people.com.cn/rmrbhwb/html/2024-10/08/content_26083990.htm)记载方池、十字飞梁与 34 根小八角石柱。游戏保留 1.12 的柱位、桥板、朱栏与四处梯口。水面升降、南廊下的睡莲和菖蒲、池壁石块数量及其苔痕是本作的场景设计。桥翼与通道的取舍见下方 1.12 记录。

**南岸**　第一版 Reeds 近景中，石沿像一道平直的灰线，两丛水草之间大段留空。现在几株带穗的菖蒲从压顶石缝间伸出来，两边压低叶片，给廊柱倒影留空。退水后露出九层错缝石、落在石沿下的藤叶和旧水线。石材的 Waterline 参数随浮叶轴点的世界高度更新。紧贴水面的石头更暗，粗糙度降低。旧水位保留一道不连续的浅色钙痕。

**水中**　十簇睡莲共有 122 片浮叶、6 朵花和 7 个花苞。近景叶片在叶脉之间补了两道弧线，叶缘卷起，叶脉和花瓣从面色改为顶点间渐变。共享布局生成 2048 × 2048 的线性遮罩，分别记录叶下遮光、贴水亮边和外圈渐变。水面沿用双向流动法线与庭院全景贴图。反射线先检查近端压顶石，再按两侧廊柱位置估算柱脚、朱漆和箍带的倒影。它能跟视角和波纹移动，无法反映经过的沈汀与怪物。

**接入 UE**　[汀影源文件](JinCi_Tingying.blend)只含新岸景与浮叶。岸景 94,866 面，浮叶花簇 76,000 面。连同原梁柱、桥面与栏杆，五件共 345,438 个三角面。仅在精细地图进入游戏时挂接，物理碰撞沿用地图。满水隐藏三件桥体，水退至池底以下时隐藏睡莲。开发构建可加 `-JinCiOldTingying` 回看 1.48。旧岸景、睡莲和旧水面也用作整组回退。新资产在 `/Game/Tingying`，保留 `/Game/Yuzhao` 的支承、栏杆、桥板和木材。

### 汀影复验

以下命令在工程根目录运行。Blender 首次导出到 Saved。发布新工程源文件时再单独运行生成脚本并追加 `-- --publish`，已发布文件不会被覆盖。UE 默认只读，首次补建缺失资源才加 `-JinCiTingyingApply`。录制和截图单独运行，先留存已有的同名对照和视频。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/tingying.py
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/tingying_check.py
"$BL" -b --disable-autoexec Art/JinCi_YuZhao.blend --python-exit-code 1 -P Tools/yuzhao_check.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiTingying -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' -ModelContextProtocolPort=8611 \
  -run=pythonscript -script="$PWD/Tools/tingying_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
bash Tools/tingying_study.sh old
bash Tools/tingying_study.sh new
bash Tools/tingying_reel.sh
```

检查 72 处池壁、135 处植株接水点、退化面、材质槽及两条轴线的净空。重导的 FBX 中，135 个植株基点到最近水面交线采样点的最大水平距离为 0.55 厘米。离桥心两轴最近的岸景和浮叶顶点分别相距 843 和 740 厘米。退水结束时花簇最高处为 −807.56 厘米，低于池底 −700 厘米。实机对照见[美术复核](CharacterReview.md)，性能见[固定视角测试](Performance.md)。

## 1.22 圣母殿 · 八龙绕柱

[独立 Blender 模型](JinCi_ChiLong.blend)　·　[UE 分级网格与材质](../Content/ChiLong)　·　[盘绕和石础](../Tools/chilong.py)　·　[龙首](../Tools/chilong_head.py)　·　[攀柱姿态](../Tools/chilong_feet.py)　·　[几何检查](../Tools/chilong_check.py)　·　[导入](../Tools/chilong_import.py)

**实景观察**　[厦门大学建筑与土木工程学院](https://arch.xmu.edu.cn/info/1161/19204.htm)介绍了殿前八条木龙与廊柱的关系。[北京日报所摄的木龙](https://xinwen.bjd.com.cn/content/s67a2ce23e4b08edd28f4a862.html)仰首张口，两臂一展一收，探出的爪上有两指分开。结合[另一组檐下照片](https://tw.trip.com/moments/detail/taiyuan-167-126864494/)看，浅色的旧木与褪色的朱柱仍能分辨，龙身绕到柱背后又从正面露出，转折处能从肢体和柱身之间看到暗处的梁枋。

**游戏造型**　沿用原地图的七开间和四对柱位。两根中柱的龙首略向内转，角枝分叉，尾梢贴近石础上方。最外一对用卷鬣代替角枝。按从南向北的顺序，仰首分指的姿态安排在第七根柱，也就是从北侧数第二根。角枝、姿势与柱位的搭配、莲瓣石础、髯须长度和配色按游戏取景设计。没有逐柱测绘。殿前柱雕只用于辨认方向，梁廊配重和终战落柱另由玩法控制。

**雕刻和表面**　龙身沿曲线收细，腹部靠近柱面，颈端伸出。每条龙身排 78 行鳞，单行 11 片，翻起的边缘朝尾部压住下一层。正面检查眼窝能否从收窄的鼻梁两侧露出，侧面检查长须与眉棱之间的负形。顶点色区分木材本色、沟底、齿尖与眼珠。引擎材质沿木纹叠加褪色、苔斑、细裂与磕痕。远处减弱细碎斑点。独立 Blender 文件预览顶点色，最终光照和纹理请看 UE 实拍。

**装配**　八件独立网格共享原轴点 (3220, 0, 150) 厘米。柱轴沿 Y 排在 ±341、±805、±1280、±1770 厘米处，底面和柱顶的世界高度为 150 和 873 厘米。游戏开始时，八件全部就绪后才隐藏原 `SM_Wood_Dragons`，保留原组件及碰撞。新网格不参与碰撞、重叠事件或导航。未播放时编辑器保留原地图。整件模型的中柱横向包围范围相距 467.85 厘米，这是模型间距，实际通行还受门扇与机关影响。把木龙和相邻十件构件分别做三角面交叠检查，80 组均通过。检查排除了原本要穿入梁架的承重柱身。

| 整排八柱 | 三角面合计 | 屏幕尺寸阈值 |
| --- | ---: | ---: |
| 原地图 | 218,128 | 原单件 |
| 近景 LOD0 | 501,916 | 1.000 |
| 中景 LOD1 | 210,806 | 0.480 |
| 远景 LOD2 | 52,703 | 0.176 |

每根柱按自身在屏幕上的大小独立选择层级。上表按八根柱都处于同一档合计，实际渲染时不同柱可能处于不同档位。[帧耗记录](Performance.md)另测献殿与檐下两个机位。

盘龙柱和殿北古柏在开局时按资源路径加载。`Config/DefaultGame.ini` 将 `/Game/ChiLong` 和 `/Game/Qinian` 列入始终烘焙的目录。当前验收使用 UE 编辑器的独立游戏进程，发行包仍需在干净设备上单独复测。

### 盘龙柱复验

在工程根目录执行。第一行建模命令默认写入 `Saved/ChiLong/mesh`。只有第一次创建正式源模型时才加 `-- --publish`。第二行从正式源文件核对部件清单、颜色、UV 和邻接关系。UE 命令默认只读，在缺少全部新资源的开发副本中加 `-JinCiChiLongApply` 创建。三档简化参数只会写入新导入的网格，已有网格不改写。移除创建参数后再次启动，核对 `JC_CHILONG_OK apply=0` 与上表。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/chilong.py
"$BL" -b --disable-autoexec Art/JinCi_ChiLong.blend --python-exit-code 1 -P Tools/chilong_check.py

E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -ModelContextProtocolPort=8611 \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/chilong_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

开发版用 `-JinCiPortraits -JinCiColumnsStudy` 单拍六张，追加 `-JinCiOldColumns` 复拍原柱。正式游玩时按同一套画面检查水封、殿门、阵卫和交互，参见[美术复核](CharacterReview.md)。

## 1.19 殿北的周柏与撑天柏

[可编辑模型](JinCi_Qinian.blend)　·　[UE 资产](../Content/Qinian)　·　[主干与根际](../Tools/qinian.py)　·　[侧柏枝梢](../Tools/qinian_fronds.py)　·　[检查空间](../Tools/qinian_check.py)　·　[材质与导入](../Tools/qinian_import.py)

从鱼沼朝西看，圣母殿在正前方，周柏在右手的北廊旁。[国家林草局的现场记录](https://www.forestry.gov.cn/lyj/1/dzwzbh/20260225/660583.html)描写了它从殿北斜向南生长的姿态，树枝伸向飞檐。游戏取古柏的低弯、横向展开的老枝和相邻直柏形成的支点。主干曲线、断枝、树瘤和树根都为游戏手工布置。树枝与屋檐之间留出空隙，便于辨认北廊和回程，树身不能攀爬。

| 静态网格 | UE LOD0 三角面 | 制作与检查 |
| --- | ---: | --- |
| SM_QinianBole | 50,642 | 两棵树共用一组沿树干弯曲的截面。主干从根部向上收细，沟纹宽窄有别。树瘤沿树皮采点，断枝露出浅色木质。树皮色、法线和第二层较细的沟纹沿枝干的 UV 延伸。 |
| SM_QinianSprays | 54,630 | 158 处枝端各自分出小枝与扇状叶片。折弯的叶片使用已有的 T_Spray 纹理裁出鳞叶边缘。两面受光，偏黄的嫩梢和暗绿的内层在同一阵微风下摆动，顶点偏移上界约 1.2 厘米。 |
| SM_QinianEarth | 19,068 | 在树根间铺设低矮的土坡，边缘收进铺石。沿坡面向下采样放置短蕨、细草和散石。土坡和地被不投射动态阴影。 |

独立 Blender 文件已内嵌树皮颜色、法线和柏叶贴图，带一台观察全树的相机。材质预览使用顶点色与原纹理，风动和远近色差以 UE 实机为准。三个网格共 124,340 个三角面，四个独立材质和共用的 M_Leaf。运行时保留旧地图中 `SM_Garden_Zhou` 的原点，等三件都载入才隐藏旧树。新树与庭院布景一起显隐，关闭碰撞、重叠事件和导航影响。流畅档保留树干投影，关闭枝梢投影。旧版 191 棵分区柏林另计。编辑器没有进入播放时仍能看见旧树。

### 复建与验收

首次创建工程源模型时才给第一行 Blender 命令追加 `-- --publish`。以下命令默认写到 `Saved/QiNian/mesh`，再只读检查已发布模型和 UE 资产。若在新目录首次导入，先备好原有的 `/Game/Detail` 材质与贴图，给 UE 命令追加 `-JinCiQinianApply`。只创建缺少的资源。

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
"$BL" -b --factory-startup --python-exit-code 1 -P Tools/qinian.py
"$BL" -b --factory-startup --disable-autoexec Art/JinCi_Qinian.blend --python-exit-code 1 -P Tools/qinian_check.py

E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -ModelContextProtocolPort=8611 \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/qinian_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

校验从原 `JinCi_Detail.blend` 只读载入圣母殿、北廊、北亭和步道。按各自轴点换算到同一坐标后，最靠近北檐的叶片与檐口沿南北轴相隔约 144.65 厘米，静态包围范围内的枝梢最低处距院坪约 5.88 米。另对三个网格和北廊、北亭、步道逐组检查三角面交叠，给风动留出 1.2 厘米余量。查找 `JC_QINIAN_GEOMETRY_OK 124340`、`JC_QINIAN_OK apply=0` 和游戏中的 `JC_QINIAN ready=1 meshes=3 collision=0 original=0`。

用 `bash Tools/jinci.sh portraits` 复拍当前全部实机近景。单看殿北时，取景命令中同时加 `-JinCiPortraits -JinCiQinianStudy`。对照旧树时再加 `-JinCiOldCypress`，保留本版日照。相机与演示片见[美术复核](CharacterReview.md)，性能见[固定机位采样](Performance.md)。

## 1.15 圣母殿前廊与玉莲供台

[晋祠建筑介绍](https://shanxi.weather.com.cn/sxsy/tygjmls/09/1970043.shtml)记载了当心间的板门、两梢间的直棂窗及前廊木雕盘龙。[圣母殿立面图](https://icomoschina.org.cn/Upload/File/202108/20210804181048_6645.pdf#page=60)用于核对中轴与廊柱的关系。游戏保留旧版两侧共六间直棂，引导玩家从中间进殿。兽面铺首、团花卷草、十六瓣石莲、帷幔、供豆和莲心泉滴均为游戏创作。玉莲供台承担进入终战的提示，未复原实地殿内的塑像陈列。

[可编辑源文件](JinCi_Portico.blend)含六组模型，合计 98,978 个三角面。UE 资源位于 `/Game/Portico`。木纹、彩绘、石材和铜件共用 `/Game/Yuzhao` 中的材质，玉瓣与双面织锦独立着色。

| 模型 | 三角面 | 检查要点 |
| --- | ---: | --- |
| [窗下裙板](../Tools/portico_panels.py) | 27,120 | 十二块裙板下接石座，竖棂之间保留明暗变化。 |
| [石阶与铺地](../Tools/portico_treads.py) | 11,796 | 原阶口三道可见踏面，台面留五组浅刻莲纹。门内中轴有十六瓣嵌石。 |
| [门框与门楣](../Tools/portico.py) | 4,352 | 框、柱脚、木撑和门簪留在原位，开门时仍可见。 |
| [板门铜饰](../Tools/portico.py) | 12,752 | 一对兽面包围旧环。铜饰随门扇切换显隐。 |
| [圆屏与朱帷](../Tools/portico_screen.py) | 23,622 | 褶皱收在帷带内，垂带、金线和圆屏留出中央视线。 |
| [供台](../Tools/portico_lotus.py) | 19,336 | 三层玉瓣共 24 片，按顶点渐变。两只铜供豆分居泉滴两侧。 |

[实机挂接](../Source/JinCi/Portico.cpp)沿用原殿身和板门的坐标，进入游戏后才显示。只有六组资源都找到才隐藏旧黄球。殿门关闭时隐藏莲台和帷幔，关闭局部暖光。新增装饰无独立动态投影。原有门扇与台阶保留碰撞，莲台内另有一处只阻挡角色的盒体，镜头不受其影响。互动半径仍为 240 厘米。门口[引水纹](../Source/JinCi/GateProcession.cpp)沿石阶、压檐底面和立面接续，外圈水平半径与原有 175 厘米判定一致。

在项目根目录运行以下命令。第一条回读保存的源文件，检查 12 块裙板、7 处标高、供台中心和门内通道。第二条在 `Saved/Portico/mesh` 下生成预览工程与导出件。带 `-- --publish` 时仅在源文件不存在时创建。UE 导入器只补缺，去掉 `-JinCiPorticoApply` 后可独立回读。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b Art/JinCi_Portico.blend --python-exit-code 1 -P Tools/portico_check.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/portico.py
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiPorticoApply \
  -run=pythonscript -script="$PWD/Tools/portico_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh portraits
python3 -B Tools/check_playtest.py --portraits
bash Tools/portico_reel.sh
```

固定镜头的顺序与使用条件见[美术验收表](CharacterReview.md)。短片使用四个实机镜头，固定步长每秒 30 帧，共 12 秒。拍摄脚本会在第三个镜头前直接设置低水位和净化状态。

## 1.12 鱼沼飞梁

[《人民日报海外版》晋祠博物馆访谈](https://paper.people.com.cn/rmrbhwb/html/2024-10/08/content_26083990.htm)记述了方形水潭、十字形石桥和 34 根小八角石柱。关卡保留原有的 24 根主轴柱、10 根北翼柱，南翼给下行通道留出空间。柱径、两层莲瓣、额枋彩饰、朱栏和桥心十六瓣铜嵌纹均按游戏中的尺度和视线设计，未按文物逐件测绘。八组睡莲、两处泉波与双机关退水也属于游戏演绎。

| 网格 | 三角面 | 实机检查 |
| --- | ---: | --- |
| `SM_YuZhaoPiers` | 74,524 | 八角柱身从池底接至木斗。柱脚保留水痕和双层莲瓣，承梁嵌入桥板下缘。 |
| `SM_YuZhaoRails` | 69,504 | 石地栿上搭朱漆木栏，四处梯口沿用旧开口。 |
| `SM_YuZhaoDeck` | 30,544 | 石板错色、轻微倒角，刻线与铜嵌沿轴线引向桥心。南翼保留挡墙。 |
| `SM_YuZhaoBank` | 45,946 | 17 处岸边组景，叠石、菖蒲、蕨叶与垂藤沿石缝生长，台阶和机关保持净空。 |
| `SM_YuZhaoLilies` | 18,926 | 101 片浮叶与 5 朵睡莲共用双面叶材质。绑在水体顶面，保持原始尺寸。 |

[源模型](JinCi_YuZhao.blend)内有五个独立网格。浮叶在 Blender 放在高水面 Z=125 厘米，导出的 FBX 使用局部零面。游戏启动时，`ACourtRunner` 识别精细地图的原桥构件和水面，挂接无碰撞的新网格，隐藏旧显示，保留旧碰撞。因此编辑器未按播放时看到的是原桥。白盒与前两版美术地图沿用原状。

[水面材质](../Tools/yuzhao_water.py)复用庭院全景贴图和两组不同尺度的法线。反射射线取庭院包围盒交点，掠射角加强檐下的影子。倒影来自预烘焙全景，无法实时反映角色和移动机关。两道涟漪离开中轴，岸边有收窄的青绿色带。水面为不透明材质，降水时按各部件最高点恢复栏杆、铺面、承托的显示。水位降到池底以下后隐藏整组浮叶。

### 重建与验收

在项目根目录执行。第一条命令只读检查已保存的源模型，验证 34 处柱顶、柱身与柱底，沿四处梯口每隔 10 厘米投射一条竖向射线，检查扶手和水位净空。第二条命令默认生成 `Saved/Yuzhao/mesh` 下的 FBX、面数和包围盒清单以及预览工程。`-- --publish` 只在不存在源模型时建立正式文件。UE 导入命令仅补缺，已有资产不会被覆盖。移除 `-JinCiYuzhaoApply` 后在独立进程中回读。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b Art/JinCi_YuZhao.blend --python-exit-code 1 -P Tools/yuzhao_check.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/yuzhao.py
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiYuzhaoApply \
  -run=pythonscript -script="$PWD/Tools/yuzhao_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh portraits
python3 -B Tools/check_playtest.py --portraits
```

`Reflection` 和 `Crossing` 的相机坐标为 (−2280, −1120, 443)，目标为 (3440, 0, 666)，水平视场角 72°。另看 `Reeds`、`Lattice`、`Corbel` 近景，结合正常游玩距离的 `Bridge` 与 `Low` 验证标志和通道。

## 模型与光照

| 调整对象 | 编辑位置 | 实现 |
| --- | --- | --- |
| 盘龙柱 | `SM_Wood_Dragons`、[木雕脚本](../Tools/detail_dragon.py) | 逐段生成龙颈、眉弓、上下颌、牙、须和爪。每条龙有 76 排、每排 11 枚凸起鳞片。木雕与漆柱分材质。 |
| 斗拱与重檐 | `SM_ShengMu_Frame`、`SM_ShengMu_Gallery`、`SM_ShengMu_Eaves`、`SM_ShengMu_Roof`、[木构脚本](../Tools/detail_joinery.py) | 斗底收分，横拱端逐级上卷，下檐两级、上檐三级出挑。补入飞椽、圆椽、角梁、瓦当、滴水、脊饰和檐铃。 |
| 廊灯与匾额 | `SM_Shades`、`SM_Architrave`、[灯具脚本](../Tools/detail_lantern.py) | 六盏灯各有 20 根灯骨、起伏的绢面、铜链、镂空边饰、坠珠与 47 股流苏。灯芯暖色由材质表现。 |
| 柏树与林下 | `SM_Garden_Zhou`、`SM_Garden_Layers`、[种植脚本](../Tools/detail_garden.py) | 老树根部外展，树皮沿主干扭转。以柏冠、疏枝、灌木、蕨草和散石形成不同高度，主轴保留视线。 |
| 光照 | `Sun`、`Fill`、`Bounce`、`Haze`、`Court_Daylight`、[日光脚本](../Tools/detail_light.py) | 日光仰角 27°，四级动态阴影，配合天空散射、偏暖的地面反光和接触阴影。雾从相机前方 31.9 米开始。 |

[局部遮蔽脚本](../Tools/detail_finish.py) 在六组构件上按顶点向外采样 12 条短射线，记录 56 厘米内的遮蔽，存入顶点色 Alpha。重新导入时保留顶点色、法线和原点。后处理另用半径 86 厘米的屏幕空间环境光遮蔽。水面按新屋顶与树冠重烘了 4096 × 1024 环境图，仍沿用[材质版的水面近似](Surfaces.md)，倒影不包含实时移动的角色和机关。

[Blender 源文件](JinCi_Detail.blend) 内有 24 组模型、15 张内嵌贴图和 5 台观察相机。Blender 侧的材质与日光供建模预览，关卡交互、后处理和水位以 UE 为准。建模脚本统计约 222 万个三角面，含植被和远山。尚未单独制作远景 LOD 或在目标设备上测试帧率。

## 复查

在项目根目录执行。使用 `editor` 启动精细版时，脚本将阴影、后处理、纹理、植被、特效和抗锯齿设为 UE 的 Epic 档，以免本机低画质编辑器关闭动态阴影。

```bash
bash Tools/jinci.sh editor
bash Tools/jinci.sh check
bash Tools/jinci.sh test
bash Tools/jinci.sh proof
bash Tools/jinci.sh studies
```

`test` 在无图形渲染的游戏进程里跑角色路线。`proof` 在独立游戏窗口采集高低水位、角色、院落和终战等 41 张画面。`studies` 在独立编辑器载入完整纹理，等天空光更新后采集 17 张 1920 × 1080 构件图，仅在采图进程隐藏横桥、风眼及最后两个机位的水面，不保存地图。结果在 `Saved/DetailProof`。

## 从源文件重新生成

仅制作新版本时需要。使用干净的工程副本，保留建筑地图及 Courtyard 资产，确保副本内没有旧的 `Content/Detail`、`Content/Maps/L_JinCi_Detail.umap`、`Art/JinCi_Detail.blend` 和 `Saved/Detail`。生成器会跳过已有网格和纹理，并拒绝覆盖已存在的目标地图或 Blender 成品。需要 Python 3、NumPy、Pillow、Blender 5.2 与 UE 5.9。

```bash
python3 Tools/pigments.py
python3 Tools/detail_patterns.py
BL="/Applications/Blender.app/Contents/MacOS/Blender"
"$BL" -b -t 5 --factory-startup --python-exit-code 1 -P Tools/surface_mesh.py -- --detail
"$BL" -b -t 5 --factory-startup --python-exit-code 1 -P Tools/detail_studio.py
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ini:Engine:'[ConsoleVariables]':Interchange.FeatureFlags.Import.FBX=False -ModelContextProtocolPort=8611 -JinCiDetail -run=pythonscript -script="$PWD/Tools/build_surfaces.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

### 柏林分区

精细地图将原有柏林按整棵树分成 12 个独立静态网格。殿前六块、外围六块，各自参与视锥剔除。斜阳沿游戏坐标的正 X 与正 Y 方向落影，树根已在该方向场地边界以外的 83 棵远树关闭投影，保留轮廓。其余 108 棵仍投影。此方案按当前太阳方向制作，若大幅旋转日光或开放东侧、正 Y 一侧的林地，需重新检查远山地面的树影。

原始 Blender 场景中的 `SM_Cypress_Grove` 及其 UE 资产保留。精细地图仅放置分区版本。重建时在上述生成命令之后执行以下两步。当前工程已包含分区资产，直接游玩无需运行。

```bash
"$BL" -b Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/grove_tiles.py
"$ED" "$PWD/JinCi.uproject" '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' -ModelContextProtocolPort=8611 -JinCiGroveApply -run=pythonscript -script="$PWD/Tools/grove_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

导出器按现有树干与枝片的生成顺序拆分，核对面角坐标、UV、颜色和材质索引，共 191 棵、398,686 个三角面。调整树的拓扑或生成顺序后应同步更新导出器。导入器复用同名资产并核验数量、材质、变换、碰撞与投影，不覆盖已导入的网格。修改几何后应在干净副本内重新生成。省略 `-JinCiGroveApply` 可只读检查已分区的地图和导出的清单。成功时输出 `JC_GROVE_OK`。

## 1.71 檐影 · 山门至献殿的屋顶投影

从山门朝水镜台走，日光会把屋角投到院墙和石路上。步道上的三座主门楼、四座侧门和北侧亭屋共用八个上层屋顶，水镜台另有一道下檐。九处屋面都保留原来的可见瓦垄、瓦当、山花、翘角与材质。承重柱、梁架、人物和树冠各自投影，日光角度、级联距离和分区规则保持原值。简化只作用于这两种网格在步道上的动态阴影。

| 部位 | 原网格 | 只投影的网格 | 单件 LOD0 三角面 | 原轴点，厘米 |
| --- | --- | --- | ---: | --- |
| 上层 | SM_XianDian_Roof | SM_YanyingRoof | 152,748 → 19,884 | (−4825, 0, 410) |
| 下檐 | SM_ShengMu_Eaves | SM_YanyingSkirt | 206,096 → 16,656 | (4510, 0, 150) |

[生成器](../Tools/yanying_roofs.py) 沿用原屋面曲线，用三条连续的弧形构件近似密排的瓦口和椽头。UE 导入后，局部包围盒的水平边界相差 3 厘米，最高点相同，下缘最多相差 5.8 厘米。包围盒只校验整体尺寸和轴点，无法约束每一块瓦的投影。斜照下仍可看到少量边缘变化。

[步道装配](../Source/JinCi/TempleWalk.cpp) 让两个隐藏的实例组件沿用原批次变换。组件关闭碰撞、重叠事件、导航和距离场光照。注册成功且实例数一致后才关闭对应原件的投影。离开步道时随原批次回收。开发版使用 `-JinCiOldYanying` 恢复原投影并保留映伶水面。

### 复拍与核验

```bash
set -e
for side in before after serial
do
    bash Tools/quanting_study.sh "$side" --yanying
done
node Tools/qingbo_compare.mjs --yanying --check
```

生成 `Saved/ArtReview/JinCi-Yanying-1.71.html`。17 个机位均为 1600 × 1000，核对相机、40 批植被、浅池材质、纸偶动态和投影组。新加的山门、台后、侧门、檐下和长影五个机位，任一 RGB 通道变化超过 8 级的像素占 0.013% 至 0.154%。水镜台正面为 1.649%，同版改用串行生成植被复拍也有 1.535%，两组差异中有 21,491 个像素重叠。该镜头不能把全部变化归因于檐影。检查器以同版复拍差异加 0.5 个百分点为阈值，上限 4%，用于发现大面积漏光。局部细节仍需拖动分界线检查。帧耗见[性能记录](Performance.md)。

### 生成与导入

项目已包含两件 UE 资产。以下命令在工程根目录运行。导入脚本只补缺件，对已有资产只核验。省略 `-JinCiYanyingApply` 可只读复验。

```bash
set -e
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python Tools/yanying_roofs.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiYanyingApply \
    -run=pythonscript -script="$PWD/Tools/yanying_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.72 雨垣 · 水镜台沿线的瓦顶院墙

**参考与范围**　[《人民日报海外版》对晋祠博物馆的采访](https://paper.people.com.cn/rmrbhwb/html/2024-10/08/content_26083990.htm)记录了从东门经水镜台、献殿抵达鱼沼的次序，也说明了献殿通透的形制。这次调整只涉及游戏步道和两侧支院的围墙，保留了原有门洞和献殿的开敞空间。瓦件分工参考[《瓦石营造·砖瓦研究》](https://lhsr.sh.gov.cn/jnylwh/20221008/8d6e46b5544149ad9da6d6779bb52564.html)，滴水的尖形轮廓参照[山西高平市政府的滴水檐图解](https://sxgp.gov.cn/zjgp/fjms_425/202505/t20250502_2137872.shtml)。围墙位置、瓦件和墙脚的尺寸、老化程度都是游戏设计值，未对晋祠实物进行测绘。

**玩家视角**　从中轴望向北院，墙体上沿多了暗青色的细齿和窄脊。靠近时能看到筒瓦末端的圆边、下凹的瓦沟、尖形滴水和分段的脊瓦。背光处用墩座、压条和青砖分开墙根与石路，门洞中仍能辨认来路。瓦口取代了先前的方条和连续绿色嵌边。对照页中的「双坡压顶」是抬高的检视镜头，其他镜头同时覆盖近处和正常游玩距离。

**网格**　[Blender 生成器](../Tools/yuyuan_tiles.py)生成 `SM_YuyuanTiles`，一段长 288 厘米，双面各有 12 列瓦，瓦口沿中心向外挑出约 73 厘米。单段用 3,540 个三角面和一个材质槽，复用原有烧陶材质与逐面色差。沿每段墙长取最近的整数个模块并等比调整纵向间距。14 段墙共 344 个实例，合并成一个实例组件，约 121.8 万个三角面为剔除前上限。距观察点 82 米后剔除细瓦，保留坡面、压条与屋脊。连续底座承担投影，细瓦不单独投影、不参与碰撞、重叠检测或导航。远距切换为直接剔除，越过阈值时细部可能轻微跳变。

**墙面**　[UE 导入器](../Tools/yuyuan_import.py)创建 `M_YuyuanLime`，复用石灰岩颜色与法线纹理，以步道标高 3,600 厘米为基准，从世界坐标沿墙身投射。砖缝按约 37 × 9.5 厘米的错缝排列，在远处用像素覆盖宽度软化。灰泥剥落、毛细湿痕和苔色沿墙高及水平位置变化。首轮实拍的雨痕呈规则直条，复拍版降低了流痕对比度，用大尺度起伏打散潮线。砖缝和湿痕由材质表现，墩柱、基座和压条具有实际厚度。新材质仅绑定围墙，其他粉墙、阶石和桥柱继续使用原材质。

**实机验收**　开发版用 `-JinCiOldYuyuan` 单独切回檐影版。两边的步道支撑数均为 136，保留原朝向、门洞、40 批植被、纸偶倒影和动态屋顶投影。新版实机日志要求 `JC_YUYUAN walls=14 modules=344 lime=M_YuyuanLime collision=0 shadow=0`，同时检查实际材质编译和实例网格支持。缺件时[装配逻辑](../Source/JinCi/TempleWalk.cpp)回退到旧墙，回归脚本会报告缺件。

```bash
set -e
for side in before after serial
do
    bash Tools/quanting_study.sh "$side" --yuyuan
done
node Tools/qingbo_compare.mjs --yuyuan --check
```

输出 `Saved/ArtReview/JinCi-Yuyuan-1.72.html`，内含 23 组 1600 × 1000 实机画面。检查器要求瓦当、压顶、灰泥和墙脚四个近景中，任一颜色通道相差超过 8 级的像素占比在新旧对照中超过 6%，串行与并行复拍之间低于 0.5%。检查用于发现材质未生效或复拍不稳定，画面质量仍需目视复核。[南院固定机位帧耗](Performance.md)

### 重建与复验

项目已带两件资产。用下列命令从工程根目录生成中间文件并补齐缺件。省略 `-JinCiYuyuanApply` 时只核验已有资产。仅在明确需要更新已存在的灰泥材质并已保存编辑时，同时加 `-JinCiYuyuanRebuild`，会重建该材质图。脚本不会覆盖已有瓦顶网格。

```bash
set -e
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python Tools/yuyuan_tiles.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiYuyuanApply \
    -run=pythonscript -script="$PWD/Tools/yuyuan_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.84 殿影 · 献殿与鱼沼两侧亭阁

站在献殿门内看向圣母殿，画面同时包含近处的木格栅、殿前盘龙柱、鱼沼和两侧树冠。对照时从门槛走向水边，再从两侧回廊看柱脚和檐下地面的阴影。开发版加 `-JinCiOldXianjing` 可切回 1.83 的投影方式。

[建筑生成器](../Tools/jinci_art.py) 保留屋顶的举折、转角起翘、正脊与垂脊。沿屋面弧线铺设连续的投影边缘，代替逐垄青瓦、瓦当和密集椽头。上层圣母殿的檐口曲线较缓，投影下缘限定在檐下 48.5 厘米。两亭沿用柱子、梁架和斗拱的位置，北亭保留两层屋顶。

| 部位 | 原投影三角面 | 新投影三角面 | 投影网格 |
| --- | ---: | ---: | --- |
| 献殿 | 152,748 | 19,884 | SM_YanyingRoof |
| 圣母殿下檐 | 206,096 | 16,656 | SM_YanyingSkirt |
| 圣母殿上檐 | 200,612 | 20,172 | SM_XianjingHall |
| 北亭 | 146,132 | 42,868 | SM_XianjingNorth |
| 南亭 | 87,568 | 22,952 | SM_XianjingSouth |
| 合计 | 793,156 | 122,532 | 共五个组件 |

[庭院装配](../Source/JinCi/Court.cpp) 复用步道的两份檐影资产，并新增三份隐藏网格。每份网格跟随原组件的轴点和变换，只承担投影，关闭碰撞、触发和导航。单件资源缺失时保留对应原件的投影。离场时显式关闭隐藏网格的投影，回到庭院时恢复。可见建筑、碰撞、树冠、自然光和水面均沿用上一版。表中统计单件 LOD0，实际每帧提交量还受视锥、遮挡与日光级联影响。

### 验收与重建

- 以 1.83 为基准，在 Blender 内分别生成两版的建筑和院落，连同此前两份檐影网格，18 组轴点、顶点、面和颜色数据一致。两条键鼠路线共检查 17 次庭院显隐变化。
- 在工程根目录执行 `bash Tools/xianjing_study.sh`。用 UE 5.9 和 Node.js 的 sharp 模块复拍并比对 14 组画面，结果在 `Saved/Xianjing/before` 和 `Saved/Xianjing/after`。先看 `Play.png`、`Hall.png` 和 `Ridge.png`。
- [装配检查](../Tools/xianjing_check.py) 核对资产、机位、日照、图片完整性和时间。[画面检查](../Tools/xianjing_shadow.mjs) 统计 1280 × 800 图像的灰度变化。入口、圣母殿正面和献殿屋脊三处灰度绝对差大于 16 级的像素分别约占 0.010%、0.153%、0.708%。瓦口细影有局部差异，灰度统计无法替代行走时的连续观察。[入口性能](Performance.md) 单独按 1920 × 1080 采集。
- [导入检查](../Tools/xianjing_import.py) 覆盖五份资源，检查单材质槽、包围盒、三角面与简单碰撞。上下界相对原网格的水平偏差最大 3 厘米，高度偏差最大 5.79 厘米。圣母殿上檐下缘相差 0.04 厘米。
- 仓库已含资源。下方第二条命令只读复核。缺少 `Content/Xianjing` 资源时，在保留 `Content/Yanying` 和 `Content/Detail` 的工程中先运行第一条，再给第二条加 `-JinCiXianjingApply`。只补建缺失资源。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/yanying_roofs.py -- --xianjing
"/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/xianjing_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```
