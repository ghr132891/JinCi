# 献殿望水 · 实时性能记录

2026 年 12 月 14 日，Apple M4、24 GB 内存、Metal，UE 5.9.0 Mac Development 编辑器的独立游戏模式。精细地图，献殿高水位出生点，角色静止，禁用游戏输入和存档，镜头固定。以 1920 × 1080 窗口启动，关闭垂直同步、帧率上限和音频。每轮单独启动，关闭其他 UE 实例。使用项目默认画质，外景日光阴影选择「精细」。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.3 · OldStatic1 | 29.64 | 33.74 | 32.28 | 28.81 | 1.68 | 668.33 |
| 1.3 · OldStatic2 | 27.52 | 36.34 | 28.94 | 27.13 | 1.65 | 664.88 |
| 1.3 · OldStatic3 | 27.63 | 36.19 | 29.70 | 27.26 | 1.67 | 673.50 |
| **1.3 合并** | 28.26 | 35.38 | 30.99 | 27.73 | 1.67 | 668.90 |
| 1.5 · NewStatic1 | 22.45 | 44.55 | 24.11 | 22.11 | 1.75 | 332.70 |
| 1.5 · NewStatic2 | 21.46 | 46.60 | 23.02 | 21.14 | 1.56 | 339.76 |
| 1.5 · NewStatic3 | 23.85 | 41.93 | 28.60 | 23.17 | 2.00 | 343.29 |
| **1.5 合并** | 22.59 | 44.28 | 25.38 | 22.14 | 1.77 | 338.59 |

**更正**　1.4 的测试只固定了出生点。复核旧采样发现，在第 121 至 520 帧，Final1 镜头高度在 670.41 至 757.66 厘米间变化，Final2 在 704.01 至 779.81 厘米间变化。旧版 Before1、Before2 也存在位移和朝向变化。原先据此推算的帧时间减少 23.7% 及帧率提升约 31% 均已撤回。上表仅采用重新采集的六轮数据。

**采样方法**　1.3 使用提交 `4880187` 的独立副本，仅加与 1.5 相同的固定视角和禁止存取进度逻辑。两版内容资产与工程配置一致。1.5 保持室外日光阴影精细档。依次运行旧、旧、新、新、旧、新，每轮前 120 帧用于预热，第 121 至 520 帧计入统计。按版本合并 1,200 帧，帧率为 1000 除以平均帧时，百分位取最近秩。6 轮共 2,400 个有效帧使用相同的相机位置、前向向量和上向向量。

- 位置为 (−4593.9233, 84, 673.6093) 厘米，前向 (0.9848, 0, −0.1736)，上向 (0.1736, 0, 0.9848)。
- 平均帧时减少 **20.1%**，折合帧率提升 **25.1%**。平均 GPU 时间降至 22.14 ms，游戏线程从 1.67 变为 1.77 ms。线程间可能等待或并行，耗时不可相加。
- GPU 场景实例均值取 `GPUSceneInstanceCount`，包括计数器为零的帧。此值不等于绘制调用次数。献殿视野不含两院，结果不能外推到全关卡，也无法分离某一种植被或某一项光照优化的贡献。

## 1.6 柏林与林下植被

本轮在同一台机器、相同窗口尺寸、精细阴影和固定镜头下采样。先用新版运行时和分区前的原地图测一轮，再将柏林改为 12 个静态网格，为其中 83 棵远树关闭投影，连续测三轮。全部路线测试之后用同一版本再跑一轮，确认新增的日光与植被验收脚本。五轮均跳过前 120 帧，余下 2,000 帧与上表六轮的镜头一致。每轮都只创建庭院的 8 组地被，未生成山门植被。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 单体对照 · GroveBase1 | 20.85 | 47.96 | 22.68 | 20.53 | 1.46 | 338.00 |
| 1.6 · Grove1 | 18.73 | 53.38 | 19.72 | 18.33 | 1.45 | 358.54 |
| 1.6 · Grove2 | 18.76 | 53.30 | 19.86 | 18.36 | 1.45 | 357.63 |
| 1.6 · Grove3 | 18.70 | 53.49 | 19.79 | 18.33 | 1.44 | 360.36 |
| 1.6 · GroveGuard16 | 22.46 | 44.52 | 24.49 | 21.96 | 1.62 | 353.08 |
| **1.6 合并** | 19.66 | 50.86 | 23.38 | 19.24 | 1.49 | 357.40 |

同一运行时下，柏林分区并调整远树投影后，平均帧时比单轮对照少 1.19 ms，GPU 时间少 1.29 ms。场景实例数上升。单轮对照存在运行波动，不能把上表 1.5 至此处 1.6 的全部差异归给柏林，也无法单独拆出按需生成植被的贡献。第四轮低于前三轮，原因未确认，全部纳入统计。合并后仍未达到 60 帧和第 95 百分位 20 ms 的目标。

首次进入山门时仍需同步生成 40 组植被。空渲染路线测试中，正常路线首次创建耗时 14.34 ms，跨进程读档测试中的一次创建耗时 23.82 ms。截图进程由庭院切到山门时，首次创建耗时 46.02 ms。三项记录均来自并行测试，不能视为独立试玩的帧时。仍需单独测量切换时的停顿。

## 1.11 沈汀新模型

两轮均加载 `SK_ShenTingWillow`。角色在献殿前静止，镜头、阴影和预热规则沿用上文。两轮各取第 121 至 520 帧，合并 800 帧。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.11 · Willow1 | 20.41 | 49.00 | 21.88 | 20.06 | 1.40 | 352.17 |
| 1.11 · Willow2 | 19.30 | 51.81 | 20.73 | 18.95 | 1.38 | 348.53 |
| **1.11 合并** | 19.85 | 50.37 | 21.55 | 19.50 | 1.39 | 350.35 |

本轮没有在同一构建里切换新旧男主做对照，无法单独归因到角色网格或着色器。固定机位也不覆盖跑动、回访和殿内交锋。

## 1.12 鱼沼飞梁

两轮均加载沈汀新版、五组鱼沼网格和 `M_YuZhaoWater`。原有的高水机位保持不变，各采 520 帧并丢弃前 120 帧。新网格共 239,444 个三角面，其中桥栏、铺面与承托合计 174,572 个三角面。水面完全盖住它们时关闭这三组显示，保留原碰撞。整片浮叶退到池底以下后隐藏。水岸与浮叶共 64,872 个三角面，数字来自网格清单，不能用于推算实际绘制量。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.12 · Yuzhao1 | 20.77 | 48.15 | 22.51 | 20.42 | 1.42 | 343.94 |
| 1.12 · Yuzhao2 | 20.66 | 48.41 | 22.51 | 20.28 | 1.41 | 352.11 |
| **1.12 合并** | 20.71 | 48.28 | 22.51 | 20.35 | 1.42 | 348.03 |

与 1.11 合并值相比，平均帧时增加 0.86 ms，折算帧率降低 2.09 帧 / 秒。GPU 均时增加 0.85 ms。两版未在同一进程逐项开关水面、投影和植被，无法把差异归到单个改动。下次应分开采集水面材质开销与退水后的桥下视角。

## 1.14 沈汀表情与衣饰

两次分别启动独立游戏，均加载 `SK_ShenTingHeron`。`JC_HERON` 确认 2 个表情形态、21 根骨骼和无碰撞的显示网格。沿用献殿望水的静止镜头，每次先预热 120 帧，再取 400 帧。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.14 · Heron1 | 20.18 | 49.55 | 21.54 | 19.84 | 1.43 | 354.83 |
| 1.14 · Heron2 | 20.22 | 49.45 | 21.57 | 19.87 | 1.41 | 357.56 |
| **1.14 合并** | 20.20 | 49.50 | 21.57 | 19.85 | 1.42 | 356.19 |

1.12 的同机位记录为 48.28 帧 / 秒。两版来自不同构建，不能把这点差异归因于男主改动。此处只测了庭院静止视角，未覆盖面部特写、奔跑和听水潭排水。

## 1.15 圣母殿前廊

两次启动均载入六组新构件，原有黄球隐藏，供台碰撞体已注册。高水位时朱帷、供台与局部暖光关闭。门楣、铺首、窗下木雕与台阶可见。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.15 · Portico1 | 20.86 | 47.94 | 22.47 | 20.45 | 1.44 | 354.11 |
| 1.15 · Portico2 | 20.75 | 48.19 | 22.21 | 20.35 | 1.41 | 357.76 |
| **1.15 合并** | 20.81 | 48.07 | 22.41 | 20.40 | 1.43 | 355.94 |

上版同机位为 49.50 帧 / 秒。两次构建的结果只能用于观察波动。本轮样本不能代表开门、战斗或殿内近景的开销。

## 1.17 沈汀新造型

两轮日志均确认加载 `SK_ShenTingJade`，21 根骨骼、两个形态键和四个材质槽。网格不参与碰撞。每轮 520 帧，剔除前 120 帧后合并原始帧记录。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.17 · Jade1 | 20.86 | 47.93 | 22.45 | 20.50 | 1.44 | 361.43 |
| 1.17 · Jade2 | 20.92 | 47.81 | 22.37 | 20.54 | 1.42 | 353.19 |
| **1.17 合并** | 20.89 | 47.87 | 22.44 | 20.52 | 1.43 | 357.31 |

相比 1.15 同机位，平均帧时增加 0.08 毫秒。两版还包含木伶等其他变化，这次测量无法单独归因到角色。距 60 帧目标的 16.67 毫秒仍差约 4.22 毫秒。近景、快速移动和首领战需另测。录制演示时固定了时间步长，不能用于估计实际帧率。

## 1.18 圣母殿 · 第二潮

苹果 M4，Metal，1920 × 1080，精细阴影。用 `bash Tools/benchmark.sh Regalia1 oldregalia` 与新标签 Regalia2 分别启动游戏，每次记录 520 帧，跳过前 120 帧。用 `python3 -B Tools/frame_report.py --pool --fixed-view Saved/Refine/Regalia[12].csv` 核对视角并合并有效帧。重测须改用未用过的标签。

固定在 Undertow 的机位，水平视场 55°，第二潮 8.2 秒，破甲未净水。中央与侧台水位分别为 60 和 110 厘米。战斗计时锁定，保留金身与水纹动画，不显示 HUD，不读输入、不写旅程。两轮均载入金身八件、殿内 25 批构件和圣母殿专用光照。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.18 · Regalia1 | 21.35 | 46.84 | 23.00 | 20.84 | 1.62 | 3338.00 |
| 1.18 · Regalia2 | 20.83 | 48.00 | 22.40 | 20.42 | 1.64 | 3338.00 |
| **1.18 合并** | 21.09 | 47.41 | 22.63 | 20.63 | 1.63 | 3338.00 |

圣母殿首次单独测量，不能与献殿室外机位直接比较。合并 800 帧，渲染线程平均 21.08 毫秒，平均帧时超出 60 帧预算约 4.42 毫秒。还需测入殿时资源加载、移动交锋和落柱过程。固定步长演示片的帧率只反映播放速度。

## 1.19 周柏与庭院日照

苹果 M4，24 GB，UE 5.9 Development，Metal，1920 × 1080，精细阴影，逐次独立启动。每次 520 帧，剔除前 120 帧，以下为每组两轮共 800 帧的统计。共 3,200 个有效帧。相机位置、前向和上向按机位分别核对。献殿保留正常视野和 HUD，古柏全景隐藏 HUD，水平视场角 85°。

| 机位与模型 | 轮次 1 / 2 帧时 ms | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 献殿 · 1.18 | 20.50 / 20.64 | 20.57 | 48.61 | 22.41 | 20.20 | 1.46 |
| 献殿 · 1.19 | 20.63 / 20.51 | 20.57 | 48.61 | 22.04 | 20.25 | 1.42 |
| 殿北 · 1.19 旧树 | 15.43 / 15.78 | 15.61 | 64.07 | 17.29 | 15.21 | 1.53 |
| 殿北 · 1.19 新树 | 15.80 / 16.99 | 16.39 | 61.00 | 18.21 | 15.98 | 1.52 |

献殿两版的平均帧时在 0.01 毫秒精度下相同，距离 60 帧预算仍差 3.90 毫秒。殿北对照均采用 1.19 的同一日照与同一角度，只切换周柏。两组均值相差约 0.78 毫秒，仍有运行间波动。新树近景第二轮为 58.86 帧 / 秒，第 95 百分位也超过 16.67 毫秒，尚不能保证稳定 60 帧。以上均为静止视角，不涵盖快速转向与关卡切换。

原版在修改前使用 QinianOld1、QinianOld2 测量。1.19 顺序为献殿、旧树、新树、新树、旧树、献殿。可按下列命令复测，标签不可复用。

```bash
for kind in court oldtree cypress
do
    bash Tools/benchmark.sh "Sample${kind}1" "$kind"
done
for kind in cypress oldtree court
do
    bash Tools/benchmark.sh "Sample${kind}2" "$kind"
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Sample${kind}[12].csv
done
```

## 1.20 沈汀 · 云冠

两次独立启动都加载 `SK_ShenTingYun`，两种形态键和 21 根骨骼均生效，角色网格不参与碰撞。献殿望水视角、精细阴影、1920 × 1080 与 1.19 相同。每轮去掉开头 120 帧，合并两轮各 400 帧。录制实机片和路线测试均在性能采样之后进行。

| 版本与轮次 | 平均帧时 ms | 折合帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.19 · Qicourt 合并 | 20.57 | 48.61 | 22.04 | 20.25 | 1.42 | 360.64 |
| 1.20 · Yun1 | 21.12 | 47.35 | 22.80 | 20.74 | 1.40 | 353.28 |
| 1.20 · Yun2 | 21.18 | 47.22 | 22.74 | 20.77 | 1.40 | 356.96 |
| **1.20 合并** | 21.15 | 47.28 | 22.80 | 20.76 | 1.40 | 355.12 |

角色源网格比上一版少 808 个三角面，四个材质槽保持不变。此次测量平均帧时多 0.58 毫秒，GPU 时间多 0.51 毫秒。两个版本分时段测量，未对着色器、阴影和设备负载分别做对照，不能判断单一成因。离 60 帧目标还差约 4.48 毫秒。以下命令使用新标签复测。

```bash
bash Tools/benchmark.sh YunCourtA
bash Tools/benchmark.sh YunCourtB
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YunCourt[AB].csv
```

## 优化范围

- 主庭院在山门段、梁廊、殿内交锋、B2 与 B3 隐藏主要装饰网格，保留远山。返回地表或切到结局外景时恢复。水宫仅在退水后需要时刷新。B2、B3 各自处理网格与灯光显隐，保留落脚面、碰撞、升降台和任务进度。
- [山门植被](GardenLife.md)按区域和材质合批。低草、石丛、远景小件与灯饰减免动态投影，主要屋顶、立柱和角色继续投影。[室外布光](Daylight.md)缩短阴影距离、减少级联，缩小柱脚和檐下环境光遮蔽半径。
- 暂歇页可选「流畅」。该档收短室外阴影距离并减少一级级联，额外关闭序章新树和圣母殿北侧周柏枝梢的投影。本表没有测量该档收益。

## 复测

项目编译完成后退出编辑器，固定电源状态、窗口尺寸与日光阴影档位，采集时保持窗口在前台且不要输入。每一轮需要新标签。脚本使用 UE CSV Profiler，日志与帧记录留在本机的 `Saved/Refine/`。

```bash
bash Tools/benchmark.sh Check1
bash Tools/benchmark.sh Check2
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Check1.csv Saved/Refine/Check2.csv
```

脚本传入 `-JinCiCourt -JinCiBench`。日志中须有 `JC_BENCH`，1.6 起脚本还核对首次显示时只创建庭院地被，并检查 `JC_LIGHT region=court` 和 `csm=13800`。严格模式检查预热后的每帧和不同轮次间的极差。相机位置每轴最多相差 0.01 厘米，方向每轴最多相差 0.0001。缺帧、未完成的 UE 文件、损坏的数值、缺失的视点或异常朝向均会报错。

[十九轮逐帧记录](Frames/)保留 520 行原值以及统计和视角所需的 14 列，去掉环境路径、事件与无关计数器。以下命令先校验全部机位，再按版本分别合并。

```bash
python3 -B Tools/frame_report.py --fixed-view Art/Frames/*.csv
python3 -B Tools/frame_report.py --fixed-view --pool Art/Frames/OldStatic*.csv
python3 -B Tools/frame_report.py --fixed-view --pool Art/Frames/NewStatic*.csv
python3 -B Tools/frame_report.py --fixed-view --pool Art/Frames/Grove[123].csv Art/Frames/GroveGuard16.csv
python3 -B Tools/frame_report.py --fixed-view --pool Art/Frames/Willow[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Art/Frames/Yuzhao[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Art/Frames/Heron[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Art/Frames/Portico[12].csv
```

**验收边界**　这个固定机位的精细阴影测试仍未达到平均 60 帧。还需在檐上转身、退水、地宫战、终战与回访段分别采集 60 秒，并对照打包版。运行主线测试时使用的固定步长及截图过程都不能代替实时性能测量。

## 1.21 听水潭中水位

在同一版 UE 5.9 开发模块下，使用苹果 M4、1920 × 1080，关闭垂直同步和帧率上限。相机在 (352, −4712, −3657) 厘米，水平视场角 52°，沿用 NewtHunt 的高台视角。保持水深 110 厘米，冻结遭遇推进并关闭操作与存档，巨鲵仍然划水。当轮计时前关闭编辑器，独立启动游戏，每次采 520 帧，去掉开头 120 帧。四轮的视点、方向和上向量相同，场景实例均值均为 766。

| 版本 | 单轮帧时 ms | 合并帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1.20 巨鲵与旧布光 | 12.81 / 12.49 | 12.65 | 79.06 | 14.10 | 12.14 | 1.34 |
| 1.21 巨鲵与新布光 | 12.16 / 12.23 | 12.20 | 82.00 | 13.11 | 11.69 | 1.32 |

两版各合并 800 帧，平均相差约 0.45 毫秒。切换时同时改变网格、材质、地面、水面和环境光遮蔽。仅两轮样本，不能把差异归因于单个改动。固定角度未覆盖两次排水、追逐和操作中的负载变化，也不能代表庭院表现。影片以固定时间步长录制，未纳入计时。

按以下顺序复测。已有日志会受到保护，复测时请换用未占用的标签。

```bash
bash Tools/benchmark.sh AbyssOld1 oldmire
bash Tools/benchmark.sh Abyss1 oldabyss
bash Tools/benchmark.sh Abyss2 oldabyss
bash Tools/benchmark.sh AbyssOld2 oldmire
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/AbyssOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Abyss[12].csv
```

## 1.22 圣母殿盘龙柱

苹果 M4，UE 5.9 开发模块，1920 × 1080，精细阴影，关闭垂直同步和帧率上限。关闭编辑器，用 `-JinCiOldColumns` 在同一个构建内切换原来的一整件雕柱和新的八件分级网格，两组沿用同一份日照、桥体、水面与植被。献殿远望沿用庭院基准。檐下机位放在 (2540, −476, 341) 厘米，朝向 (3168, −266, 490)，水平视场角 69°。测量后只调整了美术采图和演示片的取景，两个性能视角不变。

| 固定视角 | 单轮帧时 ms | 合并帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 献殿 · 原柱 | 21.12 / 20.57 | 20.85 | 47.97 | 22.57 | 20.49 | 1.40 |
| 献殿 · 八柱分级 | 20.23 / 20.42 | 20.32 | 49.20 | 21.97 | 19.96 | 1.41 |
| 檐下 · 原柱 | 15.35 / 16.21 | 15.78 | 63.37 | 17.07 | 15.41 | 1.48 |
| 檐下 · 八柱分级 | 16.12 / 16.08 | 16.10 | 62.10 | 17.44 | 15.69 | 1.56 |

每次独立启动采 520 帧，去掉开头 120 帧。每行合并两轮共 800 帧。当前样本中，远望时平均帧耗降低 0.53 毫秒，走近后增加 0.32 毫秒。两次测量之间有波动，分件、材质、几何和远近简化同时变化，不能单独推断每项贡献。远望距离 60 帧预算还差 3.65 毫秒。近景平均超过 60 帧，第 95 百分位仍超过 16.67 毫秒。没有测量摄像机在不同细节级别之间切换时的最慢帧。

下列为采样顺序，重新测量时请换用新标签。

```bash
bash Tools/benchmark.sh ChiOld1 oldcourt
bash Tools/benchmark.sh ChiCourt1 court
bash Tools/benchmark.sh ChiClose1 columns
bash Tools/benchmark.sh ChiPortico1 oldcolumns
bash Tools/benchmark.sh ChiPortico2 oldcolumns
bash Tools/benchmark.sh ChiClose2 columns
bash Tools/benchmark.sh ChiCourt2 court
bash Tools/benchmark.sh ChiOld2 oldcourt
for prefix in ChiOld ChiCourt ChiClose ChiPortico; do
  python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/"$prefix"[12].csv
done
```

## 1.23 沈汀 · 岚影

苹果 M4、24 GB、Metal、1920 × 1080，UE 5.9 Mac Development 独立游戏进程。场景沿用 1.22 的八根盘龙柱与殿北古柏。保持献殿望水高水位，精细阴影，相机在 (−4593.92, 84.00, 673.61) 厘米，俯角 10°，不读写玩家进度。四次按云冠、岚影、岚影、云冠的顺序独立启动，未同时执行导入、录屏、跑图或编译。每次录制 520 帧，前 120 帧用于预热。对比只切换角色网格与随附材质。两版均加载两个面部形态键与 21 个骨骼，网格不参与碰撞。

| 模型 | 第一轮与第二轮均值（毫秒） | 800 帧均值（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 云冠 | 19.97 / 20.05 | 20.01 | 49.97 | 21.34 | 19.68 | 1.42 |
| 岚影 | 20.06 / 20.12 | 20.09 | 49.77 | 21.35 | 19.75 | 1.43 |

岚影源网格比云冠增加 19,342 个三角面。这个视角平均帧耗增加约 0.08 毫秒，两轮之间的差别与此接近。两版均未达到 60 帧。该结果只代表献殿的这台设备和该机位。角色特写、战斗和低端设备需要另测。短片用固定时步录制，不参与性能统计。

复测时请改用未使用过的标签。

```bash
bash Tools/benchmark.sh LanOld1 oldyun
bash Tools/benchmark.sh LanFirst1
bash Tools/benchmark.sh LanFirst2
bash Tools/benchmark.sh LanOld2 oldyun
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LanOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LanFirst[12].csv
```

## 1.24 千手木伶 · 梁廊

苹果 M4、24 GB、Metal、UE 5.9 Mac Development，1920 × 1080，精细阴影。复用 Suspended 的相机位置 (1860, 3840, 4620) 厘米、目标 (2900, 3950, 4800) 厘米、水平视场角 54°。相机与游戏状态固定，木伶仍按实时钟换手、转头和摆动。两版均载入 5,524 个梁廊静态部件，关闭输入、界面与存档。对照切换的是木伶整套网格、材质、挂件动作和左侧一盏补光。新版多 6 枚短撑和 12 枚水珠。

各次独立启动，不同时录屏、编译或跑其他进程的路线测试。取每轮 520 帧中的后 400 帧，按旧、新、新、旧顺序记录。

| 版本 | 两轮均值（毫秒） | 800 帧均值（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.23 使用的木伶 | 17.46 / 17.14 | 17.30 | 57.80 | 19.14 | 16.80 | 1.45 |
| 1.24 悬铃 | 17.76 / 17.85 | 17.80 | 56.17 | 19.16 | 17.38 | 1.49 |

新版平均每帧增加 0.50 毫秒，GPU 均值增加 0.58 毫秒，游戏线程增加 0.04 毫秒。P95 相差 0.02 毫秒。两版都未稳定达到 60 帧。这里没有追踪镜头、浊雨、玩家输入和坠落开销。后续可在游玩距离单独对比肘轴细节与局部补光的成本。固定步长的短片不参与性能统计。

复测需使用新标签。

```bash
bash Tools/benchmark.sh NuoOld1 oldtheatre
bash Tools/benchmark.sh NuoFirst1 theatre
bash Tools/benchmark.sh NuoFirst2 theatre
bash Tools/benchmark.sh NuoOld2 oldtheatre
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/NuoOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/NuoFirst[12].csv
```

## 1.25 梁下听泉

2026 年 12 月 15 日，苹果 M4、24 GB、Metal、UE 5.9 Mac Development。每轮重新启动游戏，窗口 1920 × 1080，关闭垂直同步、帧率限制、输入、存档、音频与界面。两版都用 1.24 的木伶、配重和攀梁动作。井沿机位从 (2250, 3630, 4720) 厘米望向 (3050, 4010, 4190) 厘米，水平视场角 78°。梁廊机位沿用上节的 54° 取景。两组分别按旧、新、新、旧顺序采样，每次 520 帧，剔除前 120 帧。用固定机位校验检查位置和朝向。

| 视角与版本 | 两轮均值（毫秒） | 800 帧均值（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 井沿 · 1.24 | 16.40 / 16.42 | 16.41 | 60.93 | 17.50 | 15.91 | 1.37 |
| 井沿 · 1.25 | 17.80 / 17.82 | 17.81 | 56.16 | 19.13 | 17.36 | 1.38 |
| 梁廊 · 1.24 | 17.88 / 17.79 | 17.83 | 56.07 | 19.21 | 17.39 | 1.49 |
| 梁廊 · 1.25 | 18.73 / 18.72 | 18.73 | 53.39 | 20.00 | 18.31 | 1.54 |

井沿俯视增加 1.40 毫秒，梁廊平视增加 0.90 毫秒。GPU 场景实例均值从 6,127 降到 5,955，两组 GPU 帧时仍分别增加 1.45 和 0.92 毫秒。这里同时更换井室几何、灯光和水面，尚未单独测出各项开销。未达稳定 60 帧。未测移动、浊雨与入水峰值。后续可以分别测试灯光半径、石岸与窗格的分级网格以及远景水面材质。

复测时替换下列标签，以保留原始数据。

```bash
bash Tools/benchmark.sh WellOld1 oldwell
bash Tools/benchmark.sh WellFirst1 well
bash Tools/benchmark.sh WellFirst2 well
bash Tools/benchmark.sh WellOld2 oldwell
bash Tools/benchmark.sh GalleryOld1 theatre
bash Tools/benchmark.sh GalleryFirst1 gallery
bash Tools/benchmark.sh GalleryFirst2 gallery
bash Tools/benchmark.sh GalleryOld2 theatre
for take in WellOld WellFirst GalleryOld GalleryFirst; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/${take}[12].csv
done
```

## 1.26 沈汀 · 佩珩

2026 年 12 月 15 日，苹果 M4、24 GB、Metal、UE 5.9 Mac Development。献殿望水高水位，1920 × 1080，精细阴影，俯角 10°。机位在 (−4593.92, 84.00, 673.61) 厘米。测试沿用同一张精细地图，切换角色网格与材质。独立启动四次，岚影、佩珩、佩珩、岚影，每次取 520 帧中的后 400 帧。关闭垂直同步、帧率限制、玩家输入、存档和音频，测量期间没有其他 UE 进程、导入、录制或编译。

| 角色 | 两轮均值（毫秒） | 800 帧均值（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 岚影 | 20.15 / 20.25 | 20.20 | 49.50 | 21.71 | 19.85 | 1.43 |
| 佩珩 | 20.25 / 20.54 | 20.39 | 49.04 | 22.09 | 20.06 | 1.39 |

新版增加 24,346 个源三角面，平均帧时增加 0.19 毫秒，GPU 均值增加 0.21 毫秒。新版两轮帧时相差 0.29 毫秒，观察到的平均差距小于这项波动。两版均未达到稳定 60 帧。这个结果只代表此处的第三人称固定镜头，不包含近景、手势、战斗与过场。12 秒短片按固定步长录制，不参与统计。

复测时选用新标签，保留原始数据。

```bash
bash Tools/benchmark.sh HengOld1 oldlan
bash Tools/benchmark.sh HengFirst1 court
bash Tools/benchmark.sh HengFirst2 court
bash Tools/benchmark.sh HengOld2 oldlan
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/HengOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/HengFirst[12].csv
```

## 1.27 圣母殿 · 浊水金身

2026 年 12 月 15 日，苹果 M4、24 GB 内存、Metal、UE 5.9 Mac Development，1920 × 1080 独立窗口。盘龙柱已落，护体黑水仍在，第二潮中央 60 厘米、侧台 110 厘米。相机位置 (14158, 391, 7187)，方向 (0.9023, −0.4190, 0.1018)。使用同一个二进制文件和同一版沈汀。旧版参数 `-JinCiOldRegalia` 恢复 1.26 使用的金身、前方补光强度与卷须动作。新旧各两轮，顺序为旧、新、新、旧，每轮采集 520 帧，去掉前 120 帧。仅在固定镜头下比较，没有同时运行编辑器或其他 UE 进程。

| 模型 | 样本 | 平均帧时 ms | 折合帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Regalia127a | 400 | 21.33 | 46.87 | 22.85 | 20.80 | 1.61 |
| Regalia127b | 400 | 21.26 | 47.04 | 22.98 | 20.78 | 1.62 |
| 旧版合并 | 800 | 21.30 | 46.96 | 22.92 | 20.79 | 1.62 |
| Lotus127a | 400 | 21.35 | 46.83 | 23.08 | 20.86 | 1.66 |
| Lotus127b | 400 | 21.41 | 46.70 | 23.04 | 20.90 | 1.66 |
| 新版合并 | 800 | 21.38 | 46.77 | 23.08 | 20.88 | 1.66 |

两版 GPU 场景实例数均为 3,338。邑姜八件模型增加 28,974 个三角面，合并样本的帧时增加约 0.08 毫秒。测试同时更换模型、材质、补光和动作，无法单独归因。当前仍未达到 60 帧目标。落柱和净水短片固定为 30 帧时间步长，未纳入性能统计。

```bash
bash Tools/benchmark.sh Regalia127a oldregalia
bash Tools/benchmark.sh Lotus127a oldaltar
bash Tools/benchmark.sh Lotus127b oldaltar
bash Tools/benchmark.sh Regalia127b oldregalia
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Regalia127[ab].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Lotus127[ab].csv
```

## 1.28 圣母殿 · 帷影听潮

2026 年 12 月 15 日。苹果 M4、24 GB、Metal、UE 5.9 Mac Development，1920 × 1080，精细地图，独立运行。保留 1.27 版邑姜与 1.26 版沈汀，开发开关 `-JinCiOldAltar` 恢复上一版内殿。第二潮中央 60 厘米、淹水侧 110 厘米，落柱计时 2.000 秒。相机位于 (14158, 391, 7187)，朝向 (0.9023, −0.4190, 0.1018)，水平视场角 55°。采样顺序为旧、新、新、旧。每次只开一个游戏进程，各采 520 帧，去掉前 120 帧。相机位置、前向和上向保持一致。

| 内殿 | 样本 | 平均帧时 ms | 折合帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AltarOld1 | 400 | 20.91 | 47.83 | 22.69 | 20.47 | 1.70 |
| AltarOld2 | 400 | 21.34 | 46.86 | 23.36 | 20.88 | 1.65 |
| 1.27 合并 | 800 | 21.12 | 47.34 | 23.06 | 20.67 | 1.67 |
| AltarNew1 | 400 | 19.54 | 51.18 | 20.88 | 19.06 | 1.68 |
| AltarNew2 | 400 | 19.60 | 51.01 | 20.86 | 19.09 | 1.68 |
| 1.28 合并 | 800 | 19.57 | 51.10 | 20.87 | 19.07 | 1.68 |

用整组木构替换小块拼装后，殿内静态构件由 2,975 件降至 965 件，网格与材质组合由 25 组降至 23 组，支撑碰撞仍为 24 件。GPU 场景实例计数由 3,338 降至 1,328。平均帧时减少 1.55 毫秒，约 7.3%。同时调整了材质、溢流和光照，不能从这组数据单独推断某个改动的收益。仍未达到 60 帧目标。切换场景、跟随角色转身和发行版本需要另测。

```bash
bash Tools/benchmark.sh AltarOld1 oldaltar
bash Tools/benchmark.sh AltarNew1 oldlotus
bash Tools/benchmark.sh AltarNew2 oldlotus
bash Tools/benchmark.sh AltarOld2 oldaltar
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/AltarOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/AltarNew[12].csv
```

复测时要改用未占用的标签。若要复现 1.27 记录中的金身对比，使用 `oldregalia` 和 `oldaltar`，两边均恢复旧内殿。

## 1.29 沈汀 · 霁月

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿高水位，静止背身，固定相机位置（−4593.9233，84，673.6093），俯角 10°。按佩珩、霁月、霁月、佩珩顺序独立启动。每轮录制 520 帧，跳过前 120 帧。两轮原始帧合并后再取第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| JiyueOld1 | 400 | 20.69 | 48.34 | 22.19 | 20.32 | 1.42 |
| JiyueOld2 | 400 | 20.20 | 49.51 | 21.36 | 19.88 | 1.41 |
| 1.28 佩珩合并 | 800 | 20.44 | 48.92 | 21.87 | 20.10 | 1.42 |
| JiyueNew1 | 400 | 20.33 | 49.20 | 21.73 | 19.99 | 1.44 |
| JiyueNew2 | 400 | 20.31 | 49.24 | 21.56 | 19.96 | 1.42 |
| 1.29 霁月合并 | 800 | 20.32 | 49.22 | 21.61 | 19.97 | 1.43 |

霁月增加了 7,598 个三角面，沿用四个材质槽。两版平均帧时相差 0.12 毫秒，小于佩珩两轮之间的 0.49 毫秒。这个游玩机位没有观察到明显回退。光影和植被也会影响帧时，不能由此推断正面特写或战斗时的开销。此机位仍未达到 60 帧目标。

复测请换用未占用的标签。

```bash
bash Tools/benchmark.sh JiyueOld1 oldheng
bash Tools/benchmark.sh JiyueNew1 oldjiyue
bash Tools/benchmark.sh JiyueNew2 oldjiyue
bash Tools/benchmark.sh JiyueOld2 oldheng
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/JiyueOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/JiyueNew[12].csv
```

## 1.30 盲渊巨鲵 · 中水追声

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。听水潭第一次排水后，水位 110 厘米，相机在（352，−4712，−3657）。四轮位置和朝向相同，场景实例均值均为 766。旧、新、新、旧顺序独立启动，保留原池底、水面、灯光、镜头与沈汀。每轮 520 帧，跳过前 120 帧。两轮原始帧合并后计算第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DeepOld1 | 400 | 12.45 | 80.35 | 13.69 | 11.87 | 1.34 |
| DeepOld2 | 400 | 12.19 | 82.07 | 13.06 | 11.70 | 1.32 |
| 1.29 合并 | 800 | 12.32 | 81.20 | 13.45 | 11.79 | 1.33 |
| DeepNew1 | 400 | 12.38 | 80.76 | 13.71 | 11.87 | 1.34 |
| DeepNew2 | 400 | 12.35 | 81.00 | 13.56 | 11.85 | 1.35 |
| 1.30 合并 | 800 | 12.36 | 80.88 | 13.60 | 11.86 | 1.35 |

新增 4,950 个三角面，更新皮肤和古铜材质，仍使用一张骨骼网格和三个槽。平均帧时增加 0.04 毫秒，低于旧版两轮的差值 0.26 毫秒。该机位只代表中水位的游动。贴脸、转身、两次排水和其他平台的开销需另测。

复测请换用未占用的标签。

```bash
bash Tools/benchmark.sh DeepOld1 oldabyss
bash Tools/benchmark.sh DeepNew1 oldtarn
bash Tools/benchmark.sh DeepNew2 oldtarn
bash Tools/benchmark.sh DeepOld2 oldabyss
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/DeepOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/DeepNew[12].csv
```

需要重看 1.21 与 1.20 的整体变化时用 `oldabyss` 和 `oldmire`。后者也会改变灯光、潭水与悬环高度。

## 1.31 听水潭 · 石岸水影

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。中水位 110 厘米，视点（352，−4712，−3657），向下看巨鲵追声。使用同一只蚀鼎版巨鲵和同一套动作。依旧、新、新、旧顺序独立启动。每次取 520 帧，去掉前 120 帧。同一版本两轮合并原始帧后计算第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TarnOld1 | 400 | 12.56 | 79.60 | 13.68 | 11.98 | 1.35 |
| TarnOld2 | 400 | 12.33 | 81.10 | 13.32 | 11.81 | 1.35 |
| 1.30 合并 | 800 | 12.45 | 80.35 | 13.61 | 11.90 | 1.35 |
| TarnNew1 | 400 | 13.41 | 74.56 | 14.65 | 12.88 | 1.43 |
| TarnNew2 | 400 | 13.21 | 75.72 | 14.41 | 12.74 | 1.41 |
| 1.31 合并 | 800 | 13.31 | 75.14 | 14.55 | 12.81 | 1.42 |

场景实例均值从 766 降至 705。平均帧时增加 0.86 毫秒，GPU 增加 0.91 毫秒，游戏线程增加 0.07 毫秒。新版两轮第 95 百分位帧时均低于 16.67 毫秒。测试一并切换了台阶、柱窗、池底、潭水和两处补光，未分离各项成本。结果仅代表中水位固定机位，不能推算满屏水面、角色移动或其他平台的帧率。

复测时更换标签以保留原数据。

```bash
bash Tools/benchmark.sh TarnOld1 oldtarn
bash Tools/benchmark.sh TarnNew1 olddeep
bash Tools/benchmark.sh TarnNew2 olddeep
bash Tools/benchmark.sh TarnOld2 oldtarn
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/TarnOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/TarnNew[12].csv
```

## 1.32 沈汀 · 朗玉

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿高水位，沈汀背对相机，视点（−4593.9233，84，673.6093），俯角 10°。按霁月、朗玉、朗玉、霁月的顺序独立启动。同一个构建，两版均保留听水潭的石岸与灯影。每次采集 520 帧，去掉前 120 帧。合并同版两轮原始帧后再取第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LangyuOld1 | 400 | 20.20 | 49.51 | 21.63 | 19.87 | 1.42 |
| LangyuOld2 | 400 | 20.29 | 49.29 | 21.62 | 19.95 | 1.43 |
| 霁月合并 | 800 | 20.24 | 49.40 | 21.62 | 19.91 | 1.42 |
| LangyuNew1 | 400 | 20.38 | 49.06 | 21.73 | 20.04 | 1.43 |
| LangyuNew2 | 400 | 20.36 | 49.11 | 22.00 | 20.04 | 1.41 |
| 朗玉合并 | 800 | 20.37 | 49.08 | 21.87 | 20.04 | 1.42 |

朗玉比霁月多 12,568 个三角面。平均帧时和 GPU 耗时各增加 0.13 毫秒，游戏线程均值不变。两版场景实例均值分别为 365.16 和 360.47。这个视角主要看到马尾和背部，且场景实例数有波动，不能将差值完全归因于模型，也不能外推至面部特写或交战。两版都尚未达到每秒 60 帧的目标。

复测请更换标签，保留已有 CSV。

```bash
bash Tools/benchmark.sh LangyuOld1 oldjiyue
bash Tools/benchmark.sh LangyuNew1 oldlangyu
bash Tools/benchmark.sh LangyuNew2 oldlangyu
bash Tools/benchmark.sh LangyuOld2 oldjiyue
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LangyuOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LangyuNew[12].csv
```

## 1.33 千手木伶 · 牵丝

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。高梁戏台同一座井室，沈汀沿用朗玉版。固定相机（1860，3840，4620），目标（2900，3950，4800），水平视场角 54°。关闭界面与存取进度，每次采集 520 帧，略去前 120 帧。两轮数据合并后再计算第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| QiansiOld1 | 400 | 19.24 | 51.98 | 20.67 | 18.71 | 1.58 |
| QiansiOld2 | 400 | 18.74 | 53.36 | 19.88 | 18.30 | 1.56 |
| 悬铃合并 | 800 | 18.99 | 52.66 | 20.36 | 18.50 | 1.57 |
| QiansiRim1 | 400 | 18.94 | 52.79 | 20.27 | 18.53 | 1.57 |
| QiansiRim2 | 400 | 19.05 | 52.48 | 20.68 | 18.64 | 1.58 |
| 牵丝合并 | 800 | 19.00 | 52.63 | 20.48 | 18.58 | 1.58 |

实测顺序为 Old1、New1、New2、Old2、Rim1、Rim2。中间的 New1 和 New2 是试灯，均值 19.25 毫秒，左上臂靠近冷光源，铜箍在高光里失去纹理。将灯移到臂后重新编译，表中列入修正后的 Rim1 和 Rim2。两组都在最后的抓梁侧倾限幅修正前测量。实例数均值从 5,955 增至 5,956。平均帧时差 0.01 毫秒，小于同版不同轮之间的波动，无法判断哪一版更快。两版均未达到 16.67 毫秒的 60 帧目标。

复测请换用未占用的标签。旧井使用 `oldwell`，判定新版木伶开销时请保留井室。

```bash
bash Tools/benchmark.sh QiansiOld1 oldnuo
bash Tools/benchmark.sh QiansiRim1 oldloft
bash Tools/benchmark.sh QiansiRim2 oldloft
bash Tools/benchmark.sh QiansiOld2 oldnuo
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QiansiOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QiansiRim[12].csv
```

## 1.34 高梁戏台 · 棂下天光

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。沿用朗玉版沈汀、牵丝版木伶和同一井室。固定相机（1860，3840，4620），目标（2900，3950，4800），水平视场角 54°。关闭界面与存取进度，每次采集 520 帧，略去前 120 帧。两轮数据合并后再计算第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LingguangOld1 | 400 | 18.90 | 52.92 | 20.48 | 18.47 | 1.59 |
| LingguangOld2 | 400 | 18.83 | 53.12 | 20.04 | 18.44 | 1.55 |
| 旧廊合并 | 800 | 18.86 | 53.02 | 20.20 | 18.46 | 1.57 |
| LingguangNew1 | 400 | 19.20 | 52.10 | 20.66 | 18.83 | 1.61 |
| LingguangNew2 | 400 | 19.19 | 52.12 | 20.60 | 18.81 | 1.62 |
| 棂下天光合并 | 800 | 19.19 | 52.11 | 20.60 | 18.82 | 1.62 |

实测顺序为 Old1、New1、New2、Old2。1.42 起复拍旧廊和新廊分别使用 `oldloft` 和 `oldqiansi`，两侧均使用牵丝。只切换上层木构、攀梁、灯罩材质和灯位。GPU 场景实例从 5,956 减至 4,052，减少 1,904 个。新廊平均帧时增加 0.33 毫秒，GPU 时间增加 0.36 毫秒，游戏线程增加 0.05 毫秒。两次新廊都比两次旧廊慢，距离每帧 16.67 毫秒仍有差距。这里记录的是单机固定视角，不能推导整条关卡的帧率，尚未把材质、几何和灯光的开销拆开测量。

换用未占用的标签复测。早期木伶对照需要沿用旧廊，`oldnuo` 应和 `oldloft` 配对。

```bash
bash Tools/benchmark.sh LingguangOld1 oldloft
bash Tools/benchmark.sh LingguangNew1 oldqiansi
bash Tools/benchmark.sh LingguangNew2 oldqiansi
bash Tools/benchmark.sh LingguangOld2 oldloft
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LingguangOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LingguangNew[12].csv
```

## 1.35 沈汀 · 怀瑾

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿高水位，沈汀背对相机，视点（−4593.9233，84，673.6093），俯角 10°。按朗玉、怀瑾、怀瑾、朗玉的顺序独立启动。同一个构建，两版均保留相同的地图和光照。每次采集 520 帧，去掉前 120 帧。合并同版两轮原始帧后再取第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HuaijinOld1 | 400 | 20.93 | 47.78 | 22.39 | 20.52 | 1.44 |
| HuaijinOld2 | 400 | 20.48 | 48.83 | 21.83 | 20.10 | 1.44 |
| 朗玉合并 | 800 | 20.70 | 48.30 | 22.18 | 20.31 | 1.44 |
| HuaijinNew1 | 400 | 20.97 | 47.69 | 22.45 | 20.57 | 1.43 |
| HuaijinNew2 | 400 | 20.96 | 47.71 | 22.59 | 20.58 | 1.41 |
| 怀瑾合并 | 800 | 20.96 | 47.70 | 22.47 | 20.57 | 1.42 |

怀瑾比朗玉多 960 个三角面。平均帧时和 GPU 耗时各增加 0.26 毫秒，游戏线程均值减少 0.02 毫秒。朗玉两轮的平均帧时相差 0.45 毫秒，超过两版的合并差值。两版场景实例均值为 367.97 和 358.59。样本不足以将耗时差异归因于模型。两版均未达到每秒 60 帧，仍需另测面部特写和交战场景。

复测请更换标签，保留已有 CSV。

```bash
bash Tools/benchmark.sh HuaijinOld1 oldlangyu
bash Tools/benchmark.sh HuaijinNew1 oldhuaijin
bash Tools/benchmark.sh HuaijinNew2 oldhuaijin
bash Tools/benchmark.sh HuaijinOld2 oldlangyu
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/HuaijinOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/HuaijinNew[12].csv
```

## 1.36 圣母殿 · 邑姜之影「玄波」

2026 年 12 月 15 日，Apple M4、24 GB、Metal、UE 5.9 Mac Development、1920 × 1080。保持 1.28 的后龛、照明和水帘，以及 1.35 的沈汀。第二潮中央水深 60 厘米，淹水侧 110 厘米。盘龙柱已经落下两秒，黑水尚未净化。相机位于 (14158, 391, 7187)，朝向 (0.9023, −0.4190, 0.1018)，水平视场角 55°。

同一构建依旧、新、新、旧的顺序分别启动四次。每轮采 520 帧，舍去前 120 帧。第 95 百分位合并各版本的 800 个帧时样本后计算。表中只列第三稿定稿和原金身，早期试作另存。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XuanboGold1 | 400 | 20.12 | 49.70 | 21.60 | 19.61 | 1.67 |
| XuanboGold2 | 400 | 19.76 | 50.61 | 21.13 | 19.31 | 1.69 |
| 浊水金身合并 | 800 | 19.94 | 50.15 | 21.45 | 19.46 | 1.68 |
| XuanboWave1 | 400 | 20.23 | 49.44 | 21.66 | 19.73 | 1.65 |
| XuanboWave2 | 400 | 19.95 | 50.12 | 21.35 | 19.49 | 1.68 |
| 玄波合并 | 800 | 20.09 | 49.78 | 21.54 | 19.61 | 1.66 |

新旧装配均为 1,328 个场景实例，玄波增加了 33,434 个首级三角面。平均帧时和 GPU 耗时各增加 0.15 毫秒。旧版两轮差 0.36 毫秒，新版两轮差 0.28 毫秒。两版差值小于同版两轮的差异。该机位没有达到每秒 60 帧，结果只适用于这段静止观察，不能外推到移动交战。

复测时使用未占用的标签。

```bash
bash Tools/benchmark.sh XuanboGold1 oldlotus
bash Tools/benchmark.sh XuanboWave1 oldzhaoying
bash Tools/benchmark.sh XuanboWave2 oldzhaoying
bash Tools/benchmark.sh XuanboGold2 oldlotus
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/XuanboGold[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/XuanboWave[12].csv
```

## 1.37 圣母殿 · 照影

2026 年 12 月 15 日，Apple M4、24 GB、Metal、UE 5.9 Mac Development、1920 × 1080。固定使用怀瑾版沈汀和玄波版邑姜。仅切换内殿布置、灯光、水面和状态条。第二潮中央水深 60 厘米，淹水侧 110 厘米。盘龙柱已经落下两秒，黑水尚未净化。相机位于 (14158, 391, 7187)，朝向 (0.9023, −0.4190, 0.1018)，水平视场角 55°。

同一构建依旧、新、新、旧的顺序分别启动四次。每轮采 520 帧，舍去前 120 帧。第 95 百分位合并各版本的 800 个帧时样本后计算。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZhaoyingOld1 | 400 | 20.73 | 48.23 | 22.43 | 20.22 | 1.70 |
| ZhaoyingOld2 | 400 | 20.14 | 49.65 | 21.41 | 19.65 | 1.66 |
| 旧内殿合并 | 800 | 20.44 | 48.93 | 22.18 | 19.94 | 1.68 |
| ZhaoyingNew1 | 400 | 18.74 | 53.37 | 19.96 | 18.16 | 1.65 |
| ZhaoyingNew2 | 400 | 18.50 | 54.06 | 19.57 | 17.94 | 1.66 |
| 照影合并 | 800 | 18.62 | 53.71 | 19.85 | 18.05 | 1.65 |

两轮新版的平均帧时均低于两轮旧版。合并后每帧用时少 1.82 毫秒，约下降 8.9%。GPU 计时从 19.94 降到 18.05 毫秒，游戏线程从 1.68 降到 1.65 毫秒。场景实例计数由 1,328 变为 1,325。这是整套改动的结果，不能将差异单独归给某一材质或模型。该机位仍未达每秒 60 帧，移动交战时的帧率需要另外测量。

复拍时另取未占用的标签。

```bash
bash Tools/benchmark.sh ZhaoyingOld1 oldzhaoying
bash Tools/benchmark.sh ZhaoyingNew1 oldxuanbo
bash Tools/benchmark.sh ZhaoyingNew2 oldxuanbo
bash Tools/benchmark.sh ZhaoyingOld2 oldzhaoying
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ZhaoyingOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ZhaoyingNew[12].csv
```

## 1.38 沈汀 · 凌霄

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿高水位，沈汀背对相机，视点（−4593.9233，84，673.6093），俯角 10°。按怀瑾、凌霄、凌霄、怀瑾的顺序独立启动。同一个构建，两版均保留相同的地图和光照。每次采集 520 帧，去掉前 120 帧。合并同版两轮原始帧后再取第 95 百分位。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LingxiaoOld1 | 400 | 20.92 | 47.80 | 22.37 | 20.53 | 1.41 |
| LingxiaoOld2 | 400 | 20.63 | 48.48 | 22.09 | 20.25 | 1.42 |
| 怀瑾合并 | 800 | 20.77 | 48.14 | 22.29 | 20.39 | 1.42 |
| LingxiaoNew1 | 400 | 20.99 | 47.65 | 22.52 | 20.61 | 1.44 |
| LingxiaoNew2 | 400 | 20.82 | 48.02 | 23.08 | 20.44 | 1.42 |
| 凌霄合并 | 800 | 20.91 | 47.83 | 22.74 | 20.52 | 1.43 |

凌霄增加 7,742 个三角面。两版平均帧时相差 0.14 毫秒，GPU 耗时相差 0.13 毫秒。怀瑾两轮平均帧时相差 0.29 毫秒，凌霄两轮相差 0.17 毫秒。场景实例均值分别为 362.81 和 363.28。两版差值小于各自的轮间波动，不能据此确定新增几何与材质的独立开销。献殿机位仍未达到每秒 60 帧，角色正面特写和交战中的帧率需要另测。

复测请更换标签，保留已有 CSV。

```bash
bash Tools/benchmark.sh LingxiaoOld1 oldhuaijin
bash Tools/benchmark.sh LingxiaoNew1 oldlingxiao
bash Tools/benchmark.sh LingxiaoNew2 oldlingxiao
bash Tools/benchmark.sh LingxiaoOld2 oldhuaijin
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LingxiaoOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LingxiaoNew[12].csv
```

## 1.39 盲渊巨鲵 · 沉渊

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。听水潭中水位 110 厘米，视点（352，−4712，−3657），目标（16，−5042，−4091）。保留石岸、灯影、水面、沈汀和划水动作。两版均有 20 根石柱、16 扇窗、51 个支撑盒和 5 个湿痕材质实例，水面使用 M_TarnWater。依次启动蚀鼎、沉渊、沉渊、蚀鼎。同一构建，每轮 520 帧，去掉前 120 帧。合并同版两轮的逐帧记录后计算分位数。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ChenyuanOld1 | 400 | 13.53 | 73.91 | 14.81 | 13.02 | 1.43 |
| ChenyuanOld2 | 400 | 13.64 | 73.29 | 14.82 | 13.12 | 1.45 |
| 蚀鼎合并 | 800 | 13.59 | 73.60 | 14.82 | 13.07 | 1.44 |
| ChenyuanNew1 | 400 | 13.46 | 74.32 | 14.51 | 12.92 | 1.44 |
| ChenyuanNew2 | 400 | 13.49 | 74.15 | 14.63 | 12.97 | 1.49 |
| 沉渊合并 | 800 | 13.47 | 74.24 | 14.56 | 12.95 | 1.47 |

两版的 GPU 场景实例均值均为 705。沉渊增加 10,532 个三角面，平均帧时少 0.12 毫秒，蚀鼎两轮自身相差 0.11 毫秒。差值接近轮间波动，无法据此断言新版更快。镜头保持在高台上，只衡量中水位的原地划水，排水、追逐、交战和头部特写还需另测。

复测时使用新标签，保留旧的 CSV。

```bash
bash Tools/benchmark.sh ChenyuanOld1 olddeep
bash Tools/benchmark.sh ChenyuanNew1 oldhanguang
bash Tools/benchmark.sh ChenyuanNew2 oldhanguang
bash Tools/benchmark.sh ChenyuanOld2 olddeep
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ChenyuanOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ChenyuanNew[12].csv
```

## 1.40 听水潭 · 涵光

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。视点（352，−4712，−3657），目标（16，−5042，−4091），水高 110 厘米。两版都是沉渊版巨鲵与凌霄版沈汀，保留划水和水面动画。按石岸水影、涵光、涵光、石岸水影的顺序启动四个独立进程，每轮采集 520 帧，舍去前 120 帧。合并每版两轮的逐帧数据再取分位数。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HanguangOld1 | 400 | 13.62 | 73.41 | 14.95 | 13.00 | 1.43 |
| HanguangOld2 | 400 | 13.19 | 75.82 | 14.10 | 12.67 | 1.40 |
| 石岸水影合并 | 800 | 13.41 | 74.60 | 14.70 | 12.83 | 1.42 |
| HanguangNew1 | 400 | 13.89 | 72.01 | 15.15 | 13.34 | 1.45 |
| HanguangNew2 | 400 | 13.82 | 72.36 | 15.13 | 13.24 | 1.45 |
| 涵光合并 | 800 | 13.85 | 72.18 | 15.15 | 13.29 | 1.45 |

GPU 场景实例均值均为 705。三组模型按完整的实例数量展开，从 223,460 增至 324,196 个三角面，实际可见数量随镜头剔除变化。涵光版平均帧时增加 0.44 毫秒，GPU 耗时增加 0.46 毫秒。旧版两轮平均帧时相差 0.43 毫秒，不能分离判断材质或几何各自的开销。两版在此机位都高于每秒 60 帧，未覆盖排水、追逐或其他关卡。

复测请换用空闲标签，保留已有 CSV。

```bash
bash Tools/benchmark.sh HanguangOld1 oldhanguang
bash Tools/benchmark.sh HanguangNew1 cistern
bash Tools/benchmark.sh HanguangNew2 cistern
bash Tools/benchmark.sh HanguangOld2 oldhanguang
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/HanguangOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/HanguangNew[12].csv
```

## 1.41 沈汀 · 清衡

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿高水位，沈汀背对相机，视点（−4593.9233，84，673.6093），俯角 10°。使用同一个构建，仅改变沈汀的蒙皮网格和材质。按凌霄、清衡、清衡、凌霄的顺序启动独立进程。每轮舍去前 120 帧，合并同一模型的两轮各 400 帧再计算分位数。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| QinghengOld1 | 400 | 21.08 | 47.44 | 22.70 | 20.67 | 1.44 |
| QinghengOld2 | 400 | 20.58 | 48.59 | 22.03 | 20.22 | 1.46 |
| 凌霄合并 | 800 | 20.83 | 48.01 | 22.53 | 20.44 | 1.45 |
| QinghengNew1 | 400 | 20.53 | 48.70 | 21.87 | 20.20 | 1.42 |
| QinghengNew2 | 400 | 20.64 | 48.45 | 22.21 | 20.29 | 1.42 |
| 清衡合并 | 800 | 20.59 | 48.58 | 22.01 | 20.24 | 1.42 |

三角面从 351,700 减到 339,330，减少 3.52%。两版平均帧时相差 0.24 毫秒。凌霄两轮平均帧时相差 0.50 毫秒，清衡两轮相差 0.11 毫秒。凌霄轮间的差值较两版本的平均差值更大。该机位包含水面、殿宇和植被，无法单独估算发丝、服饰或皮肤各自的渲染开销。两版都未达到每秒 60 帧。未覆盖正面近景和连续交战。

复测时换用新标签，保留已有数据。

```bash
bash Tools/benchmark.sh QinghengOld1 oldlingxiao
bash Tools/benchmark.sh QinghengNew1 oldqingheng
bash Tools/benchmark.sh QinghengNew2 oldqingheng
bash Tools/benchmark.sh QinghengOld2 oldlingxiao
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QinghengOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QinghengNew[12].csv
```

## 1.42 千手木伶 · 弦音

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。高梁戏台固定视点（1860，3840，4620），朝向（2900，3950，4800），水平视场角 54°。保留清衡版沈汀、棂下天光、井室与原有灯位。指尖净空修正后，按牵丝、弦音、弦音、牵丝的顺序启动独立进程，每轮 520 帧，跳过前 120 帧。分位数用同一版本的两轮原始样本合并计算。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XianyinGripOld1 | 400 | 19.34 | 51.72 | 20.67 | 18.92 | 1.63 |
| XianyinGripOld2 | 400 | 19.41 | 51.51 | 20.70 | 19.01 | 1.65 |
| 牵丝合并 | 800 | 19.37 | 51.62 | 20.69 | 18.96 | 1.64 |
| XianyinGripNew1 | 400 | 19.45 | 51.41 | 21.20 | 19.00 | 1.64 |
| XianyinGripNew2 | 400 | 19.39 | 51.58 | 20.72 | 18.97 | 1.65 |
| 弦音合并 | 800 | 19.42 | 51.49 | 20.99 | 18.98 | 1.64 |

新版连配重与十二枚水滴的三角面上限从 455,572 降至 439,394，少 16,178 面。场景实例数都是 4,052。平均帧时差 0.05 毫秒，牵丝两轮相差 0.07 毫秒，弦音两轮相差 0.06 毫秒。仅测一台机器，不能凭少量重复采样断言模型改动会带来稳定的帧率差异。这个视角两版均未达到每秒 60 帧。没有测量不同硬件和整个交战过程。

复测时换用新标签，保留已有数据。

```bash
bash Tools/benchmark.sh XianyinGripOld1 oldqiansi
bash Tools/benchmark.sh XianyinGripNew1 oldlangying
bash Tools/benchmark.sh XianyinGripNew2 oldlangying
bash Tools/benchmark.sh XianyinGripOld2 oldqiansi
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/XianyinGripOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/XianyinGripNew[12].csv
```

## 1.43 高梁戏台 · 廊影

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。高梁戏台固定视点（1860，3840，4620），朝向（2900，3950，4800），水平视场角 54°。保留清衡版沈汀、弦音版木伶、井室与原有灯位。按旧回廊、廊影、廊影、旧回廊的顺序交替启动独立进程，每轮 520 帧，跳过前 120 帧。分位数用同一版本的两轮原始样本合并计算。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LangyingOld1 | 400 | 19.92 | 50.21 | 21.47 | 19.45 | 1.66 |
| LangyingOld2 | 400 | 19.90 | 50.26 | 21.47 | 19.46 | 1.67 |
| 旧回廊合并 | 800 | 19.91 | 50.23 | 21.47 | 19.45 | 1.67 |
| LangyingNew1 | 400 | 20.13 | 49.68 | 21.69 | 19.66 | 1.72 |
| LangyingNew2 | 400 | 20.07 | 49.83 | 21.86 | 19.64 | 1.73 |
| 廊影合并 | 800 | 20.10 | 49.75 | 21.80 | 19.65 | 1.72 |

戏台静态装配从 3,448 件降到 2,812 件，整帧 GPU 场景实例数从 4,052 降至 3,416。两项都减少了 636，不能由此推断绘制调用减少了同样的数目。平均帧时增加 0.19 毫秒，GPU 耗时增加 0.20 毫秒，第 95 百分位帧时增加 0.33 毫秒。新版细分了莲瓣和卷叶，增加了材质分区。未单独测量各部分开销，暂时不能确定哪项占比最大。这个视角两版均未达到每秒 60 帧。没有测量不同硬件和整个交战过程。

复测时换用新标签，保留已有数据。

```bash
bash Tools/benchmark.sh LangyingOld1 oldlangying
bash Tools/benchmark.sh LangyingNew1 gallery
bash Tools/benchmark.sh LangyingNew2 gallery
bash Tools/benchmark.sh LangyingOld2 oldlangying
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LangyingOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LangyingNew[12].csv
```

## 1.44 沈汀 · 照临

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿高水位，沈汀背对相机，视点（−4593.9233，84，673.6093），俯角 10°。使用同一个构建，仅改变沈汀的蒙皮网格和材质。按清衡、照临、照临、清衡的顺序启动独立进程。每轮舍去前 120 帧，合并同一模型的两轮各 400 帧再计算分位数。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧 / 秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZhaolinOld1 | 400 | 20.53 | 48.70 | 22.07 | 20.17 | 1.42 |
| ZhaolinOld2 | 400 | 20.98 | 47.66 | 22.66 | 20.58 | 1.41 |
| 清衡合并 | 800 | 20.76 | 48.17 | 22.41 | 20.38 | 1.42 |
| ZhaolinNew1 | 400 | 20.66 | 48.41 | 22.27 | 20.30 | 1.44 |
| ZhaolinNew2 | 400 | 20.60 | 48.55 | 22.06 | 20.23 | 1.43 |
| 照临合并 | 800 | 20.63 | 48.48 | 22.24 | 20.27 | 1.44 |

三角面从 339,330 增至 342,314，增加 2,984 面，约 0.88%。清衡两轮平均帧时相差 0.45 毫秒，照临两轮相差 0.06 毫秒。版本间仅差 0.13 毫秒，小于清衡两次运行的差距，无法确认帧率有实质提升。该机位包含水面、殿宇和植被，无法单独估算发丝、服饰或皮肤各自的渲染开销。两版都未达到每秒 60 帧。未覆盖正面近景和连续交战。

复测时换用新标签，保留已有数据。

```bash
bash Tools/benchmark.sh ZhaolinOld1 oldqingheng
bash Tools/benchmark.sh ZhaolinNew1 oldzhaolin
bash Tools/benchmark.sh ZhaolinNew2 oldzhaolin
bash Tools/benchmark.sh ZhaolinOld2 oldqingheng
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ZhaolinOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ZhaolinNew[12].csv
```

## 1.45 圣母殿 · 邑姜之影「澄漪」

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。在照影内殿保留照临版沈汀，用同一构建切换金身。盘龙柱落下两秒后取第二潮，中央和淹水侧分别为 60、110 厘米，黑水仍在。视点（14158，391，7187）朝向（15000，0，7282），水平视场角 55°。

按旧、新、新、旧顺序启动四次，每次记录 520 帧，去掉开头 120 帧。每版合并 800 帧重新计算第 95 百分位。

| 版本 | 帧数 | 平均帧时 ms | 平均 FPS | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ChengyiOld1 | 400 | 18.21 | 54.91 | 19.72 | 17.72 | 1.62 |
| ChengyiOld2 | 400 | 18.06 | 55.37 | 19.55 | 17.57 | 1.61 |
| 玄波合并 | 800 | 18.14 | 55.14 | 19.65 | 17.64 | 1.62 |
| ChengyiNew1 | 400 | 18.24 | 54.84 | 19.58 | 17.70 | 1.63 |
| ChengyiNew2 | 400 | 18.13 | 55.16 | 19.35 | 17.60 | 1.62 |
| 澄漪合并 | 800 | 18.18 | 55.00 | 19.51 | 17.65 | 1.63 |

八件网格的首级三角面由 478,869 减少到 456,402，下降 4.69%。场景实例保持 1,325 个。两次玄波测试的平均帧时相差 0.15 毫秒，两次澄漪相差 0.11 毫秒。版本间均值相差约 0.04 毫秒，小于同版波动，无法据此判断有实际提速或降速。该视角仍低于每秒 60 帧，结果只覆盖殿内这个固定机位。

复测请更换标签，以保留已存档的 CSV。使用 `oldxuanbo` 只换金身，`oldzhaoying` 同时切回帷影内殿和玄波金身。

```bash
bash Tools/benchmark.sh ChengyiOld1 oldxuanbo
bash Tools/benchmark.sh ChengyiNew1 oldqiguang
bash Tools/benchmark.sh ChengyiNew2 oldqiguang
bash Tools/benchmark.sh ChengyiOld2 oldxuanbo
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ChengyiOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ChengyiNew[12].csv
```

## 1.46 圣母殿 · 砌光

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。两边均使用照临版沈汀与澄漪版邑姜之影。仅切换内殿石作、朱柱、后龛、光照和水面。第二潮落柱两秒后，水位 60 和 110 厘米。视点（14158，391，7187）朝向（15000，0，7282），水平视场角 55°。同一编译依次运行旧、新、新、旧。每次 520 帧，舍去前 120 帧，每版合并 800 帧重算 P95。

| 版本 | 帧数 | 平均帧时 ms | 平均 FPS | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| QiguangOld1 | 400 | 18.56 | 53.88 | 20.17 | 18.11 | 1.68 |
| QiguangOld2 | 400 | 18.70 | 53.48 | 20.34 | 18.14 | 1.64 |
| 照影合并 | 800 | 18.63 | 53.68 | 20.27 | 18.12 | 1.66 |
| QiguangNew1 | 400 | 18.96 | 52.73 | 20.39 | 18.38 | 1.68 |
| QiguangNew2 | 400 | 19.01 | 52.61 | 20.49 | 18.45 | 1.69 |
| 砌光合并 | 800 | 18.99 | 52.67 | 20.42 | 18.42 | 1.69 |

平均帧时增加 0.36 毫秒，P95 增加 0.15 毫秒，平均帧率降低约 1.9%。两次新版的帧时都高于两次旧版。GPU 时间增加约 0.30 毫秒。这个视角的 GPUSceneInstanceCount 从 1,325 降到 1,197。殿内构件从 962 降到 834，但按网格与材质组合的实例组从 24 增到 28。实例数不代表绘制调用次数。新增石阶曲面、侧光和倒影同轮启用，尚未分项计时。下次在同一潮位拆开水面反射与石材窗光，优先检查远处阴影和反射的开销。固定相机结果不能推断低配机、打包版或整条路线的帧率。

在工程根目录用新的记录名复测，保留原 CSV。

```sh
bash Tools/benchmark.sh RecheckOld1 oldqiguang
bash Tools/benchmark.sh RecheckNew1 sanctuary
bash Tools/benchmark.sh RecheckNew2 sanctuary
bash Tools/benchmark.sh RecheckOld2 oldqiguang
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/RecheckOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/RecheckNew[12].csv
```

## 1.47 沈汀 · 砚青

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿高水位，背向机位（−4593.9233，84，673.6093），俯角 10°。同一次编译，旧版参数 `-JinCiOldZhaolin` 仅切换沈汀的蒙皮网格和材质。分四个进程按旧、新、新、旧次序计时。每次去掉 520 帧中的前 120 帧，合并每个版本的 800 帧后再计算分位数。

| 版本 | 帧数 | 平均帧时 ms | 平均 FPS | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| YanqingOld1 | 400 | 20.73 | 48.24 | 22.48 | 20.37 | 1.44 |
| YanqingOld2 | 400 | 21.01 | 47.60 | 22.58 | 20.60 | 1.45 |
| 照临合并 | 800 | 20.87 | 47.91 | 22.51 | 20.48 | 1.44 |
| YanqingNew1 | 400 | 20.60 | 48.54 | 22.24 | 20.25 | 1.41 |
| YanqingNew2 | 400 | 21.10 | 47.40 | 22.78 | 20.71 | 1.42 |
| 砚青合并 | 800 | 20.85 | 47.97 | 22.67 | 20.48 | 1.41 |

新增 3,730 个三角面，约 1.09%。平均帧时相差 0.02 毫秒，P95 增加 0.16 毫秒。两版的平均 GPU 帧时均为 20.48 毫秒。单次测试间的波动大于合并后的差值。此处只反映第三人称背影，不说明正脸特写、快速转身或打包版的性能。

在工程根目录运行。若记录名已用过，给四轮换一组新名称。

```sh
bash Tools/benchmark.sh YanqingOld1 oldzhaolin
bash Tools/benchmark.sh YanqingNew1 court
bash Tools/benchmark.sh YanqingNew2 court
bash Tools/benchmark.sh YanqingOld2 oldzhaolin
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YanqingOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YanqingNew[12].csv
```

## 1.48 盲渊巨鲵 · 伏潭

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。听水潭水高 110 厘米，相机位置（352，−4712，−3657），目标（16，−5042，−4091）。沉渊和伏潭均使用砚青版沈汀和涵光听水潭，保留水波和划水动作。按旧、新、新、旧顺序启动四次，分别跳过最初 120 帧，合并同一版本的 800 个原始帧样本后计算分位数。

| 模型和轮次 | 帧数 | 平均帧时 ms | 帧/秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FutanOld1 | 400 | 13.81 | 72.43 | 14.99 | 13.24 | 1.44 |
| FutanOld2 | 400 | 13.61 | 73.49 | 14.77 | 13.07 | 1.44 |
| 沉渊合并 | 800 | 13.71 | 72.96 | 14.93 | 13.15 | 1.44 |
| FutanNew1 | 400 | 13.95 | 71.70 | 15.39 | 13.43 | 1.48 |
| FutanNew2 | 400 | 13.50 | 74.06 | 14.50 | 13.00 | 1.44 |
| 伏潭合并 | 800 | 13.72 | 72.86 | 15.16 | 13.22 | 1.46 |

GPU 场景实例均值均为 705。巨鲵减少 7,164 个三角面，皮肤增加了浅斑和水膜粗糙度变化。两版平均帧时相差 0.01 毫秒，伏潭两轮相差 0.45 毫秒。第 95 百分位增加 0.23 毫秒。此镜头未测全程追逐或退水过程。

从工程根目录运行，标签已用过时整组换名。

```sh
bash Tools/benchmark.sh FutanOld1 oldchenyuan
bash Tools/benchmark.sh FutanNew1 cistern
bash Tools/benchmark.sh FutanNew2 cistern
bash Tools/benchmark.sh FutanOld2 oldchenyuan
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/FutanOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/FutanNew[12].csv
```

## 1.49 鱼沼飞梁 · 汀影

2026 年 12 月 15 日，Apple M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080。献殿望向满水的鱼沼，机位（−4593.92，84，673.61），俯角 10°，偏航 0°。两版均为砚青沈汀和精细庭院光影。按旧、新、新、旧次序独立启动，每次记录 520 帧，舍弃最初的 120 帧。

| 版本与轮次 | 帧数 | 平均帧时 ms | 帧/秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TingyingOld1 | 400 | 20.94 | 47.76 | 22.58 | 20.63 | 1.41 |
| TingyingOld2 | 400 | 21.05 | 47.51 | 22.65 | 20.62 | 1.41 |
| 原鱼沼合并 | 800 | 20.99 | 47.63 | 22.64 | 20.63 | 1.41 |
| TingyingNew1 | 400 | 21.03 | 47.56 | 22.55 | 20.65 | 1.41 |
| TingyingNew2 | 400 | 20.91 | 47.82 | 22.32 | 20.56 | 1.42 |
| 汀影合并 | 800 | 20.97 | 47.69 | 22.46 | 20.61 | 1.42 |

新岸与睡莲比原来多 105,994 个三角面，仍合成两件显示网格。GPU 场景实例的平均数量从 362.34 变为 363.28。合并帧时相差 0.02 毫秒，小于旧版两轮的 0.11 和新版两轮的 0.12 毫秒。本次只测满水固定视角，不能据此推断退水瞬间或全程帧率。

从工程根目录复测，已用过的标签需要整组换名。

```sh
bash Tools/benchmark.sh TingyingOld1 oldtingying
bash Tools/benchmark.sh TingyingNew1 court
bash Tools/benchmark.sh TingyingNew2 court
bash Tools/benchmark.sh TingyingOld2 oldtingying
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/TingyingOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/TingyingNew[12].csv
```

## 1.51 清波 · 南北两院与鱼沼

2026 年 12 月 15 日，Apple M4，UE 5.9 Development，1920 × 1080。两版都使用明澈角色，视角固定在献殿满水出生点。按旧、新、新、旧顺序分别运行 520 帧，去掉前 120 帧，每版合并 800 帧。测试从独立工程副本运行，期间 Git 上传仍在进行。

| 场景 | 两轮各自的平均帧时 ms | 合并帧时 ms | 帧/秒 | 第 95 百分位 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 汀影水面与原植被 | 21.16 / 22.59 | 21.88 | 45.71 | 24.00 | 21.36 | 1.47 |
| 清波水面与新植被 | 22.42 / 22.34 | 22.38 | 44.68 | 24.38 | 21.91 | 1.41 |

清波平均每帧多用 0.50 毫秒。旧版两轮相差 1.43 毫秒，单次对照不足以判定稳定的性能差异。固定视角没有测量穿过南北两院或退水过程中的帧率。

在另一组 15 机位实拍中，山门与两院共 40 组程序化植被，从 291,218 增至 822,994 个三角面，首次创建耗时从 20.582 增至 85.922 毫秒。主庭院保持 8 组，从 23,132 增至 62,932 个三角面，首次创建从 1.669 增至 5.226 毫秒。这是每个区域第一次显示时游戏线程的单次测量。后续访问复用已建网格。首次进入山门时有短暂停顿风险，应优先排查生成和拷贝耗时。

复测命令中的标签需要保持唯一。旧版开关同时切换鱼沼水面、程序化植被和两院柏树。

```sh
bash Tools/benchmark.sh ClearWaterOld1 oldqingbo
bash Tools/benchmark.sh ClearWaterNew1 court
bash Tools/benchmark.sh ClearWaterNew2 court
bash Tools/benchmark.sh ClearWaterOld2 oldqingbo
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ClearWaterOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/ClearWaterNew[12].csv
```

## 1.52 泉汀 · 南院三池

2026 年 12 月 15 日，Apple M4、24 GB、Metal、UE 5.9.0 Mac Development。用精细地图 1920 × 1080 窗口，关闭垂直同步、帧率上限、音频、输入和存档。镜头位于 (−15420, −5870, 3802)，看向 (−12500, −7300, 3660)，视场角 68°。南院固定机位看得到浅池、灌木和大柏。按旧、新、新、旧顺序每次独立启动，录制 520 帧，丢弃前 120 帧。各版合并 800 帧。

| 版本 | 帧时均值 ms | 折合帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 清波 | 10.41 | 96.05 | 11.27 | 10.01 | 1.34 | 5720.00 |
| 泉汀 | 10.59 | 94.45 | 11.48 | 10.19 | 1.33 | 5308.36 |

泉汀平均帧时增加 0.18 毫秒，P95 增加 0.21 毫秒。旧版两轮平均帧时分别为 10.49 和 10.33 毫秒，新版为 10.43 和 10.74 毫秒。两轮之间有波动，数据只覆盖这个静止镜头。每处睡莲从 10 个基础形体换成 1 个精细实例，山门装饰实例总数从 5,321 降到 4,916，136 处支撑保持不变。每组睡莲 3,964 个三角面，45 组合计 178,380 个三角面，实际可见数量随视角变化。

同一批日志另取第一帧 `JC_GARDEN_ZONE zone=walk`，统计山门种植带在游戏线程上的首次构建时间。后续 GPU 工作、资源加载和院落其余组件不在此项内。

| 轮次 | 构建 ms | 生成与等待 ms | 写入 ms | 组件注册 ms | 其他 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| QuantingOld1 | 75.710 | 32.586 | 9.147 | 29.123 | 4.854 |
| QuantingNew1 | 41.679 | 9.926 | 0.969 | 30.112 | 0.670 |
| QuantingNew2 | 48.271 | 7.850 | 2.689 | 33.699 | 4.033 |
| QuantingOld2 | 77.298 | 32.939 | 9.601 | 28.548 | 6.210 |

十片种植带按固定顺序注册。首次构建平均从 76.504 降至 44.975 毫秒，减少约 41%。并行任务可能在之前的种植带注册时运行，表中生成时间只反映游戏线程上的耗时。新版每轮注册仍需 30 至 34 毫秒，首次进入仍可能短暂停顿。另用 14 组同机位采集核对两版，山门 40 组与庭院 8 组的几何、位置和碰撞记录一致。详见[植被与浅池](GardenLife.md)。

录屏和游玩检查的首次构建另记。在 1400 × 850 的游玩截图流程中，从殿前转到山门耗时 53.107 毫秒。1280 × 800 离屏录制直接从花丛开场时耗时 92.143 毫秒，其中注册 47.521 毫秒。两种启动方式和采集负载不同，均未并入固定机位结果。

复测时换用未占用的标签，基准脚本会保留现有 CSV 和日志。

```sh
bash Tools/benchmark.sh QuantingOld1 oldsprings
bash Tools/benchmark.sh QuantingNew1 springs
bash Tools/benchmark.sh QuantingNew2 springs
bash Tools/benchmark.sh QuantingOld2 oldsprings
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QuantingOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QuantingNew[12].csv
```

## 1.53 柏荫 · 南院三池与远处柏树

2026 年 12 月 15 日，Apple M4、24 GB、Metal、UE 5.9.0 Mac Development。沿用 1.52 南院三池的机位和 68° 视角。精细地图使用 1920 × 1080 窗口，关闭垂直同步、帧率上限、音频、输入和存档。每组按泉汀、柏荫、柏荫、泉汀的顺序启动四次独立进程，每次从 520 帧中去掉前 120 帧，每版合并 800 帧。

| 采集条件 | 版本 | 帧时均值 ms | 折合帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 首轮 | 1.52 泉汀 | 11.68 | 85.61 | 12.97 | 11.20 | 1.44 |
| 首轮 | 1.53 柏荫，只有近景 | 12.28 | 81.43 | 13.99 | 11.77 | 1.56 |
| 复测 | 1.52 泉汀 | 17.30 | 57.81 | 20.64 | 16.55 | 2.11 |
| 复测 | 1.53 柏荫，自动选择三档网格 | 17.89 | 55.90 | 21.23 | 17.20 | 1.93 |

复测中，泉汀两轮平均帧时分别为 17.35 和 17.25 毫秒，柏荫两轮分别为 17.35 和 18.43 毫秒。柏荫合并后平均帧时增加 0.59 毫秒，折合帧率低约 3.3%。两版都低于 60 帧。首轮和复测期间后台负载发生变化，泉汀基准自身也相差 5.62 毫秒。只能在同一组内比较版本。新版同时变更了大柏、鳞叶材质和水面，无法据此分离各项开销或给出分级网格节省的毫秒数。

复测中另记山门 40 组种植带在游戏线程上的首次构建。泉汀为 85.2 和 109.8 毫秒，柏荫为 79.1 和 75.0 毫秒。这段开销发生在前 120 帧内，首次进入仍可能卡顿。在另一次 1400 × 850 的 41 张实机截图流程里，从主庭院转到山门时，种植带的首次构建耗时 147.8 毫秒。这次区域切换没有计入固定机位平均值。

### 柏树远景检查

每株柏树从近到远依次有 69,038、34,014 和 17,310 个三角面。最远一档比近景少约 75%，仍保留 4,704 簇鳞叶。UE 独立回读确认三档的树皮和叶簇材质槽一致，20 株树都无碰撞。

用同一组 12 个 1600 × 1000 机位，分别检查自动选择、强制中景和强制远景，并与加入分级前的画面核对。在 `South` 右侧树冠的天空背景区内，以左上角为原点，截取横坐标 [1275, 1580)、纵坐标 [43, 327) 的像素，用蓝通道减红通道小于 15 粗略区分树冠和天空。近景、中景、远景分别覆盖 26,397、25,232 和 25,523 个像素。自动选择结果与中景一致，三档的树梢最高点相差 1 像素。此检查只衡量这个视角的局部轮廓，不能排除移动时的细枝跳变。另见[柏树与浅池复拍方法](GardenLife.md)。

复测使用未占用的标签，保留每轮 CSV 与日志。

```sh
bash Tools/benchmark.sh BaiyinLODOld1 springs
bash Tools/benchmark.sh BaiyinLODNew1 baiyin
bash Tools/benchmark.sh BaiyinLODNew2 baiyin
bash Tools/benchmark.sh BaiyinLODOld2 springs
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/BaiyinLODOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/BaiyinLODNew[12].csv
```

## 1.54 林汀 · 南院三池与山门首次进入

2026 年 12 月 15 日，Apple M4、24 GB、Metal、UE 5.9.0 Mac Development。精细地图使用 1920 × 1080 窗口，沿用南院三池 68° 固定镜头，位置 (−15420, −5870, 3802)。关闭垂直同步、帧率上限、音频、输入和存档。依次启动柏荫、林汀、林汀、柏荫四个独立进程。每次采 520 帧，去掉前 120 帧，两版各合并 800 帧。

| 版本 | 帧时均值 ms | 折合帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.53 柏荫 | 13.58 | 73.62 | 15.96 | 13.02 | 1.93 | 5315 |
| 1.54 林汀 | 13.67 | 73.17 | 15.95 | 13.11 | 2.10 | 5315 |

柏荫两轮平均帧时为 13.38 和 13.79 毫秒，林汀为 13.50 和 13.83 毫秒。合并后帧时增加 0.09 毫秒，平均帧率下降约 0.6%，差距小于同版两轮的波动。这一镜头以浅池为主，未覆盖所有近景、移动或战斗。不同日期或后台负载下的绝对帧率不宜直接比较。

### 首次显示的开销

在上述四轮固定机位中，从游戏线程首次请求显示到 40 组网格注册完成，柏荫分别耗时 71.904、56.431 毫秒，林汀分别为 33.653、37.747 毫秒。林汀的十个任务启动较早，两次都在请求显示前完成。首次显示前有约 2 至 2.7 秒的进程初始化时间，不能将这项差值视为游玩中切换场景所节省的时间。

另用同一批 1600 × 1000 的场景对照镜头，在已运行的进程内返回山门。全程以同一帧日志中 `JC_RETURN` 至 `JC_GARDEN_ZONE zone=walk` 的时间差估算，包含创建建筑和浅池的时间。每条路径各采一次，受后台负载影响。以下单位均为毫秒。

| 路径 | 生成与等待 | 写入 | 组件注册 | 首次显示合计 | 返回到注册完毕 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.53 柏荫 | 14.122 | 1.483 | 27.625 | 44.277 | 58 |
| 1.54 林汀预生成 | 0.009 | 1.736 | 40.878 | 43.863 | 62 |
| 1.54 林汀串行 | 36.395 | 11.835 | 30.670 | 85.241 | 99 |

首次显示合计还包括少量场景组件准备和校验开销。林汀提前 17.558 毫秒启动，显示请求到达时已有 7 片准备完毕。最后一片在启动后 27.103 毫秒就绪，期间游戏线程已经开始注册其他片区。等待时间显著缩短，组件注册仍可能造成卡顿。这次返回山门的全程耗时比柏荫多约 4 毫秒。

在 1400 × 850 的 41 张游玩截图流程里，主庭院返回山门从 `JC_RETURN` 到 40 组网格注册完成共约 172 毫秒。十片植被在 53.911 毫秒内生成，显示请求到来前已全部就绪。显示阶段耗时 42.730 毫秒，其中组件注册占 39.252 毫秒。上版同流程的全程记录约 278 毫秒，两轮后台负载和执行时刻不同，不能据此推算稳定的提速比例。

### 网格核对与复测

山门和两院程序化植被仍有 40 组、822,994 个三角面。顶点数从 898,744 增至 918,946，增加约 2.25%。程序化植被的顶点数不包括 20 株大柏和 45 组睡莲。每片种植带的三角面总数与柏荫相同。对照新版本预生成和串行结果，40 组顶点、索引、变换与碰撞记录吻合。详见[林汀的建模与对照检查](GardenLife.md)。

复测时请改用未占用的标签。以下是本轮命令。

```sh
bash Tools/benchmark.sh LintingOld1 baiyin
bash Tools/benchmark.sh LintingNew1 linting
bash Tools/benchmark.sh LintingNew2 linting
bash Tools/benchmark.sh LintingOld2 baiyin
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LintingOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LintingNew[12].csv
```

## 1.55 漪荷 · 献殿前望鱼沼

2026 年 12 月 15 日，Apple M4、24 GB、Metal、UE 5.9.0 Mac Development。用精细地图的主庭院机位从献殿前望向鱼沼。窗口 1920 × 1080，关闭垂直同步、帧率上限、音频、输入和存档。四次采样时相机位置均为 (−4593.9233, 84, 673.6093)，俯角 10°，朝向 +X。测试顺序为林汀、漪荷、漪荷、林汀。每次记录 520 帧，剔除前 120 帧预热，每版合并 800 帧。P95 由合并后的帧时间直接计算。

| 鱼沼版本 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms | GPU 场景实例均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.54 林汀 | 21.71 | 46.07 | 23.73 | 21.30 | 1.57 | 368.91 |
| 1.55 漪荷 | 22.47 | 44.50 | 25.47 | 22.10 | 1.51 | 366.56 |

两轮林汀的平均帧时分别为 22.29、21.13 毫秒，两轮漪荷分别为 23.28、21.66 毫秒。新版平均帧时增加 0.76 毫秒，GPU 增加 0.80 毫秒，P95 增加 1.74 毫秒。第二轮两版均快于第一轮。数据反映这一台机器的固定视角，包含网格、材质和阴影的共同影响。近距离观看睡莲、动态退水和战斗没有单独计时。后续优先测量岸草和浮叶远景的网格与着色开销。

复测请换用新的文件名前缀，保留原 CSV 和日志。

```sh
bash Tools/benchmark.sh YiheOld1 oldyihe
bash Tools/benchmark.sh YiheNew1 court
bash Tools/benchmark.sh YiheNew2 court
bash Tools/benchmark.sh YiheOld2 oldyihe
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YiheOld[12].csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YiheNew[12].csv
```

## 1.56 澄汀 · 鱼沼远景与倒影

2026 年 12 月 15 日，Apple M4、24 GB、Metal、UE 5.9.0 Mac Development。两版使用同一构建和 1920 × 1080 献殿机位，位置 (−4593.9233, 84, 673.6093)，俯角 10°，朝向 +X。按漪荷、澄汀、澄汀、漪荷运行第一批，第二批互换顺序。每次启动独立 UE 进程，记录 520 帧，去掉开头 120 帧，合并每版的 1,600 个有效帧。四次澄汀日志均确认岸草和睡莲使用远景模型。漪荷基准通过 `-JinCiOldChengting` 同时还原近景网格与原水材质。

| 批次 | 版本 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 漪荷 | 20.85 | 47.96 | 27.30 | 20.50 |
| 第一批 | 澄汀 | 19.17 | 52.16 | 20.40 | 18.89 |
| 第二批 | 漪荷 | 19.98 | 50.05 | 21.13 | 19.67 |
| 第二批 | 澄汀 | 19.86 | 50.35 | 21.92 | 19.54 |
| 全部 | 漪荷 | 20.42 | 48.98 | 24.46 | 20.09 |
| 全部 | 澄汀 | 19.52 | 51.24 | 21.17 | 19.22 |

合并后平均帧时减少 0.90 毫秒。第一批漪荷首次运行的 P95 达到 28.42 毫秒，对合并结果影响较大。第二批平均帧率只相差 0.30 帧/秒，澄汀的 P95 增加了 0.79 毫秒。现有数据支持这个固定视角下的平均帧时有所缩短，收益会随运行批次波动。没有单独计量水面、网格、移动镜头或战斗的成本。

两组鱼沼模型的可见三角面合计从 270,516 降到 125,378，减少约 53.7%。数据只包含这两组网格。远景模型与近景模型同时加载，GPU 场景实例均值从 367.73 增至 370.78。磁盘上新增约 5.6 MiB 的 UE 资产，未单独测量常驻显存。网格和切换检查见[鱼沼精细版](Detail.md)。

以下是两批测试的顺序。复测时请更换标签前缀以保留已有日志。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=oldchengting;; New*) mode=court;; esac
    bash Tools/benchmark.sh "Chengting$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Chengting${version}[1234].csv
done
```

## 1.57 苔汀 · 鱼沼南岸近景

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。复用「岸边蒲穗」机位，镜头位于 (−2370, −2625, 213.5) 厘米，朝向 (−2046, −2950, 171)，水平视野 56°。满水时固定镜头，岸石与睡莲均为近景模型。每轮独立启动 1920 × 1080 窗口，关闭垂直同步、帧率上限、音频、输入和存档。采集 520 帧，排除前 120 帧，逐帧核对相机位置与方向。每个版本两批合计 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 澄汀 | 13.08 | 76.46 | 13.84 | 12.72 |
| 第一批 | 苔汀 | 12.86 | 77.79 | 13.32 | 12.52 |
| 第二批 | 澄汀 | 12.60 | 79.36 | 13.20 | 12.26 |
| 第二批 | 苔汀 | 13.70 | 72.99 | 14.33 | 13.37 |
| 合并 | 澄汀 | 12.84 | 77.88 | 13.78 | 12.49 |
| 合并 | 苔汀 | 13.28 | 75.31 | 14.12 | 12.95 |

第一批苔汀平均帧时间缩短 0.22 毫秒，第二批增加 1.10 毫秒。合并后平均帧时间增加 0.44 毫秒，P95 增加 0.34 毫秒，GPU 时间增加 0.46 毫秒，游戏线程均为 1.35 毫秒。两批差异方向相反，未分离网格、叶片、湿石和水面材质各自的成本。

近岸网格从 144,546 增至 214,940 个三角面，增加 48.7%。连同近景睡莲共 340,910 个三角面。全远景仍为 125,378 个三角面。新 UE 资产约 8.9 MiB，旧版保留。未单独测量常驻显存。此机位只衡量岸边静止画面，不能直接与献殿远景、走动或战斗比较。

复测时使用新的标签前缀以保留原数据。两批的启动顺序互换。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=oldmargin;; New*) mode=margin;; esac
    bash Tools/benchmark.sh "Taiting$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Taiting${version}[1234].csv
done
```

## 1.58 含芳 · 南院三池

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。相机位于 (−15420, −5870, 3802) 厘米，朝向 (−12500, −7300, 3660)，水平视野 68°。以 1920 × 1080 窗口运行，关闭垂直同步、帧率上限、音频、输入和存档。两批独立启动，先后次序互换。每轮 520 帧，去掉前 120 帧。每个版本共 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 苔汀 | 10.52 | 95.09 | 11.61 | 10.15 |
| 第一批 | 含芳 | 10.31 | 97.04 | 11.28 | 9.97 |
| 第二批 | 苔汀 | 10.83 | 92.31 | 12.41 | 10.43 |
| 第二批 | 含芳 | 10.75 | 93.00 | 11.96 | 10.38 |
| 合并 | 苔汀 | 10.67 | 93.68 | 11.89 | 10.29 |
| 合并 | 含芳 | 10.53 | 94.98 | 11.80 | 10.18 |

合并后的平均帧时间相差 0.14 毫秒，小于各版本两批之间的波动。两个版本的 GPU 场景实例均值都为 5,315。这个机位未观察到明显的持续性能下降。

山门与两院的植被从 822,994 增至 915,378 个三角面，约增加 11.2%。主庭院从 62,932 增至 75,156 个三角面，约增加 19.4%。两区独立显示。测试只涵盖南院三池固定机位，包含新版灌木和浅池材质，未单独测量两者开销或移动中的帧率。

复测时更换标签前缀。`linting` 沿用原南院基准的浅池与灌木，在这个机位对应苔汀版。脚本通过水面材质、植被批次、面数和相机姿态校验版本。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=linting;; New*) mode=hanfang;; esac
    bash Tools/benchmark.sh "Hanfang$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Hanfang${version}[1234].csv
done
```

## 1.59 青阶 · 南院三池

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。相机位于 (−15420, −5870, 3802) 厘米，朝向 (−12500, −7300, 3660)，水平视野 68°。以 1920 × 1080 窗口运行，关闭垂直同步、帧率上限、音频、输入和存档。两批独立启动，先后次序互换。每轮 520 帧，去掉前 120 帧。每个版本共 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 含芳 | 10.56 | 94.69 | 11.19 | 10.23 |
| 第一批 | 青阶 | 11.42 | 87.58 | 13.05 | 11.06 |
| 第二批 | 含芳 | 11.03 | 90.69 | 11.61 | 10.66 |
| 第二批 | 青阶 | 11.03 | 90.63 | 11.65 | 10.68 |
| 合并 | 含芳 | 10.79 | 92.65 | 11.51 | 10.45 |
| 合并 | 青阶 | 11.23 | 89.08 | 12.70 | 10.87 |

合并后，青阶每帧多用 0.44 毫秒，P95 增加 1.19 毫秒。第一批青阶的首轮为 12.13 毫秒，次轮为 10.70 毫秒，两轮均保留。第二批平均帧时间基本一致。GPU 场景实例均值从 5,315 降至 4,195，GPU 时间仍增加 0.42 毫秒。尚未单独测量院落着色和石板几何各自的开销。

石板路新增 10 段无碰撞网格，替换原有路砖实例。前后保留 136 处支撑、40 组山门和两院植被，以及相同的浅池材质。这个测试只反映南院三池固定视角，未测量长距离移动时的帧率或内存峰值。

复测时更换标签前缀。`hanfang` 使用原铺地，`qingjie` 使用青阶石板和院落材质。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=hanfang;; New*) mode=qingjie;; esac
    bash Tools/benchmark.sh "Qingjie$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Qingjie${version}[1234].csv
done
```

## 1.60 溯痕 · 首渠水面近景

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。相机位于 (−28048, −166, 3728) 厘米，朝向 (−27900, −63, 3594)，水平视野 58°。以 1920 × 1080 窗口运行，关闭垂直同步、帧率上限、音频、输入和存档。两批独立启动，先后次序互换。每轮 520 帧，去掉前 120 帧。每个版本共 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 青阶 | 10.01 | 99.87 | 10.58 | 9.64 |
| 第一批 | 溯痕 | 10.19 | 98.12 | 10.65 | 9.82 |
| 第二批 | 青阶 | 9.96 | 100.42 | 10.34 | 9.58 |
| 第二批 | 溯痕 | 10.48 | 95.39 | 11.06 | 10.11 |
| 合并 | 青阶 | 9.99 | 100.14 | 10.45 | 9.61 |
| 合并 | 溯痕 | 10.34 | 96.74 | 10.96 | 9.97 |

合并后，溯痕平均每帧多用 0.35 毫秒，P95 增加 0.51 毫秒。两批的平均帧时间差分别为 0.18 和 0.52 毫秒。GPU 时间增加 0.36 毫秒，GPU 场景实例均值从 4,200 降至 4,184。

两版均保留 1,834 块石板、136 处支撑、40 组植被与九座浅池。近景采用 `InkPair`，新材质覆盖大部分画面。比较包含 16 个扁球的移除及三道渠材质的切换。测试范围限于这个固定机位，不能直接推算常规跟随镜头、全程通关或其他硬件的帧率。

复测时更换标签前缀。`oldsuhen` 在相同机位回看青阶，`suhen` 载入溯痕。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=oldsuhen;; New*) mode=suhen;; esac
    bash Tools/benchmark.sh "Suhen$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Suhen${version}[1234].csv
done
```

## 1.61 苔根 · 山门根区

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。相机位于 (−29090, −1410, 3732) 厘米，朝向 (−28804, −1669, 3635)，水平视野 62°。以 1920 × 1080 窗口运行，关闭垂直同步、帧率上限、音频、输入和存档。两批独立启动，先后次序互换。每轮 520 帧，去掉前 120 帧。每个版本共 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 溯痕 | 10.21 | 97.97 | 10.78 | 9.88 |
| 第一批 | 苔根 | 10.12 | 98.85 | 10.50 | 9.76 |
| 第二批 | 溯痕 | 10.16 | 98.38 | 10.70 | 9.83 |
| 第二批 | 苔根 | 10.24 | 97.61 | 10.72 | 9.93 |
| 合并 | 溯痕 | 10.19 | 98.17 | 10.73 | 9.85 |
| 合并 | 苔根 | 10.18 | 98.23 | 10.65 | 9.84 |

两批先后互换，平均帧时间的差异方向相反。合并后仅相差 0.01 毫秒，未见稳定的帧率变化。两版 GPU 场景实例均值均为 4,184。

两版均保留 1,834 块石板、136 处支撑、40 组植被和三道浅渠。山门与两院的程序化植被从 915,378 增至 938,658 个三角面，增加约 2.54%。相机对准山门一侧的古柏根部，未单独测量移动树位、增添根系和更新材质各自的开销。该结果只适用于本次固定视角。

复测时更换标签前缀。`oldtaigen` 在同一机位载入溯痕，`taigen` 载入苔根。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=oldtaigen;; New*) mode=taigen;; esac
    bash Tools/benchmark.sh "Taigen$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Taigen${version}[1234].csv
done
```

## 1.62 青露 · 柏下长草近景

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。相机位于 (−29041, −1514, 3679) 厘米，朝向 (−28942, −1624, 3614)，水平视野 58°。以 1920 × 1080 窗口运行，关闭垂直同步、帧率上限、音频、输入和存档。两批独立启动，先后次序互换。每轮 520 帧，去掉前 120 帧。每个版本共 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 苔根 | 8.90 | 112.41 | 16.22 | 8.56 |
| 第一批 | 青露 | 8.99 | 111.24 | 16.62 | 8.64 |
| 第二批 | 苔根 | 8.85 | 112.95 | 16.19 | 8.50 |
| 第二批 | 青露 | 9.01 | 110.98 | 16.75 | 8.66 |
| 合并 | 苔根 | 8.87 | 112.68 | 16.22 | 8.53 |
| 合并 | 青露 | 9.00 | 111.11 | 16.71 | 8.65 |

两批中青露版的平均帧时间均略高，合并后增加 0.13 毫秒。GPU 场景实例均值保持在 4,184。按每秒 60 帧的单帧预算计算，苔根有 62 帧超出 16.67 毫秒（3.88%），青露有 83 帧超出（5.19%）。青露的 P95 略高于预算，后续优先检查草叶占满画面时的像素开销。

两版均保留 1,834 块石板、136 处支撑、40 组植被和三道浅渠。山门与两院的程序化植被从 938,658 增至 1,012,130 个三角面，增加约 7.83%。相机对准山门一侧的古柏根部，未单独测量曲面长叶、苔缘和地被材质各自的开销。该结果只适用于本次固定视角。

复测时更换标签前缀。`oldqinglu` 在同一机位载入苔根，`qinglu` 载入青露。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=oldqinglu;; New*) mode=qinglu;; esac
    bash Tools/benchmark.sh "Qinglu$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Qinglu${version}[1234].csv
done
```

## 1.63 栖叶 · 柏下落叶与草丛近景

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。相机位于 (−29041, −1514, 3679) 厘米，朝向 (−28942, −1624, 3614)，水平视野 58°。以 1920 × 1080 窗口运行，关闭垂直同步、帧率上限、音频、输入和存档。两批独立启动，先后次序互换。每轮 520 帧，去掉前 120 帧。每个版本共 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 青露 | 10.32 | 96.86 | 24.57 | 9.98 |
| 第一批 | 栖叶 | 10.02 | 99.82 | 10.34 | 9.70 |
| 第二批 | 青露 | 10.38 | 96.31 | 24.56 | 9.85 |
| 第二批 | 栖叶 | 10.64 | 93.97 | 25.31 | 10.20 |
| 合并 | 青露 | 10.35 | 96.59 | 24.57 | 9.92 |
| 合并 | 栖叶 | 10.33 | 96.81 | 24.76 | 9.95 |

合并后平均帧时间相差 0.02 毫秒。两批间差异方向相反，尚不能确认有稳定提升。GPU 场景实例均值均为 4,184。青露和栖叶在同一次测试中都出现了慢帧，栖叶的 P95 高于每秒 60 帧对应的 16.67 毫秒预算。

| 超过 16.67 毫秒的帧数 | 第一批（800 帧） | 第二批（800 帧） | 合计（1,600 帧） |
| --- | ---: | ---: | ---: |
| 青露 | 59 | 57 | 116（7.25%） |
| 栖叶 | 1 | 110 | 111（6.94%） |

栖叶的 111 个慢帧在同一行 CSV 中都记录到渲染线程耗时超过 16.67 毫秒，青露为 115 个。两版这些慢帧的游戏线程耗时都低于预算。CSV 无法区分渲染工作、提交等待或系统调度，GPU 与 CPU 记录也可能跨帧。后续可用 Unreal Insights 检查渲染线程的等待区间。跨轮次对照请使用本节同期采集的青露数据。

两版均保留 1,834 块石板、136 处支撑、40 组植被和三道浅渠。山门与两院的程序化植被从 1,012,130 增至 1,041,522 个三角面，增加约 2.90%。相机对准山门一侧的古柏根部，未单独测量石板落叶、土丘碎苔和枯叶材质各自的开销。该结果只适用于本次固定视角。

复测时更换标签前缀。`oldqiye` 在同一机位载入青露，`qiye` 载入栖叶。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=oldqiye;; New*) mode=qiye;; esac
    bash Tools/benchmark.sh "Qiye$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Qiye${version}[1234].csv
done
```

## 1.64 鉴波 · 水镜台纸偶与浅池

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。相机位于 (−20125, −244, 3710) 厘米，朝向 (−19785, 15, 3613)，水平视野 65°。以 1920 × 1080 窗口运行，关闭垂直同步、帧率上限、音频、输入和存档。两批独立启动，先后次序互换。每轮 520 帧，去掉前 120 帧。每个版本共 1,600 个有效样本。

| 批次 | 版本 | 帧时间 ms | 帧/秒 | P95 ms | GPU ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 第一批 | 栖叶 | 35.59 | 28.10 | 46.72 | 35.04 |
| 第一批 | 鉴波 | 39.91 | 25.06 | 45.58 | 39.25 |
| 第二批 | 栖叶 | 26.24 | 38.11 | 29.44 | 25.72 |
| 第二批 | 鉴波 | 32.25 | 31.01 | 42.18 | 31.72 |
| 合并 | 栖叶 | 30.91 | 32.35 | 45.32 | 30.38 |
| 合并 | 鉴波 | 36.08 | 27.72 | 44.08 | 35.48 |

按实际启动顺序记录每轮平均帧时间，单位为毫秒。

| 栖叶 1 | 鉴波 1 | 鉴波 2 | 栖叶 2 | 鉴波 3 | 栖叶 3 | 栖叶 4 | 鉴波 4 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 42.62 | 41.38 | 38.44 | 28.57 | 25.87 | 26.13 | 26.35 | 38.62 |

鉴波在两批合计的平均帧时间高出 5.17 毫秒，GPU 时间高出 5.10 毫秒。两版均有 1,597 帧超过 16.67 毫秒。每版各轮波动超过 15 毫秒，单独比较第一轮或第三轮时差异方向相反。当前按性能回退跟踪，尚未隔离材质本身的开销。鉴波第一轮第 493 帧的实例计数为零，其余帧均为 4,184，统计保留了该帧。建议在同一进程锁定机位切换材质，以 GPU 分项计时复核，并补测第三人称移动视角。

两版使用同一块浅池网格，保留 136 处通行支撑、40 组植被、九座镶边池和三道浅渠。栖叶使用基础泉水材质，鉴波使用烘焙环境反射和局部起伏的浅水材质，没有添加实时场景采集组件。此处测试固定在纸偶金环前，玩家不涉水，未测移动、教学回响及其他区域的负载。

复测请更换标签前缀。`oldjianbo` 在同一机位载入栖叶，`jianbo` 载入鉴波。

```sh
for run in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    case "$run" in Old*) mode=oldjianbo;; New*) mode=jianbo;; esac
    bash Tools/benchmark.sh "Jianbo$run" "$mode"
done
for version in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Jianbo${version}[1234].csv
done
```

## 1.65 敛景 · 水镜台的水面与植被投影

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal，1920 × 1080 窗口，关闭垂直同步和帧率上限，启用 GPU 分项。沿用鉴波近景相机与光照。上轮跨进程整场帧耗差 5.17 毫秒，这次分别控制浅水材质和植被投影，每次只改一项。

每次启动 UE 采集 928 帧。先预热两种状态共 120 帧，后续按 ABBA、BAAB 排列八段，每段 100 帧，取段内第 25 至 96 帧。每侧共 288 帧。逐段检查水面实际材质、投影开关与 CSV 标记，再按段内帧号检查相机位置和方向。平均帧耗、P95、GPU 总时间与绘制阴影图的 GPU 时间均以毫秒计。P95 取排序后向上取整的第 95 百分位，帧率按平均帧耗折算。

### 只替换水面

同一块水镜台前浅池、同一近景、完整投影，A 使用 `M_Spring`，B 使用鉴波动态材质实例。两侧均保留动态实例更新，角色未进入浅水。

| 采集 | 平均帧耗 A → B | P95 A → B | GPU A → B |
| --- | ---: | ---: | ---: |
| Baseline | 40.09 → 40.76 | 51.83 → 59.88 | 39.53 → 39.76 |
| Water | 23.70 → 23.41 | 25.81 → 25.47 | 23.30 → 22.98 |

两次同进程差值为 +0.68 和 −0.30 毫秒，方向不同。第一轮长帧仍值得跟踪，现有结果无法将上轮跨进程的全部差距归因于水面材质。保留台柱倒影、水下石板和贴岸波纹。

### 只切换植被投影

始终使用鉴波材质，A 允许 40 组植被投影，B 按相机与树影范围选择投影组。固定近景从 40 组降为 20 组。移动段使用第三人称弹簧臂，沿水镜台前石路反复走同一条直线，每帧移动 8 厘米，一段从头到尾 7.92 米，取样部分首尾相距 5.68 米。脚本控制角色位置，隐藏 HUD，不涉及真实输入和存档。

| 采集 | 平均帧耗 A → B | 帧率 A → B | P95 A → B | GPU A → B | 阴影图 A → B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Focus 近景 | 28.63 → 26.75 | 34.93 → 37.38 | 31.38 → 29.85 | 28.13 → 26.26 | 8.22 → 7.23 |
| Walk 移动 | 29.99 → 28.45 | 33.34 → 35.15 | 34.13 → 31.21 | 28.48 → 27.36 | 8.49 → 7.79 |
| Fixed2 修正后近景 | 27.21 → 26.92 | 36.76 → 37.15 | 29.10 → 29.42 | 26.82 → 26.51 | 8.95 → 8.44 |
| Track2 修正后移动 | 32.42 → 31.95 | 30.84 → 31.30 | 35.38 → 35.24 | 31.96 → 31.50 | 9.35 → 8.67 |

Focus 和 Walk 是首轮测量。修复尾声恢复旅程首帧的相机位置后，在最终模块复测 Fixed2 和 Track2。两轮的阴影图耗时均降低。最终版近景平均节省 0.29 毫秒，移动段节省约 0.48 毫秒。近景 P95 增加 0.32 毫秒，移动段 P95 仍高于 33.33 毫秒。两处都没有达到稳定 60 帧，短距离移动也无法代表整个关卡的帧率。

部分帧的 GPU 分项计时为零。分项比较从八段中同时排除对应帧号，保证两侧取样位置一致。Focus、Walk、Fixed2、Track2 的阴影图每侧分别保留 288、280、280、284 帧。整帧和 GPU 总时间统计保留每侧全部 288 帧。

三次复拍的 40 组植被几何校验值和 12 个机位一致。以任意 RGB 通道相差超过 8 级统计，最终版与完整投影相比，差异比例较高的画面是走近戏台 0.372%、檐下 0.328% 和纸偶脚下 0.253%。南北院均为零。远墙附近的部分树影会变浅。串行与并行复拍本身也有最高约 0.090% 的差异，静帧差异比例无法证明移动时完全没有阴影跳变。

### 复测

每次使用尚未占用的标签。脚本串行运行，原始日志和 CSV 保存在 `Saved/Lianjing`。三个模式的 A、B 均在各自同一进程内交替运行，避免用不同启动之间的绝对帧耗判断改动效果。

```bash
bash Tools/water_pair.sh PondA water
bash Tools/water_pair.sh CloseA shadows
bash Tools/water_pair.sh MoveA track
python3 -B Tools/water_pair.py Saved/Lianjing/{PondA,CloseA,MoveA}.csv
python3 -B -m unittest Prep.UE59.test_water_pair Prep.UE59.test_frame_report
```

## 1.66 疏影 · 南院池边柏树近景

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。固定在「柏叶近看」机位 (−15322, −4976, 3788) 厘米，朝向 (−15058, −4740, 3810)，水平视野 43°。精细模式，1920 × 1080 窗口，关闭垂直同步与帧率上限。关闭 HUD、输入与存档。新旧版本均使用敛景的投影策略和鉴波的水面。

每次独立启动采集 520 帧，去掉开头 120 帧后每次保留 400 帧。先按旧、新、新、旧顺序运行，再按新、旧、旧、新顺序复测。两版各 1,600 帧，跨八次采集检查相机位置和方向。P95 取帧耗从低到高排列后的第 95 百分位，时间均以毫秒计。

| 批次 | 版本 | 平均帧耗 | 平均帧率 | P95 | GPU 时间 |
| --- | --- | ---: | ---: | ---: | ---: |
| 正序 | 敛景 | 23.44 | 42.66 | 49.01 | 23.03 |
| 正序 | 疏影 | 17.69 | 56.54 | 20.36 | 17.32 |
| 倒序 | 敛景 | 17.48 | 57.22 | 18.96 | 17.09 |
| 倒序 | 疏影 | 17.66 | 56.63 | 19.24 | 17.27 |
| 合并 | 敛景 | 20.46 | 48.88 | 25.33 | 20.06 |
| 合并 | 疏影 | 17.67 | 56.58 | 19.98 | 17.30 |

| 敛景 1 | 疏影 1 | 疏影 2 | 敛景 2 | 疏影 3 | 敛景 3 | 敛景 4 | 疏影 4 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 21.83 | 16.66 | 18.72 | 25.05 | 18.13 | 17.50 | 17.45 | 17.18 |

八次采集均有 13 组植被投影，平均场景实例数均为 4,184。敛景第 2 次的 P95 为 62.60 毫秒，合并统计保留了这次卡顿。倒序复测的疏影平均帧耗反而多 0.18 毫秒。两批差值方向不同，不能认为增加曲面后帧率有所提高。此次优先改善柏树近景轮廓，新增三角面约占步道植被原总数的 3.74%。当前采样仅覆盖近景固定镜头，未证明整条路线能稳定达到 60 帧。

### 复测方法

每次选用新的标签前缀，避免覆盖既有采样。以下命令在工程根目录用 Bash 运行。

```bash
set -e
for label in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    mode=shuying
    if [[ $label == Old* ]]; then mode=oldshuying; fi
    bash Tools/benchmark.sh "Pine$label" "$mode"
done
python3 -B Tools/frame_report.py --fixed-view Saved/Refine/Pine{Old,New}{1..4}.csv
python3 -B Tools/frame_report.py --pool --fixed-view Saved/Refine/PineOld{1..4}.csv
python3 -B Tools/frame_report.py --pool --fixed-view Saved/Refine/PineNew{1..4}.csv
```

## 1.67 翠羽 · 柏叶侧面与斜生短梢

2026 年 12 月 15 日，Apple M4、24 GB、UE 5.9.0 Mac Development、Metal。沿用「柏叶近看」机位 (−15322, −4976, 3788) 厘米，朝向 (−15058, −4740, 3810)，水平视野 43°。精细模式，1920 × 1080 窗口，关闭垂直同步、帧率上限和 HUD，关闭输入与存档。两版的镜头、光照、树皮、叶材质及水面相同。旧版使用疏影的两排叶片，新版使用翠羽的三排弯曲叶片和斜生短梢。

八次独立启动，按旧、新、新、旧和新、旧、旧、新的顺序采集。每次 520 帧，先排除开头的 120 帧，每版共 1,600 个有效样本。时间单位为毫秒。各批 P95 和合并 P95 均从对应的原始帧耗计算。

| 批次 | 版本 | 平均帧耗 | 平均帧率 | P95 | GPU 时间 |
| --- | --- | ---: | ---: | ---: | ---: |
| 正序 | 疏影 | 22.38 | 44.69 | 25.33 | 22.00 |
| 正序 | 翠羽 | 23.06 | 43.36 | 26.05 | 22.68 |
| 倒序 | 疏影 | 22.89 | 43.69 | 25.82 | 22.52 |
| 倒序 | 翠羽 | 23.59 | 42.38 | 27.34 | 23.20 |
| 合并 | 疏影 | 22.63 | 44.18 | 25.57 | 22.26 |
| 合并 | 翠羽 | 23.33 | 42.87 | 26.67 | 22.94 |

| 疏影 1 | 翠羽 1 | 翠羽 2 | 疏影 2 | 翠羽 3 | 疏影 3 | 疏影 4 | 翠羽 4 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 22.86 | 23.06 | 23.06 | 21.89 | 22.12 | 22.78 | 22.99 | 25.07 |

两批均显示新叶簇增加了帧耗。合并平均增加约 0.70 毫秒，GPU 时间增加约 0.68 毫秒，P95 增加 1.10 毫秒。八次的投影组数均为 13。翠羽第 4 次采集的第 121 帧场景实例计数为零，其余采样帧均为 4,184，表内统计保留该帧。以上是开发版固定近景结果，不能据此推算完整路线的帧率。

步道植被多出 72,800 个三角面，约增加 6.74%。下一步优先评估远处叶簇简化的收益，切换时要检查树冠轮廓、透光和影子有无突然变化。保留 `-JinCiOldCuiyu` 作为旧版对照开关。

### 复测方法

每次选用新的标签前缀，避免覆盖既有采样。以下命令在工程根目录用 Bash 运行。

```bash
set -e
for label in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    mode=cuiyu
    if [[ $label == Old* ]]; then mode=oldcuiyu; fi
    bash Tools/benchmark.sh "Foliage$label" "$mode"
done
python3 -B Tools/frame_report.py --fixed-view Saved/Refine/Foliage{Old,New}{1..4}.csv
python3 -B Tools/frame_report.py --pool --fixed-view Saved/Refine/FoliageOld{1..4}.csv
python3 -B Tools/frame_report.py --pool --fixed-view Saved/Refine/FoliageNew{1..4}.csv
```

## 1.68 远翠 · 水镜台前的叶冠精度

UE 5.9 精细版，1920 × 1080，关闭垂直同步和帧率上限。固定机位对准水镜台前的纸偶，移动机位沿玩家前进方向每帧走 8 厘米。两边都使用鉴波水面和敛景投影规则，均已载入两套叶冠网格。对照组显示近景层，实验组按距离选择。两处实测都切换 8 组叶冠，所选网格少 53,760 个三角面。普通与潜行路线记录到的范围为 26,880 至 58,240。这个数字包含视锥外和可能被剔除的部分，不能直接换算成 GPU 实际绘制量。

每个进程预热 120 帧，随后按 ABBA、BAAB 顺序采集八段，每段 100 帧，取第 24 至 95 帧。逐帧核对相机、材质和切换日志。每次每种模式保留 288 帧，两个进程合计每种模式 576 帧。P95 从合并样本取第 548 个升序帧时。GPU 分项若缺计时，八段一起去掉相应帧，全帧统计保留。以下时间均为毫秒。

| 机位 | 叶冠显示 | 平均帧时 | P95 | GPU | 阴影深度 | 基础着色 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 纸偶前固定 | 全近景 | 31.774 | 35.445 | 31.282 | 9.578 | 6.419 |
| 纸偶前固定 | 按视距 | 31.293 | 34.540 | 30.788 | 9.298 | 6.271 |
| 沿中轴行走 | 全近景 | 37.465 | 41.091 | 36.718 | 10.020 | 9.267 |
| 沿中轴行走 | 按视距 | 37.039 | 40.976 | 36.383 | 9.867 | 9.273 |

固定镜头两次平均帧耗分别减少 0.892 和 0.071 毫秒，波动较大。行走两次分别减少 0.390 和 0.461 毫秒，合并后帧耗减少约 1.1%，折合从 26.69 到 27.00 帧每秒。移动机位的基础着色耗时几乎没变，阴影深度仍接近 10 毫秒。水镜台前距离流畅目标还有明显差距。后续需要在保留近树接触阴影和台柱轮廓的条件下定位投影开销。

9 组额外顶点和索引数组共分配 23,137,884 字节，约 22.1 MiB。这个数只覆盖 CPU 端数组，未计渲染代理和显存。两种模式的资源常驻量相同，本次对照只用于判断稳态绘制成本。启动成本、跨切换线瞬间的帧时和其他区域的表现需要单独测试。

复测使用新的文件名，采样数据在 `Saved/Yuancui`。同一时刻只启动一个 UE 进程。

```bash
set -e
bash Tools/water_pair.sh Focus canopy
bash Tools/water_pair.sh Walk walk
bash Tools/water_pair.sh Walk2 walk
bash Tools/water_pair.sh Focus2 canopy
python3 -B Tools/water_pair.py Saved/Yuancui/{Focus,Walk,Walk2,Focus2}.csv
```

## 1.69 柏骨 · 池边树皮与枝领

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal。固定在「柏叶近看」机位 (−15322, −4976, 3788) 厘米，朝向 (−15058, −4740, 3810)，水平视野 43°。窗口 1920 × 1080，垂直同步关闭，帧率不限。两版均开启远翠和敛景，核对本机位 9 组叶冠有 3 组使用远景网格。开发版加 `-JinCiOldBaigu` 同时切回旧网格和旧材质。结果包含几何与材质的共同影响。

八次独立启动按旧、新、新、旧和新、旧、旧、新分成两批。每次采集 520 帧，去掉最初 120 帧。合并每版 1,600 帧后重新计算 P95 和帧率。时间单位为毫秒。

| 批次 | 版本 | 平均帧时 | 平均帧率 | P95 | GPU 时间 |
| --- | --- | ---: | ---: | ---: | ---: |
| 正序 | 远翠 | 24.75 | 40.41 | 27.74 | 24.35 |
| 正序 | 柏骨 | 24.39 | 41.00 | 27.19 | 23.98 |
| 倒序 | 远翠 | 24.46 | 40.88 | 27.08 | 24.05 |
| 倒序 | 柏骨 | 24.28 | 41.19 | 26.84 | 23.88 |
| 合并 | 远翠 | 24.61 | 40.64 | 27.43 | 24.20 |
| 合并 | 柏骨 | 24.34 | 41.09 | 27.08 | 23.93 |

本机位平均帧时降低 0.27 毫秒，P95 降低 0.35 毫秒。柏骨各次均值介于 23.97 至 24.59 毫秒，差异大于两版合并均值之差。没有测到明显退化，尚不足以判断稳定提速。

该视角集中在南院近树，不能据此推算水镜台行走帧率。小柏几何额外增加的 20,280 个三角面中，10,816 个来自主干，9,464 个来自粗枝。材质继续使用原有两张贴图。视频逐帧采集的 30 帧每秒是播放速率。

在短片第二个固定镜头中，从原始 1280 × 800 图像取两个树皮区域。左上角坐标分别为 (642, 626)、(796, 290)，大小为 32 × 30 和 33 × 12 像素。用 sharp 读取灰度值，计算 90 帧内相邻两帧的逐像素绝对差均值。两处分别为 0.539 和 0.509，满量程为 255。此项检查用于发现静止视角下的明显亮度跳变，无法排除运动时的细节闪烁。

复测时为每个进程选择未用过的文件名。

```bash
set -e
for label in Old1 New1 New2 Old2 New3 Old3 Old4 New4; do
    mode=baigu
    if [[ $label == Old* ]]; then mode=oldbaigu; fi
    bash Tools/benchmark.sh "Bark$label" "$mode"
done
python3 -B Tools/frame_report.py --fixed-view Saved/Refine/Bark{Old,New}{1..4}.csv
python3 -B Tools/frame_report.py --pool --fixed-view Saved/Refine/BarkOld{1..4}.csv
python3 -B Tools/frame_report.py --pool --fixed-view Saved/Refine/BarkNew{1..4}.csv
```

## 1.70 映伶 · 纸偶反射的水面开销

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal。使用水镜台纸偶近景和沿中轴行走的两条对照，分辨率 1920 × 1080，垂直同步和帧率上限关闭。固定镜头对准金环前的水面，移动镜头每帧沿中轴前进 8 厘米。两组均保留柏骨枝干、远翠叶冠切换、敛景投影和相同的趟水波纹。

同进程中交替绑定鉴波与映伶两种材质，逐段核对材质和相机。每次预热 120 帧，再按 ABBA、BAAB 顺序采集八段，每段 100 帧，保留第 24 至 95 帧。每个镜头重复两次，每种材质合计 576 帧。P95 按合并后的原始帧耗计算。若某个 GPU 分项缺少时间戳，同一相位的八段一起排除，全帧时间保留。

| 镜头 | 水面材质 | 平均帧时 | P95 | GPU | 基础着色 |
| --- | --- | ---: | ---: | ---: | ---: |
| 纸偶前固定 | 鉴波 | 31.819 | 34.705 | 31.262 | 6.341 |
| 纸偶前固定 | 映伶 | 31.510 | 34.307 | 30.974 | 6.304 |
| 沿中轴行走 | 鉴波 | 36.904 | 40.087 | 36.195 | 9.513 |
| 沿中轴行走 | 映伶 | 36.859 | 39.937 | 36.174 | 9.491 |

固定机位两次平均帧时分别减少 0.524 和 0.093 毫秒。行走两次分别减少 0.010 和 0.079 毫秒，合并约为每秒 27.13 帧。两轮行走的阴影深度耗时均接近 10 毫秒。新增反射没有测到明显的稳态帧耗回退，差异也不足以说明带来了稳定提速。

本表时间单位为毫秒。两个模式都加载两种材质，并持续更新纸偶变换。结果主要比较切换水面着色的影响，没有单独测出材质参数更新和纹理常驻的成本。新视图来自两张 512 × 512 纹理，运行时没有新增场景捕捉相机。

复测时使用未占用的采集名。

```bash
set -e
bash Tools/water_pair.sh Focus paper
bash Tools/water_pair.sh Walk crossing
bash Tools/water_pair.sh Walk2 crossing
bash Tools/water_pair.sh Focus2 paper
python3 -B Tools/water_pair.py Saved/Yingling/{Focus,Walk,Walk2,Focus2}.csv
```

## 1.71 檐影 · 步道屋顶的动态投影

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080，关闭垂直同步与帧率上限。固定机位看水镜台纸偶脚下，移动机位每帧沿中轴向前 8 厘米。对照两侧均保留映伶水面、纸偶动画、树冠远近切换和植被投影筛选。日光投影距离为 146 米。九件可见屋面保持不变。

每次在同一进程中只切换两组屋顶的投影来源。前 120 帧不计，随后以 ABBA、BAAB 顺序各跑四段，每段 100 帧，保留第 24 至 95 帧（从 0 计）。相同位置的镜头姿态逐帧核对。两轮分别按固定、移动和移动、固定的顺序采集。下表单位为毫秒，每个机位每种模式合并 576 个帧时样本。若 Metal 缺少单项时间戳，单项统计在该轮八段中同步剔除对应帧，完整帧时仍保留。

| 镜头 | 投影源 | 平均帧时 | 帧时 P95 | GPU | 阴影深度 | 基础绘制 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 纸偶前固定 | 原屋顶 | 22.361 | 23.611 | 21.849 | 7.276 | 5.248 |
| 纸偶前固定 | 简化投影 | 19.272 | 20.201 | 18.902 | 4.464 | 5.209 |
| 沿中轴行走 | 原屋顶 | 25.777 | 26.879 | 25.416 | 7.425 | 7.390 |
| 沿中轴行走 | 简化投影 | 22.814 | 24.145 | 22.417 | 4.301 | 7.437 |

固定近景两次分别节省 2.780 和 3.399 毫秒，合并后平均帧时下降 13.8%，约从每秒 44.7 帧升至 51.9 帧。行走两次分别节省 2.753 和 3.172 毫秒，合并后平均帧时下降 11.5%，约从每秒 38.8 帧升至 43.8 帧。行走时阴影深度阶段耗时下降 42.1%，基础绘制耗时相差不到 0.05 毫秒。固定近景两个模式各保留 564 个分项样本，行走各保留 576 个。

按八件上层和一件下檐的 LOD0 统计，用于投影的三角面合计从 1,428,080 降到 175,728，减少 87.7%。这是剔除前的网格面数，实际绘制受视野和级联影响。新增两件资产合计约 0.99 MB。两种网格在对照进程中均常驻，没有测量首次载入或新增显存占用。两次运行间系统负载可能变化，只比较同次采集内的投影切换。结果限于这两个机位和本机开发版，不能外推到整张地图。

[网格来源、边缘误差和 17 组画面对照](Detail.md) · 复测时请为各轮选择尚未使用的采集名。

```bash
set -e
bash Tools/water_pair.sh Focus roof
bash Tools/water_pair.sh Walk avenue
bash Tools/water_pair.sh Walk2 avenue
bash Tools/water_pair.sh Focus2 roof
python3 -B Tools/water_pair.py Saved/Yanying/{Focus,Walk,Walk2,Focus2}.csv
```

## 1.72 雨垣 · 南院长墙与浅池

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal。实机窗口 1920 × 1080，关闭垂直同步和帧率上限。固定在南院 (−15420, −5870, 3802) 厘米，朝向 (−12500, −7300, 3660)，水平视野 68°。两版保留相同的步道支撑、庭院植被、檐影、南院水面和日光。旧版使用 `-JinCiOldYuyuan`。新版增加双坡瓦顶、墙脚与墩座，并替换院墙材质。

按旧、新、新、旧的顺序独立启动四次。每次 520 帧，去掉前 120 帧预热。帧耗和 GPU 时间单位均为毫秒，合并每个版本 800 帧后重新计算帧率与 P95。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 檐影 1.71 | 10.34 | 96.69 | 10.80 | 10.02 |
| 雨垣 1.72 | 10.80 | 92.57 | 11.18 | 10.47 |

前后两次旧版平均帧时为 10.19 和 10.49 毫秒，两次新版为 10.79 和 10.82 毫秒。合并后平均帧时增加约 0.46 毫秒，GPU 时间增加约 0.45 毫秒。两边均有 6 批远景叶冠，40 批植被中有 12 批投影。记录的 GPU 场景实例数从 4,193 增至 4,893，包含新增 344 个瓦顶模块和底座、墩柱等构件净增量。计数不代表逐帧可见的实例数量。

该数据只涵盖南院固定镜头的稳态开销。按不同进程分组，受运行时负载波动影响，未分离材质、网格与阴影的各自开销。尚未测量 82 米剔除距离附近的连续移动画面和发行包表现。

[建模与同机位对照](Detail.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh YuyuanOld1 oldyuyuan
bash Tools/benchmark.sh YuyuanNew1 yuyuan
bash Tools/benchmark.sh YuyuanNew2 yuyuan
bash Tools/benchmark.sh YuyuanOld2 oldyuyuan
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YuyuanOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YuyuanNew{1,2}.csv
```

## 1.73 溪砾 · 九座浅池的水面与岸石

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080，关闭垂直同步与帧率上限。南院固定机位 (−15420, −5870, 3802) 厘米，看向 (−12500, −7300, 3660)，水平视野 68°，对应「南院三池」实拍。新旧版均使用雨垣院墙、檐影投影、远翠叶冠和相同的日光。对照版加 `-JinCiOldXili`。本次对比同时包含水面着色、岸石分块与材质变化。

四次独立启动，顺序为旧、新、新、旧。每轮采集 520 帧，去掉预热的前 120 帧。按版本合并 800 帧计算均值、帧率和 P95，时间单位为毫秒。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 雨垣 1.72 | 12.18 | 82.11 | 13.64 | 11.55 |
| 溪砾 1.73 | 11.42 | 87.56 | 12.10 | 11.03 |

两次旧版平均帧时分别为 12.34 和 12.02 毫秒，新版为 11.57 和 11.27 毫秒。两版均使用 6 批远景叶冠，40 批植被中有 12 批投影。新版增加了九段程序网格，共 39,984 个三角面，省去 18 根连续绿条，加入一张 1024 × 1024 的池底数据纹理。

本次合并数据中，新版平均帧时低 0.76 毫秒。相同的雨垣版在上一轮独立采集中平均帧时为 10.80 毫秒，跨批次的波动大于本轮差值。当前只能确认在南院游玩视角未测到明显的帧耗回退。该采集未测量近距离俯看整屏卵石时的峰值开销，也未单独测量首次生成岸石的成本。

[建模与同机位对照](Surfaces.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh XiliOld1 oldxili
bash Tools/benchmark.sh XiliNew1 xili
bash Tools/benchmark.sh XiliNew2 xili
bash Tools/benchmark.sh XiliOld2 oldxili
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/XiliOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/XiliNew{1,2}.csv
```

## 1.74 蒲影 · 浅池水草与穗头

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080，关闭垂直同步与帧率上限。沿用溪砾版南院三池机位 (−15420, −5870, 3802) 厘米，看向 (−12500, −7300, 3660)，水平视野 68°。对照版加 `-JinCiOldPuying`。两版均保留溪砾的水面、岸石和池底，6 批远景叶冠、12 批植被投影与 4,884 个 GPU 场景实例。步道植被仍为 40 批，新版增加 186,180 个三角面。

四次独立启动，依次为旧、新、新、旧。每次采集 520 帧，去掉前 120 帧后每版合并 800 帧。时间单位为毫秒。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 溪砾 1.73 | 11.08 | 90.23 | 11.73 | 10.67 |
| 蒲影 1.74 | 11.36 | 88.03 | 12.08 | 10.98 |

旧版两轮平均帧时为 10.87 和 11.30 毫秒，新版为 11.20 和 11.52 毫秒。新版合并平均帧时增加 0.28 毫秒，P95 增加 0.35 毫秒。两轮之间的平均帧时波动分别为 0.43 和 0.32 毫秒。此组数据只覆盖南院固定游玩视角，未测贴近叶丛时的峰值。步道首次生成耗时旧版为 57.75 和 44.85 毫秒，新版为 58.48 和 46.45 毫秒，未计入稳定帧时。

[建模与同机位对照](GardenLife.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh PuyingOld1 oldpuying
bash Tools/benchmark.sh PuyingNew1 puying
bash Tools/benchmark.sh PuyingNew2 puying
bash Tools/benchmark.sh PuyingOld2 oldpuying
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/PuyingOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/PuyingNew{1,2}.csv
```

## 1.75 岚岫 · 悬瓮山方向与云层

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080，关闭垂直同步与帧率上限。南院三池机位 (−15420, −5870, 3802) 厘米，看向 (−12500, −7300, 3660)，水平视野 68°。对照版加 `-JinCiOldLanxiu`。新旧两版均启用 6 批远景叶冠、12 批植被投影，步道植被保持 40 批。新增山体和云层各一个组件，不参与碰撞和阴影。

按旧、新、新、旧分别启动游戏。每轮采集 520 帧，去掉前 120 帧预热后按版本合并 800 帧。时间单位为毫秒。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 蒲影 1.74 | 11.25 | 88.86 | 11.97 | 10.90 |
| 岚岫 1.75 | 11.62 | 86.04 | 12.12 | 11.18 |

旧版两轮平均帧时为 11.05 和 11.46 毫秒，新版为 11.47 和 11.77 毫秒。合并后新版平均帧时增加 0.37 毫秒，P95 增加 0.15 毫秒。旧版两轮间的波动为 0.41 毫秒，仅凭本组数据难以分离各项开销。该机位以庭院和池岸为主，尚未测试仰视整屏云层的峰值。

新版 800 帧的 GPU 场景实例数均为 4,886。旧版 799 帧为 4,884，第一轮第 291 帧的实例计数为 0，帧时为 9.74 毫秒，GPU 时间为 10.76 毫秒。合并统计保留了这帧。

[建模与同机位对照](Detail.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh LanxiuOld1 oldlanxiu
bash Tools/benchmark.sh LanxiuNew1 lanxiu
bash Tools/benchmark.sh LanxiuNew2 lanxiu
bash Tools/benchmark.sh LanxiuOld2 oldlanxiu
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LanxiuOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LanxiuNew{1,2}.csv
```

## 1.76 云波 · 山脊、云场和院墙倒影

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080，关闭垂直同步与帧率上限。南院三池机位 (−15420, −5870, 3802) 厘米，看向 (−12500, −7300, 3660)，水平视野 68°。对照版加 `-JinCiOldYunbo`。两版使用相同的岚岫天空、山体、蒲影水草和溪砾岸石。新版九池共享一张 1281 × 3 的半精度 RGBA 数据纹理，像素数据共 30,744 字节，不含驱动对齐或资源管理开销。没有新增场景捕获相机。

按旧、新、新、旧分别启动游戏。每轮采集 520 帧，去掉前 120 帧预热后按版本合并 800 帧。时间单位为毫秒。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 岚岫 1.75 | 13.11 | 76.27 | 14.19 | 12.50 |
| 云波 1.76 | 12.93 | 77.33 | 13.95 | 12.33 |

旧版两轮平均帧时为 13.12 和 13.10 毫秒，新版为 13.10 和 12.76 毫秒。合并差值 0.18 毫秒小于新版两轮间的波动 0.34 毫秒。在该固定机位没有测到明显回退，数据不足以证明新版更快。上一轮独立测试中岚岫版平均帧时为 11.62 毫秒，跨轮波动较大。此处没有测量贴近水面或几乎整屏为水时的峰值。

旧版第一轮第 246 帧的 GPU 场景实例计数为 0，帧时 12.40 毫秒，GPU 时间 12.50 毫秒。合并时保留该帧。其余 1,599 帧的场景实例计数均为 4,886。

[建模与同机位对照](Surfaces.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh YunboOld1 oldyunbo
bash Tools/benchmark.sh YunboNew1 yunbo
bash Tools/benchmark.sh YunboNew2 yunbo
bash Tools/benchmark.sh YunboOld2 oldyunbo
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YunboOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YunboNew{1,2}.csv
```

## 1.77 檐波 · 柱列、梁底和屋檐倒影

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080。沿用云波版南院三池固定机位，关闭垂直同步和帧率上限。旧版加 `-JinCiOldYanbo`，新版使用默认材质。两版复用同一份山脊轮廓数据，区别在于新版水面增加了门楼、侧门和北亭的解析投影。

按旧、新、新、旧的顺序独立启动游戏。每次采集 520 帧，移除开头 120 帧后，每个版本合并 800 帧。帧时与 GPU 时间单位为毫秒。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 云波 1.76 | 13.94 | 71.74 | 15.36 | 13.32 |
| 檐波 1.77 | 14.03 | 71.26 | 15.51 | 13.43 |

旧版两轮平均帧时为 14.07 和 13.81 毫秒，新版为 14.17 和 13.90 毫秒。新版平均多 0.09 毫秒，小于同版本两次采集的差值。南院三池机位看不出显著回退，贴水看屋檐或水面占据整屏时的峰值仍需另测。

旧版第一轮第 222 帧的 GPU 场景实例计数为 0，帧时 12.13 毫秒，GPU 时间 11.29 毫秒。保留该帧，其余 1,599 帧均为 4,886 个实例。

[建模与同机位对照](Surfaces.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh YanboOld1 oldyanbo
bash Tools/benchmark.sh YanboNew1 yanbo
bash Tools/benchmark.sh YanboNew2 yanbo
bash Tools/benchmark.sh YanboOld2 oldyanbo
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YanboOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/YanboNew{1,2}.csv
```

## 1.78 秋枝 · 北院树下的帧时

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080。关闭垂直同步、帧率上限与输入。用 `-JinCiQiuzhiBench` 从 (−15759, 5510, 3841) 厘米看向 (−15058, 4740, 4047)，水平视野 60°。与离线页「北院金叶」同机位，树冠占据画面上半部。旧版另加 `-JinCiOldQiuzhi`，两版都启用檐波水面。

按旧、新、新、旧的顺序独立启动游戏。每轮采集 520 帧，去掉前 120 帧预热。每版合并 800 帧。帧时和 GPU 时间单位为毫秒。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 檐波 1.77 | 19.98 | 50.05 | 21.59 | 19.38 |
| 秋枝 1.78 | 19.78 | 50.55 | 21.49 | 19.19 |

旧版两轮平均帧时为 19.92 和 20.04 毫秒，新版为 19.72 和 19.84 毫秒。四轮采集保留的 1,600 帧中，GPU 场景实例计数均为 4,886。两版在该视角都切换了六组远景叶簇，旧版少绘制 31,360 个三角面，新版少绘制 48,160 个。对照页复拍时远景顶点与索引缓冲的已分配容量从 23,137,884 字节降至 20,428,800 字节。该值只覆盖远景缓冲，不包含近景和驱动占用。

此机位没有测到明显回退。树冠轮廓和遮罩覆盖面积同时改变，样本无法单独说明每项调整的成本。平均帧时仍高于 60 帧每秒对应的 16.67 毫秒，GPU 时间接近总帧时。后续可重点检查叶簇重叠和阴影开销。上一版测试位于南院，无法直接与此处的树下机位比较。

[建模与同机位对照](GardenLife.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh QiuzhiOld1 oldqiuzhi
bash Tools/benchmark.sh QiuzhiNew1 qiuzhi
bash Tools/benchmark.sh QiuzhiNew2 qiuzhi
bash Tools/benchmark.sh QiuzhiOld2 oldqiuzhi
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QiuzhiOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QiuzhiNew{1,2}.csv
```

## 1.79 秋影 · 北池贴水近景

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080。关闭垂直同步、帧率上限与输入。用 `-JinCiQiuyingBench` 从 (−12390, 4290, 3777) 厘米看向 (−15058, 4740, 3150)，水平视野 47°。与「水中枝杈」同机位，倒影覆盖画面中央，右侧能见部分青柏倒影。旧版另加 `-JinCiOldQiuying`。两版都使用秋枝树冠和檐波的建筑投影。

按旧、新、新、旧的顺序分别启动游戏。每轮采集 520 帧，去掉前 120 帧预热后每版合并 800 帧。帧时和 GPU 时间单位为毫秒。

| 版本 | 平均帧时 | 平均帧率 | 帧时 P95 | GPU 时间 |
| --- | ---: | ---: | ---: | ---: |
| 秋枝 1.78 | 14.41 | 69.38 | 15.94 | 13.83 |
| 秋影 1.79 | 14.30 | 69.92 | 15.70 | 13.72 |

旧版两轮平均帧时为 14.52 和 14.31 毫秒，新版为 14.27 和 14.33 毫秒。合并后平均差值 0.11 毫秒，小于旧版两轮的差值 0.21 毫秒。在这个贴近水面的固定机位没有测到明显回退。树影覆盖率随池岸、视角与波纹而变，结果不能推及全部水域或移动中的峰值。

旧版第二轮第 225 帧的 GPU 场景实例计数为 0，帧时 13.95 毫秒，GPU 时间 14.06 毫秒。保留该帧。其余 1,599 帧的场景实例计数均为 4,886。新增纹理和材质资源包在磁盘上合计 2,829,633 字节，显存占用需另测。没有新增实时反射捕获相机。

[建模与同机位对照](Surfaces.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh QiuyingOld1 oldqiuying
bash Tools/benchmark.sh QiuyingNew1 qiuying
bash Tools/benchmark.sh QiuyingNew2 qiuying
bash Tools/benchmark.sh QiuyingOld2 oldqiuying
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QiuyingOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/QiuyingNew{1,2}.csv
```

## 1.80 量泉 · 南院双杯

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080。机位位于 (−16105, −5510, 4030) 厘米，朝向 (−16100, −5934, 3785)，水平视野 51°。关闭输入、存档、HUD、垂直同步与帧率上限。静态版和连续引水版使用同一庭院、植被及阴影设置。新版每轮演示结束后自动开始下一轮，在同一机位测量填充、流动及停流过程。采集时不输出截图。

每轮采集 520 帧，预热 120 帧。依次测量旧版、新版、新版、旧版，每种状态合并 800 帧。

| 场景 | 平均帧时（毫秒） | 平均 FPS | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.79 静态铜杯 | 11.67 | 85.68 | 13.26 | 11.05 | 1.24 |
| 1.80 连续引水 | 11.74 | 85.19 | 13.31 | 11.10 | 1.50 |

游戏线程均值增加 0.26 毫秒。旧版两轮的平均帧时分别为 11.73、11.61 毫秒，新版为 11.78、11.70 毫秒。两组合并帧时差 0.07 毫秒，小于旧版两轮的差值。该结果仅适用于南院近景，不能据此估算整条路线的帧率。新版第一轮第 282 帧的 GPU 场景实例计数为 0，帧时 11.64 毫秒，GPU 时间 11.09 毫秒。保留此帧，其余 1,599 帧的实例计数均为 4,886。

[双杯玩法与实机机位](Liangquan.md) · 复测时请使用未占用的采集名。

```bash
set -e
bash Tools/benchmark.sh LiangquanOld1 oldliangquan
bash Tools/benchmark.sh LiangquanNew1 liangquan
bash Tools/benchmark.sh LiangquanNew2 liangquan
bash Tools/benchmark.sh LiangquanOld2 oldliangquan
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LiangquanOld{1,2}.csv
python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/LiangquanNew{1,2}.csv
```

## 1.81 野菊 · 山门花丛近景

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080。使用山门石径旁的 `Gilt` 机位，从 (−29531, −748, 3716) 厘米看向 (−29498, −786, 3658)，水平视野 39°。关闭输入、存档、HUD、垂直同步与帧率上限。每种显示模式各按旧、新、新、旧顺序独立启动四次。每次采集 520 帧，剔除开头 120 帧预热，每行合并 800 帧。所有有效帧的 GPU 场景实例数均为 4,886。

| 模式与版本 | 平均帧时（毫秒） | 平均 FPS | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） | 超过 16.67 毫秒的帧数 | 最大帧时（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 窗口 1.80 | 11.63 | 85.97 | 20.11 | 10.93 | 1.49 | 131 | 20.39 |
| 窗口 1.81 | 11.69 | 85.52 | 20.11 | 10.99 | 1.49 | 134 | 29.32 |
| 离屏 1.80 | 11.27 | 88.72 | 13.03 | 10.72 | 1.59 | 0 | 14.46 |
| 离屏 1.81 | 11.50 | 86.92 | 13.32 | 10.92 | 1.59 | 0 | 14.81 |

窗口平均帧时增加 0.06 毫秒。新旧两版都出现约 20 毫秒的长帧。新版第二轮最慢一帧为 29.32 毫秒，渲染线程为 29.45 毫秒，GPU 记录为 9.10 毫秒，保留该帧。相同机位的离屏采集中未复现这种波动，平均帧时增加 0.23 毫秒。两种模式的差异提示后续应继续检查窗口呈现和帧间等待。目前无法据此确定长帧原因，也不能用离屏结果估算全程游玩帧率。

[野菊建模、风动和截图](GardenLife.md) · 复测时请使用未占用的采集名。报告脚本会拒绝合并带有不同显示模式标记的采集。

```bash
set -e
for mode in Window Off; do
    if [[ "$mode" == Off ]]; then export JINCI_BENCH_OFFSCREEN=1; else export JINCI_BENCH_OFFSCREEN=0; fi
    name="Yeju${mode}"
    bash Tools/benchmark.sh "${name}Old1" oldyeju
    bash Tools/benchmark.sh "${name}New1" yeju
    bash Tools/benchmark.sh "${name}New2" yeju
    bash Tools/benchmark.sh "${name}Old2" oldyeju
    python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/${name}Old"{1,2}.csv
    python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/${name}New"{1,2}.csv
done
unset JINCI_BENCH_OFFSCREEN
```

## 1.82 泉灯 · 山门石灯近景

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080。使用石灯 `Gate` 机位，从 (−30122, −328, 3743) 厘米看向 (−30300, −603, 3678)，水平视野 53°。窗口与离屏分别按旧、新、新、旧的顺序采集，各四轮。关闭输入、存档、HUD、垂直同步与帧率上限。每轮 520 帧，预热 120 帧，每行合并 800 帧。

| 模式与版本 | 平均帧时（毫秒） | 平均 FPS | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） | 超过 16.67 毫秒的帧数 | 最大帧时（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 窗口 1.81 | 11.29 | 88.54 | 20.04 | 10.58 | 1.55 | 102 | 31.56 |
| 窗口 1.82 | 11.38 | 87.86 | 20.02 | 10.66 | 1.54 | 109 | 20.43 |
| 离屏 1.81 | 10.58 | 94.56 | 12.23 | 10.05 | 1.67 | 0 | 15.57 |
| 离屏 1.82 | 10.53 | 95.01 | 12.18 | 10.01 | 1.65 | 0 | 16.66 |

窗口版平均帧时增加 0.09 毫秒。旧版两轮均值分别为 11.41 和 11.18 毫秒，新版为 11.33 和 11.43 毫秒。离屏版平均帧时减少 0.05 毫秒。两种模式下差值均较小且方向不同。窗口模式仍有间歇性长帧，这组数据仅供山门固定机位对照。

旧版 GPU 场景实例计数为 4,886，新版为 4,937。增加的 51 个实例共用一份 88 个三角面的隐藏投影模型，全部参与时合计 4,488 个三角面。可见石灯使用四级细节网格，叶丛、屋顶与浅池设置保持一致。

[造型、光影和实机机位](Prelude.md) · 复测时请使用未占用的采集名。

```bash
set -e
for mode in Window Off; do
    if [[ "$mode" == Off ]]; then export JINCI_BENCH_OFFSCREEN=1; else export JINCI_BENCH_OFFSCREEN=0; fi
    name="Quandeng${mode}"
    bash Tools/benchmark.sh "${name}Old1" oldquandeng
    bash Tools/benchmark.sh "${name}New1" quandeng
    bash Tools/benchmark.sh "${name}New2" quandeng
    bash Tools/benchmark.sh "${name}Old2" oldquandeng
    python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/${name}Old"{1,2}.csv
    python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/${name}New"{1,2}.csv
done
unset JINCI_BENCH_OFFSCREEN
```

## 1.83 滴露 · 鱼沼睡莲近景

UE 5.9.0 Mac Development，Apple M4、24 GB、Metal，1920 × 1080。使用 `Rings` 机位，从 (−2471, −2708, 198) 厘米看向 (−2377, −2622, 125)，水平视野 54°。画面大部分由鱼沼水面覆盖。窗口和离屏分别按旧、新、新、旧的顺序采集，关闭输入、存档、HUD、垂直同步和帧率上限。每轮 520 帧，去掉前 120 帧，每行合并两轮的 800 帧。

| 模式与版本 | 平均帧时（毫秒） | 平均 FPS | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） | 超过 16.67 毫秒的帧数 | 最大帧时（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 窗口 1.82 | 15.65 | 63.90 | 17.18 | 15.05 | 1.43 | 111 | 19.78 |
| 窗口 1.83 | 15.68 | 63.79 | 17.08 | 15.07 | 1.43 | 95 | 22.04 |
| 离屏 1.82 | 15.07 | 66.35 | 16.97 | 14.56 | 1.44 | 60 | 19.61 |
| 离屏 1.83 | 14.81 | 67.53 | 16.65 | 14.31 | 1.44 | 40 | 18.21 |

窗口平均帧时增加 0.03 毫秒，小于旧版两轮间的 0.10 毫秒差距。离屏平均帧时减少 0.26 毫秒，也小于旧版两轮的差距。现有样本不足以判断性能变化的方向。GPU 场景实例从 377 增至 378。新版窗口仍有约 12% 的帧超过 16.67 毫秒，最慢一帧用时 22.04 毫秒。这个结果只覆盖固定近景，不能推算整条游玩路线的最低帧率。

另用 `bash Tools/benchmark.sh DiluCourt1 court` 和 `DiluCourt2` 复核献殿入口的固定游玩视角。两轮均进入远景档，合并 800 帧，平均 42.79 FPS、23.37 毫秒，P95 为 25.19 毫秒，GPU 为 22.91 毫秒。入口未达到 60 FPS，后续应先拆分远处建筑、植被阴影和水面的 GPU 成本。入口仅测了新版，不能从这组数值推断新增效果的开销。

[水面、网格和实机检查](Surfaces.md) · 复测请使用未占用的采集名。

```bash
set -e
for mode in Window Off; do
    if [[ "$mode" == Off ]]; then export JINCI_BENCH_OFFSCREEN=1; else export JINCI_BENCH_OFFSCREEN=0; fi
    name="DiluRepeat${mode}"
    bash Tools/benchmark.sh "${name}Old1" olddilu
    bash Tools/benchmark.sh "${name}New1" dilu
    bash Tools/benchmark.sh "${name}New2" dilu
    bash Tools/benchmark.sh "${name}Old2" olddilu
    for variant in Old New; do
        python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/${name}${variant}1.csv" "Saved/Refine/${name}${variant}2.csv"
    done
done
```

## 1.84 殿影 · 献殿入口

苹果 M4、24 GB，UE 5.9.0 Mac Development，Metal，1920 × 1080。使用献殿入口的游戏镜头和 HUD，镜头位置 (−4593.92, 84, 673.61) 厘米，俯角 10°。关闭输入、存档、垂直同步和帧率上限。窗口、离屏各按旧、新、新、旧顺序独立运行四次，每次采集 520 帧，舍弃前 120 帧。每行合并两轮的 800 帧。

| 模式与版本 | 平均帧时（毫秒） | 平均 FPS | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） | 最大帧时（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 窗口 1.83 | 23.03 | 43.43 | 24.69 | 22.60 | 1.46 | 27.61 |
| 窗口 1.84 | 21.59 | 46.32 | 23.13 | 21.17 | 1.43 | 27.13 |
| 离屏 1.83 | 22.80 | 43.86 | 25.03 | 22.36 | 1.42 | 28.68 |
| 离屏 1.84 | 21.32 | 46.91 | 23.10 | 20.91 | 1.41 | 24.99 |

窗口两次旧版为 23.00 和 23.06 毫秒，新版为 21.61 和 21.57 毫秒。平均帧时减少 1.44 毫秒，约 6.3%。GPU 平均耗时减少 1.43 毫秒。窗口新版 800 帧均超过 16.67 毫秒，入口仍未达到每秒 60 帧。这里只有一处固定视角，无法代表移动、战斗时的最低帧率。

### 定位开销

在 1.83 的献殿入口做过单轮诊断。每次在预热期间临时改变一项，保留相同的相机、分辨率和光照预设。以下数据用于决定优先级，受遮挡和渲染通道之间的相互影响，不能直接相加。诊断开关没有保留在游戏中。

| 临时测试 | 帧时（毫秒） | GPU（毫秒） |
| --- | ---: | ---: |
| 原场景 | 22.98 | 22.59 |
| 鱼沼替换为基础材质 | 22.92 | 22.52 |
| 关闭场景中参与测试的 315 个组件的投影 | 17.17 | 16.58 |
| 单独关闭树丛投影 | 21.28 | 20.84 |
| 隐藏树丛及其投影 | 20.16 | 19.71 |
| 单独关闭圣母殿主体投影 | 22.32 | 21.88 |
| 单独关闭献殿投影 | 22.45 | 22.02 |
| 单独关闭两侧亭阁投影 | 22.72 | 22.32 |

本轮保留日照、树冠透光和水面倒影。仅改变五个建筑组件的投影方式，详见[生成与画面对照](Detail.md)。接下来宜先看古柏树丛在远处的枝叶重叠、叶片遮罩与投影开销，尤其要观察沿回廊行走时的枝叶轮廓和树影稳定性。

### 复测

请使用未占用的采集名。脚本校验同机位、日照、植被、五个投影网格的装配以及鱼沼的远景切换。

```bash
set -e
for mode in Window Off; do
    if [[ "$mode" == Off ]]; then export JINCI_BENCH_OFFSCREEN=1; else export JINCI_BENCH_OFFSCREEN=0; fi
    name="XianjingRepeat${mode}"
    bash Tools/benchmark.sh "${name}Old1" oldxianjing
    bash Tools/benchmark.sh "${name}New1" court
    bash Tools/benchmark.sh "${name}New2" court
    bash Tools/benchmark.sh "${name}Old2" oldxianjing
    for variant in Old New; do
        python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/${name}${variant}1.csv" "Saved/Refine/${name}${variant}2.csv"
    done
done
```

## 1.85 柏隙 · 献殿入口和屋脊旁的树冠

苹果 M4、24 GB，UE 5.9.0 Mac Development，Metal，1920 × 1080。入口保留 HUD，机位 (−4593.92, 84, 673.61) 厘米，俯角 10°。树冠镜头从 (2250, −1580, 1860) 看向 (3870, −2530, 1770)，水平视场角 66°，隐藏 HUD。场景与日照固定，关闭输入、存档、垂直同步和帧率上限。四组分别按旧、新、新、旧顺序运行，每次采集 520 帧，舍弃前 120 帧。每行合并两轮 800 个有效样本。

| 机位、输出和版本 | 平均帧时（毫秒） | 平均 FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 入口窗口 1.84 | 18.23 | 54.86 | 18.91 | 17.93 | 798 | 20.21 |
| 入口窗口 1.85 | 17.87 | 55.95 | 18.44 | 17.58 | 797 | 19.71 |
| 入口离屏 1.84 | 18.15 | 55.10 | 18.86 | 17.83 | 799 | 20.04 |
| 入口离屏 1.85 | 17.85 | 56.02 | 18.51 | 17.55 | 793 | 19.79 |
| 树冠窗口 1.84 | 12.19 | 82.05 | 38.92 | 11.78 | 70 | 41.77 |
| 树冠窗口 1.85 | 11.75 | 85.11 | 37.91 | 11.30 | 70 | 40.94 |
| 树冠离屏 1.84 | 12.59 | 79.43 | 36.43 | 12.19 | 70 | 44.11 |
| 树冠离屏 1.85 | 11.71 | 85.37 | 31.96 | 11.29 | 70 | 41.10 |

入口窗口的平均帧时节省 0.36 毫秒，离屏节省 0.30 毫秒。和上一批的 46.32 FPS 相比，本轮旧版本身也更快，收益只用同批样本计算。入口仍未稳定在 60 FPS。树冠窗口两版都出现了 70 个慢帧，第一轮第 7、28、31 个有效样本都能看到帧时尖峰，离屏也有慢帧。固定镜头采集无法推断沿路游玩的流畅度，仍需单独排查帧间隔。

### 复测

在 1.85 版本使用未占用的采集名。脚本同时检查树影、建筑投影、日照和机位。每个机位分别合并两个同版本记录。

```bash
set -e
for output in 0 1; do
    export JINCI_BENCH_OFFSCREEN=$output
    for camera in court crowns; do
        old=oldbaixi
        if [[ "$camera" == crowns ]]; then old=oldcrowns; fi
        label="BaixiRepeat${output}${camera}"
        bash Tools/benchmark.sh "${label}Old1" "$old"
        bash Tools/benchmark.sh "${label}New1" "$camera"
        bash Tools/benchmark.sh "${label}New2" "$camera"
        bash Tools/benchmark.sh "${label}Old2" "$old"
        for variant in Old New; do
            python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/${label}${variant}1.csv" "Saved/Refine/${label}${variant}2.csv"
        done
    done
done
```

## 1.88 浸阶 · 献殿入口

同一份 UE 5.9.0 Mac Development 构建，苹果 M4、24 GB，Metal，1920 × 1080 窗口。固定献殿入口相机和 HUD，关闭输入、存档、垂直同步和帧率上限。对照组关闭踏波和浸阶，实测组启用两者。脚本核查新旧组是否按预期加载两块浅水面，检查尺寸、碰撞、树影、建筑投影和日照。每次记录 520 帧，丢弃前 120 帧。按旧、新、新、旧顺序各两次，每组保留 800 帧。

| 入口视角 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 关闭踏波和浸阶 | 17.89 | 55.90 | 18.62 | 17.59 | 788 | 20.22 |
| 1.88 默认 | 17.90 | 55.86 | 18.76 | 17.61 | 791 | 20.13 |

平均帧时相差 0.01 毫秒，P95 增加 0.14 毫秒。两轮旧版的平均帧时相差 0.04 毫秒，当前样本不足以区分平均帧时变化与轮次波动。入口仍未达到稳定 60 FPS。

该机位从献殿远看鱼沼，角色停在预警区外。池面使用常态材质。入水时会临时开启四道波的法线计算，这组数据没有测量入水特效的峰值成本。行进时的画面与退水衔接另见[三组同机位实拍](Surfaces.md)。

使用未占用的采集名复测。

```bash
set -e
bash Tools/benchmark.sh TaboRepeatOld1 oldtabo
bash Tools/benchmark.sh TaboRepeatNew1 oldqianjie
bash Tools/benchmark.sh TaboRepeatNew2 oldqianjie
bash Tools/benchmark.sh TaboRepeatOld2 oldtabo
for variant in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/TaboRepeat${variant}1.csv" "Saved/Refine/TaboRepeat${variant}2.csv"
done
```

## 1.89 浅阶 · 献殿入口

UE 5.9.0 Mac Development，苹果 M4、24 GB，Metal，1920 × 1080 窗口。入口固定相机和 HUD，关闭输入、存档、垂直同步和帧率上限。两组都保留两段浅水和脚步波纹逻辑，分别使用 1.88 的不透明水面和 1.89 的透光折射材质。按旧、新、新、旧顺序采集，每次记录 520 帧，去掉前 120 帧。两轮合并后每组保留 800 帧。

| 入口视角 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.88 浸阶 | 17.87 | 55.96 | 18.46 | 17.58 | 795 | 19.47 |
| 1.89 浅阶 | 18.29 | 54.67 | 18.90 | 17.73 | 799 | 20.15 |

透光折射开启后，两轮的平均帧时为 18.26、18.32 毫秒，对照组为 17.89、17.85 毫秒。合并后平均帧时增加 0.42 毫秒，P95 增加 0.44 毫秒，GPU 平均耗时增加 0.15 毫秒。入口尚未达到稳定 60 FPS。

机位在预警区外，水面只占画面一部分。此处没有测量贴近石阶、波纹叠加时的峰值开销。走下台阶和退水过程见[东西两端实拍](Surfaces.md)。

复测时使用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh QianjieRepeatOld1 oldqianjie
bash Tools/benchmark.sh QianjieRepeatNew1 oldhuitan
bash Tools/benchmark.sh QianjieRepeatNew2 oldhuitan
bash Tools/benchmark.sh QianjieRepeatOld2 oldqianjie
for variant in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool "Saved/Refine/QianjieRepeat${variant}1.csv" "Saved/Refine/QianjieRepeat${variant}2.csv"
done
```

## 1.90 洄滩 · 献殿入口与西阶近景

UE 5.9.0 Mac Development，苹果 M4、24 GB，Metal，1920 × 1080 窗口，关闭输入、存档、垂直同步和帧率上限。对照组为 1.89 浅阶，实测组为 1.90 洄滩。两个版本都有浅水透光折射。各机位按旧、新、新、旧顺序采集，每轮 520 帧，剔除前 120 帧，每个版本在每个机位保留 800 帧。

献殿入口保留 HUD，角色静止在预警区外。西阶近景固定相机在（−2600，−307，418）厘米，望向（−3070，0，100），水平视角 64°，隐藏 HUD。给主池和浅水同时写入一道落水波和三道脚步波，波龄固定为 0.24、0.46、0.68 和 0.90 秒。近景测量的是四道波同时参与渲染时的开销，未覆盖角色连续移动、触发和切换材质的全部成本。

| 机位与版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 入口，1.89 | 18.32 | 54.59 | 19.05 | 17.77 | 800 | 20.09 |
| 入口，1.90 | 18.32 | 54.58 | 19.01 | 17.75 | 796 | 21.29 |
| 西阶，1.89 | 11.56 | 86.47 | 11.90 | 11.22 | 0 | 13.33 |
| 西阶，1.90 | 11.67 | 85.70 | 12.02 | 11.32 | 0 | 13.28 |

入口的两组平均帧时保留两位小数后相同，仍未达到稳定 60 FPS。西阶近景的平均帧时增加约 0.11 毫秒，GPU 耗时增加约 0.10 毫秒。两处画面中的建筑、植被、水面占比不同，宜在同一机位内比较两个版本。

参见[岸线、原图采样和复拍方法](Surfaces.md)。以下命令使用新的采集名，脚本拒绝覆盖已有测量。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
for view in Entry Near; do
    old=oldhuitan
    new=oldyuanjie
    if [[ $view == Near ]]; then
        old=oldsteps
        new=steps
    fi
    label="HuitanRepeat$view"
    bash Tools/benchmark.sh "${label}Old1" "$old"
    bash Tools/benchmark.sh "${label}New1" "$new"
    bash Tools/benchmark.sh "${label}New2" "$new"
    bash Tools/benchmark.sh "${label}Old2" "$old"
    for variant in Old New; do
        base="Saved/Refine/$label$variant"
        python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
    done
done
```

## 1.91 远阶 · 献殿入口

UE 5.9.0 Mac Development，苹果 M4、24 GB，Metal，1920 × 1080 窗口。玩家停在献殿入口，HUD、机位、光照、远景岸草和睡莲保持一致。关闭输入、存档、垂直同步和帧率上限。1.90 对照组在两侧踏步保留折射，1.91 进入远景水面。两组都使用相同的主池材料。按旧、新、新、旧顺序各两轮，记录 520 帧，丢弃预热的 120 帧。合并后每个版本保留 800 帧。

| 入口版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.90 全程折射 | 18.29 | 54.68 | 18.85 | 17.72 | 799 | 20.56 |
| 1.91 远阶 | 17.90 | 55.86 | 19.00 | 17.52 | 783 | 19.96 |

新版本两轮平均帧时分别为 17.89、17.92 毫秒，旧版本分别为 18.30、18.27 毫秒。合并后平均帧时降低约 0.39 毫秒，GPU 时间减少 0.20 毫秒。新版 P95 增加 0.15 毫秒，两轮 P95 分别是 18.41 和 19.15 毫秒。较慢帧仍有波动，尚未达到稳定 60 FPS。

此处测量远景稳定后的成本。镜头移动时的远近切换另见[逐帧画面对照](Surfaces.md)。本机首次切回近景时会短暂缺少折射水面，保留一帧远景覆盖的修复已包含在这组测量中。其他渲染后端尚未验证。

用未占用的采集名复测。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh YuanjieRepeatOld1 oldyuanjie
bash Tools/benchmark.sh YuanjieRepeatNew1 oldfengsui
bash Tools/benchmark.sh YuanjieRepeatNew2 oldfengsui
bash Tools/benchmark.sh YuanjieRepeatOld2 oldyuanjie
for variant in Old New; do
    base="Saved/Refine/YuanjieRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.92 风穗 · 献殿入口

苹果 M4、24 GB，UE 5.9.0 Mac Development，Metal，1920 × 1080 窗口。两组均保留远阶水面和原有日照。关闭输入、存档、垂直同步和帧率上限，使用相同的玩家机位和 HUD。旧版启用原风场标记，新版加载两座铜盘及飘带。此时鱼沼尚未退水，桥头风眼隐藏。按旧、新、新、旧顺序采集，每轮 520 帧，剔除前 120 帧，每个版本保留 800 帧。

| 入口版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.91 原风场 | 17.91 | 55.84 | 18.35 | 17.52 | 796 | 19.51 |
| 1.92 风穗 | 17.95 | 55.72 | 18.43 | 17.52 | 797 | 20.95 |

新版两轮平均帧时为 17.93 和 17.96 毫秒，旧版为 17.92 和 17.89 毫秒。合并后新版平均帧时增加约 0.04 毫秒，P95 增加约 0.08 毫秒，GPU 平均耗时保留两位小数后相同。平均 GPU 场景实例数由 384.15 降至 371.60。入口仍未稳定达到 60 FPS。

测试机位从献殿门内望向圣母殿，侧边风场不在画面中央。数据不能代表站在铜盘上仰看飘带的近景成本。两处风眼的[实机对照与复拍说明](Detail.md)另列。复测时使用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh FengsuiRepeatOld1 oldfengsui
bash Tools/benchmark.sh FengsuiRepeatNew1 oldtaijing
bash Tools/benchmark.sh FengsuiRepeatNew2 oldtaijing
bash Tools/benchmark.sh FengsuiRepeatOld2 oldfengsui
for variant in Old New; do
    base="Saved/Refine/FengsuiRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.93 苔径 · 献殿入口

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。两版都保留风眼、日照、远阶水面和 HUD。固定玩家视角，关闭输入、存档、垂直同步和帧率上限。按旧、新、新、旧顺序各采集 520 帧，每轮剔除前 120 帧，各版合并 800 帧。

| 入口版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.92 风穗 | 18.00 | 55.57 | 18.56 | 17.61 | 798 | 20.68 |
| 1.93 苔径 | 18.08 | 55.32 | 18.59 | 17.70 | 797 | 20.09 |

旧版两轮平均帧时为 18.02 和 17.97 毫秒，新版为 18.07 和 18.09 毫秒。合并后平均帧时增加约 0.08 毫秒，P95 增加约 0.03 毫秒。入口尚未稳定达到 60 FPS。该机位沿中轴望向圣母殿，花床主要在侧边，无法据此推算草叶占满画面时的成本。[花床近景对照](GardenLife.md)采用固定时间步长，供检查画面和交互。

复测时使用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh TaijingRepeatOld1 oldtaijing
bash Tools/benchmark.sh TaijingRepeatNew1 oldyindengcourt
bash Tools/benchmark.sh TaijingRepeatNew2 oldyindengcourt
bash Tools/benchmark.sh TaijingRepeatOld2 oldtaijing
for variant in Old New; do
    base="Saved/Refine/TaijingRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.94 引灯 · 水宫下阶和献殿入口

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。每处都按旧、新、新、旧顺序采集，关闭输入、存档、垂直同步和帧率限制。每轮 520 帧剔除前 120 帧，每个版本和机位各合并 800 帧。固定镜头分别检查水宫入口近景，以及高水位时看不到石灯的献殿入口。

| 机位及版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 水宫下阶 1.93 | 10.29 | 97.13 | 10.73 | 9.95 | 0 | 11.47 |
| 水宫下阶 1.94 | 10.95 | 91.34 | 11.50 | 10.62 | 0 | 12.43 |
| 献殿入口 1.93 | 18.37 | 54.42 | 19.27 | 17.97 | 800 | 20.59 |
| 献殿入口 1.94 | 18.41 | 54.31 | 19.13 | 18.01 | 800 | 20.52 |

水宫下阶采用[实机对照](Detail.md)的第三个镜头，正对灯座、门框和前殿机关，关闭 HUD。近景中 GPU 场景实例由 630 增至 634，平均帧时增加 0.66 毫秒，GPU 平均耗时增加 0.67 毫秒。两轮新版平均帧时分别为 10.86 和 11.03 毫秒。

献殿入口保留玩家视角与 HUD。新版两轮平均帧时为 18.49 和 18.34 毫秒。合并后与旧版相差 0.04 毫秒，小于两轮之间的差异。当前高水位入口尚未达到 60 FPS，仍需单独优化。

复测时使用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
for place in Descent Court; do
    old=oldyindeng
    new=yindeng
    if [[ $place == Court ]]; then old=oldyindengcourt; new=oldfenting; fi
    tag="YindengRepeat$place"
    bash Tools/benchmark.sh "${tag}Old1" "$old"
    bash Tools/benchmark.sh "${tag}New1" "$new"
    bash Tools/benchmark.sh "${tag}New2" "$new"
    bash Tools/benchmark.sh "${tag}Old2" "$old"
    for variant in Old New; do
        base="Saved/Refine/$tag$variant"
        python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
    done
done
```

## 1.95 分庭 · 庭院地被分区

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。两组均保留引灯门框和照明。每处按旧、新、新、旧顺序录制，关闭输入、存档、垂直同步和帧率上限。每轮固定机位取 520 帧，剔除前 120 帧，每个版本和机位各合并 800 帧。

| 机位及版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 献殿入口 1.94 | 18.07 | 55.33 | 18.54 | 17.68 | 800 | 19.72 |
| 献殿入口 1.95 | 17.90 | 55.87 | 18.41 | 17.52 | 799 | 19.59 |
| 水宫下阶 1.94 | 10.88 | 91.94 | 11.20 | 10.53 | 0 | 11.90 |
| 水宫下阶 1.95 | 10.85 | 92.16 | 11.15 | 10.52 | 0 | 11.66 |

献殿入口保留 HUD。旧版两轮平均帧时分别为 18.07、18.08 毫秒，新版为 17.88、17.92 毫秒。合并后平均帧时减少 0.17 毫秒，GPU 平均耗时减少 0.16 毫秒，P95 减少 0.13 毫秒。此处收益约 0.9%，仍未稳定达到 60 FPS。仅对比本轮同机位样本。

水宫下阶采用无 HUD 的固定近景，GPU 场景实例从 634 增至 640，合并后平均帧时只差 0.03 毫秒。地被原始网格仍在工程内，新分区占用约 17 MiB 磁盘。移动镜头的[逐帧外观检查](GardenLife.md)单独执行。

复测时使用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
for place in Court Descent; do
    old=oldfenting
    new=court
    if [[ $place == Descent ]]; then old=yindeng; new=fentingdescent; fi
    tag="FentingRepeat$place"
    bash Tools/benchmark.sh "${tag}Old1" "$old"
    bash Tools/benchmark.sh "${tag}New1" "$new"
    bash Tools/benchmark.sh "${tag}New2" "$new"
    bash Tools/benchmark.sh "${tag}Old2" "$old"
    for variant in Old New; do
        base="Saved/Refine/$tag$variant"
        python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
    done
done
```

## 1.96 指津 · 退水后的桥心

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。角色停在桥心，面朝正殿，保留任务栏和桥卫。两个版本使用相同的引灯、地被分区和低水位。旧版使用固定文字，新版加入桥面铜嵌和三支方向针。关闭输入、存档、垂直同步和帧率上限，按旧、新、新、旧顺序采集，每次 520 帧，舍去前 120 帧，每个版本合计 800 帧。

| 桥心版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.95 原桥心 | 18.03 | 55.47 | 18.42 | 17.60 | 799 | 20.20 |
| 1.96 指津 | 18.17 | 55.04 | 18.60 | 17.63 | 800 | 19.42 |

旧版两轮平均帧时为 18.02 和 18.04 毫秒，新版为 18.16 和 18.18 毫秒。合并后平均帧时增加 0.14 毫秒，P95 增加 0.18 毫秒，游戏线程平均耗时由 1.39 增至 1.51 毫秒。该视角仍未稳定达到 60 FPS。

固定机位直接从低水位启动，任务栏和模型须在最初两帧内就绪。常规路线仍检查绞盘先完成退水，再显示铜嵌。首次测试将两种流程按同一启动顺序检查，因而中止。修正检查条件后另取四次完整录制，表中只使用这四次结果。[旋转镜头的实机验证](Detail.md)另列。

复测时使用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh ZhijinRepeatOld1 oldzhijin
bash Tools/benchmark.sh ZhijinRepeatNew1 zhijin
bash Tools/benchmark.sh ZhijinRepeatNew2 zhijin
bash Tools/benchmark.sh ZhijinRepeatOld2 oldzhijin
for variant in Old New; do
    base="Saved/Refine/ZhijinRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.97 余润 · 飞梁石材

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。桥心低水位固定机位朝向正殿，保留桥卫、铜嵌和方向针。只切换飞梁石材。每轮关闭输入、存档、垂直同步和帧率上限，取 520 帧中的后 400 帧。按旧、新、新、旧采集，每组 800 帧。该机位只反映退水后的绘制成本。[退水过程的逐帧核对](Surfaces.md)另列。

| 飞梁石材 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.96 固定高度着色 | 18.20 | 54.94 | 18.62 | 17.66 | 800 | 20.85 |
| 1.97 余润 | 18.20 | 54.93 | 18.64 | 17.66 | 800 | 19.78 |

两轮原版平均帧时分别为 18.26 和 18.14 毫秒，新版为 18.24 和 18.17 毫秒。合并后两组平均帧时和 GPU 时间在两位小数精度下相同，新版 P95 高 0.02 毫秒。该机位仍未达到稳定 60 FPS，不能据此推断移动镜头或其他机器的帧率。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh YurunRepeatOld1 oldyurun
bash Tools/benchmark.sh YurunRepeatNew1 yurun
bash Tools/benchmark.sh YurunRepeatNew2 yurun
bash Tools/benchmark.sh YurunRepeatOld2 oldyurun
for variant in Old New; do
    base="Saved/Refine/YurunRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.98 泽脉 · 退水后桥下近景

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。低水位下从东南白阶前朝桥心取景，镜头在池底上方 131 厘米，视场角 72°。保留飞梁湿痕，隐藏界面，只切换池底材质。每轮关闭输入、存档、垂直同步和帧率上限，取 520 帧中的后 400 帧。首批按旧、新、新、旧采集，复测按新、旧、旧、新采集，每个版本共 1,600 帧。该机位只反映退水后的绘制成本。[退水过程的逐帧核对](Surfaces.md)另列。

| 批次与版本 | 帧数 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒的帧数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 首批 1.97 | 800 | 12.36 | 80.87 | 12.70 | 11.93 | 0 | 13.82 |
| 首批 1.98 | 800 | 13.12 | 76.24 | 15.31 | 12.68 | 1 | 16.89 |
| 复测 1.97 | 800 | 12.47 | 80.16 | 12.78 | 12.04 | 2 | 35.07 |
| 复测 1.98 | 800 | 12.48 | 80.15 | 12.83 | 12.03 | 0 | 14.06 |
| 合并 1.97 | 1,600 | 12.42 | 80.52 | 12.75 | 11.98 | 2 | 35.07 |
| 合并 1.98 | 1,600 | 12.80 | 78.15 | 14.92 | 12.36 | 1 | 16.89 |

首批新版第二轮平均帧时达 13.80 毫秒，按每 100 帧分段均在 13.67–13.88 毫秒。其余三轮新版为 12.43、12.52、12.43 毫秒。反向复测时未重现持续偏慢的情况，旧版也出现了一次 35.07 毫秒的长帧。保留全部采集，合并后新版平均帧时增加 0.38 毫秒，P95 增加 2.17 毫秒。现有数据不足以确定持续波动的原因。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh ZemaiRepeatOld1 oldzemai
bash Tools/benchmark.sh ZemaiRepeatNew1 zemai
bash Tools/benchmark.sh ZemaiRepeatNew2 zemai
bash Tools/benchmark.sh ZemaiRepeatOld2 oldzemai
bash Tools/benchmark.sh ZemaiCheckRepeatNew1 zemai
bash Tools/benchmark.sh ZemaiCheckRepeatOld1 oldzemai
bash Tools/benchmark.sh ZemaiCheckRepeatOld2 oldzemai
bash Tools/benchmark.sh ZemaiCheckRepeatNew2 zemai
for variant in Old New; do
    base="Saved/Refine/ZemaiRepeat$variant"
    extra="Saved/Refine/ZemaiCheckRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv" "${extra}1.csv" "${extra}2.csv"
done
```

## 1.99 白阶 · 东南回桥石阶近景

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。低水位下朝东南白阶取景，镜头在池底上方 210 厘米，视场角 67°。保留飞梁湿痕、池底浅水和原有碰撞，隐藏界面。旧版使用原始盖板和地图踏步，新版改用四处白阶与去除旧盖板的走廊副本。每轮关闭输入、存档、垂直同步和帧率上限，取 520 帧中的后 400 帧。按旧、新、新、旧采集，每组 800 帧。该机位只反映退水后的绘制成本。[模型与退水复拍](Detail.md)另列。

| 白阶版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | GPU 场景实例数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.98 原踏步 | 13.00 | 76.92 | 13.63 | 12.57 | 641 | 14.82 |
| 1.99 白阶 | 13.19 | 75.83 | 13.74 | 12.76 | 545 | 14.36 |

旧版两轮平均帧时均为 13.00 毫秒，新版两轮分别为 13.21 和 13.17 毫秒。该机位中 GPU 场景实例减少 96 个，平均帧时增加 0.19 毫秒，P95 增加 0.11 毫秒。两版各 800 帧均未超过 16.67 毫秒。结果只覆盖东南白阶固定视角，不能推算桥心或庭院全景的帧率。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh BaijieRepeatOld1 oldbaijie
bash Tools/benchmark.sh BaijieRepeatNew1 baijie
bash Tools/benchmark.sh BaijieRepeatNew2 baijie
bash Tools/benchmark.sh BaijieRepeatOld2 oldbaijie
for variant in Old New; do
    base="Saved/Refine/BaijieRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.100 汀蒲 · 东南白阶水草近景

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。低水位下朝东南阶侧取景，镜头在池底上方 96 厘米，视场角 64°。关闭界面，保留白阶、飞梁湿痕和池底浅水，仅切换四组阶脚水草与卵石。每轮关闭输入、存档、垂直同步和帧率上限，取 520 帧中的后 400 帧。按旧、新、新、旧采集，每组 800 帧。该机位只反映退水后的绘制成本。[模型与退水复拍](GardenLife.md)另列。

| 阶脚版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | GPU 场景实例数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.99 原阶脚 | 12.34 | 81.07 | 12.70 | 11.90 | 545 | 13.80 |
| 1.100 汀蒲 | 12.61 | 79.29 | 13.20 | 12.18 | 549 | 14.62 |

旧版两轮平均帧时为 12.34 和 12.33 毫秒，新版为 12.67 和 12.55 毫秒。合并后平均帧时增加 0.27 毫秒，P95 增加 0.50 毫秒，GPU 场景实例增加 4 个。两版各 800 帧均未超过 16.67 毫秒。该固定机位的结果不能代表整院移动视角。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh TingpuRepeatOld1 oldtingpu
bash Tools/benchmark.sh TingpuRepeatNew1 tingpu
bash Tools/benchmark.sh TingpuRepeatNew2 tingpu
bash Tools/benchmark.sh TingpuRepeatOld2 oldtingpu
for variant in Old New; do
    base="Saved/Refine/TingpuRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.101 引归 · 东北白阶侧洞近景

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。镜头位于池底上方 267 厘米，视场角 67°。退水后从侧前方观察门楼、石灯与交互双圈。两版共用白阶、水草、池底湿痕与庭院光照。关闭界面、输入、存档、垂直同步和帧率上限。每轮取 520 帧中的后 400 帧，按旧、新、新、旧顺序采集，每版合并 800 帧。固定机位仅测侧洞近景，沿阶移动与切换房间另见[往返复拍](Detail.md)。

| 侧洞版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | GPU 场景实例数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.100 原侧洞 | 11.54 | 86.65 | 11.97 | 11.11 | 549 | 13.25 |
| 1.101 引归 | 11.75 | 85.11 | 12.07 | 11.24 | 562 | 13.21 |

旧版两轮平均帧时为 11.55 和 11.53 毫秒，新版为 11.74 和 11.76 毫秒。合并后平均帧时增加 0.21 毫秒，P95 增加 0.10 毫秒，GPU 场景实例增加 13 个。两版各 800 帧均未超过 16.67 毫秒。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh YinguiRepeatOld1 oldyingui
bash Tools/benchmark.sh YinguiRepeatNew1 yingui
bash Tools/benchmark.sh YinguiRepeatNew2 yingui
bash Tools/benchmark.sh YinguiRepeatOld2 oldyingui
for variant in Old New; do
    base="Saved/Refine/YinguiRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.102 石隙 · 鱼沼低水位岸脚

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。镜头在池底上方 109 厘米，以 65° 视场角斜看东北池壁。保留水宫侧洞、白阶、阶脚水草、飞梁湿痕与池底浅水，只切换八段岸脚。关闭界面、输入、存档、垂直同步和帧率上限。每轮取 520 帧中的后 400 帧，按旧、新、新、旧顺序采集，每版合并 800 帧。[退水与玩家视角复拍](GardenLife.md)另列。

| 岸脚版本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | GPU 场景实例数 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.101 原岸脚 | 12.70 | 78.72 | 13.31 | 12.28 | 562 | 14.66 |
| 1.102 石隙 | 12.85 | 77.80 | 13.20 | 12.43 | 570 | 14.13 |

旧版两轮平均帧时为 12.63 和 12.77 毫秒，新版为 12.85 和 12.86 毫秒。合并后平均帧时和 GPU 帧时均增加 0.15 毫秒，GPU 场景实例增加 8 个。两版各 800 帧均未超过 16.67 毫秒。这个固定近景只覆盖退水后的岸脚，不能据此推算全程帧率。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh ShixiRepeatOld1 oldshixi
bash Tools/benchmark.sh ShixiRepeatNew1 shixi
bash Tools/benchmark.sh ShixiRepeatNew2 shixi
bash Tools/benchmark.sh ShixiRepeatOld2 oldshixi
for variant in Old New; do
    base="Saved/Refine/ShixiRepeat$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.103 出澜 · 水宫侧洞瓦顶近景

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。退水后从侧前方观察门楼，镜头位于池底上方 609 厘米，视场角 64°。两版都保留白阶、岸脚水草、湿石和门前双灯。关闭界面、输入、存档、垂直同步和帧率上限。每轮取 520 帧中的后 400 帧，先按旧、新、新、旧采集，再按新、旧、旧、新复测，保留两组全部样本。固定镜头记录瓦顶出水后的绘制成本。退水过程另见[门楼显隐复拍](Detail.md)。

| 版本 | 样本 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.102 首组 | 800 | 13.66 | 73.22 | 18.36 | 13.09 | 97 | 95.90 |
| 1.103 首组 | 800 | 12.26 | 81.57 | 13.87 | 11.79 | 12 | 34.99 |
| 1.102 复测 | 800 | 12.47 | 80.20 | 13.99 | 12.07 | 1 | 18.33 |
| 1.103 复测 | 800 | 12.27 | 81.49 | 13.46 | 11.88 | 1 | 25.16 |
| 1.102 合计 | 1,600 | 13.06 | 76.55 | 17.02 | 12.58 | 98 | 95.90 |
| 1.103 合计 | 1,600 | 12.27 | 81.53 | 13.57 | 11.84 | 13 | 34.99 |

首组旧版的两轮平均帧时分别为 15.77 和 11.55 毫秒，其中第一轮出现 97 个超过 16.67 毫秒的样本。调换顺序后，新旧版本的平均帧时只相差 0.20 毫秒。组内波动较大，无法据此断言新增瓦顶提高了帧率，也无法推算整院移动时的性能。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh ChulanAOld1 oldchulan
bash Tools/benchmark.sh ChulanANew1 chulan
bash Tools/benchmark.sh ChulanANew2 chulan
bash Tools/benchmark.sh ChulanAOld2 oldchulan
bash Tools/benchmark.sh ChulanBNew1 chulan
bash Tools/benchmark.sh ChulanBOld1 oldchulan
bash Tools/benchmark.sh ChulanBOld2 oldchulan
bash Tools/benchmark.sh ChulanBNew2 chulan
for variant in Old New; do
    python3 -B Tools/frame_report.py --fixed-view --pool Saved/Refine/Chulan{A,B}"$variant"{1,2}.csv
done
```

## 1.104 涟波 · 退水中的侧洞灯座

苹果 M4、24 GB，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。镜头在池底上方 310 厘米，以 61° 视场角看向侧洞石灯。两版都将水位固定在 −647.31 厘米，保留门楼、石灯、岸脚、浮叶和原有鱼沼材质，只有新版叠加局部反射。关闭界面、输入、存档、垂直同步和帧率上限。每轮取 520 帧中的后 400 帧，按旧、新、新、旧采集，每版合并 800 帧。[正常退水的同机位检查](Surfaces.md)另列。

初稿对门梁、左右门柱和灯具逐项求交，两次交替顺序采集共 1,600 帧。旧水面平均 16.21 毫秒，初稿平均 17.52 毫秒，分别有 628 和 764 帧超过 16.67 毫秒。初稿两个组的最长帧分别为 94.93 和 208.61 毫秒。后者同时记录到游戏线程 138.49 毫秒、渲染线程 157.21 毫秒和 GPU 21.57 毫秒。线程可能重叠，数据不足以确定长帧原因。下表使用加入分组检测后重新采集的成对数据。

| 灯座近景 | 平均帧时（毫秒） | FPS | P95（毫秒） | GPU（毫秒） | 超过 16.67 毫秒 | 最长帧（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.103 原水面 | 18.75 | 53.33 | 28.24 | 18.09 | 400 | 37.71 |
| 1.104 涟波 | 18.92 | 52.87 | 28.05 | 18.32 | 368 | 33.36 |

第一对旧、新版本平均帧时分别为 14.16、15.16 毫秒，第二对新、旧版本为 22.67、23.35 毫秒。最终合并后新版平均帧时高 0.17 毫秒，平均 GPU 耗时高 0.23 毫秒。两版后半段同时变慢，轮间波动大于版本差异，无法据此分离材质本身的开销。最后一组没有重现 90 毫秒以上长帧，不能据此排除偶发卡顿。这个机位两版均未稳定达到 60 FPS。

复测时用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh LianboAOld1 oldlianbo
bash Tools/benchmark.sh LianboANew1 lianbo
bash Tools/benchmark.sh LianboANew2 lianbo
bash Tools/benchmark.sh LianboAOld2 oldlianbo
for variant in Old New; do
    base="Saved/Refine/LianboA$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.105 收澜 · 同一进程内切换灯座倒影材质

2026-12-16，Mac mini M4，UE 5.9 Development 版，Metal，1920 × 1080 窗口，关闭帧率上限和垂直同步，开启 GPU 分项计时。固定相机在 (2060, 1680, −390) 厘米，朝向 (1660, 2130, −640)，视场角 61°，水位 −647.31 厘米。两版使用同一水面组件、同一场景与照明。仅开发版测量时切换材质。普通游玩不会载入对照组用于切换。

每次采集 928 帧，先各预热 60 帧。按 ABBA BAAB 顺序切换，其中 A 为涟波，B 为收澜。每段 100 帧，只用段内第 24 至 95 帧（从零编号），避开切换与 GPU 延迟。检查材质绑定、机位、水位与 CSV 标识。共三次独立启动，每版测得 864 帧。

| 版本 | 平均帧时 ms | FPS | P95 ms | 最长帧 ms | 平均 GPU ms | 游戏线程 ms | 超过 16.67 ms 的帧 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 涟波 | 26.057 | 38.38 | 31.22 | 35.15 | 25.473 | 1.937 | 864 |
| 收澜 | 25.971 | 38.50 | 31.63 | 39.34 | 25.375 | 1.946 | 862 |

三次新旧平均帧时差为 −0.314、+0.020、+0.037 毫秒。合并后平均少 0.086 毫秒，P95 多 0.41 毫秒。方向不一致，不能认定有稳定提速。该近景离稳定 60 FPS 仍有差距。本轮未重现之前超过 90 毫秒的长帧，也无法证明偶发卡顿已经消失。

三次采集的 72 个采样位置中，分别只有 38、43、45 个位置在全部 8 段都有半透明阶段计时，均未达到 90% 的完整度要求。报告单独标记该项不可用，保留完整帧时和总 GPU 时间。不能从这些数据单独推算倒影着色器的 GPU 成本。此处开启了分项计时，跨轮比较应使用相同采集方式。

用未占用的文件名依次运行。脚本保留日志和原始数据在 `Saved/Shoulan`。画面与玩法复拍见[材质说明](Surfaces.md)。

```bash
set -e
bash Tools/water_pair.sh GateA mirror
bash Tools/water_pair.sh GateB mirror
bash Tools/water_pair.sh GateC mirror
python3 -B Tools/water_pair.py Saved/Shoulan/Gate{A,B,C}.csv
```

## 1.106 拱基 · 白阶侧面与透水小拱

2026-12-16，Apple M4，UE 5.9 Development，Metal，1920 × 1080 窗口。固定相机 (2150, −1568, −625) 朝向 (1670, −1480, −654)，视场角 59°。低水位，四处白阶和阶边水草已露出。每轮单独启动并采集 520 帧，略过前 120 帧，每版合并 800 帧。仅切换白阶网格。两版均使用收澜材质配置和相同的灯光设置。

| 版本 | 单座三角面 | 场景实例数 | 平均帧时 ms | FPS | P95 ms | 平均 GPU ms | 最大帧时 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.105 白阶 | 20,616 | 571 | 25.58 | 39.09 | 29.06 | 24.86 | 86.51 |
| 1.106 拱基 | 18,196 | 571 | 25.31 | 39.52 | 28.92 | 24.68 | 51.17 |

旧、新、新、旧四轮平均帧时依次为 25.23、25.25、25.36、25.93 毫秒。新版平均少 0.27 毫秒，比旧版两次采集之间的差值小。两版均有 799 帧超过 16.67 毫秒，无法认定有稳定提速或解决了偶发长帧。四座合计减少 9,680 个三角面，仍使用各自原来的组件数量和单个材质槽。此表只覆盖拱口近景。画面变化和回访检查见[白阶拱基](Detail.md)。

复测时使用未占用的采集名。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh ArchOld1 oldgongji
bash Tools/benchmark.sh ArchNew1 gongji
bash Tools/benchmark.sh ArchNew2 gongji
bash Tools/benchmark.sh ArchOld2 oldgongji
for variant in Old New; do
    base="Saved/Refine/Arch$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.107 泽穗 · 白阶花穗与水草近景

2026-12-16，Apple M4，UE 5.9 Development，Metal，1920 × 1080 窗口。固定相机 (1925, −1792, −650) 朝向 (1713, −1582, −671)，视场角 60°。水已退尽，两版保留四座拱基与岸墙。每轮独立启动，采集 520 帧，排除最初 120 帧，每版合并 800 帧。

| 版本 | 四组总三角面 | 场景实例数 | 平均帧时 ms | FPS | P95 ms | 平均 GPU ms | 最长帧 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.106 汀蒲 | 83,268 | 571 | 18.00 | 55.57 | 20.18 | 17.45 | 25.92 |
| 1.107 泽穗 | 114,972 | 571 | 18.99 | 52.67 | 21.68 | 18.41 | 71.44 |

旧、新、新、旧四轮平均帧时依次为 17.62、18.15、19.82、18.37 毫秒。两次新版采集都慢于相邻的旧版，合计平均多 0.99 毫秒，P95 增加 1.50 毫秒。旧版有 698 帧超过 16.67 毫秒，新版有 765 帧。该机位尚未稳定达到 60 FPS。

第二次新版采集的第 244 帧耗时 71.44 毫秒，同帧渲染线程 66.76 毫秒，GPU 31.15 毫秒，游戏线程 3.25 毫秒。该轮有 14 帧超过 25 毫秒，第一次新版采集只有 1 帧。数据包含全部有效帧。各轮单独启动，尚不能从整帧数据确定长帧的具体原因。后续可分别测量几何和叶片着色的影响。[风动和退水复拍](GardenLife.md)使用固定时间步，不参与上表统计。

使用新标签依次采集。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh SprayOld1 oldzesui
bash Tools/benchmark.sh SprayNew1 zesui
bash Tools/benchmark.sh SprayNew2 zesui
bash Tools/benchmark.sh SprayOld2 oldzesui
for variant in Old New; do
    base="Saved/Refine/Spray$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.108 穗径 · 白阶水草的自动细节层级

2026-12-16，Apple M4，UE 5.9 Development，Metal，1920 × 1080 窗口。沿用泽穗的退水近景，机位 (1925, −1792, −650) 朝向 (1713, −1582, −671)，视场角 60°。四轮独立启动，每轮采集 520 帧，排除预热的 120 帧，每版合并 800 帧。

| 版本 | 场景实例数 | 平均帧时 ms | FPS | P95 ms | 平均 GPU ms | 最长帧 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.107 泽穗 | 571 | 16.71 | 59.86 | 19.00 | 16.05 | 90.07 |
| 1.108 穗径 | 571 | 17.48 | 57.20 | 19.45 | 16.99 | 23.50 |

旧、新、新、旧四轮平均帧时依次为 15.92、17.26、17.71、17.50 毫秒。两轮新版均慢于相邻旧版，合并后平均帧时增加约 0.77 毫秒，P95 增加 0.45 毫秒。超过 16.67 毫秒的帧数从 398 增至 649，近景仍未稳定达到 60 FPS。旧版首轮有一帧超过 90 毫秒，已保留。两轮旧版均值相差 1.58 毫秒，现有采样难以区分进程间波动和网格切换成本。四份 Metal 采集的 `RHI/PrimitivesDrawn` 和 `RHI/DrawCalls` 列均为零，无法据此计算实际绘制量。

[穗径网格表和实机复拍](GardenLife.md)记录了资源面数和拉远过程。四组全部采用中景或远景时，三角面总数分别比近景少 45.1% 和 65.6%。本组固定机位数据只反映近景整帧成本，没有单独记录每组水草的实际细节级别，也未采集远景帧率。

首次导入前，编辑器启动日志出现 13 条自动化断言错误。独立进程回读四份资产时记录了零错误、零警告。首次终战第二种组合的日志中出现 Concert 组件 CreationTimeInTicks 初始化错误，保留首次日志并用相同参数复测后通过，未放宽日志检查。

使用新标签依次采集。

```bash
set -e
export JINCI_BENCH_OFFSCREEN=0
bash Tools/benchmark.sh RangeOld1 oldsuijing
bash Tools/benchmark.sh RangeNew1 suijing
bash Tools/benchmark.sh RangeNew2 suijing
bash Tools/benchmark.sh RangeOld2 oldsuijing
for variant in Old New; do
    base="Saved/Refine/Range$variant"
    python3 -B Tools/frame_report.py --fixed-view --pool "${base}1.csv" "${base}2.csv"
done
```

## 1.109 浅痕 · 同一机位轮换池底材质

2026-12-16，Apple M4，UE 5.9 Development，Metal，1920 × 1080 窗口。沿用[穗径](GardenLife.md)的水草网格和近景机位 (1925, −1792, −650)，朝向 (1713, −1582, −671)，视场角 60°。两版的水位均为 −830 厘米，角色输入和存档写入关闭。每次独立启动后在同一进程内只切换池底材质。预热 120 帧后按旧、新、新、旧、新、旧、旧、新排列八段，每段 100 帧，取第 25 至 96 帧。程序检查每段的材质绑定、标记和相机位置。

### 关闭 GPU 分项计时

每次每版 288 帧。应用更新打断了首次采集，未生成 CSV。下表合并更新后重跑的三次完整采集，每版 864 帧，保留全部长帧。

| 版本 | 平均帧时 ms | FPS | 中位数 ms | P95 ms | 平均 GPU ms | 最长帧 ms | 超过 16.67 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.108 穗径 | 25.14 | 39.78 | 23.72 | 31.85 | 24.24 | 126.00 | 856 |
| 1.109 浅痕 | 24.66 | 40.55 | 23.86 | 30.60 | 23.70 | 114.99 | 860 |

三次新版平均帧时相对旧版依次变化 −1.14、−1.60、+1.31 毫秒。合并均值减少约 0.48 毫秒，中位数增加 0.14 毫秒。两版都未稳定达到 60 FPS。单次结果方向不一致，尚不能确定预先计算固定水道形状能否稳定提速。本轮同进程对照的帧率不可直接与上轮分别启动的数据相减来估算材质成本。

### 开启 GPU 分项计时

另一次带分项计时的采集每版有 288 个有效样本。阴影深度从 4.26 变为 4.39 毫秒，基础绘制从 2.92 变为 2.95 毫秒，整帧从 25.54 变为 26.18 毫秒。该次渲染线程读数在所有阶段都固定为 177689.75 毫秒，报告将其标为不可用。阴影深度是后续值得单独排查的开销，单凭当前整场景数据无法把它归因于水草。

用新标签执行以下命令。每条命令只启动一个 UE 实例，原始数据保存在 `Saved/Qianhen`。

```bash
set -e
bash Tools/water_pair.sh SedimentPass bed
for run in 1 2 3; do
    bash Tools/water_pair.sh "Sediment$run" bed-frame
done
```

## 1.110 分岸 · 鱼沼近岸的投影与裁剪

2026-12-16，Apple M4，UE 5.9 Development，Metal，1920 × 1080 窗口。使用[八段近岸](GardenLife.md)和原苔汀整岸，同一进程内切换组件可见性，保持同一石材动态实例、植被风动、光照和水位。两个固定机位分别观察退水后的白阶和高水位的南岸。每段开始时核对材质、整岸与八段互斥、远岸隐藏，逐帧从 CSV 核对相机。

| 机位 | 位置 cm | 朝向目标 cm | 水平视场角 | 相机视野内的候选岸段 | 候选三角面 |
| --- | --- | --- | ---: | --- | ---: |
| 白阶 | (1925, −1792, −650) | (1713, −1582, −671) | 60° | 2、5 | 45,818 |
| 南岸 | (−2370, −2625, 213.5) | (−2046, −2950, 171) | 56° | 0、4 | 64,902 |

[包围盒估算](../Tools/fenan_check.py)使用导出清单，将每段的包围盒按运行时设置放大 1.005 倍，再与 16∶9 视锥的四个侧面比较。完整近岸的 214,940 个三角面原本共用一个包围盒。这项估算未考虑遮挡剔除、屏幕外投影或实际提交量。分段后近景增加七个组件，各有三个材质槽。远岸保留原单件网格。

### 整帧对照

关闭 GPU 分项计时，按白阶、南岸、南岸、白阶的顺序独立启动。每轮先预热 120 帧，再按整、分、分、整、分、整、整、分切换，每段 100 帧，取第 25 至 96 帧。每个机位每版合并 576 帧，保留全部长帧。

| 机位和版本 | 平均帧时 ms | FPS | P95 ms | 平均 GPU ms | 最长帧 ms | 超过 16.67 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 白阶整岸 | 16.89 | 59.21 | 20.34 | 16.34 | 23.60 | 284 |
| 白阶分岸 | 16.29 | 61.37 | 20.20 | 15.73 | 26.20 | 258 |
| 南岸整岸 | 15.89 | 62.92 | 18.79 | 15.36 | 39.44 | 224 |
| 南岸分岸 | 15.33 | 65.24 | 18.19 | 14.83 | 33.84 | 160 |

分岸四轮平均帧时分别少 0.34、0.60、0.52、0.86 毫秒。首次白阶测试里，超过 16.67 毫秒的帧数从 4 增至 14，第二次从 280 降至 244。两机位合并均值均高于 60 FPS，各自的 P95 仍超过 16.67 毫秒。各次启动间波动明显，无法由静止机位推算整段探索的帧率。

### 献殿远景

默认庭院机位 (−4593.92, 84, 673.61) 运行 `bash Tools/benchmark.sh FenanCourtCheck court`，记录 `bank=1 pads=1`，确认远岸和睡莲都进入远景。520 帧排除最初 120 帧后平均 41.56 FPS，P95 为 26.02 毫秒。此处没有旧版配对样本，远景仍需独立优化。

### GPU 分项

另在两处各启动一次开启分项计时的对照。每版保留 284 帧相同阶段的有效 GPU 时间戳，整帧统计保留 288 帧。白阶的阴影深度从 3.410 降至 3.064 毫秒，基础绘制从 3.082 降至 2.857 毫秒。南岸的阴影深度从 2.793 降至 2.571 毫秒，基础绘制从 3.275 降至 2.837 毫秒。以上都是整场景分项，不能将全部差值归于某一类材质。

使用新标签逐次执行，日志与 CSV 保存到 `Saved/Fenan`。对照进程会同时加载两版近岸。正常游玩只加载选中的近岸和保留的远岸。

```bash
set -e
bash Tools/water_pair.sh StepsPass bank
bash Tools/water_pair.sh MarginPass margin
bash Tools/water_pair.sh StepsRun1 bank-frame
bash Tools/water_pair.sh MarginRun1 margin-frame
bash Tools/water_pair.sh MarginRun2 margin-frame
bash Tools/water_pair.sh StepsRun2 bank-frame
```

## 1.111 西柏 · 献殿远景的柏林裁剪

从献殿高水位出生点望向圣母殿。固定相机 (−4593.92, 84, 673.61)，俯角 10°，偏航 0°，水平视场角 90°。鱼沼岸边和睡莲均显示远景。取精细地图中柏树组件的实际变换，将包围盒按运行时相同的 1.004 倍扩张，检查最靠近视野内部的角点到对应视锥侧面的有符号距离。正值朝向画面内侧，负值表示全组在该侧面之外。

| 侧面 | 旧版整片，米 | 内侧，米 | 外侧偏西，米 | 外侧偏东，米 |
| --- | ---: | ---: | ---: | ---: |
| 南侧 | +9.95 | −7.33 | −16.88 | −2.54 |
| 北侧 | +14.81 | −0.80 | −14.08 | −0.77 |

两片旧包围盒都穿过视锥侧面。六个新包围盒全部在视锥外，最近的一组距侧面约 77 厘米。这个结果说明主视图能按包围盒排除六组柏树。遮挡查询、其他渲染通道和转动镜头时实际提交的三角面数量仍会变化。投影沿用原来的独立网格。

### 同一进程内的对照

UE 5.9 精细地图，1920 × 1080，关闭垂直同步与帧率上限。两版都驻留内存，按 2 片和 6 组切换显示。日志逐段确认投影网格数量保持为 6，树皮材质一致。每轮预热 120 帧，再按 ABBA、BAAB 各测 4 段，每段 100 帧，取第 24 至 95 帧（从 0 起算）。用 CSV 核对所有阶段的实际相机位置和朝向。

单独开启 GPU 分项的那一轮每版保留 284 帧有效分项计时。基础绘制从 7.578 降到 7.216 毫秒，阴影深度从 4.683 到 4.634 毫秒，光照从 2.180 到 2.242 毫秒。这些数值包含整个场景。下表只统计关闭分项计时的六次独立启动，每版 1,728 帧，包含全部长帧。

| 版本 | 平均帧时，毫秒 | FPS | 中位数，毫秒 | P95，毫秒 | GPU 均值，毫秒 | 最长帧，毫秒 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 两片柏林 | 25.82 | 38.73 | 26.35 | 35.10 | 25.24 | 96.32 |
| 六组西柏 | 25.67 | 38.96 | 26.05 | 34.09 | 25.12 | 269.61 |

前三轮新版减去旧版的平均帧时分别为 +2.60、−0.51、+0.81 毫秒。首轮中途帧时突然变化，第三轮出现明显长帧，因此再测三轮，差值为 −2.53、−0.71、−0.58 毫秒。六轮等权合并，平均帧时仅缩短 0.15 毫秒。按每两个相邻区段配对，24 对中有 18 对新版较快，差值中位数为 −0.58 毫秒。

超过 50 毫秒的帧由 6 帧增至 9 帧。第三轮新版最长一帧为 269.61 毫秒，其中渲染线程计时 263.47 毫秒，GPU 计时 30.74 毫秒。另有一帧耗时 116.86 毫秒，GPU 计时 114.60 毫秒。现有记录不能确定两次卡顿的原因。各次启动之间的波动大于合并均值的差异，暂时只能确认视锥裁剪范围改善，无法据此推断游玩全程有稳定的帧率提升。

### 复测

在工程根目录使用新标签串行执行，输出位于 `Saved/Xibai`。原场景与柏林复拍方法见[西柏](GardenLife.md)。

```bash
set -e
bash Tools/water_pair.sh GrovePass west
for n in 1 2 3 4 5 6
do
    bash Tools/water_pair.sh "GroveRun$n" west-frame
done
```

## 1.112 侧枝 · 枝梢近景的绘制开销

在精细地图复用第二段特写机位，从 (−3840, −1780, 868) 看向 (−4140, −2402, 1080)，水平视场角 48°。此处池岸与睡莲保持近景。检查脚本最初沿用了献殿门口的远景条件，导致首次 GPU 数据解析失败。核对 `FPondRange` 和实机日志后按近景检查，并重新解析同一份 CSV。旧机位继续检查远景。

同进程在两组西柏和两组侧枝之间切换，四组外围柏树和六组投影网格保持不变。两版共用树皮与鳞叶材质。1920 × 1080，关闭垂直同步与帧率上限。沿用西柏的 ABBA、BAAB 顺序和取样区间，另开进程测量 GPU 分项。下表为三次关闭分项计时的独立启动，每版共 864 帧。

| 版本 | 平均帧时，毫秒 | FPS | P95，毫秒 | GPU 均值，毫秒 | 最长帧，毫秒 | 超过 16.67 毫秒的帧数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 西柏 | 10.044 | 99.56 | 14.54 | 9.605 | 21.41 | 16 |
| 侧枝 | 10.200 | 98.04 | 18.09 | 9.650 | 21.74 | 63 |

三轮新版平均帧时分别增加 0.275、0.161、0.034 毫秒。P95 在前两轮变长，第三轮缩短。单独开启 GPU 分项时每版取得 280 帧相同阶段的有效计时。基础绘制从 0.865 增至 0.883 毫秒，阴影深度从 1.003 到 1.000 毫秒。平均开销很小，但长帧增加，当前只替换靠近通道的八株。镜头大部分被树冠遮住，不能用此帧率估算面向鱼沼的庭院远景。

复测时使用新标签并串行执行。CSV 与日志写入 `Saved/Cezhi`。拍摄前后画面的命令见[侧枝复现说明](GardenLife.md)。

```bash
set -e
bash Tools/water_pair.sh SprayPass cezhi
for n in 1 2 3
do
    bash Tools/water_pair.sh "SprayRun$n" cezhi-frame
done
```

## 1.113 根盘 · 西廊树下近景

复用根际横移镜头的中点 (−4070, −4120, 267)，朝向 (−4358, −4435, 177)，水平视场角 52°。精细地图以 1920 × 1080 运行，关闭垂直同步和帧率上限。原有分区和新分区同时载入，每段只显示其中一版的三个西侧分区。六组古柏投影、岸边近景和睡莲远景保持不变。使用西柏的 ABBA、BAAB 顺序、120 帧预热及每段 72 帧的取样范围。

| 版本 | 平均帧时，毫秒 | FPS | P95，毫秒 | GPU 均值，毫秒 | 最长帧，毫秒 | 超过 16.67 毫秒的帧数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 侧枝 | 10.0060 | 99.94 | 10.391 | 9.563 | 11.25 | 0 |
| 根盘 | 10.0425 | 99.58 | 10.418 | 9.594 | 26.72 | 2 |

三轮独立启动，每版共 864 帧。均值差约 0.037 毫秒。第二、三轮的新版各有一帧耗时较长，分别为 24.23 和 26.72 毫秒，对应的 GPU 计时为 9.01 和 10.13 毫秒，原因尚未确定。近景仅涵盖局部地被，不能据此推算整段游玩的帧率。

单独开启 GPU 分项的那轮每版保留 280 帧有效分项记录。全场景基础绘制从 1.163 到 1.222 毫秒，深度预通道从 0.152 到 0.061 毫秒，阴影深度从 1.180 到 1.244 毫秒。两版地被本身均不投射动态阴影。

根据[根盘生成与复拍方法](GardenLife.md)准备好资产后，用新标签串行执行。日志与 CSV 存放在 `Saved/Genpan`。

```bash
set -e
bash Tools/water_pair.sh RootsPass genpan
for n in 1 2 3
do
    bash Tools/water_pair.sh "RootsRun$n" genpan-frame
done
```

## 1.114 细叶 · 灌木固定近景

复用[细叶实机对照](GardenLife.md)的第二个镜头。相机位于 (−4090, −4300, 246)，朝向 (−4340, −4515, 238)，水平视场角 41°。在精细地图上以 1920 × 1080 运行，关闭垂直同步和帧率上限。每次只显示一组三个地被分区，切换顺序为 ABBA、BAAB。六组古柏投影、岸边近景与睡莲远景保持相同。预热 120 帧后每段运行 100 帧，取段内第 24 至 95 帧，按零起点计数。三轮独立启动，每版共 864 帧。

| 版本 | 平均帧时，毫秒 | FPS | P95，毫秒 | GPU 均值，毫秒 | 最长帧，毫秒 | 超过 16.67 毫秒的帧数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 根盘 | 10.0870 | 99.14 | 10.498 | 9.6640 | 35.971 | 5 |
| 细叶 | 10.0606 | 99.40 | 10.391 | 9.5792 | 25.131 | 5 |

新版三个分区共增加 38,584 个三角面。三轮平均帧时差分别为 −0.039、+0.030 和 −0.071 毫秒，方向不一致，未观察到稳定的帧时变化。两版都出现了超过 16.67 毫秒的慢帧。此处只测灌木近景，无法推算整条游玩路线的性能。

单独开启 GPU 分项的一轮每版保留 284 帧有效分项。全场景基础绘制从 1.233 到 1.235 毫秒，阴影深度从 1.240 到 1.230 毫秒。两版地被都关闭独立投影。

使用新标签串行执行，日志和 CSV 位于 `Saved/Xiye`。

```bash
set -e
bash Tools/water_pair.sh LeavesPass xiye
for n in 1 2 3
do
    bash Tools/water_pair.sh "LeavesRun$n" xiye-frame
done
```

## 1.115 枝桠 · 西廊灌木固定近景

使用[枝桠复拍](GardenLife.md)第二个镜头，位置 (−4090, −4300, 246)，看向 (−4340, −4515, 238)，水平视场角 41°。关闭垂直同步和帧率上限，以 1920 × 1080 运行。同一次启动中切换细叶和枝桠，各显示三个西廊分区，保留相同的六组古柏投影。每轮预热 120 帧，按 ABBA、BAAB 交替八段，每段 100 帧，保留从零计数的第 24 至 95 帧。三轮独立启动，每版各取 864 帧。

| 版本 | 平均帧时，毫秒 | FPS | P95，毫秒 | GPU 均值，毫秒 | 最长帧，毫秒 | 超过 16.67 毫秒的帧数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 细叶 | 10.0520 | 99.48 | 10.399 | 9.5507 | 20.375 | 5 |
| 枝桠 | 10.0178 | 99.82 | 10.385 | 9.5231 | 20.037 | 1 |

新版多 65,688 个三角面。前两轮平均帧时差均小于 0.004 毫秒。第三轮旧版有 3 帧超过 16.67 毫秒，新版没有，均值差为 −0.105 毫秒。两版在这个机位的表现接近，未验证整段游玩的性能变化。

单独采集 GPU 分项时，每版有 280 帧有效分项。全场景基础绘制由 1.224 增至 1.235 毫秒，阴影深度由 1.226 增至 1.260 毫秒。两版地被均未开启独立投影，无法将全场景阴影耗时的波动归因于枝条。

使用新标签串行执行，日志和 CSV 位于 `Saved/Zhiya`。

```bash
set -e
bash Tools/water_pair.sh StemsPass zhiya
for n in 1 2 3
do
    bash Tools/water_pair.sh "StemsRun$n" zhiya-frame
done
```

## 1.116 云柏 · 西墙外柏林

复用[柏林复拍](GardenLife.md)的墙头机位，位于 (−5350, −3400, 964)，看向 (−7090, −3550, 1360)，水平视场角 65°。以 1920 × 1080 运行，关闭垂直同步和帧率上限。每次只显示两组西墙外柏树，沿用原有投影，内圈的六组独立树影保持开启。鱼沼岸边与睡莲均处于远景。两版按 ABBA、BAAB 顺序交替。每轮预热 120 帧，随后每段运行 100 帧，取段内第 24 至 95 帧，按零起点计数。三次独立启动，每版各 864 帧。

| 版本 | 平均帧时，毫秒 | FPS | P95，毫秒 | GPU 均值，毫秒 | 最长帧，毫秒 | 超过 16.67 毫秒的帧数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 枝桠 | 10.0079 | 99.92 | 10.418 | 9.7097 | 14.455 | 0 |
| 云柏 | 10.0062 | 99.94 | 10.477 | 9.6658 | 15.548 | 0 |

两组西墙外树冠增加 42,768 个三角面。三轮均值差不到 0.005 毫秒。新版 P95 比旧版高 0.059 毫秒，最长帧高 1.093 毫秒。这个镜头只覆盖西墙树冠，无法据此推算整条路线的表现。

单独开启 GPU 分项时，每版保留 284 帧有效分项。全场景基础绘制从 0.881 到 0.779 毫秒，光照从 0.996 到 1.099 毫秒，阴影深度从 0.867 到 0.924 毫秒。该轮新版还出现一帧 29.75 毫秒的慢帧，原因未确定。三轮常规采样没有复现。

使用新标签串行执行，日志和 CSV 位于 `Saved/Yunbai`。

```bash
set -e
bash Tools/water_pair.sh CypressPass yunbai
for n in 1 2 3
do
    bash Tools/water_pair.sh "CypressRun$n" yunbai-frame
done
```

## 1.117 细澜 · 鱼沼南岸

1920 × 1080，固定机位在 (−2370, −2625, 213.5)，看向 (−2046, −2950, 171)，视野 56°。高水位、无输入，保留植被、石岸和浅阶。池面交替绑定 `M_HuitanPool` 和 `M_XilanPool`，记录实际材质并核对机位。每轮预热 120 帧，再按 ABBA BAAB 顺序分为 8 段，每段 100 帧，剔除前 24 帧和末 4 帧。每轮每种材质保留 288 帧。

三轮关闭 GPU 分项采样，按帧合并，单位为毫秒。

| 水面 | 帧数 | 平均帧时 | 中位数 | P95 | 最慢帧 | 超过 16.67 毫秒 | GPU 均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 洄滩 | 864 | 12.593 | 12.581 | 13.614 | 16.405 | 0 | 12.050 |
| 细澜 | 864 | 12.591 | 12.594 | 13.711 | 14.681 | 0 | 12.109 |

三个进程内的平均帧时差依次为 +0.067、−0.029、−0.044 毫秒。两版都约 79.4 帧每秒，细澜的 GPU 均值增加 0.059 毫秒，P95 增加 0.097 毫秒。该镜头只覆盖高水位近岸静观，不能据此推断移动、踩水和退水时的帧率。

另开一个进程采集 GPU 分项，每种材质有 284 个有效分项样本。Basepass 从 2.253 增至 2.275 毫秒，ShadowDepths 从 1.934 降至 1.901 毫秒。阴影配置相同，分项波动不能归因于水面。该轮平均帧时分别为 12.755 与 12.618 毫秒，单独记录。

使用新标签串行复测，数据保存在 `Saved/Xilan`。

```bash
set -e
bash Tools/water_pair.sh ShorePass xilan
for n in 1 2 3
do
    bash Tools/water_pair.sh "ShoreRun$n" xilan-frame
done
```

另用 `bash Tools/benchmark.sh XilanCourt01 court` 检查庭院全景。同为 1920 × 1080，保留 400 帧，平均 19.17 毫秒，约 52.16 帧每秒，P95 为 20.38 毫秒，GPU 均值为 18.74 毫秒。该镜头仍超出 60 帧的时间预算。本轮全景只测当前版本，无法单独判断水面改动对全景的影响。

## 1.118 垂蔓 · 鱼沼藤叶

沿用细澜的南岸机位、1920 × 1080 分辨率和 8 段采样顺序。新旧两套近岸各有 8 段，共用同一石材实例、水位和细澜水面。逐段核对同一时刻只显示一套近岸，远岸保持隐藏。关闭 GPU 分项采样，合并三轮，每版 864 帧，单位为毫秒。

| 近岸 | 平均帧时 | 中位数 | P95 | 最慢帧 | 超过 16.67 毫秒 | GPU 均值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 分岸 | 12.613 | 12.609 | 13.641 | 17.250 | 1 | 12.089 |
| 垂蔓 | 12.589 | 12.589 | 13.637 | 14.708 | 0 | 12.110 |

三轮平均帧时差依次为 −0.009、−0.048 和 −0.013 毫秒。平均帧率从 79.29 到 79.43，GPU 均值增加 0.021 毫秒。单独测量的 GPU 分项每版各 288 个有效样本，Basepass 从 2.269 增至 2.297 毫秒，ShadowDepths 从 1.888 增至 1.889 毫秒。此处只测高水位近岸固定镜头，前后差异很小，未测资源加载和移动中的帧时。

用新标签依次复测，日志和 CSV 位于 `Saved/Chuiman`。

```bash
set -e
bash Tools/water_pair.sh VinePass chuiman
for n in 1 2 3
do
    bash Tools/water_pair.sh "VineRun$n" chuiman-frame
done
```

另用 `bash Tools/benchmark.sh ChuimanCourt01 court` 采集庭院全景。保留的 400 帧平均 19.19 毫秒，约 52.10 帧每秒，P95 为 20.36 毫秒，GPU 均值为 18.76 毫秒。这个机位已经切到远岸，仍高于 60 帧的时间预算。

## 1.119 望池 · 献殿全景的高水位远岸

UE 5.9 Mac Development，Metal，1920 × 1080。固定镜头 (−4593.92, 84, 673.61)，俯角 10°，偏航 0°。玩家停在献殿入口，面对圣母殿。保持光照、阴影、水面、睡莲、界面和材质实例相同。在一个进程中交替显示完整远岸与高水位远岸。检查每段只有一套可见，近岸保持隐藏。预热 120 帧后按 ABBA BAAB 依次播放 8 段，每段 100 帧，剔除前 24 帧和末 4 帧。

关闭 GPU 分项计时，合并三轮，保留每轮每版 288 帧。单位为毫秒。

| 远岸 | 样本 | 平均帧时 | 帧每秒 | 中位数 | P95 | 最慢帧 | 超过 16.67 毫秒 | 平均 GPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 澄汀 | 864 | 19.125 | 52.29 | 19.072 | 20.331 | 23.954 | 863 | 18.674 |
| 望池 | 864 | 18.820 | 53.14 | 18.773 | 19.924 | 23.084 | 864 | 18.372 |

平均帧时三轮分别减少 0.307、0.306 和 0.301 毫秒，合并后降低约 1.6%。P95 降低 0.407 毫秒。新版本所有样本仍超过 60 帧预算。另开进程测 GPU 分项，各 288 个有效样本。Basepass 从 5.457 降到 5.394 毫秒，ShadowDepths 从 3.305 降到 3.228 毫秒。该轮最长帧由 21.76 增至 25.19 毫秒，单独列出。

新增远岸资源约 3.5 MiB，运行时保留完整远岸以便随水位切回。本轮只测固定视角，未测额外驻留内存和切换瞬间的帧时。切换时的可见性和画面检查见[望池复拍](Detail.md)。

使用新采集名串行执行，日志和 CSV 位于 `Saved/Wangchi`。

```bash
set -e
bash Tools/water_pair.sh ShoreGpu wangchi
for n in 1 2 3
do
    bash Tools/water_pair.sh "ShoreFrame$n" wangchi-frame
done
```

默认版本另用 `bash Tools/benchmark.sh WangchiCourt01 court` 复测。日志确认 `high=1 full=0 near=0`。预热后 400 帧的平均帧时为 18.82 毫秒，约 53.13 帧每秒，P95 为 19.94 毫秒，GPU 均值为 18.35 毫秒。

## 1.120 轻舞 · 鱼沼中远景风纹

UE 5.9 Mac Development，Metal，1920 × 1080。沿用望池的献殿入口机位及高水位远岸。保留角色、界面、雾效、动态阴影和相机，仅交替绑定 `M_XilanPool` 与 `M_QingwuPool`。每轮预热 120 帧，按 ABBA BAAB 进行 8 段测试，每段 100 帧，取第 25 至 96 帧。检查每次切换后的材质名和每段相机位置。

关闭 GPU 分项采样，合并三轮，每版 864 帧。耗时单位为毫秒。

| 水面 | 平均帧时 | 帧每秒 | 中位数 | P95 | 最慢帧 | 超过 16.67 毫秒 | 平均 GPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 细澜 | 18.847 | 53.06 | 18.797 | 20.116 | 22.334 | 861 | 18.393 |
| 轻舞 | 18.849 | 53.05 | 18.796 | 19.912 | 24.387 | 863 | 18.404 |

三轮平均帧时差分别为 +0.025、−0.028、+0.009 毫秒，均值接近。轻舞 P95 低 0.204 毫秒，最长帧高 2.053 毫秒。庭院全景仍未达到 60 帧预算。单独测量的 GPU 分项每版各有 284 个有效样本。Basepass 从 5.428 增到 5.432 毫秒，ShadowDepths 从 3.183 增到 3.231 毫秒。两版阴影设置相同，单次差值不足以确定因果关系。

本项只覆盖静水和固定视角。行走、踩水和退水时的性能仍需另测。[实机画面对照](Surfaces.md)覆盖入口、向池心推进和退水。使用新标签串行复测，数据在 `Saved/Qingwu`。

```bash
set -e
bash Tools/water_pair.sh WindPass qingwu
for n in 1 2 3
do
    bash Tools/water_pair.sh "WindRun$n" qingwu-frame
done
```

默认版本另用 `bash Tools/benchmark.sh QingwuCourt01 court` 复测。预热后 400 帧平均 18.87 毫秒，约 52.99 帧每秒，P95 为 19.97 毫秒，GPU 均值为 18.45 毫秒。

## 1.121 东柏 · 殿后柏林在入口的开销

UE 5.9 Mac Development，Metal，1920 × 1080。献殿入口默认视角，角色、任务提示、鱼沼高水位和轻舞水面均保持开启。两组柏林保持相同的树位和投影设置。在同一进程中交替显示两组各两个分区的网格，检查新旧可见数量、材质、相机和 6 组内圈投影。预热 120 帧，按 ABBA BAAB 顺序测量 8 段，每段 100 帧，保留第 25 至 96 帧。

关闭 GPU 分项采样，合并三次独立运行，每版 864 帧。除帧率和帧数外，单位为毫秒。

| 柏林 | 平均帧时 | 帧每秒 | 中位数 | P95 | 最慢帧 | 超过 16.67 毫秒 | 平均 GPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 修枝 | 17.827 | 56.09 | 17.583 | 19.038 | 20.468 | 864 | 17.379 |
| 东柏 | 18.182 | 55.00 | 17.986 | 19.231 | 26.386 | 861 | 17.726 |

三轮帧时各增加 0.347、0.396、0.320 毫秒，合计平均增加约 0.355 毫秒。GPU 均值增加 0.347 毫秒。两区共增加 80,892 个三角面，当前开销高于 60 帧的预算。默认版本另用 `bash Tools/benchmark.sh DongbaiCourt01 court` 单独复测，预热后的 400 帧平均 18.18 毫秒，约 55.02 帧每秒，P95 为 18.82 毫秒，GPU 平均 17.74 毫秒。

另一次开启 GPU 分项采样，每版各 284 个有效分项样本。Basepass 从 5.578 增至 5.631 毫秒，Prepass 从 1.346 降至 1.196 毫秒。该轮中两版最慢帧分别达到 83.8 和 50.77 毫秒，均单独保留，未并入三轮帧时统计。分项结果有波动，无法仅凭这轮数据判断性能瓶颈。

[近景和屋脊横移](GardenLife.md)用于观察画面，帧时只代表献殿入口。复测使用未占用的标签，结果在本地 `Saved/Dongbai`。

```bash
set -e
bash Tools/water_pair.sh EastPass dongbai
for n in 1 2 3
do
    bash Tools/water_pair.sh "EastRun$n" dongbai-frame
done
```

## 1.122 隐林 · 入口遮挡实验

**结论**　正常游玩保留 1.121 的完整东柏。实验分组在献殿入口减少 8,008 个三角面（约 5.02%），但平均帧时、P95 和超过 33.33 毫秒的帧数均未改善。移出遮挡区后，分组版需要显示四个组件，原版只需两个。靠近圣母殿时的帧时成本尚未单独量化。[网格和实机对照](GardenLife.md)

UE 5.9 Mac Development，Metal，1920 × 1080。六个独立进程各预热 120 帧，固定献殿默认玩家机位，保留人物、界面、池水与全部其他场景设置。每个进程按 ABBA BAAB 顺序交替显示完整东柏和隐林，逐段校验相机、材质、可见分区、关闭的低枝与内圈投影。每段 100 帧，取第 25 至 96 帧。下面统计关闭 GPU 分项采样的六轮，每版各 1,728 帧，保留慢帧，耗时单位为毫秒。

| 入口柏林 | 平均帧时 | 帧每秒 | 中位数 | P95 | P99 | 最慢帧 | 超过 33.33 毫秒 | 平均 GPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 完整东柏 | 19.425 | 51.48 | 18.891 | 21.741 | 34.457 | 136.703 | 21 | 18.859 |
| 隐林分组 | 19.870 | 50.33 | 18.851 | 23.267 | 38.681 | 224.463 | 31 | 19.077 |

每轮平均帧时差（分组减完整）依次为 −0.183、−0.108、+0.356、−0.138、+3.722、−0.982 毫秒。第五轮两版都有明显慢帧，波动来源未定。合并后分组平均多用 0.445 毫秒。即使观察两端各去掉 5% 样本的均值，也只从 18.937 变为 18.979 毫秒。仅凭这六轮无法将慢帧归因于分组。

另一次带 GPU 分项采样，每版 284 个有效分项样本。Basepass 从 5.544 降至 5.497 毫秒，ShadowDepths 从 3.109 变为 3.114 毫秒。分组版出现 77.56 毫秒的慢帧，此次独立记录，未计入六轮。较早的一次调试发现低枝意外开启投影，修正并重编译后才开始上述各项测量。

### 复测

首次生成资产见[隐林重建步骤](GardenLife.md)。使用未占用的标签，结果保存在本地 `Saved/Yinlin`。最后的 `court` 命令单独测量正常游玩配置，结果位于 `Saved/Refine`。

```bash
set -e
bash Tools/water_pair.sh HidePass yinlin
for n in 1 2 3 4 5 6
do
    bash Tools/water_pair.sh "HideRun$n" yinlin-frame
done
bash Tools/benchmark.sh FullCourtCheck court
```

关闭实验后的默认版本另用 `YinlinDefault01` 复测，确认载入两块完整东柏。预热后 400 帧平均 21.05 毫秒，约 47.51 帧每秒，P95 为 25.79 毫秒，GPU 平均 20.51 毫秒。该次测量和六轮对照分属不同进程，无法据此计算分组收益。

切换默认设置后，单独使用 `BoughOpt` 标签验证开发对照开关。完整东柏约 52.62 帧每秒，实验分组约 51.89 帧每秒。该次验证独立于上表的六轮测量。

## 1.123 青带 · 献殿入口

2026 年 12 月 16 日，精细地图，用同一版本的 UE 5.9 Mac Development 游戏进程分别测量，窗口 1920 × 1080。入口固定镜头，保留完整东柏。每轮采集 520 帧，去掉前 120 帧，按下表顺序交替使用原入口和青带。对照开关同时恢复原入口文字。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| QingdaiOld01 | 19.88 | 50.31 | 23.06 | 19.41 | 1.49 |
| QingdaiCourt01 | 20.61 | 48.52 | 23.78 | 20.13 | 1.58 |
| QingdaiCourt02 | 20.76 | 48.17 | 25.66 | 20.22 | 1.73 |
| QingdaiOld02 | 20.48 | 48.84 | 24.93 | 20.01 | 1.68 |

按两轮均值算，原入口约 20.18 毫秒，青带约 20.69 毫秒，增加约 0.51 毫秒。两轮原入口自身相差 0.60 毫秒，当前样本不足以单独归因于布带。该结果仅覆盖入口静止视角，不能推算飞行或整条路线的帧率。

```bash
JINCI_OLD_QINGDAI=1 bash Tools/benchmark.sh QingdaiOld01 court
bash Tools/benchmark.sh QingdaiCourt01 court
bash Tools/benchmark.sh QingdaiCourt02 court
JINCI_OLD_QINGDAI=1 bash Tools/benchmark.sh QingdaiOld02 court
```

## 1.124 层麓 · 两侧山坡

2026 年 12 月 16 日，UE 5.9 Mac Development，Metal，精细地图入口，1920 × 1080。保留青带与完整东柏，每次启动独立进程，前 120 帧预热，统计后 400 帧。按原版、新版、新版、原版的顺序测量。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| CengluOld01 | 30.07 | 33.25 | 36.73 | 29.42 | 2.28 |
| CengluCourt01 | 29.27 | 34.16 | 34.34 | 28.55 | 2.17 |
| CengluCourt02 | 30.46 | 32.83 | 36.12 | 29.84 | 2.06 |
| CengluOld02 | 28.24 | 35.41 | 33.40 | 27.66 | 1.97 |

用表内数据计算，原版平均约 29.16 毫秒，新版约 29.87 毫秒，增加 0.71 毫秒。原版两轮相差 1.83 毫秒。新网格减少 896 个三角面，增加一个材质槽。未测出稳定的性能收益。两组都比上轮测试慢，跨轮数据不宜直接相减。入口测量不代表飞行中或其他平台上的性能。

```bash
JINCI_OLD_CENGLU=1 bash Tools/benchmark.sh CengluOld01 court
bash Tools/benchmark.sh CengluCourt01 court
bash Tools/benchmark.sh CengluCourt02 court
JINCI_OLD_CENGLU=1 bash Tools/benchmark.sh CengluOld02 court
```

需要重做 1.123 青带对照时，四次命令都加 `JINCI_OLD_CENGLU=1`，使两边都沿用当时的侧坡。

## 1.125 泉漪 · 南院三池

2026 年 12 月 16 日，UE 5.9 Mac Development 独立游戏模式，Metal，1920 × 1080。相机位于 (−15420, −5870, 3802) 厘米，朝向 (−12500, −7300, 3660)，水平视野 68 度。每次启动独立进程，采集 520 帧，去掉前 120 帧。两版均开启层麓和量泉机关，用同样的光照和植被，单独切换三座刻度池的水面。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| QuanyiOld01 | 17.29 | 57.85 | 19.39 | 16.78 | 1.81 |
| QuanyiCourt01 | 17.68 | 56.55 | 19.37 | 17.12 | 1.78 |
| QuanyiCourt02 | 17.86 | 55.99 | 20.13 | 17.31 | 1.84 |
| QuanyiOld02 | 17.52 | 57.09 | 20.58 | 16.98 | 1.91 |

由表中两轮均值计算，原版约 17.41 毫秒，新版约 17.77 毫秒，增加约 0.37 毫秒。GPU 均值由 16.88 毫秒上升到约 17.22 毫秒。三池共用一份新材质，各自绑定原有的远山轮廓纹理。实测仅代表南院固定镜头，无法推算鱼沼或整条路线的表现。

```bash
bash Tools/benchmark.sh QuanyiOld01 oldquanyi
bash Tools/benchmark.sh QuanyiCourt01 quanyi
bash Tools/benchmark.sh QuanyiCourt02 quanyi
bash Tools/benchmark.sh QuanyiOld02 oldquanyi
```

## 1.126 承檐 · 量泉池看回廊

2026 年 12 月 16 日，UE 5.9 Mac Development，Metal，1920 × 1080。沿用南院三池斜望机位，位置 (−15420, −5870, 3802) 厘米，朝向 (−12500, −7300, 3660)，水平视野 68 度。四次独立启动，只切换四段回廊的承檐组件。每轮采集 520 帧，舍去前 120 帧。两版均保留三池水面、量泉机关和原屋面投影。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| ChengyanOld01 | 12.25 | 81.65 | 13.27 | 11.76 | 1.50 |
| ChengyanCourt01 | 12.24 | 81.68 | 12.94 | 11.75 | 1.47 |
| ChengyanCourt02 | 12.23 | 81.79 | 12.91 | 11.72 | 1.45 |
| ChengyanOld02 | 12.18 | 82.12 | 13.20 | 11.66 | 1.50 |

按表中两轮均值，原版约 12.22 毫秒，新版约 12.24 毫秒。差值 0.02 毫秒小于原版两轮间的 0.07 毫秒波动。这个机位未测出明显开销，尚未单独测量廊内仰视或多段回廊同时入镜的帧时。与上一节为不同时间的采样，跨组结果不用于推算优化收益。

```bash
bash Tools/benchmark.sh ChengyanOld01 oldchengyan
bash Tools/benchmark.sh ChengyanCourt01 chengyan
bash Tools/benchmark.sh ChengyanCourt02 chengyan
bash Tools/benchmark.sh ChengyanOld02 oldchengyan
```

## 1.127 柏梢 · 南院石灯旁的小柏

2026 年 12 月 16 日，UE 5.9 Mac Development，Metal，1920 × 1080。机位 (−15800, −5310, 3790) 厘米，朝向 (−15058, −4740, 3840)，水平视野 60 度。四轮独立启动，每轮 520 帧，前 120 帧预热。两版都保留承檐梁架、三池水面和量泉机关，仅切换入口小柏的叶簇。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| BaishaoOld01 | 17.23 | 58.04 | 18.15 | 16.79 | 1.19 |
| BaishaoCourt01 | 17.36 | 57.60 | 18.62 | 16.91 | 1.19 |
| BaishaoCourt02 | 17.24 | 58.02 | 18.26 | 16.79 | 1.17 |
| BaishaoOld02 | 17.84 | 56.04 | 19.34 | 17.39 | 1.44 |

原版两轮平均约 17.54 毫秒，新版约 17.30 毫秒。差值小于原版的轮间波动 0.61 毫秒，无法据此判断提速。新版近景增加 4,480 个三角面，约占原步道植被总面数的 0.29%。远景树冠顶点和索引缓冲合计多占 537,600 字节。当前只测了这株小柏正面，全院同时增加侧梢时需要另测。

```bash
bash Tools/benchmark.sh BaishaoOld01 oldbaishao
bash Tools/benchmark.sh BaishaoCourt01 baishao
bash Tools/benchmark.sh BaishaoCourt02 baishao
bash Tools/benchmark.sh BaishaoOld02 oldbaishao
```

## 1.128 绒苔 · 南院树脚横移起点

2026 年 12 月 16 日，UE 5.9 Mac Development，Metal，1920 × 1080。机位 (−15303, −4910, 3662) 厘米，朝向 (−15058, −4740, 3624)，水平视野 55 度。四次独立启动，固定相机在横移起点。各录制 520 帧，去掉前 120 帧，两版都保留柏梢、承檐和南院三池。切换范围仅为入口小柏脚下的植被与碎石。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| RongtaiOld01 | 16.87 | 59.26 | 17.63 | 16.41 | 1.31 |
| RongtaiCourt01 | 16.93 | 59.08 | 17.67 | 16.46 | 1.28 |
| RongtaiCourt02 | 16.96 | 58.95 | 17.68 | 16.48 | 1.31 |
| RongtaiOld02 | 16.86 | 59.31 | 17.60 | 16.39 | 1.31 |

由表内均值计算，原版约 16.87 毫秒，新版约 16.95 毫秒，增加 0.08 毫秒。GPU 平均用时由 16.40 升至 16.47 毫秒。南院地被组件增加 12,540 个顶点、12,610 个三角面。没有增加组件数。当前数据只反映一株小柏的固定近景，不能推算所有院落同时增加细节时的开销。

```bash
bash Tools/benchmark.sh RongtaiOld01 oldrongtai
bash Tools/benchmark.sh RongtaiCourt01 rongtai
bash Tools/benchmark.sh RongtaiCourt02 rongtai
bash Tools/benchmark.sh RongtaiOld02 oldrongtai
```

## 1.130 听瓦 · 北院碑前近景

2026 年 12 月 16 日，UE 5.9 Mac Development，Metal，1920 × 1080。机位 (−16308, 5600, 3784) 厘米，朝向 (−16100, 5900, 3604)，水平视野 58 度。每轮独立启动，录 520 帧，舍弃最初 120 帧。两组采用相反顺序，每版合计 1,600 个有效帧。机位固定，音频和输入关闭。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| TingwaOld01 | 12.89 | 77.61 | 14.10 | 12.38 | 1.32 |
| TingwaCourt01 | 17.24 | 57.99 | 19.35 | 16.72 | 1.59 |
| TingwaCourt02 | 16.47 | 60.70 | 20.17 | 15.90 | 1.71 |
| TingwaOld02 | 12.09 | 82.70 | 12.87 | 11.61 | 1.11 |
| TingwaCourt03 | 16.09 | 62.17 | 18.49 | 15.55 | 1.45 |
| TingwaOld03 | 15.94 | 62.75 | 19.51 | 15.41 | 1.41 |
| TingwaOld04 | 15.06 | 66.39 | 17.28 | 14.57 | 1.35 |
| TingwaCourt04 | 16.26 | 61.51 | 19.40 | 15.72 | 1.44 |

按原始帧时汇总，旧版平均 13.99 毫秒，新版 16.52 毫秒。第一组差 4.37 毫秒，第二组差 0.67 毫秒。新版第二次采集前 250 帧约 17 至 18 毫秒，最后 100 帧约 13 毫秒。相同机位内波动明显，独立进程均值差不能直接归因于瓦面几何。新版四轮的 P95 均超过 60 帧预算，近景仍有优化空间。

另以 `JINCI_BENCH_GPU=1` 开启 GPU 分项计时，单独比较 TingwaOldGPU 与 TingwaCourtGPU。每版保留 400 帧，整帧均值分别 16.07 和 15.88 毫秒，未合入上表。按帧序对齐并剔除任一侧阴影或基础绘制缺失的时间戳后，396 对样本中 ShadowDepths 为 4.78 / 4.65 毫秒，Basepass 为 1.55 / 1.75 毫秒。暂保留投影。后续优先在同一进程切换两种瓦面，分离基础绘制与整机波动。

复测时每次选择新标签，避免覆盖已有记录。

```bash
bash Tools/benchmark.sh TingwaOld05 oldtingwa
bash Tools/benchmark.sh TingwaCourt05 tingwa
JINCI_BENCH_GPU=1 bash Tools/benchmark.sh TingwaOldGPU2 oldtingwa
JINCI_BENCH_GPU=1 bash Tools/benchmark.sh TingwaCourtGPU2 tingwa
```

## 1.131 铜沁 · 北院听瓦同进程对照

沿用 1.130 的 1920 × 1080 固定机位，UE 5.9 Mac Development，Metal。每次启动在同一进程交替切换两种瓦面。先各预热 60 帧，再按 A、B、B、A、B、A、A、B 顺序采集。每段 100 帧，取序号 24 至 95，合计每版每轮 288 帧。逐帧核对相机位置、朝向和段序号，每段开头核对可见数量。切换仅在开发版性能测试中启用。

| 对照 | 轮次 | A 平均帧时 ms | B 平均帧时 ms | A P95 ms | B P95 ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 原砖与听瓦 | Frame01 | 15.058 | 15.624 | 18.20 | 18.36 |
| 原砖与听瓦 | Frame02 | 15.999 | 15.850 | 20.10 | 18.35 |
| 听瓦与铜沁 | Frame01 | 15.790 | 15.749 | 18.29 | 18.16 |
| 听瓦与铜沁 | Frame02 | 16.652 | 16.487 | 19.79 | 19.51 |

第一组将原砖的 60 个部件从庭院批次中单独取出对比 20 块听瓦，主要用于观察波动。两轮帧时差方向相反，未稳定重现 1.130 独立进程测试中的整帧差距。第二组让两套有浮雕的瓦面复用相同的 20 个变换。铜沁近景保留每块 2,088 个三角面，分段由三个减为一个。两轮平均帧时差约 0.10 毫秒，收益较小。两轮铜沁的 P95 均高于 16.67 毫秒，固定近景仍有慢帧。测试没有覆盖不同视距的切换瞬间，不能据此推断整个关卡的帧率。

另开 GPU 分项计时，仅对齐八段均有时间戳的采样位置。下表单位为毫秒。分项计时会增加开销，整帧统计单列。

| GPU01 对照 | 每版分项样本 | A 基础绘制 | B 基础绘制 | A 阴影深度 | B 阴影深度 | A 整帧 | B 整帧 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 原砖与听瓦 | 288 | 1.596 | 1.772 | 4.727 | 4.825 | 16.140 | 16.390 |
| 听瓦与铜沁 | 280 | 1.808 | 1.676 | 4.791 | 4.717 | 16.507 | 15.722 |

以下命令依次复测。每次使用新的标签。普通帧时和 GPU 分项分别使用带有和不带有 `-frame` 的模式，结果保存到 `Saved/TilePair` 或 `Saved/Tongqin`。

```bash
bash Tools/water_pair.sh Frame03 tingwa-frame
bash Tools/water_pair.sh GPU02 tingwa
bash Tools/water_pair.sh Frame03 tongqin-frame
bash Tools/water_pair.sh GPU02 tongqin
```

## 1.132 杏梢 · 北院银杏与池边

2026 年 12 月 16 日，UE 5.9 Mac Development，Metal，1920 × 1080。机位 (−15759, 5510, 3841) 厘米，朝向 (−15058, 4740, 4047)，水平视野 60 度。按下表顺序独立启动四次，每次录制 520 帧，舍弃开头 120 帧。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原版 Old01 | 19.78 | 50.54 | 22.51 | 19.30 | 1.46 |
| 杏梢 Court01 | 20.61 | 48.52 | 23.08 | 20.09 | 1.40 |
| 杏梢 Court02 | 19.11 | 52.32 | 21.23 | 18.65 | 1.46 |
| 原版 Old02 | 19.07 | 52.43 | 20.36 | 18.63 | 1.40 |

步道植被的三角面总数从 1,572,298 增至 1,589,658，增加约 1.1%。仍有 40 组，其中 37 组的几何校验值未变。原版和杏梢两轮的平均帧时分别约 19.43 和 19.86 毫秒。差值约 0.44 毫秒，小于同一版本两次测量间的波动。测试同时切换银杏网格与北池倒影，无法单独归因。新版两轮 P95 均超过 60 帧 / 秒对应的 16.67 毫秒，后续需复测远景枝叶简化及移动时的慢帧。

复测时依次执行，使用未占用的标签。

```bash
bash Tools/benchmark.sh XingshaoOld03 oldxingshao
bash Tools/benchmark.sh XingshaoCourt03 xingshao
```

## 1.133 岸蒲 · 北池长边近景

2026 年 12 月 16 日，UE 5.9 Mac Development，Metal，1920 × 1080。机位 (−13692, 4540, 3660) 厘米，朝向 (−13855, 4697, 3623)，水平视野 57 度。每轮单独启动，记录 520 帧，分析最后 400 帧。原版为 1.132 的杏影水面和四角水草，两版都保留原有银杏网格。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原版 Old01 | 13.35 | 74.93 | 14.72 | 12.82 | 1.42 |
| 岸蒲 Court01 | 12.96 | 77.18 | 13.76 | 12.44 | 1.40 |
| 岸蒲 Court02 | 13.69 | 73.05 | 15.23 | 13.14 | 1.46 |
| 原版 Old02 | 12.91 | 77.48 | 13.67 | 12.38 | 1.38 |

两轮平均帧时从 13.13 增至约 13.33 毫秒。差值约 0.20 毫秒，低于同一版本两轮间的波动。这里同时切换水面材质与植物，无法拆分各自开销。新版两次 P95 都低于 16.67 毫秒，数据只覆盖静止的岸边近景。下表另列银杏冠层机位的复测结果。

步道植被仍为 40 组。第 28 组地被新增 13,128 个顶点和 18,688 个三角面，步道植被总面数从 1,589,658 增至 1,608,346。两次实机拍摄的其余 39 组网格校验值、碰撞状态和远近树冠统计一致。

复测需使用未占用的标签。

```bash
bash Tools/benchmark.sh AnpuOld03 oldanpu
bash Tools/benchmark.sh AnpuCourt03 anpu
```

### 听瓦碑旁的银杏冠层复测

复用 1.132 的树冠机位。保持银杏和光照不变，交替启用原版与岸蒲。每次同样分析 400 帧。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原版 Tree01 | 18.88 | 52.96 | 20.74 | 18.39 | 1.32 |
| 岸蒲 Bank01 | 18.50 | 54.04 | 20.14 | 18.03 | 1.31 |
| 岸蒲 Bank02 | 18.38 | 54.41 | 19.39 | 17.92 | 1.32 |
| 原版 Tree02 | 18.86 | 53.01 | 20.78 | 18.36 | 1.33 |

此机位新版帧时平均低 0.43 毫秒。每版只采两轮且跨进程运行，不能据此判断岸蒲带来稳定提速。新版 GPU 用时仍高于 16.67 毫秒。要区分树叶覆盖、阴影和背景的开销，还需分项计时。

```bash
bash Tools/benchmark.sh AnpuTree03 xingshao
bash Tools/benchmark.sh AnpuBank03 anpucrown
```

## 1.134 剪叶 · 北院树冠的透明边角

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080。复用 1.132 的听瓦碑旁树冠机位 (−15759, 5510, 3841) 厘米，目标 (−15058, 4740, 4047)，水平视野 60 度。两版采用 1.133 岸蒲和相同的林汀树冠材质。每轮独立启动，记录 520 帧，跳过开头 120 帧。

| 顺序 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原版 Old01 | 18.76 | 53.31 | 20.25 | 18.26 | 1.25 |
| 剪叶 Trim01 | 18.74 | 53.35 | 19.91 | 18.26 | 1.25 |
| 剪叶 Trim02 | 18.87 | 52.99 | 20.26 | 18.38 | 1.27 |
| 原版 Old02 | 18.83 | 53.11 | 20.10 | 18.33 | 1.25 |

剪叶两轮平均多用约 0.01 毫秒，低于独立进程之间的波动。新版仍超过 60 帧/秒的 16.67 毫秒预算。另开分项计时，取两次录制相同位置且四项时间戳均有效的 393 帧。全场景基础绘制由 5.023 变为 5.137 毫秒，阴影深度由 3.352 变为 3.442 毫秒，速度缓冲绘制由 1.478 变为 1.506 毫秒，深度预通道均为 1.347 毫秒。不能把纹理坐标面积减少直接换算为 GPU 性能提升。

复拍前后各 360 帧，统计每帧任一颜色通道相差至少 10 级的像素占比。四个镜头中各自最大值为步道 0.0041% 以内、树冠 0.0151% 以内、树下横移 0.0545% 以内、隔池 0.0123% 以内。十组近景叶簇以外的三十组网格和远景校验值一致。

### 杏幕材质实验

原始数组默认关闭多级纹理，南院近 6.74% 的像素超过差异阈值。将数组的多级纹理设置改为与两张源遮罩一致后，通过同机位观感检查，树下横移仍有一帧约 1.25% 的像素达到差异阈值。该实验保持开发开关关闭。旧数组的性能采集不用于评价新版。复测以下命令时换用新的标签，最后两条使用同一进程的八段交替采样，仅切换材质。

```bash
bash Tools/benchmark.sh JianyeOld03 anpucrown
bash Tools/benchmark.sh JianyeTrim03 jianye
JINCI_BENCH_GPU=1 bash Tools/benchmark.sh JianyeOldGPU02 anpucrown
JINCI_BENCH_GPU=1 bash Tools/benchmark.sh JianyeTrimGPU02 jianye
bash Tools/water_pair.sh Frame05 xingmu-frame
bash Tools/water_pair.sh GPU04 xingmu
```

## 1.135 莲脉 · 北池浮叶与水面接触

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080。沿用岸蒲机位 (−13692, 4540, 3660) 厘米，目标 (−13855, 4697, 3623)，水平视野 57 度。两版均启用剪叶，每轮独立启动，记录 520 帧并分析最后 400 帧。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原浮叶 Old01 | 13.14 | 76.11 | 13.81 | 12.66 | 1.35 |
| 莲脉 Court01 | 13.31 | 75.14 | 14.11 | 12.80 | 1.37 |
| 莲脉 Court02 | 13.22 | 75.64 | 13.99 | 12.71 | 1.36 |
| 原浮叶 Old02 | 13.21 | 75.70 | 14.01 | 12.72 | 1.36 |

新版两轮平均帧时比原版增加约 0.09 毫秒，与新版两轮间的波动相当。新版 P95 最高 14.11 毫秒，低于 60 帧/秒对应的 16.67 毫秒。这组数据只覆盖固定近岸机位，无法单独归因于网格或水面材质，也不能代表整段游玩表现。

步道植被仍为 40 组，共 1,619,578 个三角面。第 28 组地被新增 6,048 个顶点、11,232 个三角面，其余 39 组网格校验值一致。浮叶接触区域复用原有纹理，在每丛叶片附近计算三次距离。两版都保留 43,680 个近景叶簇的裁边和原有远景树冠。

复测时为四次启动分别取未使用过的标签。

```sh
bash Tools/benchmark.sh LianmaiRepeatOld01 oldlianmai
bash Tools/benchmark.sh LianmaiRepeatCourt01 lianmai
bash Tools/benchmark.sh LianmaiRepeatCourt02 lianmai
bash Tools/benchmark.sh LianmaiRepeatOld02 oldlianmai
```

## 1.136 蒲矶 · 北池半浸卵石和石缝低芽

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080。沿用莲脉机位 (−13692, 4540, 3660) 厘米，目标 (−13855, 4697, 3623)，水平视野 57 度。两版均启用莲脉水面和剪叶树冠。每轮单独启动，采集 520 帧，去掉开头 120 帧，分析其余 400 帧。

| 轮次 | 平均帧时 ms | 帧 / 秒 | P95 ms | GPU ms | 游戏线程 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 莲脉 Old01 | 12.39 | 80.71 | 13.66 | 11.87 | 1.31 |
| 蒲矶 Court01 | 12.93 | 77.32 | 15.43 | 12.41 | 1.50 |
| 蒲矶 Court02 | 12.71 | 78.65 | 14.38 | 12.04 | 1.37 |
| 莲脉 Old02 | 12.32 | 81.14 | 13.55 | 11.84 | 1.31 |

两轮平均帧时从约 12.36 增至 12.82 毫秒，按表中四次读数计算，增加约 0.47 毫秒。新版两轮 P95 均低于 16.67 毫秒，较旧版分别上升 1.77 和 0.83 毫秒。本次同时加入卵石与风动短叶，只测了固定近岸视角。后续若继续加密岸边细节，应先复测侧向移动时的开销。

另看首次创建步道植被的耗时，四轮基准按上表顺序为 53.37、73.65、84.60、59.32 毫秒。新旧复拍时分别为 50.56、54.95 毫秒。完整流程截图测试中有一次达到 167.23 毫秒，其中组件注册占 159.18 毫秒。各次启动波动较大，现有数据不足以把这次尖峰归因于新增网格。后续应单独测量首次进院的组件注册与可见帧时，避免稳定帧率掩盖进场停顿。

北池八丛蒲草新增 96 块石头与 160 片短叶。第 28 组地被增加 4,160 个顶点、5,760 个三角面，第 29 组增加 5,856 个顶点、10,368 个三角面。步道植被仍为 40 组，共 1,635,706 个三角面。其余 38 组校验值及远景树冠校验值一致，沿用原碰撞设置和纹理。

以未使用过的标签执行复测。

```sh
bash Tools/benchmark.sh PujiRepeatOld01 oldpuji
bash Tools/benchmark.sh PujiRepeatCourt01 puji
bash Tools/benchmark.sh PujiRepeatCourt02 puji
bash Tools/benchmark.sh PujiRepeatOld02 oldpuji
```

## 1.137 预荫 · 主庭院首次进入山门

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。上一版完整流程出现过一次 167.23 毫秒的步道植被创建。为分开观察首次创建和随后几帧的等待，本轮从主庭院启动，关闭输入和存档，运行 120 帧后调用正常的 `OpenApproach(false)`，把玩家放在山门 (−30400, 0)。保持默认相机和真实时间。每轮独立启动，UE CSV 共 220 帧，保留过渡前 10 帧、切换帧和后 20 帧。

先测试过 UE 的批量组件注册。在相同的两轮对照中，原版注册分别为 50.59、65.96 毫秒，批量注册并提前选取投影后为 53.86、83.53 毫秒。最终保留普通注册，提前选取投影，并延后创建视距与投影范围以外的渲染数据。下表只列最终实现和同一次构建的原版对照，单位均为毫秒。

| 轮次 | 生成与等待 | 网格写入 | 注册 | 植被创建合计 | 切换帧间隔 | 后 20 帧最大间隔 | 切换及后 20 帧累计 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 蒲矶 Old01 | 1.42 | 0.59 | 51.35 | 53.60 | 215.21 | 736.44 | 1714.58 |
| 预荫 Court01 | 1.34 | 1.14 | 22.20 | 26.00 | 186.42 | 747.84 | 1695.17 |
| 预荫 Court02 | 1.59 | 0.67 | 15.54 | 18.09 | 265.02 | 795.60 | 1809.03 |
| 蒲矶 Old02 | 1.46 | 0.66 | 51.55 | 53.99 | 240.43 | 719.81 | 1804.86 |

- 两轮平均注册从 51.45 降至 18.87 毫秒，约减少 63%。植被创建合计从 53.80 降至 22.05 毫秒。山门视角保留 8 组投影，首次设置后重复修改投影的组件由 32 个减至 0 个。40 组组件均已注册，26 组暂不显示。
- 进场仍会卡顿。切换及后 20 帧累计平均约为 1760 和 1752 毫秒，差距小于轮间波动。游戏线程的连续 Tick 间隔包含后续渲染等待，不等同于显示器呈现时间。用 UE CSV 的 FrameTime 和相机位置另行核对了切换时刻及最大间隔。
- 四轮最高峰都出现在切换后第 2 帧。CSV 中游戏线程事件等待约 712 至 790 毫秒，渲染线程事件等待约 708 至 784 毫秒，两者并发，不能相加。切换帧另有约 66 至 94 毫秒用于等待异步加载完成。第 6 帧还出现约 319 至 327 毫秒的长帧，并记录 32 至 34 次渲染管线状态缓存未命中。仅凭这些计数无法判定两个长帧的根因。后续需分别追踪资源加载、Metal 管线创建和线程等待。

在 1400 × 850 的完整流程截图中，预荫版首次步道植被注册用时 48.49 毫秒，同一构建关闭预荫后补拍为 131.80 毫秒。每版各一次，采集负载和切换时刻与固定测试不同，未合并统计。山门截图名为 `JinCi_Mountain`，两次复拍的临时提示显示时间不同。对照中山门门洞内的远树、近处地被与路面投影均可见。截图流程跳转到水镜台、北院和南院时分别启用 22、3、1 组。键鼠常规和潜行路线均分 26 次逐组启用。

从工程根目录执行 `bash Tools/yuyin_entry.sh EntryRepeat01`，使用未占用的标签。脚本调用[进场检查](../Tools/yuyin_check.py)，核对区域顺序、网格数量、投影与镜头位置，把 31 个过渡帧的计数保存到 `Saved/Yuyin/EntryRepeat01/*.frames.csv`。旧版对照使用 `-JinCiOldYuyin`。生成的日志和帧数据仅保存在本机。

## 1.138 首景 · 九池材质与切换后的长帧

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。沿用预荫的主庭院到山门测试，玩家输入和存档关闭。每轮先等主庭院运行 120 帧，再切到山门。新旧版本来自同一构建，均使用预荫的首帧投影与显隐设置。每组以旧、新、新、旧的顺序分别启动四个进程。

### 备用水面按需加载

此前步道创建时先请求含芳、溪砾水面，最终用带水岸距离纹理的秋影水面覆盖。首景版先检查现行水面是否可用。正常进场的两项备用材质请求均由一次降为零。日志只统计步道主动发起的请求，无法据此推断其他资源的间接依赖。

下表单位为毫秒。加载等待取 UE CSV 的 `Exclusive/GameThread/FlushAsyncLoading`，已包含在切换帧内。切换帧、峰值与累计取相邻游戏 Tick 的间隔，累计包含切换帧及之后 20 帧。读图、主庭院预运行与进程启动另计。

| 组别 | 版本 | 加载等待 | 切换帧 | 后 20 帧峰值 | 累计 |
| --- | --- | ---: | ---: | ---: | ---: |
| water01 | Old01 | 84.12 | 143.22 | 596.80 | 1528.30 |
| water01 | Court01 | 67.04 | 139.48 | 489.18 | 1276.25 |
| water01 | Court02 | 69.33 | 151.05 | 569.66 | 1301.92 |
| water01 | Old02 | 88.28 | 184.88 | 512.43 | 1317.54 |
| water02 | Old01 | 89.56 | 137.89 | 494.17 | 1430.51 |
| water02 | Court01 | 100.62 | 207.68 | 656.40 | 1545.27 |
| water02 | Court02 | 71.76 | 118.95 | 469.58 | 1182.32 |
| water02 | Old02 | 89.20 | 135.15 | 484.53 | 1346.34 |

旧版和新版各四次。切换帧加载等待平均从 87.79 降到 77.19 毫秒，整帧间隔平均从 150.29 升到 154.29 毫秒。累计从 1405.67 降到 1326.44 毫秒。第二组 Court01 进场前的帧间隔中位数已达 33.20 毫秒，进场后也最慢。保留这次记录。两组波动大，无法确认整体进场有稳定提速。

八次峰值都在切换后第 2 帧。新版峰值为 470 至 656 毫秒，游戏线程事件等待约 469 至 652 毫秒，渲染线程事件等待约 460 至 649 毫秒，两者重叠。另一次独立采样中，渲染线程在更新场景时等待 RHI 任务，工作线程在缓存网格绘制命令、提交着色器任务和预处理着色器。采样会改变时序，未纳入表格。还需用时间线确认哪个任务占据关键路径。以上数据来自开发版编辑器的 `-game` 进程，不能推断发行包的表现。

### 同机位检查

新旧版本使用独立的 `-UserDir`，都开启 `-JinCiPortraits -JinCiXingshaoStudy -JinCiPujiStudy -JinCiVerifyBeds` 并固定 30 帧步进。仅旧版增加 `-JinCiOldShoujing`。各拍 4 段北池画面和南院对照，分辨率为 1280 × 800。两版的 5 个机位、40 组步道植被网格和远景树冠校验值一致。复查蒲草根部、岸线、浮叶接触和远岸树影，未发现缺失。逐帧对照 360 对北池图与 1 对南院图，按 0 到 255 的 RGB 通道计算，单帧平均绝对误差均低于 0.004。共 9 个通道采样相差至少 10，最大相差 15。

另按正常流程复拍 41 张截图，山门、水镜台、北院与南院的平均绝对误差分别为 4.46、0.72、0.65、0.72。山门灯罩边缘和地面阴影的清晰度有差别。普通流程未固定渲染历史，不能据此判断画质改善。键鼠常规与潜行路线共创建步道 12 次，均未请求两种备用材质。

### 开发对照与复测

提前加载使用 [FirstSteps.cpp](../Source/JinCi/FirstSteps.cpp) 中的 21 项资源清单。它包括当前步道所需的水面、铺石、屋檐、灯具、植物、量杯和听瓦声音。进入关卡时提交一次异步请求，步道第一次创建完成后释放句柄。仅在非发行构建同时提供 `-JinCiEntryProbe` 与 `-JinCiShoujingWarm` 时启用。常规启动与读档均不开启。

最终开发开关下复测四次。旧版两次切换帧为 122.25、154.50 毫秒，后续峰值为 534.09、471.82 毫秒。两次提前加载均在进场前完成 21 项，切换帧的加载等待为零，切换帧缩短至 86.86、87.53 毫秒，后续峰值增至 619.38、614.01 毫秒。虽然这组的 21 帧累计从 1262、1204 降至 1165、1169 毫秒，但两组早期试验的预加载峰值还达到过 789 至 1019 毫秒。保留按需加载，避免把更重的停顿移到玩家开始移动时。

[检查脚本](../Tools/yuyin_check.py)按日志中的帧号对齐 UE CSV，核对相机位置、切换时间、加载请求、九池材质、量水池与北池专用效果。模拟降级时还核对 45 组浮叶、距离纹理与两种岸石状态。每次启动写入独立日志和 31 帧的数据。以下各次复测需使用未占用的标签。

```sh
bash Tools/yuyin_entry.sh --shoujing WaterRepeat01
bash Tools/yuyin_entry.sh --warm WarmRepeat01
bash Tools/yuyin_entry.sh --fallback FallbackRepeat01
```

`--shoujing` 比较预荫与首景，`--warm` 比较预荫与开启 21 项预加载的首景。两组旧版均用 `-JinCiOldShoujing`。不要直接相减两组差值来估算单项收益。`--fallback` 跳过当前水面或前两级水面的加载以测试备用路径。详情见[水面切换规则](GardenLife.md)。

## 1.139 蒲穗 · 听瓦池的长叶与穗头

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。相机位于 (−13692, 4540, 3660)，看向 (−13855, 4697, 3623)，水平视场角 57 度。使用同一构建交替开启和关闭蒲穗。每次独立启动记录 520 帧，跳过前 120 帧后统计 400 帧。

| 轮次 | 平均帧时（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 首景 Old01 | 12.80 | 78.14 | 13.54 | 12.31 | 1.37 |
| 蒲穗 Court01 | 12.51 | 79.92 | 13.31 | 12.02 | 1.41 |
| 蒲穗 Court02 | 12.95 | 77.24 | 14.22 | 12.46 | 1.37 |
| 首景 Old02 | 13.10 | 76.31 | 14.51 | 12.61 | 1.39 |

两轮平均帧时分别为 12.95 和 12.73 毫秒。差值 0.22 毫秒小于同版两次采样的差值。当前结果仅覆盖北池固定近景，未能证明整体性能改变，也没有测量山门切换时的长帧。

第 28 组地被增加 1,305 个顶点与 2,088 个三角面，步道植被总量由 1,635,706 增至 1,637,794 个三角面，约增加 0.13%。40 组中其余 39 组与远景树冠的网格校验值保持一致。地被仍分为 10 组，校验时未发现异常法线、退化面或新增碰撞。

复拍采用四个北池机位各 90 帧，加一张南院对照。初版主穗在贴水近景超出画面上沿。调整主穗高度后，连续 90 帧中两个穗头均完整入画。对 1280 × 800 的新旧画面做差，在穗头窗口内统计明显变化像素的横向重心，两穗的移动范围分别为 16.44 与 14.84 像素。该数值包含光照及轮廓变化。听瓦碑、浮叶和池心树影在对应机位通过遮挡检查。

在工程根目录使用未占用的标签复测。短片保存在 `Saved/Pusui/BankRepeat01`，每段 12 秒。对照短片左侧为首景，右侧为蒲穗。

```sh
bash Tools/pusui_study.sh BankRepeat01
bash Tools/benchmark.sh PusuiRepeatOld01 oldpusui
bash Tools/benchmark.sh PusuiRepeatCourt01 pusui
bash Tools/benchmark.sh PusuiRepeatCourt02 pusui
bash Tools/benchmark.sh PusuiRepeatOld02 oldpusui
```

## 1.140 穗波 · 北池水面上的蒲穗倒影

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。沿用蒲穗固定近岸机位，旧版和新版使用同一构建，只有北池水面材质不同。每次独立启动采集 520 帧，去掉前 120 帧。两版步道植被均为 40 组，共 1,637,794 个三角面。

| 轮次 | 平均帧时（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 蒲穗 Old01 | 13.24 | 75.55 | 14.73 | 12.73 | 1.41 |
| 穗波 Court01 | 13.32 | 75.07 | 14.75 | 12.83 | 1.35 |
| 穗波 Court02 | 13.18 | 75.90 | 14.44 | 12.69 | 1.35 |
| 蒲穗 Old02 | 13.10 | 76.35 | 14.10 | 12.61 | 1.39 |

两次配对的平均帧时都增加 0.08 毫秒。旧版两轮平均为 13.17 毫秒，新版为 13.25 毫秒。GPU 时间平均增加 0.09 毫秒。固定视角下测得的差值小于同版两次采样的差值。未测试镜头极低、画面几乎全部为水面时的成本。

另在 1280 × 800、固定 30 帧步进下复拍。核对两版九根茎秆的位置、40 组网格与远景树冠校验值。四个镜头共 360 对画面逐帧比较，判据为 RGB 任一通道相差至少 10。贴水画面变化像素占 0.317% 至 0.339%，横移时为 0.221% 至 0.479%。在贴水机位第 655 至 718 行取两个茎影窗口，90 帧中横向重心的跨度为 4.91 与 9.27 像素，相邻帧最大步长为 0.25 与 0.37 像素。窗口测得的是局部投影移动。远处树影、近处浮叶和南院对照通过遮挡检查。

使用未占用的标签在项目根目录复测。水面采样与降级细节见[北池蒲穗倒影](GardenLife.md)。

```sh
bash Tools/pusui_study.sh --suibo BankRepeat01
bash Tools/benchmark.sh SuiboRepeatOld01 oldsuibo
bash Tools/benchmark.sh SuiboRepeatCourt01 suibo
bash Tools/benchmark.sh SuiboRepeatCourt02 suibo
bash Tools/benchmark.sh SuiboRepeatOld02 oldsuibo
```

## 1.141 叶映 · 北池长叶和岸石倒影

2026 年 12 月 17 日，UE 5.9 Mac Development，Metal，1920 × 1080 窗口。沿用穗波近岸视角。两版使用同一构建，按旧、新、新、旧各启动一次，每次记录 520 帧并跳过前 120 帧。

| 轮次 | 平均帧时（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 穗波 Old01 | 12.27 | 81.50 | 12.69 | 11.80 | 1.27 |
| 叶映 Court01 | 12.32 | 81.17 | 12.80 | 11.84 | 1.26 |
| 叶映 Court02 | 12.33 | 81.08 | 12.86 | 11.85 | 1.26 |
| 穗波 Old02 | 13.50 | 74.06 | 15.10 | 12.95 | 1.44 |

旧版两轮平均帧时相差 1.23 毫秒。第一对采样中新版平均帧时增加 0.05 毫秒，第二对减少 1.17 毫秒。保留全部读数，无法判定整体性能改善。新材质增加一张 2048 × 4096 的覆盖图，在可见区域读取相邻四个视图。纹理资产文件约 1.66 MiB，材质资产约 74 KiB。未测设备端纹理驻留量。游戏中没有新增场景捕获相机、网格组件或碰撞体。

两版各拍摄 360 帧北池画面与一张南院对照。步道的 40 组植被网格、远景树冠及九根茎穗坐标均一致。按 RGB 任一通道相差至少 10 统计，贴水近景有 7.481% 至 7.670% 的像素明显变化，横移时为 2.645% 至 7.383%。两组镜头中变化面积占比的相邻帧最大差分别为 0.0373 和 0.418 个百分点。该指标用于检查大面积突变，无法排除局部细叶的闪烁。跨池远望时变化占比约为 0 至 0.002%，玩家路线全景的差别也很小。听瓦碑、浮叶中心、池心树影和南院对照通过检查。

在工程根目录使用未占用的标签复测。[网格导出和方向采样](GardenLife.md)记录了数据生成过程。

```sh
bash Tools/pusui_study.sh --yeying BankRepeat01
bash Tools/benchmark.sh YeyingRepeatOld01 oldyeying
bash Tools/benchmark.sh YeyingRepeatCourt01 yeying
bash Tools/benchmark.sh YeyingRepeatCourt02 yeying
bash Tools/benchmark.sh YeyingRepeatOld02 oldyeying
```

## 1.142 阶柏 · 听瓦院登亭台阶旁的老柏

2026 年 12 月 17 日，Mac Development，Metal，1920 × 1080 窗口。观察点为 (−16210, 5490, 3790) 厘米，朝向 (−15035, 6760, 4130)，水平视角 60°。每轮单独启动 UE 5.9，采集 520 帧，跳过前 120 帧。开发开关仅改变台阶旁的低枝，两个版本都启用叶映水面。

| 轮次 | 平均帧时（毫秒） | 帧 / 秒 | P95（毫秒） | GPU（毫秒） | 游戏线程（毫秒） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 叶映 Old01 | 16.34 | 61.20 | 17.92 | 15.86 | 1.42 |
| 阶柏 Court01 | 16.24 | 61.58 | 17.18 | 15.71 | 1.40 |
| 阶柏 Court02 | 16.36 | 61.14 | 17.91 | 15.88 | 1.39 |
| 叶映 Old02 | 16.16 | 61.87 | 17.56 | 15.70 | 1.38 |

两次平均帧时的均值从 16.25 变为 16.30 毫秒，差距比两版各自的轮间波动更小。该机位的 P95 超过 60 帧每秒对应的 16.67 毫秒。步道近景共 1,646,822 个三角面，比上版多 9,028 个。远景叶簇切换时额外减少 3,360 个三角面。十组远景树冠的网格缓冲统计从 20,966,400 增至 21,772,800 字节。

[实机复拍](GardenLife.md)采用 1280 × 800 分辨率，两版同机位各取 360 帧。按任一 RGB 通道差值至少为 10 统计，玩家机位每帧有 1.276% 至 1.287% 的像素明显变化，台阶全景为 7.237% 至 7.480%，横移为 22.449% 至 33.336%，树下仰视为 37.870% 至 38.420%。听瓦碑、听音砖和角色所在区域的变化占比均低于 0.2%。南院对照通过，40 组步道网格仅第 34 和 35 组发生变化。

### 从主庭院首次切入山门

使用同一个程序分别启动四次，顺序和上表相同。下表各项单位为毫秒。事件由 UE 的进场探针计时，峰值帧的游戏线程和渲染线程等待来自同一帧的 CSV 采样，二者会重叠。

| 轮次 | 步道植被创建 | 切入帧 | 随后 20 帧的最长间隔 | 峰值帧游戏线程等待 | 峰值帧渲染线程等待 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 叶映 Old01 | 12.20 | 156.79 | 480.91 | 479.59 | 469.13 |
| 阶柏 Court01 | 12.07 | 158.59 | 469.68 | 468.45 | 458.50 |
| 阶柏 Court02 | 13.54 | 160.18 | 478.69 | 477.55 | 468.42 |
| 叶映 Old02 | 12.24 | 155.10 | 467.76 | 466.56 | 457.72 |

四轮均在切入后的第 2 帧出现峰值。首帧启用 8 组投影，26 组延迟注册。两版均存在接近半秒的停顿，当前计时只能定位到等待集中的帧，尚未确定触发等待的渲染工作。定位时优先跟踪切入后第 2 帧的渲染线程及 GPU 提交时间。

在工程根目录使用空闲标签复测。

```sh
bash Tools/benchmark.sh JiebaiRepeatOld01 oldjiebai
bash Tools/benchmark.sh JiebaiRepeatCourt01 jiebai
bash Tools/benchmark.sh JiebaiRepeatCourt02 jiebai
bash Tools/benchmark.sh JiebaiRepeatOld02 oldjiebai
bash Tools/yuyin_entry.sh --jiebai GateRepeat01
```

## 1.143 分进 · Mac 山门进场

[Mac 配置](../Config/Mac/MacEngine.ini)将游戏的 `r.AsyncPipelineCompile` 设为 2。预编译请求仍可异步执行，绘制时临时需要的管线状态可直接创建。交互式编辑器的 `SystemSettingsEditor` 保留值 1。未改变材质、植被密度、视距、投影或其他平台的配置。

### 时间线诊断

本机 UE 5.9 的 `Runtime/RHI/Private/PipelineStateCache.cpp` 中，`FCompilePipelineStateTask::GetDesiredThread` 将 Mac 异步管线创建任务送入后台队列。`Runtime/Engine/Private/ShaderCompiler/ShaderCompilerJobCache.cpp` 中的着色器预处理也使用后台工作线程。比较两次 Unreal Insights 记录，均启用 `-trace=cpu,frame,bookmark,log,gpu,task -statnamedevents`。以下计时来自单独的诊断进程，未混入下方性能对照。

| 相对切入帧 | 渲染帧编号 | 原渲染帧长 | 原显式等待 | 新渲染帧长 | 新显式等待 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 第 2 帧 | 122 | 472.95 | 463.18 | 6.95 | 0.49 |
| 第 6 帧 | 126 | 169.40 | 166.59 | 23.91 | 未记录 |

单位为毫秒。按 `Rendering Frames` 时间段统计渲染线程的 `Explicit wait for tasks` 事件。旧版第 122 渲染帧中，`FScene_UpdateAllPrimitiveSceneInfos` 占 463.55 毫秒，同期两条后台线程执行的 80 个 `ShaderJobTask` 合计约 943 毫秒线程时间。四个 `FCompilePipelineStateTask` 合计仅约 1.31 毫秒。新版该帧仍在做着色器预处理，未记录异步管线创建任务。结果支持后台任务排队拖延了场景更新的判断。不能把不同线程的时间相加当作玩家等待时长。

### 主庭院切入山门

2026 年 12 月 17 日，Mac Development，Metal，1920 × 1080，窗口模式，关闭垂直同步和帧率上限。每次独立启动 UE 的 `-game` 进程，读取实际生效的管线设置。两版都使用 1.142 的柏树、叶映水面和相同的 40 组植被。在主庭院稳定运行后由测试镜头切入山门，不读取玩家存档。使用 UE CSV 的 FrameTime，单位为毫秒，以第 122 个索引为切入帧，核对游戏线程的切换日志和相机位置。

| 轮次 | 切入帧 | 第 2 帧 | 第 6 帧 | 第 1 至 20 帧峰值 | 含切入帧的 21 帧累计 | 后续 77 帧峰值 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 原设置 Old01 | 147.23 | 475.78 | 176.09 | 475.78 | 1279.89 | 35.65 |
| 分进 Court01 | 147.91 | 7.64 | 24.54 | 25.88 | 593.35 | 28.71 |
| 分进 Court02 | 200.89 | 7.22 | 25.44 | 25.44 | 643.11 | 44.30 |
| 原设置 Old02 | 147.39 | 482.49 | 178.44 | 482.49 | 1266.95 | 34.47 |

两次 21 帧累计的均值从 1,273.42 降至 618.23 毫秒，约减少 51%。切入帧本身仍需 148 至 201 毫秒。较快和较慢的两轮均保留。观察结束前没有再次出现约半秒的长帧。

### 直接启动旅程菜单

正常新旅程会在启动时直接创建山门。另用四个独立的用户目录进入旅程选择界面，关闭声音，无输入，保持相同分辨率和帧率设置。每次记录 220 帧。首个 CSV 样本包含引擎启动开销，单列为秒。其余列以毫秒计。

| 轮次 | 起始样本（秒） | 第 1 帧 | 第 2 至 20 帧累计 | 第 21 至 219 帧峰值 | 第 21 至 219 帧中位数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原设置 Old01 | 14.14 | 486.78 | 971.14 | 28.81 | 24.79 |
| 分进 Court01 | 14.60 | 465.71 | 568.50 | 33.93 | 25.19 |
| 分进 Court02 | 14.65 | 469.86 | 481.56 | 100.98 | 25.61 |
| 原设置 Old02 | 14.57 | 423.86 | 918.15 | 29.35 | 24.76 |

菜单第 1 帧仍有明显等待。Court02 在第 35 帧还有一次 100.98 毫秒的停顿。无法据此确认整个冷启动加快。按需创建管线也可能在其他场景首次绘制时增加开销。以上测试仅覆盖本机开发环境，未验证打包版本、其他设备和编辑器内播放。

### 复测

使用两个未占用的标签。每组的原设置通过 `-ini:Engine:[SystemSettings]:r.AsyncPipelineCompile=1` 恢复，新设置直接读取项目配置。[检查脚本](../Tools/fenjin_check.py)核对镜头、光照、水面、全量植被和完整帧序列。每次将不含启动元数据的计时另存到 `Saved/Fenjin/标签/*.window.csv`。早先的 `yuyin_entry.sh` 保留原设置，供旧版复测。

```sh
bash Tools/fenjin_study.sh gate GateRepeat01
bash Tools/fenjin_study.sh menu MenuRepeat01
```

## 1.144 初见 · 旅程选择与独立试玩

### 从山门看进院内

原来的跟随视角把“晋”字压在左侧旅程卡下，角色鞋尖露在面板底边。第一版抬高镜头后，匾额完整了，却又遮住水镜台。最后把镜头放在山门出生点后方 220 厘米、右侧 220 厘米、地面上方 290 厘米，向左转 35°，仰角 7°，水平视场 82°。左边选择旅程，右边可以从檐下看到水镜台和石路。

[角色镜头](../Source/JinCi/Court.cpp)只在山门出生点两米内、从开场进入旅程册时覆盖最终取景。沿用游戏光照和真实场景，保留相机臂、控制器朝向和角色坐标。首次选择时的覆盖确认沿用开场机位。游戏中按 P 打开旅程册或重新确认时保留游玩机位。[存档回归](../Source/JinCi/ArchiveRoute.cpp)用键盘输入在独立测试槽选择新旅程、重开菜单、确认并取消，逐步比较实际取景与默认跟随取景。

### 启动时在等什么

本机 Mac Development 的精细关卡以 `-game` 直接启动。Unreal Insights 的一次原始记录中，首个游戏帧为 456.92 毫秒，其中 Python 插件的启动脚本占 241.22 毫秒。跳过脚本后，另一次记录为 243.27 毫秒，其中 Slate 清理字体缓存仍耗时 223.13 毫秒。启动期间还有约 2 秒的同步资产查找。单次带跟踪的记录只用于定位，下面用关闭跟踪的多次测试比较启动策略。

[独立试玩脚本](../Tools/standalone.sh)为试玩、分段练习和对应的流程、存档、结局、截图检查添加 `-DisablePython`。不修改插件、编辑器、资产生成、工程配置或玩家存档。需要在独立进程内执行 Python 时，用 `JINCI_PLAY_TOOLS=1 bash Tools/jinci.sh play`。MCP 服务启动记录也在检查范围内，未验证服务端所有工具调用。

### 复测开场

```sh
bash Tools/chujian_study.sh MenuRepeat01
python3 -B Tools/chujian_check.py MenuRepeat01
```

选一个未用过的目录名。每次启用独立用户目录，关闭声音和垂直同步，不限帧，1920 × 1080，Metal，保留 `r.AsyncPipelineCompile=2`。六次启动按正序再逆序进行。Full 保留完整启动脚本，Sync 是默认试玩，Play 是额外加上 `-AssetGatherSync=false` 的实验组。检查器核对实际命令行、脚本执行、资产扫描完成、镜头、山门光照、植被、水面及连续的 220 帧。CSV 第 0 个样本含引擎启动开销，单独计时。第 1 个游戏帧的耗时不能用来推算从点击启动到看到菜单的时间。

2026 年 12 月 17 日，使用最终机位，以下均为毫秒。三个方案均在同一台 Mac 上各启动两次。

| 样本 | 起始样本 0 | 游戏帧 1 | 1 至 20 累计 | 21 至 219 峰值 | 21 至 219 中位数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full01 | 14174.29 | 429.20 | 837.56 | 88.32 | 19.88 |
| Sync01 | 13158.13 | 214.67 | 648.39 | 89.59 | 19.91 |
| Play01 | 12259.15 | 228.91 | 1176.70 | 86.84 | 19.89 |
| Play02 | 12547.99 | 188.80 | 1109.07 | 88.06 | 19.78 |
| Sync02 | 14050.41 | 219.13 | 663.46 | 88.38 | 19.90 |
| Full02 | 14611.84 | 461.89 | 851.75 | 88.14 | 19.84 |

跳过 Python 后，首个游戏帧的均值从 445.55 降到 216.90 毫秒，前 20 帧累计均值从 844.66 降到 655.93 毫秒。异步扫描压缩了起始样本，但菜单前 20 帧累计升到 1142.89 毫秒，因此保留同步扫描。后续约 90 毫秒的峰值还在。样本量有限，未实测打包版、编辑器内播放和其他硬件。

### 开场植被仍有短暂灰色

在独立空存档目录中按同一机位截取 1920 × 1080 的普通游戏帧。第 9 帧水镜台前的树冠偏灰，瓦面和木纹细节较少。第 126 帧已看到绿色枝叶和木纹。两个时间点无法确定恢复的具体帧或根因。此现象仍需追踪。

复现时另开一次试玩，避免截图干扰计时。用 `-UserDir` 指向未使用的测试目录，加 `-RenderOffscreen -benchmark -fps=30 -seconds=6`，以普通 `Shot` 命令分别延迟 8 和 125 个游戏帧。下列 Bash 参数可直接加入启动命令。UE 的 `r.HighResScreenshotDelay` 在截图内部重复绘制，无法代替游戏帧推进。

```bash
"-ExecCmds=$(printf 'defer %.0s' {1..8})Shot filename=Early -nosuffix,$(printf 'defer %.0s' {1..125})Shot filename=Late -nosuffix"
```

## 1.145 翠色 · 山门树冠初显

### 开场先看到什么

在旅程册右侧的门洞里，水镜台前的柏树和左侧黄叶在最初几帧曾呈灰色。山门第 1 帧已经建好 40 组植被。分别用 `-NoTextureStreaming` 和 `-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False` 做单独试验，第 3 帧两个区域都仍偏灰。强制等到古柏材质完成能让柏树提前显色，但在一次试验中两个材质合计阻塞约 3.09 秒，黄叶仍灰。单独等黄叶所在的程序化植被层则只改善黄叶。

[进入旅程册](../Source/JinCi/Court.cpp)时，[园林组件](../Source/JinCi/GardenLife.cpp)从现有古柏网格的两个材质槽和程序化树冠取出材质，跳过已完成或正在编译的资源，向 UE 请求后台着色器编译。只在 Mac 编辑器可执行文件的独立试玩开场运行。没有在每帧、重新开册或从侧门返回时重复请求。普通编辑器、无渲染测试和打包版沿用原流程。不开全场景同步等待，保留纹理流送。

### 同机位实测

2026 年 12 月 17 日，Mac Development，Metal，1920 × 1080，独立空用户目录。四次启动按原版、新版、新版、原版排列。以普通游戏帧的 `Shot` 采样，不改变相机、树木分布、灯光、碰撞和风动。绿色区为画面左上起算的 x 1270 至 1439，y 565 至 647，黄叶区为 x 1106 至 1147，y 566 至 619。树干取 x 1338 至 1367，y 657 至 693，比较红蓝通道均值之差。像素数量用于识别近灰画面，不能表示叶片数量或几何精度。

| 第 3 帧，两次结果相同 | 古柏绿色像素 | 黄叶像素 | 树干红蓝差 |
| --- | ---: | ---: | ---: |
| 原版 | 2 | 6 | 2.72 |
| 翠色 | 5681 | 1275 | 21.55 |

[图像检查](../Tools/cuise_check.py)也读取第 9、18、33、61、126 帧。第 126 帧按原版和新版一一配对，全图 RGB 每通道平均绝对差分别为 0.0007 和 0.0008，范围为 0 到 255。两版均保留 20 株无阻挡古柏、40 组植被及 9 个水池。最早采样为第 3 帧，无法证明前两帧一定显色。第 3 帧的叶缘和灯笼边缘仍比稳定画面粗糙。

### 无截图帧时

同机位另开四个独立进程，窗口模式，关声音和垂直同步，不限帧，保留管线模式 2，每次 220 帧。排除包含引擎启动时间的 CSV 第 0 个样本。表内单位为毫秒。

| 启动 | 第 1 帧 | 第 1 至 20 帧累计 | 第 21 至 219 帧峰值 | 后段中位数 |
| --- | ---: | ---: | ---: | ---: |
| 原版 01 | 215.70 | 609.03 | 89.02 | 19.89 |
| 翠色 02 | 219.13 | 688.18 | 90.26 | 19.87 |
| 翠色 03 | 206.67 | 640.08 | 90.93 | 19.83 |
| 原版 04 | 198.56 | 594.81 | 90.94 | 19.92 |

计时组两次提交后台请求分别耗时 2.52 和 2.44 毫秒，这只是提交时间。第 1 帧均值由 207.13 变为 212.90 毫秒，前 20 帧累计均值由 601.92 变为 664.13 毫秒。第 17 帧原版约 39 和 47 毫秒，新版约 85 和 60 毫秒。之前同时准备五种材质的单独实验中，前 20 帧累计均值为 694.15 毫秒，同组原版为 607.38 毫秒。最终保留三种直接可见的材质，地被和较小的树干保持原有加载时机。每组样本较少，不能推断未命中缓存时的表现或其他硬件上的开销。

第 17 帧的渲染线程可见性等待（`Exclusive/RenderThread/EventWait/Visibility`）为原版 34.85、41.53 毫秒和新版 79.79、54.40 毫秒。同期 GPU 仅为 22.29 至 23.16 毫秒。后段约 90 毫秒的峰值出现在原版第 41、40 帧和新版第 24、28 帧。其中渲染图执行（`RDG_Execute`）占 66.94 至 69.16 毫秒。两处停顿的主要计时项不同，单凭 CSV 还无法确定等待的具体任务。

另录一轮开启 Unreal Insights 的新版启动。对应 CSV 第 17 帧的 Game Frame 16 中，`WaitForVisibilityTasks` 耗时 58.6 毫秒。同一时段 `OcclusionCullPipe` 内等待 GPU 遮挡查询结果 58.5 毫秒。Game Frame 26 耗时 91.1 毫秒，其中一次 `STAT_CaptureSceneToScratchCubemap_Flush` 耗时 38.4 毫秒，随后 `ComputeDiffuseIrradiance` 下的浮点表面读回耗时 21.5 毫秒。这两次等待分别涉及遮挡查询和天空光照采集。带跟踪记录仅用于定位，本轮没有关闭遮挡剔除或改变天空光照。

### 复测

使用未占用的标签，依次执行。图像检查使用装有 NumPy 和 Pillow 的 Python。脚本只在两次原版进程加 `-JinCiOldCuise`。计时和截图分开采集，结果保存在 `Saved/Cuise`。每个进程使用独立测试目录。

```sh
bash Tools/cuise_study.sh images ViewRepeat01
python3 -B Tools/cuise_check.py images ViewRepeat01
bash Tools/cuise_study.sh timing ProfileRepeat01
python3 -B Tools/cuise_check.py timing ProfileRepeat01
```

## 1.146 石灯蕨影 · 山门两侧地被

### 从进门到转身

从旅程册用键盘进入第一册，正面能看见两座石灯和朱墙前成排的小花。转身时原花丛的纵深很浅。[山门地被](../Source/JinCi/GardenLife.cpp)改为南北各六个不同位置的生长点。门柱前留空，较高的叶片靠近墙脚，低草和落叶沿灯座散开。两侧共八株蕨，每株七片羽状叶。短叶直立，外围叶向石面下弯。每条叶轴上分布十四对错位小叶和一片顶端小叶。细草、野菊和蕨叶共用原有地被材质与批次。

[取景脚本](../Tools/jianshi_study.sh)在隔离的写档测试里启用 `-JinCiGateStudy`。起步淡入结束后保留角色与界面，依次记录正面、右转 34°、回正途中和左转 34°，再隐藏界面查看两座石灯和蕨叶。后三张是固定观察机位。两次运行分别创建独立的旅程和用户目录。普通写档、读档和正常游玩不走取景分支。

- Mac UE 5.9，`Pair03`，1400 × 850，固定步长，仅用于检查画面。两版七个机位逐一配对，取景帧号和镜头一致。正面左右下方分别有 7,468 和 7,469 个像素的最大 RGB 通道差超过 12。正面与回正时，中央下方 440 × 370 区域超过此阈值的像素均为零。这个检查用于定位变化范围，不能评价画面质量。
- 两侧新增地被的静态顶点离道路中线最近 536.24 和 569.90 厘米，局部最高 86.16 和 83.72 厘米。内柱中线距道路中线 482 厘米。保留地被原有的无碰撞设置。静态测量不含材质风动。
- 外院步行区植被从 1,646,822 增至 1,673,150 个三角面，增加 1.60%。仍为 40 个植被批次。活动层检查 647,554，苔面检查 27,828，异常为零。旧版回放开关为 `-JinCiOldJianshi`。
- 近看时苔面与整块铺石的交界仍较圆整。后续可让地被沿石缝收窄，补足草根附近的碎石和泥土过渡。

### 分开测量帧耗

`Profile01` 使用 1920 × 1080 的旅程册山门镜头，每次记录 220 帧，关闭垂直同步和帧率上限。四次运行均不拍照，也不固定步长。表中为毫秒，首帧含启动开销，单独列出。

| 顺序 | 版本 | 第 0 帧 | 第 1–20 帧最大值 | 第 21–219 帧中位数 | 第 21–219 帧最大值 |
|---|---|---:|---:|---:|---:|
| 01 | 调整前 | 15612.81 | 169.38 | 19.17 | 85.42 |
| 02 | 石灯蕨影 | 14725.64 | 302.39 | 19.33 | 92.50 |
| 03 | 石灯蕨影 | 15625.14 | 228.59 | 19.16 | 87.82 |
| 04 | 调整前 | 16025.72 | 243.81 | 19.85 | 93.84 |

稳定段中位数接近。新版第 1–20 帧的一次峰值达到 302.39 毫秒，开场卡顿仍待排查。每版仅两次，不能从中断言性能提升，也不能推算全程帧率。

本轮另在调整前的山门做了六次遮挡查询对照。默认设置两次稳定段中位数为 19.82 和 19.84 毫秒。增加到两帧查询缓冲并重置时保留缓冲后，中位数为 19.94 和 19.96，峰值均超过 109 毫秒。启用 HZB 后峰值均低于 78 毫秒，中位数却增到 22.86 和 22.81。工程保留默认设置。

### 复测

先完成开发版编译并关闭其他测试实例。使用新目录名，图像检查需 Pillow 和 NumPy。所有结果写入本地 `Saved/Jianshi`。

```sh
bash Tools/jianshi_study.sh GateRepeat01
python3 -B Tools/jianshi_check.py GateRepeat01
bash Tools/jianshi_study.sh ProfileRepeat01 timing
python3 -B Tools/jianshi_check.py ProfileRepeat01 timing
```

## 1.147 石缝苔痕 · 山门草根与铺石

从山门向两侧转身，原先灯座附近的苔面像一排圆垫，叶丛边缘有几处草根直接落在石板上。新版在[地被生成器](../Source/JinCi/GardenLife.cpp)中沿用[侧道铺石材质](../Tools/qingjie_import.py)的名义分缝，格长 90 厘米、宽 52 厘米，奇数排横移 45 厘米。负坐标按向下取整计算排号。石纹引起的毫米级偏移仍由材质单独处理。尺寸服务于游戏场景，未按晋祠实物测绘。

每侧取六个丁字缝，沿通缝和短缝分别生成逐渐埋入石面的苔带。边缘根据地表交点摆放碎石与苔粒。蕨株、野菊和草簇先选最近的缝，再沿缝压入薄土。土层与砂石使用静止的材质坐标，叶片保留原有风动。第一轮截面起伏过大，近景出现尖角。第二轮缩窄两侧起伏范围并补上草根下的土层。最终版进一步拉长、收窄小块土层，在短缝末端截住。

### 同机位检查

Mac UE 5.9，`Pair03`，1400 × 850。两版分别从独立旅程用键盘进场，保留四个玩家视角与三个固定近景。七组取景时间、玩家转向和近景镜头一致。开发版加 `-JinCiOldTaihen` 可单独恢复 1.146。

- 两侧各 88 个根部落点。静态顶点距道路中线最近 514.83 和 553.66 厘米，局部最高 85.75 和 80.59 厘米。最近处比内柱中线靠外 32.83 厘米，不含风动偏移。
- 40 个植被批次均无碰撞，仅山门两侧地被和灌丛层的 4 个批次改变。三角面从 1,673,150 增至 1,683,866，增加 10,716 个，约 0.64%。活动顶点仍为 647,554 个，苔土顶点增至 34,420 个。顶点属性和退化面校验异常为零。
- 正面画面左右下方分别有 5,142 和 7,035 个像素变化超过 12 级，按 RGB 三通道最大绝对差计算。正面和回正时，中央下方的 440 × 370 区域都没有超过此阈值的像素。这个指标只检查变动范围。近景还可看出部分叶缘的直线折角。

### 独立帧耗

`Profile01` 在 1920 × 1080 的旅程册山门机位分别记录 220 个真实帧，无截图、不锁步、关闭垂直同步和帧率上限。下表单位为毫秒，第 0 帧包含启动时间。

| 顺序 | 版本 | 第 0 帧 | 第 1–20 帧最大值 | 第 21–219 帧中位数 | 第 21–219 帧最大值 |
|---|---|---:|---:|---:|---:|
| 01 | 1.146 | 13952.16 | 201.35 | 18.87 | 86.69 |
| 02 | 1.147 | 13733.99 | 197.05 | 18.88 | 84.39 |
| 03 | 1.147 | 13172.85 | 207.05 | 18.85 | 84.55 |
| 04 | 1.146 | 14151.72 | 197.45 | 18.85 | 84.89 |

两版的稳定段中位数接近，早期仍有超过 190 毫秒的单帧。每版两次样本只用于检查山门固定机位的明显退化，不能推算全程帧率。

### 复测

使用新目录名，图像比对需要 Pillow 和 NumPy。省略 `--taihen` 可复查 1.145 与 1.146 之间的变化。

```sh
bash Tools/jianshi_study.sh --taihen GateRepeat01
python3 -B Tools/jianshi_check.py --taihen GateRepeat01
bash Tools/jianshi_study.sh --taihen ProfileRepeat01 timing
python3 -B Tools/jianshi_check.py --taihen ProfileRepeat01 timing
```

## 1.154 初光 · 山门与水镜台的首次天空光采集

### 改动和取舍

Mac 上用 UE 5.9 编辑器的 `-game` 模式进入精细版山门，第一轮天空光采集可能早于角色第一次更新。引擎在着色器、贴图或静态网格仍在编译时会保留未完成的采集请求，之后再处理。上一版的跟踪记录中，采集需要刷新渲染线程并读回漫反射数据。单独改成同步编译后，水镜台前 20 帧累计从 546 增至 1,044 毫秒，因此保留异步编译。

[角色开场代码](../Source/JinCi/Court.cpp)在第 0 帧套用山门已有的太阳、雾和补光参数。在首个 `OnBeginFrame` 回调中先移除自身，若天空光还有请求，就用引擎的时间限制处理一次已经就绪的资源。没有循环等待、强制编译、关闭遮挡或跳过正常补采。六次新版计时中，每次待处理网格均从 44 个降至 0 个，这次调用用时 11.32 至 19.25 毫秒。植被仍在第一次角色更新时生成。启动检查要求第 0 帧按顺序出现山门日光和资源处理记录，第 1 帧建立步道植被。其他路径维持原校验。

改动仅用于 Mac 编辑器独立游戏在精细版从山门步道起步的情况，包含直接打开该步道的水镜台测试机位。编辑器视口、PIE、打包版以及从鱼沼返回山门的游戏流程保持原样。加 `-JinCiOldChuguang` 可复现 1.153 的启动顺序。按需加 `-JinCiChuguangProbe`，记录前 319 帧内引擎天空光队列和三类编译状态发生变化的时刻。这是引擎范围的队列观察，不能直接据此计算 GPU 的采集次数。

### 画面对照

第一次试验只提前处理就绪资源，沿用了地图默认天光。第 126 帧水镜台全图 RGB 每通道平均绝对差为 3.4042，山门为 1.6655，取值范围 0 至 255。将步道日光提前后重新拍摄。以下两组各六对，1920 × 1080，固定每秒 30 帧，保留原有风动和水面动画。

| 机位 | 第 3 帧 | 第 9 帧 | 第 18 帧 | 第 33 帧 | 第 61 帧 | 第 126 帧 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 山门旅程册 | 4.3342 | 1.6020 | 0.8316 | 0.3789 | 0.1102 | 0.0129 |
| 水镜台池沿 | 1.8495 | 2.4025 | 0.4769 | 0.1661 | 0.0398 | 0.0040 |

山门第 3 帧仍能见到叶缘和灯笼的锯齿。六个检查点的柏冠、黄叶和树皮均通过颜色检查。两处保留 20 株无阻挡古柏、40 个步道植被批次、12 处石缝地被、9 个水池和原有浅池嵌铜。稳定画面的误差很小，开场前几帧仍有明暗差异。

### 启动计时

`Profile01` 在两个机位分别按原、新、新、原的顺序启动，`GateRepeat` 在山门按新、原、原、新复测。每次独立运行 320 帧，1920 × 1080 窗口，关闭声音、帧率上限与垂直同步。计时不截图。共 3,840 个样本，第 0 帧包含引擎启动时间。下表时间单位为毫秒，列出的峰值对应各次启动，其他时间列取各次结果的算术平均值。后段取第 21 至 319 帧。

| 机位与版本 | 第 0 帧 | 第 1 帧 | 前 20 帧累计 | 后段中位数 | 后段 P95 | 各次后段峰值 | 后段超过 50 毫秒的总帧数 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 山门 1.153 | 15424.21 | 210.18 | 661.50 | 20.38 | 22.75 | 95.02、95.15、94.68、93.60 | 4 |
| 山门 1.154 | 15609.93 | 240.62 | 645.23 | 20.49 | 23.77 | 73.10、110.94、75.49、56.79 | 6 |
| 水镜台 1.153 | 15451.56 | 252.63 | 620.91 | 14.94 | 17.83 | 96.20、96.94 | 2 |
| 水镜台 1.154 | 15078.27 | 228.42 | 548.83 | 14.80 | 16.40 | 45.75、39.17 | 0 |

原版队列在山门第 27 至 29 帧、水镜台第 57 和 73 帧首次观测为空，后面一帧均出现约 94 至 97 毫秒的峰值。新版六次在角色第 1 帧观察时队列都已经为空。水镜台两次后段峰值都低于 50 毫秒。该机位用于单独测量池沿启动，不能推算正常从山门行走到池边的帧率。

山门的结果有得有失。四次峰值的中位数由约 94.85 降到 74.30 毫秒，但首帧均值、后段 P95 和超过 50 毫秒的帧数都上升了。四次新版的后段峰值中，渲染线程等待可见性处理分别占 67.47、103.76、70.61、51.90 毫秒。保留本次改动的依据是两处均提前完成了天空光队列处理，且六次中五次的后段峰值低于同机位原版的最低峰值。山门仍需单独排查遮挡查询和材质首次绘制的等待。样本来自同一台 Mac，未清空引擎缓存。

### 游玩回归

常规自动路线使用空渲染器，无法验证首帧的资产处理。因此另用独立用户目录在 1280 × 800 分辨率开启离屏渲染，按每秒 60 帧固定步长运行完整主线。使用 `-JinCiTest -JinCiChuguangProbe -RenderOffscreen -benchmark -fps=60 -seconds=650`。第 1 帧天空光队列已清空，步道植被在该帧生成。水镜台记录到 16 次脚步波纹。进入庭院时，日光与庭院植被同帧更新。途中完成 15 项教学、1 条线索和 7 页记录，鱼沼退水、水宫、梁架机关、正殿战斗和尾声全部通过。这组用于验收流程，固定步长不代表实际帧率。

另通过两条常规路线、两次独立存档进程、四种终战、41 张实机截图和 181 项离线测试。

### 复测

先编译开发版，关闭其他 UE 实例。使用未占用的标签，图像检查需要 NumPy 和 Pillow。每轮都在独立测试目录启动。通过[采集脚本](../Tools/chuguang_study.sh)和[检查脚本](../Tools/chuguang_check.py)按下列顺序复测。

```sh
bash Tools/chuguang_study.sh images ViewRepeat01
python3 -B Tools/chuguang_check.py images ViewRepeat01
bash Tools/chuguang_study.sh timing ProfileRepeat01
python3 -B Tools/chuguang_check.py timing ProfileRepeat01
bash Tools/chuguang_study.sh gate GateRepeat02
python3 -B Tools/chuguang_check.py gate GateRepeat02
```

### 山门可见性调度复查

在开始 1.155 的场景修改前，用 1.154 的 Mac 独立试玩山门机位检查了三种可见性调度选项。`Dispatch01` 通过单次进程的 `-ini:Engine:[SystemSettings]` 覆盖设置，启动日志回读了生效值。每种只跑了一次，1920 × 1080，关闭声音与垂直同步，无截图，记录 320 帧。以下为 CSV 第 21 至 319 帧，单位为毫秒。

| 单独覆盖项 | 中位数 | P95 | 峰值 |
| --- | ---: | ---: | ---: |
| 默认 | 21.1 | 24.9 | 46.5 |
| `r.Visibility.TaskSchedule=0` | 20.3 | 22.6 | 60.5 |
| `r.OcclusionQueryDispatchOrder=1` | 20.5 | 23.0 | 67.1 |
| `r.Visibility.OcclusionCull.MaxQueriesPerTask=256` | 20.7 | 23.4 | 78.0 |

将可见性工作放到渲染线程后，最慢帧中的 `FetchVisibilityForPrimitives` 为 54.74 毫秒。另两种设置在最慢帧中的 `EventWait/Visibility` 分别为 60.76 和 69.34 毫秒。三组都没有显示出足以改变默认配置的收益。默认组峰值也显著低于之前的四次启动，说明单次差异不足以判断优化效果。保留原配置，后续可在同一帧中用跟踪记录对齐首批材质绘制与 GPU 查询完成时刻。

## 1.173 开场慢帧排查

12 月 18 日在同一台 Mac 上复查山门和第一渠。离屏固定视角各录制 1,500 帧。山门约 30.75 秒、银杏约 18.58 秒，均从第 1 帧开始计时。两次都在约 2.4 秒出现一次集中开销。另开详细日志后，观察到纹理、着色器准备完成，天空光待处理队列清空，随后渲染图执行耗时增大。Metal 日志同一时段还记录了管线创建。这些计数器只能定位时间窗口，不能把全部耗时归到单个渲染步骤或银杏网格。

### 新建与复用资产索引

`Sample02` 采用 UE 5.9 独立游戏窗口，Metal，1920 × 1080，关闭声音、垂直同步和帧率限制。每组先用全新用户目录启动，再把工程已有的资产索引复制到另一独立目录启动。逐次确认引擎是否读入索引。仅更换或重用用户目录不能保证命中缓存，前期试跑中第二次启动仍重扫了资产。没有清理着色器缓存。旅程册用正常开场，另外两处禁用输入和存档，核对固定镜头。每种条件只有一次，不能外推发行版本表现。

帧号从 0 开始。第 0 帧包含引擎初始化。下表除索引耗时为秒外，时间均为毫秒。最后两列取第 21 帧起的峰值所在帧，分别为渲染图执行和渲染线程等待可见性。线程计时不可与帧时间相加。

| 机位 | 索引 | 索引耗时 | 第 0 帧 | 第 1–20 帧峰值 | 首次观察到天空光队列空的帧号 | 第 21–519 帧峰值及帧号 | 渲染图执行 | 可见性等待 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 旅程册 | 新建 | 1.7919 | 13049 | 221.63 | 1 | 134.69（27） | 2.06 | 126.03 |
| 旅程册 | 复用 | 0.1471 | 11424 | 105.04 | 137 | 86.96（138） | 64.93 | 0.11 |
| 山门 | 新建 | 1.6515 | 12796 | 202.82 | 1 | 119.55（32） | 0.02 | 113.93 |
| 山门 | 复用 | 0.1458 | 11591 | 105.57 | 124 | 90.35（125） | 67.14 | 0.19 |
| 银杏 | 新建 | 1.6305 | 12824 | 192.33 | 1 | 49.26（52） | 0.05 | 1.03 |
| 银杏 | 复用 | 0.1435 | 11870 | 107.89 | 197 | 62.54（198） | 40.29 | 0.09 |

三次复用索引的启动都更快，但第 21 帧起的峰值均出现在首次观测到天空光队列为空的下一帧。山门的第 125 帧距离常规统计起点只有 5 帧。以往固定机位的 400 帧统计仍保留原始数据，比较前需检查是否仅一侧包含该慢帧。新建索引时另有可见性等待峰值，需分别排查。试验中改用完整材质缓存导致首轮 156 项材质着色器映射缺失，未采用该设置。本轮未修改运行时光照、网格或缓存策略。

### 复测

从项目根目录在 Mac 上执行以下命令，选择未用过的目录名。需要工程已有 UE 资产索引。脚本只复制索引文件，不复用玩家目录。

```sh
bash Tools/zhenxi_study.sh Sample03
python3 -B Tools/zhenxi_check.py Saved/Zhenxi/Sample03
```

[常规场景对照](../Tools/quying_bench.sh)也启用已有的天空光探针。[逐帧检查](../Tools/zhenxi_check.py)分列第 1–20、21–119、120–519 帧的最高帧时，并逐一报告第 21 帧起耗时超过 50 毫秒的帧。探针仅在前 320 帧记录队列状态变化。未观察到清空时标为待处理。

## 1.179 存光

### 山门的第二次天空光更新

沿用 1.173 的山门机位。在 Mac 用 UE 5.9 编辑器的独立游戏进程打开精细地图，若首帧还有资源编译，UE 可能先采一次天空光，再在资源就绪后重新采集和过滤。现在复用同一张地图、同一套晨光下由引擎生成的漫反射球谐系数、平均亮度和镜面反射立方体。由 UE 自己管理渲染资源和更新队列。复用时探针仍能短暂看到队列非空。

[光照文件](Lighting/GateSky.jcsky) 长 1,048,680 字节，含 128 × 128 至 1 × 1 共八级、每级六面 RGBA16F，平均亮度 0.158203125。仅离线采集会在第 390 帧等待渲染线程并读回数据。普通启动只读本地文件。原有太阳、雾、分区补光和水面材质仍按游玩位置变化。天空环境贴图固定在晨光，未覆盖动态天气或昼夜循环。

Mac 工程启动时允许使用预过滤天空光，交互编辑器保留默认关闭。只有 Mac 编辑器的独立游戏模式在精细地图山门首次布光时才提交数据，PIE 和打包版本不加载该文件。不在游戏模块或 BeginPlay 中动态更改开关。两种时机实测均曾导致全局天空光队列到第 319 帧仍未清空。指定 `-JinCiOldGateSky`、显式关闭开关、地图或光照文件校验不符、实时天空光或分辨率不匹配时，均保留原采集方式。

### 本机验证

2026 年 12 月 18 日，Apple M4，UE 5.9，Metal，1920 × 1080，精细地图，关闭垂直同步和帧率限制。四次独立启动使用已有资产索引，顺序按下表。每次 520 帧，编号从 0 开始。第 0 帧包含进程初始化。记录首次观测到天空光队列清空后的下一帧，并取清空前两帧至后五帧共八帧的峰值，防止只把一次慢帧移到相邻帧。RDG 为该帧渲染线程执行渲染图的耗时，不能单独归因于某个 GPU 通道。

| 顺序 | 初始化 ms | 第 1–20 帧峰值 ms | 队列清空帧 | 下一帧 ms | RDG ms | 八帧峰值 ms | 第 21–519 帧超过 50 ms 的帧数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 原采集 1 | 18292 | 231.16 | 129 | 198.90 | 88.96 | 198.90 | 5 |
| 复用 1 | 18535 | 118.53 | 128 | 29.79 | 0.09 | 32.40 | 3 |
| 复用 2 | 19489 | 85.14 | 163 | 27.33 | 0.04 | 29.12 | 1 |
| 原采集 2 | 15053 | 176.17 | 145 | 108.65 | 70.96 | 108.65 | 5 |

本机负载有波动，原采集首轮该帧还伴有 66.37 ms 可见性等待。复用后两个观察窗口均未出现超过 50 ms 的帧，窗口外仍有慢帧，最高 80.74 ms。按原有第 120–519 帧口径合并，每侧 800 帧，平均帧时从 27.70 到 27.30 ms，P95 从 31.01 到 32.23 ms。样本只支持改善这一处开场卡顿，无法证明整体帧率或进程启动速度提升。

截图另用独立用户目录，固定每秒 30 帧的时间步，在山门石道、旅程册、第一渠水面各取第 9、54、180 和 246 帧。以下为对应原图逐像素、逐通道的平均绝对差，满量程 255。

| 机位 | 第 9 帧 | 第 54 帧 | 第 180 帧 | 第 246 帧 |
| --- | ---: | ---: | ---: | ---: |
| 山门 | 1.2398 | 0.3855 | 0.0076 | 0.0058 |
| 旅程册 | 0.6946 | 0.1435 | 0.0061 | 0.0052 |
| 浅渠 | 0.0582 | 0.1185 | 0.0619 | 0.0619 |

第 9 帧三组仍在编译着色器。山门这一帧超过静态对照阈值，目检两侧柏树和银杏仍在显示灰褐色临时材质，树干可见方格。此问题仍需处理。脚本单列加载中的帧并报告超限，资源就绪后要求平均差小于 1 且亮度差超过 12 的像素少于 1%。第 180、246 帧必须完成加载。显式关闭 `r.SkyLight.UsePreFiltered` 的独立启动已验证回退，无复用日志且队列清空。

### 复测与换光

在项目根目录运行，目录名每次换新。图片对照需要 Pillow。工具依次运行并拒绝覆盖已有目录。

```sh
bash Tools/gate_sky.sh bench SampleA
bash Tools/gate_sky.sh images ViewsA
python3 -B Tools/gate_sky_check.py --bench Saved/GateSky/SampleA --images Saved/GateSky/ViewsA
bash Tools/gate_sky.sh fallback DisabledA
```

精细地图和光照文件使用 CRC32 配对。代码里的日照参数、地图引用的材质或天空资源单独变化时，地图文件可能不变。此时需要主动复采并复核。采集脚本在独立用户目录生成候选文件，不会覆盖在用数据。

```sh
bash Tools/gate_sky.sh bake MorningA
python3 -B Tools/gate_sky_check.py --candidate Saved/GateSky/MorningA/GateBake/Saved/GateSky/Capture.jcsky
```

本轮另用隔离目录验证了复采。候选亮度 0.158081，原件为 0.158203，未用候选替换已完成画面对照的原件。不同启动的采集结果并非逐字节一致。

检查候选文件的版本、尺寸、亮度、球谐系数和六面内容。确认晨光与关卡匹配后，将候选文件和 [配对校验值](../Source/JinCi/GateSky.cpp) 一起更新，重新构建，复测三处机位和慢帧。没有合格的新采集时保留原路径，不能只改地图校验值。

## 1.180 初叶

### 开场植被

1.179 的山门截图中，近处古柏树干在第 9 帧仍显示方格，树冠像黑色的折片。正常旅程册的古柏已有 1.145 的启动准备，但左侧门柱间的银杏扇叶依然偏灰。两处原因不同。原有三项准备只在旅程册运行，固定山门机位没有触发。后续加入的银杏细叶使用 `Grove` 几何层的 `M_QuantingLeaf`，与程序化树冠的 `M_LintingGrove` 分属两个材质。

[入口](../Source/JinCi/Court.cpp)在 Mac 编辑器独立试玩首次打开前院时，给[园林组件](../Source/JinCi/GardenLife.cpp)一次提前准备的机会。古柏两个槽位和程序化树冠之外，增加扇叶、枝干和地被。地被使用实际生效的材质选择，首次读取后由园林组件持有并在种植时复用。材质对象的首次加载可能产生同步开销。着色器使用后台请求，不等待编译完成，已就绪或已在编译的材质不重复提交。后续重开旅程册、侧门往返不再请求。没有改变贴图流送、光照、树冠远近切换、碰撞或播种位置。

### 实机对照

2026 年 12 月 18 日，UE 5.9，Mac Development，Metal，1920 × 1080。四个独立用户目录，时间步固定为每秒 30 帧，按新版旅程册、新版山门、原版山门、原版旅程册启动。原版仅使用 `-JinCiOldChuye` 撤销本轮的材质准备，两侧都启用 1.179 的天空光。保留本机已有的派生数据缓存。本次没有清空全局缓存，也没有测量首次安装引擎时的编译时间。

| 机位与取样区 | 第 3 帧原版 → 初叶 | 第 9 帧原版 → 初叶 | 第 246 帧原版 → 初叶 |
| --- | ---: | ---: | ---: |
| 旅程册门洞银杏 | 18 → 722 | 18 → 1239 | 1504 → 1504 |
| 山门柏冠 | 472 → 93305 | 441 → 101329 | 106225 → 106220 |
| 山门银杏 | 963 → 11261 | 2396 → 22612 | 29004 → 29002 |
| 山门树干红蓝差 | 25.66 → 56.42 | 26.00 → 58.07 | 59.47 → 59.47 |
| 山门近处地被 | 0 → 15932 | 0 → 23002 | 28139 → 28140 |

树干记录取样区红、蓝通道均值之差，其他项目记录符合指定颜色条件的像素数。[取样区域和阈值](../Tools/chuye_check.py)只用于识别临时材质，无法据此推算叶片数量。最早截图为第 3 帧。第 9 帧仍能看见银杏叶缘较稀、门柱纹理模糊。稳定后的第 180、246 帧，两处机位全图逐通道平均绝对差均小于 0.004，满量程 255。日志中两版都保留 20 株无阻挡古柏、40 批前院植被、480 片落叶及 3010 片草叶。

### 仍可见的树梢间隙

山门固定机位（眼点 −29460、−1360、3770 厘米，水平视场 83°）使用银杏远景网格。在两版的第 180、246 帧，取左上角为原点，横坐标 1042 至 1117、纵坐标 308 至 325 的 18 行都符合亮天空筛选条件（每像素 RGB 之和大于 475，红减蓝小于 19）。上方约 277 至 307 行处有一簇黄叶，与下方树冠之间看不到明显的枝条。第 54 帧同处间隙为 19 行。该观察尚不能区分几何断开、细枝投影不足一个像素或远景简化，需要从树侧面和近处再核对。

### 帧耗时

另用四个独立游戏进程，不截图、不限帧、关闭垂直同步，使用已有资源索引，固定山门机位。四轮均保留 520 个样本，编号从 0 开始，耗时单位为毫秒。旅程册只有图像检查，以下计时对应山门。采样时另有 UE 项目选择窗口，未关闭它。

| 采集顺序 | 含初始化的第 0 帧 | 第 1–20 帧累计 | 第 21–519 帧峰值 | 天空光队列清空后下一帧 |
| --- | ---: | ---: | ---: | ---: |
| 原版 1 | 16278 | 609.48 | 52.40 | 30.09 |
| 初叶 1 | 15683 | 588.95 | 40.96 | 28.82 |
| 初叶 2 | 16764 | 552.56 | 33.03 | 26.66 |
| 原版 2 | 13903 | 514.93 | 58.58 | 25.99 |

两次新版增加的三项材质提交分别花费 5.47 和 7.97 毫秒。第 1–20 帧累计均值从 562.21 增至 570.76 毫秒。按常规口径去掉每轮前 120 帧，每侧合并 800 帧，平均帧时从 26.48 到 26.69 毫秒，P95 从 30.11 到 30.56 毫秒。两次新版后段未出现超过 50 毫秒的帧，但两组启动耗时波动较大，样本不足以判断整体性能提升。

### 复测

在项目根目录运行。图片检查需要 Pillow 和 NumPy。每次选未用过的目录名。图片与帧耗时分开采集，避免截图读回影响数据。

```sh
bash Tools/gate_sky.sh leaves PhotosA
bash Tools/gate_sky.sh leaves-bench TimesA
python3 -B Tools/chuye_check.py Saved/Chuye/PhotosA --bench Saved/Chuye/TimesA
```

## 1.263 归环 · 院门远景与金环引路

沿[南院量泉池](GardenLife.md#1262-池隙--量泉池沿与返程)走到转角，抬头会同时看到近门的灯穗、两座院门的屋面和远处的楼阁。1.262 这段的帧耗在本机约 18 毫秒。分组诊断发现屋面、廊灯、楼阁和回廊占用较多的深度与基础着色时间。结合[庭院与实景的关系](Detail.md#实景依据与关卡取舍)，保留门楼比例与近景雕饰，仅在前院为远处物件增加细节层级。

### 前院远景网格

[制作脚本](../Tools/guihuan_import.py)复制精细地图的四件模型，按屏幕占比生成两档简化网格。近景沿用原三角面。每档均保留六组材质面和原有槽位顺序。首次试作的远处屋面只保留 18% 的面，丢失一组材质面，终版改为 35%。[前院](../Source/JinCi/TempleWalk.cpp)仍用原批次、位置、灯芯材质和九件屋面投影替身。26 个可见实例不新增碰撞。主庭院原件不变。新资源约 15 MiB，随 [Guihuan 目录](../Config/DefaultGame.ini)打包。开发参数 `-JinCiOldGuihuan` 可恢复原模型与指引。

| 资源 | 实例 | 近、中、远三角面 | 进入中档与远档的屏幕占比 |
| --- | ---: | --- | --- |
| 北楼 | 3 | 146132、51147、17535 | 0.49、0.23 |
| 南楼 | 7 | 87568、30649、10508 | 0.49、0.23 |
| 屋顶 | 8 | 152748、84012、53462 | 0.46、0.24 |
| 廊灯 | 8 | 110184、68314、41870 | 0.32、0.15 |

从南北院出门后，先在两排石灯之间回到中央石道。转向金环后，[提示](../Source/JinCi/Guihuan.h)随镜头更新。横移、斜行和转身直走均可抵达。若方向偏差会错过金环，提示转动视角。按键引导以交互圈内 35 厘米为终点，进入原有 2.65 米交互范围便可按 E。下方提示随位置依次指向灯笼、石灯和朱门前的地面，避免玩家面朝另一院时误解为继续直走。南北院线索各自记录。

### 院门帧耗

UE 5.9 Mac Development，1280 × 800，精细地图，关闭截图，旧、新、新、旧四次独立启动。每次采集 570 帧，按回放序号对齐 510 帧角色和相机位置。表内为中位数与 P95，单位均为毫秒。

| 路段与帧号 | 旧版首轮 | 新版首轮 | 新版次轮 | 旧版次轮 |
| --- | --- | --- | --- | --- |
| 面向院门 16–199 | 18.23 / 19.10 | 16.24 / 16.90 | 16.25 / 16.78 | 18.27 / 19.05 |
| 回到中轴 205–294 | 16.03 / 16.51 | 14.51 / 15.04 | 14.54 / 15.21 | 16.06 / 16.67 |
| 接近金环 340–464 | 12.93 / 13.52 | 12.91 / 13.44 | 12.97 / 13.50 | 12.89 / 13.49 |

院门段的 GPU 深度预处理从约 1.91 降至 1.14 毫秒，基础着色从约 5.77 降至 4.45 毫秒。投影仍约 3.9 毫秒。院门段 P95 略高于 16.67 毫秒，金环段变化很小。仅代表本机开发版的这条路线。

### 归环复测

仓库已有网格。使用 UE 5.9 编译项目后，从根目录执行只读回验。仅在需要创建缺失副本时加 `-JinCiGuihuanApply`。原始素材保留在 `Content/Detail/Geometry`，生成工具不覆盖已有文件。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/guihuan_import.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

复测脚本使用 NumPy 和 Pillow。每次换新标签。按键复测包含南北两院，分别转身向前走和保持原视角横移。画面与耗时对照走南院路线，第 197 帧进入中轴指引，第 282 帧改为横移，转身后按 W，第 441 帧进入交互区，第 470 帧按 E，下一帧进入献殿。

```sh
tag=Gate01
for mode in keys views timing; do
  bash Tools/quanan_study.sh --guihuan "${tag}_$mode" "$mode" || break
  python3 -B Tools/guihuan_check.py "Saved/Guihuan/${tag}_$mode" "$mode" || break
done
```

## 1.283 门道 · 院门远景与石道纠偏

沿[杏根](GardenLife.md#1282-杏根--南院树根与绕树视线)的南院路线转向灯笼院门。杏根的两次新版采样在这一段帧耗中位数为 19.61 和 19.51 毫秒。按相机位置对齐后，基础渲染、阴影和深度预处理都比拱门段耗时。另用固定机位逐组排查。隐藏程序化植被后，GPU 帧耗与对照接近。隐藏[归环](#1263-归环--院门远景与金环引路)的屋顶、廊灯和远阁时，GPU 帧耗由约 19.6 降至 16.1 毫秒。这只用于定位开销，成品保留所有建筑和灯具。

### 院门视野

[前院构建](../Source/JinCi/TempleWalk.cpp)沿用三档网格、位置和六组材质槽。屋顶 8 件、廊灯 8 件、北楼 3 件、南楼 7 件。四组跨院的原实例包围球半径约为 131、123、39 和 160 米。首轮试用分层实例，南院转向院门后的帧耗中位数变化不足 0.2 毫秒，未采用。

第二次尝试独立组件。同机位的画面接近，但需增加 22 个组件，首对匹配的样本在院门段仅相差 0.15 毫秒。另一轮出现额外视角偏移，不用于性能判断。

保留原有的四组实例。廊灯单组跨越六盏灯和灯间的空隙，模型的屏幕占比会高估单盏灯的细节需求。用 UE 的 SetLODDistanceScale 将该组的切换距离缩放至 0.25，屋顶为 0.66，远阁为 0.75。只改变何时选择现有的中景与远景网格。灯芯发光材质、最远显示距离、原有九件投影替身、日光、植被和水面均沿用杏根设置。开发版日志 JC_MENDAO 记录各组实例数、细节切换距离比例、网格档数和绑定状态。

### 院门两侧指引

[通行计算](../Source/JinCi/Chixi.h)补齐南院转角之后、回到中轴之前的石道两侧。石道宽 613 厘米，两列灯距中心各 446 厘米，门柱距中心各 595 厘米。横向偏离中心超过 200 厘米且不超过 350 厘米时，按视角推荐向内移动的键。若与水平横移方向相差超过 4°，先提示转向。进入中间 400 厘米宽的通行带，恢复穿门指引。其余位置仍按原有的池边拱门、转角和金环条件判断。没有自动纠正角色位置，也不改变键位、线索或存档。

### 门道复测

UE 5.9 开发构建可用 `-JinCiOldMendao` 恢复杏根。现有 Python 环境需有 NumPy、Pillow。各轮用未占用的目录名，依次运行。

```sh
bash Tools/jinci.sh build
for mode in keys lane pools timing transfer; do
    bash Tools/quanan_study.sh --mendao "Gate01_${mode}" "$mode" || break
    python3 -B Tools/mendao_check.py "Saved/Mendao/Gate01_${mode}" "$mode" || break
done
```

keys 和 lane 从左右各偏 321 厘米处出发。第 4 帧可比较两个版本的方向提示。第 5 帧起按提示横移，之后两版站位不同，只核对能否通过。pools 沿量泉石案至中轴走 740 帧，另测跳过试水，用 21 组同机位对照屋面、灯笼和门洞。timing 在相同路线无截图采集旧、新、新、旧四轮，按帧号检查角色和相机。transfer 用 UE 模拟键盘从南北院各走两遍，分别转身直走和横移，按 E 进入献殿，检查落点和线索。

### 院门段复测结果

UE 5.9 Mac Development 独立游戏，精细地图 1280 × 800，关闭截图，旧、新、新、旧四次各采 800 帧。对齐 740 帧的角色与机位后，比较第 450 至 589 帧。表中为帧耗中位数与 P95，单位为毫秒。

| 区间 | 旧版首轮 | 新版首轮 | 新版次轮 | 旧版次轮 |
| --- | ---: | ---: | ---: | ---: |
| 走向院门 | 19.47 / 20.90 | 18.21 / 19.66 | 18.19 / 19.07 | 19.08 / 20.00 |
| 全程第 10 至 645 帧 | 13.88 / 20.29 | 14.01 / 18.97 | 13.89 / 18.71 | 13.95 / 19.69 |

院门段两次中位数的平均值约下降 5.6%。全程中位数接近，院门段仍未稳定达到 60 帧。另以 21 对行走机位核对建筑轮廓和提示，抽查近门时仍能看到灯穗和远处屋面。第 590 帧的横梁彩画存在拉伸，后续需另查展开坐标。以上只覆盖本机测试条件。

## 1.284 门彩 · 院门彩枋与北院回程

从池边转向南院东门，走到灯笼下时，原来横跨整根梁的纹样被拉成长线。南北各两座院门共八根梁，尺寸都是 1420 × 67 × 42 厘米。复用[前院构建](../Source/JinCi/TempleWalk.cpp)里的彩枋截面和 `M_Scroll` 图集，沿梁宽居中排 33 朵，每朵宽约 43 厘米。面向室外的一侧分段调整花色与明暗，梁底、端面按相同尺度取样。沿用项目的晋祠题材彩画设计，未对实物纹样做测绘复原。

每座院门合用一个可见网格，含两根梁、908 个三角面。双面线脚的最大进深约 1.13 厘米。投影用两块内收的隐藏梁芯，注册失败时交给可见网格投影。梁底离地 395 厘米，沿用原有门柱、灯具和通行碰撞。保留门道版的远景细节距离。无需新增导入资产。

### 北院石道

北院东门回程在灯笼下曾提前提示按 E。新指引仅覆盖东侧门道，按南北对称关系换算转向和左右键，保留前后键。中心线两侧各 2 米内提示穿门。距中轴 19 至 48.7 米时，侧向偏移 2 至 3.5 米可获得回到石道的指引。抵达中轴前 19 米处由金环引导接手。按键只用于提示，保留原有移动、交互和存档条件。未将南院的池岸、转角、拱门提示带进北院。

### 门彩复测

UE 5.9 Mac Development，使用项目已有的 NumPy 和 Pillow 环境。同一构建添加 `-JinCiOldMencai` 可切回门道。每次选未使用的标签，输出在本地 `Saved/Mencai/`。

```sh
bash Tools/jinci.sh build
for mode in keys views pools timing; do
    bash Tools/quanan_study.sh --mencai "Beam01_${mode}" "$mode" || break
    python3 -B Tools/mencai_check.py "Saved/Mencai/Beam01_${mode}" "$mode" || break
done
```

keys 从南北两侧模拟键盘直走和横移，经金环进入献殿。views 在两院东门各对比两版 510 帧的角色坐标、朝向和交互状态，留取 1280 × 800 的画面。pools 走完量泉石案至中轴的 740 帧路线，另测跳过试水。timing 在沿池路线关闭截图，按旧、新、新、旧采集四轮，分开观察转弯、院门和全程。

### 门彩对照结果

同一台 Mac，UE 5.9 开发版，精细地图，1280 × 800。两组各四轮，每轮录 800 帧，按游戏帧对齐 740 帧的角色位置、朝向和相机。下表列出帧耗中位数 / P95，单位为毫秒。

| 路段 | 旧 1 | 新 2 | 新 3 | 旧 4 |
|---|---:|---:|---:|---:|
| 拱门 300–382 | 13.10 / 14.15 | 13.21 / 14.54 | 13.38 / 15.40 | 13.09 / 14.29 |
| 转向院门后 450–589 | 18.09 / 19.41 | 18.29 / 19.42 | 18.13 / 19.27 | 18.28 / 19.58 |
| 沿池回程 10–645 | 13.84 / 18.97 | 13.72 / 18.94 | 13.79 / 18.81 | 13.81 / 19.11 |

第二组沿相同路线复测。

| 路段 | 旧 1 | 新 2 | 新 3 | 旧 4 |
|---|---:|---:|---:|---:|
| 拱门 300–382 | 13.28 / 14.31 | 13.19 / 14.47 | 13.11 / 14.25 | 13.17 / 14.40 |
| 转向院门后 450–589 | 18.16 / 19.29 | 18.10 / 19.22 | 18.29 / 19.68 | 18.38 / 20.00 |
| 沿池回程 10–645 | 14.02 / 18.88 | 14.01 / 18.78 | 13.72 / 19.03 | 13.82 / 19.06 |

院门段新版帧耗中位数在 18.10 至 18.29 毫秒之间，旧版在 18.09 至 18.38 毫秒之间，仍高于稳定 60 帧所需的 16.67 毫秒。首组拱门段新版 P95 略有上升，复测时新旧交错，未稳定复现。仅测本机开发版。

对照 74 组同机位画面。北院东门第 160 帧可见梁底原本横向拉伸的金线恢复成独立花纹。旧版第 145 至 196 帧提示按 E，此时尚不在交互范围。新版这 52 帧提示按 W 穿门。南北院各以转向直走、横移两种方式接近金环，第 441 帧可交互，第 470 帧按 E，下一帧落在献殿。西侧两座门核对了生成位置、面数、材质和碰撞，未单独走拍。
