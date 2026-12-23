# 山门与水镜台

[组合源文件](JinCi_Prelude.blend)包含三件原创静态网格。脚下或树根处为原点，单位为厘米。纸偶与拓印台以 +X 为正面，沿本地 Y 展开。下表列出未缩放时的包围盒。

| 路径 | X × Y × Z | 源三角面 | LOD0 材质分区 |
| --- | --- | ---: | ---: |
| `/Game/Prelude/SM_Paper` | 8.84 × 167.04 × 195 | 25,632 | 3 |
| `/Game/Prelude/SM_Rubbing` | 54.87 × 91.72 × 86 | 9,926 | 4 |
| `/Game/Prelude/SM_Cypress` | 987.50 × 881.05 × 1600 | 6,984 | 2 |

## 1.279 铜锈 · 两院风化与南院试水

石座下缘、嵌铜包边与刻纹原有的颜色来自模型顶点，粗糙度固定。新材质沿用[两院网格](#1278-台暮--水镜台转向与两院远景)及庭院石灰岩纹理。四座碑和一座拱门在运行时按材质名称替换，两个模型的槽位顺序不同。灯笼丝绸、发光嵌线与水滴图案的亮色嵌件沿用原材质。原始网格、角色身上的同名材质、地宫和杯体不变。

| 表面 | 随环境变化的细节 |
| --- | --- |
| 石座 | 贴近地面 2 至 62 厘米的范围内逐渐减弱潮痕，凹处偏暗、粗糙，潮湿处略有反光 |
| 铜饰 | 斑驳区域降低金属度并增加粗糙度，局部保留暖色金属反光 |
| 刻纹 | 根据浅坑、纵向雨迹和高度调整明度及氧化色，保留源模型的水纹色差 |
| 漆面 | 局部增大粗糙度，磨损最重处略露出褐色底层 |

材质只用于静止建筑。世界坐标按厘米投影，两次采样 `T_Limestone_C`，一次采样 `T_Limestone_N`。石纹、雨迹在切换远近网格时仍留在原位置。三块碑共用纹样和几何，旧化随所在位置变化。没有新增纹理、网格分区、碰撞或阴影代理。四种材质中任一缺失或槽名不匹配时，该组件保留整套旧材质。开发版加 `-JinCiOldTongxiu` 可回到台暮版本。

### 铜锈复测

在 UE 5.9 项目 Python 命令行使用 `Tools/tongxiu_import.py`，默认只读。首次增加 `-JinCiTongxiuApply` 仅创建缺失材质。检查两种网格的原始材质、实例化开关、着色代码和纹理引用，再由新进程复查。使用 `bash Tools/jinci.sh build` 构建后，逐项串行运行以下命令。每个模式使用不同的新目录名，检查脚本沿用项目已有 NumPy 与 Pillow 环境。

```sh
bash Tools/quanan_study.sh --tongxiu ReviewKeys keys
python3 -B Tools/tongxiu_check.py Saved/Tongxiu/ReviewKeys keys
bash Tools/quanan_study.sh --tongxiu ReviewCups views
python3 -B Tools/tongxiu_check.py Saved/Tongxiu/ReviewCups views
bash Tools/quanan_study.sh --tongxiu ReviewCanal canal
python3 -B Tools/tongxiu_check.py Saved/Tongxiu/ReviewCanal canal
bash Tools/quanan_study.sh --tongxiu ReviewPools pools
python3 -B Tools/tongxiu_check.py Saved/Tongxiu/ReviewPools pools
bash Tools/quanan_study.sh --tongxiu ReviewTime timing
python3 -B Tools/tongxiu_check.py Saved/Tongxiu/ReviewTime timing
```

试水回放从斜向和正面走到案前，用模拟鼠标对正双杯。检查 400 帧中的方位提示、E 交互、俯看退出和两次停流。沿池回放从石案经过三座量泉池，穿过拱门返回石道，另查跳过试水的路径。计时按旧、新、新、旧顺序，无截图。返程回放另用隔离存档，核对第三渠、第二渠和四个建筑机位。

## 1.278 台暮 · 水镜台转向与两院远景

从水镜台倒退至第三渠时，玩家仍能望见台门和两侧回廊。沿用[镜廊的取景依据](#1265-镜廊--沿池回水镜台)，保留台门、回廊与树冠轮廓。两院的四座石碑和一座拱门原先只有近景模型。远处看不清的凿痕、倒角和石缝也要参与网格处理。

[前院专用副本生成脚本](../Tools/guihuan_import.py)复用 Grotto 下的原网格。近景保留原模型，另外两档按投影尺寸切换。保留材质槽、分区、碰撞与投影设置。由[前院关卡](../Source/JinCi/TempleWalk.cpp)单独加载，检测不到副本或网格档数、材质槽数不符时回到原模型。主庭院、地宫和原始资产未改动。

| 网格 | 近、中、远三角面数 | 中、远档屏幕尺寸 | 材质槽 |
| --- | --- | --- | --- |
| [石碑](../Content/Taimu/SM_TaimuStele.uasset) | 26,764、14,452、5,888 | 0.36、0.16 | 5 |
| [拱门](../Content/Taimu/SM_TaimuArch.uasset) | 61,856、29,072、10,516 | 0.32、0.145 | 7 |

五个实例全部采用远档时共 34,068 面，全部采用近档时为 168,912 面。这里按模型与实例数计算，实际提交给 GPU 的面数取决于相机、遮挡、阴影与 UE 分级选择。

回程时，站在水镜台西侧至两列石灯末端之间，距中轴不超过 1.35 米，按住 Q 会以每秒最多 240 度转向第三渠。保留俯仰角，松开即停。转向期间目标栏暂时收起方向键提示。锁定、移动、练习预警或鼠标调整视角时不主动转向。没有新增存档字段。开发版 `-JinCiOldTaimu` 可同时回看原网格和原操作。

UE 5.9 Mac Development，1280×800。退行与转向分开测试。旧版和新版各取 14 张路线画面、4 张两院固定机位画面，比较第 128–674 行的 RGB 平均绝对变化。四个固定机位中，差值超过 12 级的像素最多占 0.020%。另行模拟按住 Q，转到 40 度后松开，保持朝向，再次按住后停在 180 度，俯仰角保持在负 16 度。按 W 过第三渠后提示前往第二渠。

退行段取第 10–359 帧。每组按旧、新、新、旧复走。第一组 GPU 中位数依次为 23.19、28.26、23.41、22.59 毫秒，第二组为 20.50、20.36、20.28、20.87 毫秒。第二组全程第 10–1327 帧的帧时间第 95 百分位为 21.51、21.29、21.25、22.15 毫秒。网格远档面数减少，当前数据不足以说明实机帧率稳定提高。未达到稳定每秒 60 帧，未测打包版。

### 台暮复测

在工程目录关闭编辑器后执行。UE 5.9 会读回副本，核对三档面数、阈值、材质引用和分区顺序。仅在首次生成缺失副本时加 `-JinCiTaimuApply`。检查脚本需要 NumPy 和 Pillow。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiTaimu \
  -run=pythonscript -script="$PWD/Tools/guihuan_import.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Stage$(date +%Y%m%d%H%M%S)"
for mode in archive canal timing; do
    bash Tools/quanan_study.sh --taimu "${tag}_$mode" "$mode" || break
    python3 -B Tools/taimu_check.py "Saved/Taimu/${tag}_$mode" "$mode" || break
done
```

`archive` 先重走两组 1,340 帧退行路线，另用 620 帧检查 Q 的按下、松开、再次按下和 W 过渠。`canal` 另存路线和转向关键帧，两组退行路线结束后各拍四张侧院固定机位。`timing` 独立运行旧、新、新、旧四组，不截图、不使用 Q 转向。只比较同一条路和相同的相机轨迹。

## 1.265 镜廊 · 沿池回水镜台

从献殿返回，面向水镜台时，柏树和池岸回廊在两侧形成纵深。沿用[云匾的晋祠参考与关卡取舍](#1182-云匾--山门与水镜台)，保留戏台的重檐轮廓、斗拱色带及廊下阴影。两座长池与纸面位置沿用游戏动线。

[前院关卡](../Source/JinCi/TempleWalk.cpp)单独绑定两份网格。近景保留原始几何，远景减少檐口和廊下的细小三角形。屏幕尺寸由 UE 按投影计算。水镜台的下檐沿用简化阴影网格，四段回廊仍自行投影。两者都不参与碰撞，主院与精细地图继续使用原资源。副本缺失或材质槽数异常时加载原网格。

| 前院网格 | 近、中、远三角面数 | 两级屏幕尺寸 | 材质槽 |
| --- | --- | --- | --- |
| [戏台下檐](../Content/Jinglang/SM_JinglangEaves.uasset) | 206096、107169、57707 | 0.47、0.30 | 6 |
| [沿池回廊](../Content/Jinglang/SM_JinglangGallery.uasset) | 33524、18774、10728 | 0.48、0.25 | 7 |

[前院的 20 株大柏](../Source/JinCi/RiverNotes.cpp)保留三档立体枝叶、枝干遮挡处理和阴影。将顶点风动停用距离设为 55 米。近处继续使用原来随枝梢变化的风动权重。

### 镜廊复测

在工程根目录执行。新建网格时给下面的命令另加 `-JinCiJinglangApply`。默认仅读取已有副本，逐档检查三角面、屏幕尺寸、分区、材质槽顺序和材质引用。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiJinglang \
  -run=pythonscript -script="$PWD/Tools/guihuan_import.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

编译后，用新目录分别复测按键、画面及帧耗。沿用 NumPy 和 Pillow。开发版传入 `-JinCiOldJinglang` 可切回 1.264。每次从献殿回访落点起步，固定 30 帧每秒执行按键。第 130 帧看两院方向，第 375 帧看水镜台距离，第 665 帧向北侧移动，第 715 和 755 帧各按一次 E。检查两次拓印只获得一页，未获得两院线索，未触发存读档。

```sh
tag="West$(date +%Y%m%d%H%M%S)"
for mode in keys views timing; do
  bash Tools/quanan_study.sh --jinglang "${tag}_$mode" "$mode" || break
  python3 -B Tools/jinglang_check.py "Saved/Jinglang/${tag}_$mode" "$mode" || break
done
```

UE 5.9 Mac Development，1280 × 800，关闭截图，按旧、新、新、旧顺序各采集 860 帧。逐帧核对其中 800 帧的角色轨迹、视角、相机位置与交互状态。表中单位为毫秒，斜线前为中位数，后为第 95 百分位。

| 行走段 | 旧版一 | 新版一 | 新版二 | 旧版二 |
| --- | --- | --- | --- | --- |
| 回望岔路，第 40 至 163 帧 | 17.15 / 19.73 | 16.64 / 18.61 | 16.68 / 18.82 | 16.87 / 19.09 |
| 沿两池直行，第 164 至 479 帧 | 15.40 / 17.07 | 15.25 / 16.78 | 15.28 / 16.55 | 15.33 / 16.60 |
| 进入台门，第 480 至 639 帧 | 14.15 / 15.04 | 14.12 / 15.07 | 14.06 / 14.78 | 14.18 / 14.87 |
| 行走全段，第 40 至 639 帧 | 15.28 / 17.98 | 15.17 / 17.65 | 15.18 / 17.44 | 15.24 / 17.79 |

本机改善集中在从献殿望向水镜台的岔路段。该段第 95 百分位仍高于 16.67 毫秒。两次新版实测包含建筑与大柏调整的合计影响，未拆分各项收益。

## 1.264 献匾 · 朱门与回访两院

从南北院回到中央石道，玩家能从朱门上方的“献殿”二字辨认前进方向。靠近门前的地面金环按 E 进入献殿。回身走到身后的金环，按 E 回访两院。

### 献殿匾额

沿用[云匾的晋祠参考与游戏取舍](#1182-云匾--山门与水镜台)，采用深底、铜框与暖金字面。前院到献殿之间的朱门是关卡过渡空间。笔画按照简体字从左至右自行绘制，未临摹现场题迹。原有七个菱形与平板共十二个实例仅在旧版或缺失新资源时显示。

[制作脚本](../Tools/yunbian.py)将每笔的中心、宽度和高度沿曲线插值。铜色笔画根部埋入漆木表面，转角处收细，字面略微隆起。两侧各一对卷云，角部加折铜和钉头。[独立母版](JinCi_Xianbian.blend)与 [UE 网格](../Content/Xianbian/SM_Xianbian.uasset)均为 11,616 个三角形，宽 558 厘米、高 168 厘米，中心在前院局部坐标 (−6932, 0, 519)。材质复用鱼沼木材和氧化铜。保留阴影，无碰撞和导航。山门与水镜台仍用原匾额。前院批量实例从 4,303 降至 4,291，另增加一个独立网格组件，136 处支撑不变。

### 回访两院

从献殿返回时，落点离入殿金环只有 3 米。原本的目标会让玩家立刻按 S 回去。[回访方向](../Source/JinCi/Xianbian.h)现在从返回的第一帧引导玩家沿石道前往两院之间。视线偏斜时先提示转向。到达岔路后，只有通往两座门的方向都能留出柱脚净空时才显示对应按键。面向水镜台时按 D 去南院试水，按 A 去北院听瓦。也可以继续直走。

想重进献殿时，转身面对朱门就能看到金环指引。走过岔路、进入院内或折返一段距离后，原有探索提示接管。本次回访方向只随前院实例存在，未写入存档。开发参数 `-JinCiOldXianbian` 可恢复 1.263 的门楼与引导。

### 献匾复测

仓库包含源文件和网格。在工程根目录运行。Blender 默认为实验输出，源文件缺失时可追加 `--publish`。UE 默认只读回验，缺少网格时可追加 `-JinCiXianbianApply`。新资源单独放入打包目录。两处已有匾额的制作命令不变。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/yunbian.py -- --xianbian
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiXianbian \
  -run=pythonscript -script="$PWD/Tools/yunbian_import.py" \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

编译 UE 5.9 后用新标签复测。检查脚本沿用 NumPy 和 Pillow。第 35 帧看远处门额，第 116、150 帧随角色抬头看字面，第 190 帧按 E 入殿，第 275 帧按 E 返回，第 420 帧查看岔路提示，第 610 帧按 E 再次入殿。键鼠复测另从岔路各走一次南北院。对照两侧保持同一角色、走速、相机与 1280 × 800 分辨率。关闭截图时另测帧耗。

UE 5.9 Mac Development，关闭截图，旧、新、新、旧各采集 720 帧，逐帧对齐其中的 660 帧角色与相机轨迹。迎向朱门段的帧耗中位数依次为 13.15、13.11、13.28、13.07 毫秒。再次进入时为 13.20、13.14、13.19、13.14 毫秒。沿石道望回水镜台时，两轮新版的中位帧耗为 17.09 与 17.08 毫秒，P95 为 19.96 与 19.47 毫秒。该回程视角仍高于每帧 16.67 毫秒的参考值。

```sh
tag=Hall01
for mode in keys views timing; do
  bash Tools/quanan_study.sh --xianbian "${tag}_$mode" "$mode" || break
  python3 -B Tools/xianbian_check.py "Saved/Xianbian/${tag}_$mode" "$mode" || break
done
```

## 1.203 洄墨 · 山门渠尺回访

第一道浅渠的石尺在石道左侧。从玩家视角，旧提示只叫人沿路往前走，走过拓印台便会错过。现在，尚未拓印或净泉后第一次回来时，距台 8.75 米内会显示相对镜头的八方位和约数米。进入原交互范围后按 E 当即记录，松手不影响收集。按 Tab 可回看原始拓片。已经收过的拓片可以重看，手记不会重复计数。

站定按住 E 超过 0.18 秒，镜头用 0.41 秒移到两个铜钉之间。根据站位从三个方向选观察点，固定到本次观察结束，避免迈步时切换机位。松键、走动或明显转动鼠标会在 0.29 秒内退出。角色保留原碰撞和投影，控制朝向不变。镜头用人物至视线段的平面距离选位，未对任意新增障碍做扫掠检测。

[渠尺原模型](#1162-渠铭--山门石尺)与两枚铜钉都保留。只在该组件的 Stone 槽实例化 [洄墨材质](../Content/Quming/M_HuimoGauge.uasset)。沿用石灰岩色图与法线，石孔中的墨色沿切角向上渗，从 86 厘米爬到 99 厘米，湿缘先亮后退，完整过程约 2.1 秒。墨线为游戏叙事设计。材质依赖当前石尺世界原点和高度，移动模型须同步调整 [生成脚本](../Tools/huimo_import.py) 与观察点。原网格、铜件、泉灯和水面都不改。

手记的第一条记录描述初见。只有净泉且六页齐全，才会从上道墨迹还原石色，留下下道墨线，回看提示也跟着改变。渠尺是最后一页时当场生效，其他地点收齐后回山门同样生效。状态由已有旅程字段推导，观察进度、镜头和本次回看提示不写档。

### 洄墨复测

在项目根目录执行，标签须未用过。Python 环境需有 Pillow 和 NumPy。直接用 UE Python 命令行运行 `Tools/huimo_import.py` 会核对已保存材质，素材缺失时加 `-JinCiHuimoApply` 可创建。开发版加 `-JinCiOldHuimo` 对照原版。

```sh
bash Tools/huimo_study.sh KeyCheck keys
python3 -B Tools/huimo_check.py Saved/Huimo/KeyCheck keys
bash Tools/huimo_study.sh ViewCheck views
python3 -B Tools/huimo_check.py Saved/Huimo/ViewCheck views
bash Tools/huimo_study.sh TimeCheck timing
python3 -B Tools/huimo_check.py Saved/Huimo/TimeCheck timing
```

六段测试采用独立目录。第一段用 W 靠近，轻按 E，Tab 开合。第二段定机位重看。第三段预置净泉与另五页，按 E 收齐。第四段回到山门长按 E。第五段保持六页、撤去净泉状态，从第一段停步处长按观察。末段在另一侧按 D 打断，记录位置与镜头，不截图。前五段每段取 90 帧。定机位只用于核对墨线位置与亮度。预置终局用于覆盖条件组合，通关与冷启动由独立路线验证。

本机 UE 5.9 在 1280 × 800、30 Hz 固定步长下，新旧各录 450 帧。两条路线的脚下位置、手记页数、输入与控制朝向相符，前三段另逐帧核对机位。取石面两钉之间的斜带，以 0–255 的 RGB 三通道均值检查。补记生效前后，上道从 24.4 回升到 105.1，下道保持在 23.3。长按 E 实机观察时，六页未净泉上道为 27.2，净泉后为 107.8。两线间固定区域内，较初始帧暗逾 46 级的像素依次为 182、2,400、2,773、0，验证墨迹能升起并收回。

另开四次进程，关闭截图，在同一段行走与定机位各取 60 帧，核对 CSV 中的相机位置。表内为 GPU 毫秒中位数 / P95。

| 版本与次序 | 走向浅渠 | 正面看尺 |
| --- | ---: | ---: |
| 原版 1 | 22.046 / 23.106 | 11.898 / 12.842 |
| 洄墨 2 | 21.905 / 22.836 | 11.969 / 12.729 |
| 洄墨 3 | 22.060 / 23.117 | 11.973 / 12.912 |
| 原版 4 | 22.160 / 23.183 | 11.675 / 12.535 |

沿路中位数区间有重叠，近看石尺时新版中位数高约 0.07–0.30 毫秒。这里只覆盖这两段画面，未测打包版或不同硬件。

## 1.184 枋影 · 彩绘木枋的投影

上一版在水镜台机位记录到一帧 353.42 毫秒的长帧，渲染线程的阴影阶段占 246.85 毫秒。本轮保持两组彩绘木枋的可见几何、纹理、位置和阴影质量设置不变，单独替换投影模型。

### 投影和回退

[步道生成代码](../Source/JinCi/TempleWalk.cpp)在每根梁内放一根仅投影的长方体，两侧各收进一段最大凹槽深度。山门与水镜台下层收进 1.296 厘米，水镜台上层收进 2.403 厘米。宽度和高度不变。沿用屋檐的隐藏投影逻辑，按建筑合成两个独立实例组。梁芯不显示、不参与碰撞和导航。若某一组未能完整注册，该组继续使用原始彩绘网格投影。

| 位置 | 可见网格三角面 | 原投影三角面 | 新投影三角面 |
| --- | ---: | ---: | ---: |
| 山门四道 | 2,626 | 2,626 | 192 |
| 水镜台五道 | 3,710 | 3,710 | 240 |
| 合计 | 6,336 | 6,336 | 432 |

按 UE 5.9 实际回读，基础立方体 LOD0 每件 48 面。表中只统计这九根横枋的几何，不代表 GPU 每帧的实际绘制量。投影轮廓不再包含每条凸线，其他光照方向下细小阴影可能不同。开发开关 `-JinCiOldFangying` 恢复原始投影，`-JinCiOldCaifang` 仍会回到替换彩绘前的版本。

### 实机核验

2026 年 12 月 18 日，Mac UE 5.9 Development，Metal。[对照脚本](../Tools/fangying_check.py)核对可见网格、材质、阴影开关、梁芯数量、碰撞和机位。步道 4,303 个实例和 136 处通行支撑保持不变，隐藏投影另计。两版均使用独立用户目录，1400 × 850，固定每秒 30 帧。两张玩家画面和十张固定镜头均按相同帧号采集。

对每个像素计算三个颜色通道的平均绝对差，量程为 0–255。另把每幅图划成 25 × 25 像素的小块，检查局部偏差，避免全图平均值掩盖小面积漏光。

| 机位 | 全图平均差 | 差异最大的小块均值 |
| --- | ---: | ---: |
| 山门玩家 | 0.02425 | 1.099 |
| 水镜台玩家 | 0.00496 | 0.859 |
| 石道远景 | 0.00286 | 0.887 |
| 水镜台上层 | 0.00013 | 0.004 |
| 戏台檐下 | 0.00041 | 0.030 |
| 穿过戏台回看 | 0.00025 | 0.005 |

12 组画面中，全图与小块差异最大值均出现在山门玩家机位。梁底、匾额边缘和柱头未见明显漏光。玩家视角内其他动态物体也会影响比较。

### 水镜台性能

从浅池前石道向水镜台看，1920 × 1080 离屏渲染，69°，关闭截图、垂直同步和帧率上限。每次新进程记录 520 帧，从 0 编号。第 120 至 519 帧全部纳入统计，每版合并 1,600 帧。P95 按合并样本最近秩计算。下表均值与 P95 的单位为毫秒。

| 顺序 | 原始均值 | 简化均值 | 原始 P95 | 简化 P95 | 超过 50 毫秒的帧数，原始 / 简化 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原、简、简、原 | 25.85 | 25.69 | 28.71 | 28.38 | 3 / 1 |
| 简、原、原、简 | 25.16 | 24.90 | 27.50 | 27.08 | 0 / 0 |
| 合并 | 25.50 | 25.29 | 28.16 | 27.88 | 3 / 1 |

预热后，两组的均值差距都不到 0.3 毫秒。原始投影最慢一帧耗时 131.12 毫秒，渲染线程的可见性等待为 120.50 毫秒。简化投影最慢一帧耗时 60.19 毫秒，可见性等待为 46.67 毫秒。四个长帧的渲染线程阴影计时均不超过 2.02 毫秒。两版均未重现上轮的 353 毫秒长帧。场次间差异和偶发等待仍然存在，无法确认该长帧的根因。

开场单列。四次原始投影的第 2 帧为 85.46–98.16 毫秒，四次简化投影为 98.28–151.24 毫秒。第 1 帧渲染线程资源初始化在两版均为 25–28 毫秒，未复现上轮 216.88 毫秒的初始化峰值。简化投影第 2 帧最慢的两次启动中，前院植被首次创建分别为 104.29 和 114.40 毫秒。各线程可能并行或等待，不能将各项相加。

[前院植被计时](../Source/JinCi/GardenLife.cpp)显示，8 次启动进入前院创建阶段时，10 项后台几何生成任务均已完成。注册阶段占前院植被创建时间的 89.3%–96.6%。上述两次较慢的启动中，这一阶段分别用了 97.49 和 102.14 毫秒。此项包括包围盒计算、可见性与投影设置和组件注册，尚不能归因于其中某个调用。后续应细分这一阶段，同时检查首次进入时的树影和遮挡。

UE 5.9 开发版编译通过。两条游玩路线、两次独立进程的键鼠存档写入与恢复、四种终战、分区植被首次创建和 41 张独立实机截图均通过检查。另通过序章、泉水教学、树冠距离三组 C++ 测试和 227 项 Python 测试。本轮未验证发行版打包。

### 复测

先编译开发版，关闭已经载入工程的游戏实例。采集目录使用新名称。Python 对照需要 NumPy 和 Pillow。

```sh
bash Tools/jinci.sh build
bash Tools/quying_study.sh PairA fangying
bash Tools/gate_sky.sh casts-bench BenchA
bash Tools/gate_sky.sh casts-reverse BenchB
python3 -B Tools/fangying_check.py Saved/Fangying/PairA --bench Saved/Fangying/BenchA Saved/Fangying/BenchB
```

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
