# 晋祠庭院材质

打开 `/Game/Maps/L_JinCi_Surface`。在内容浏览器的 `Courtyard` 下查看 Geometry、Materials、Textures。材质和贴图均已存入 UE 资源包，试玩不需要 Blender、Python 或 Saved 中的缓存。原始白盒、第一版建筑地图和展示用 .blend 与 .glb 保持原样。

## 1.160 拱影 · 鱼沼白阶下的退水倒影

退水末段从东南拓印台看向拱口。水面低于泥床后，原先阶脚的浅水和开阔处一样亮。现在石条和拱脚在薄水中留下暗部，水痕经过拱洞时仍有天光，玩家可以沿它追到桥墩下。

[反射计算](../Tools/gongying.py)将反射线转入四处阶脚各自的坐标系，按[拱基模型](../Tools/gongji.py)的尺寸求交。拱口宽 88 厘米，起拱线高出泥床 16 厘米。拱圈用 11 块石头的角度分段，阶侧两道线脚沿坡抬升。靠近石脚有一线细小的亮边，拱口留出通光的缺口。水纹改变反射方向，碎石和草根仍沿用原先的接触图。

[泥床材质](../Content/Gongying/M_GongyingBed.uasset)沿用六次纹理采样。水面经过关卡中高度为 −700 厘米的泥床时，池底先保留一层接近原水面的青色，随后随水位再下降 42 厘米逐渐显露石影。全程使用现有水位参数，未改动水闸时间、通行规则或碰撞。只处理池底残水，不补深水中的拱影。反射按石阶的简化轮廓估算，无法映出主角和怪物。调整拱门、白阶位置或泥床高度时需复核求交坐标。

[关卡装配](../Source/JinCi/Court.cpp)要求四处拱基、100 级踏步对齐和四组匹配的地被，缺失时沿用原有回退顺序。开发版用 `-JinCiOldGongying` 关闭新效果。UE 5.9 Python 命令行以 `-JinCiDetail -JinCiGongyingApply` 运行 [qianhen_import.py](../Tools/qianhen_import.py) 仅创建缺失材质，独立重读用 `-JinCiGongyingInspect`。

### 同机位检查

```sh
bash Tools/shuye_study.sh --gongying Pair02 tide
python3 -B Tools/gongying_check.py Pair02
bash Tools/shuye_study.sh --gongying Time02 timing
python3 -B Tools/shuye_check.py --gongying Time02 timing
```

每次使用新目录名。画面检查使用 NumPy 和 Pillow。玩家视角、贴近阶脚和退水末段各 90 帧。每帧 1280 × 800，固定步长每秒 30 帧。

[逐帧检查](../Tools/gongying_check.py)核对 270 对截图的机位、水位曲线、材质水位参数和四组水草的显隐。实际水面从 −697.90 厘米降至 −701.57 厘米时跨过泥床。对照画面的下方 550 行，以每个像素相邻两帧 RGB 三通道绝对差的最大值为变化量，任一通道相差至少 15 级即记为明显变化。

| 退水跨过泥床的两帧 | 平均变化量 | 明显变化的像素占比 |
| --- | ---: | ---: |
| 1.159 舒叶 | 6.72 | 7.71% |
| 拱影初版，石影直接出现 | 10.01 | 29.69% |
| 1.160 拱影，分段显露 | 4.85 | 5.09% |

修正版随后 14 帧的变化量没有超过交接帧。末帧拱口附近 260 × 150 像素区域的 RGB 均值比舒叶低 8.28 级。近景仍有可见的水面切换，以上测量只覆盖东南白阶机位。

### 近景性能

本机 Mac 版 UE 5.9，1920 × 1080，固定在东南白阶侧面，水位 −830 厘米。每次独立启动，关闭垂直同步，丢弃前 240 帧后统计 480 帧。单位为毫秒。

| 顺序 | 版本 | 帧耗中位数 | P95 | 最大帧耗 | GPU 中位数 |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1.159 | 13.984 | 14.745 | 19.386 | 13.479 |
| 2 | 1.160 | 13.995 | 14.729 | 25.865 | 13.527 |
| 3 | 1.160 | 14.380 | 17.238 | 23.204 | 13.978 |
| 4 | 1.159 | 14.191 | 15.163 | 18.201 | 13.689 |

两次帧耗中位数的均值比旧版高约 0.10 毫秒。第三轮 P95 超过 16.67 毫秒。这组采样覆盖退水结束后的固定近景，无法代表整段退水或全关卡性能。

## 1.158 穗影 · 水镜台池沿草丛的倒影

上一版的水面能映出远处建筑和纸偶，靠近池沿时却看不到新种的草穗。从教学池向右岸看，草丛正下方只有柱影。现在[水镜台](../Source/JinCi/TempleWalk.cpp)优先载入 [M_SuiyingWater](../Content/Suiying/M_SuiyingWater.uasset)，保留原有池底折射、石缝沉积、纸偶正反面、脚步波和教学回响。开发版用 `-JinCiOldSuiying` 回看 1.157。

### 轮廓从哪里来

[植被生成器](../Source/JinCi/GardenLife.cpp)在开发版串行导出两岸种植带的三角形。左岸 20736 面，右岸 21892 面，包含散草、苔土和穗粒。坐标取自网格移到局部原点之前，竖向以水面为零点。导出仅在显式指定生成参数时执行。游戏运行时从 UE 资产读取数据，无需原始导出文件。

[生成脚本](../Tools/suiying_bake.mjs)按每侧 8 个左右斜率和 4 个上下斜率，将网格投到穿过种植带的平面上。采样时剔除水下部分并只保留沿反射方向最近的三角形。每个角度先计算 2048 × 256 个样本，每四个相邻样本合成一个像素。64 个角度合并为一张 [4096 × 2048 的线性数据贴图](../Content/Suiying/T_SuiyingBank.uasset)。三个通道分别记录草叶覆盖率、穗粒覆盖率和乘过覆盖率的亮度。

[水面材质](../Tools/suiying_water.py)按观察方向和波纹法线计算反射光线与左右岸的交点，在邻近四个方向之间插值。根部固定，上部按两种风动频率近似摆动。倒影位于远景之前，纸偶和石沿仍能遮挡草丛。过于斜视、陡峭或像素跨度过大的区域会淡出。补充这一层不需要额外的场景相机。

轮廓来自静止网格。近看时叶片的交叠和摆动与实体有细微差异。沿中轴接近戏台时变化很小。该方法不能反射自由移动的主角，也不覆盖其他水域。改动两岸种植位置或水面高度后需重新生成覆盖图。

### 实机核对

Mac UE 5.9 开发版，1280 × 800，固定每秒 30 帧。场景测试 `Pair02` 包含中轴远景、纸偶、右岸、斜看池沿和左岸。每版 450 帧，相机和纸偶姿态一致，步道 40 批植被的网格哈希全部相同，保留 4412 个构件和 136 个碰撞支撑。纸偶倒影区域的相邻帧平均绝对亮度差均为 1.322。

在三个水面局部区域内，按每帧新旧图像灰度差至少 8 级统计变化像素。表中的数字描述倒影的可见范围，受角度、背景和波纹影响。

| 机位 | 90 帧最少 | 中位数 | 最多 |
| --- | ---: | ---: | ---: |
| 右岸 | 1766 | 2199 | 2495 |
| 斜看池沿 | 871 | 1168 | 1451 |
| 左岸 | 393 | 1322 | 2078 |

教学复测 `Retry01` 每版 180 帧，首次漏接提示波的位置和持续时间一致，第二次回响成功。角色生命始终为 100，锁定目标保持为 23。测试调用角色动作，未测量真实键盘输入延迟。

### 右岸近景帧耗

`Steady01` 采用 1920 × 1080 的右岸近景。关闭垂直同步和帧率上限，不截屏。每轮预热 240 帧，再测量 480 帧。表内时间单位为毫秒。

| 顺序 | 版本 | 帧耗中位数 | P95 | 最慢帧 | GPU 中位数 |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1.157 | 14.56 | 15.96 | 49.66 | 14.05 |
| 2 | 1.158 | 14.44 | 15.89 | 20.18 | 13.94 |
| 3 | 1.158 | 14.50 | 15.66 | 19.83 | 14.05 |
| 4 | 1.157 | 14.48 | 15.58 | 16.61 | 14.02 |

四轮预热期间各有 3 帧超过 50 毫秒，测量期间均为 0 帧。该机位两版的中位数接近。纸偶近景与此处的场景负载不同，不能用这一组数据推断纸偶附近或全程的帧率。

### 复测与重建

在工程根目录使用新的输出名称。截图检查需要 Pillow 和 NumPy。

```sh
bash Tools/jinglan_study.sh --suiying View01
python3 -B Tools/jinglan_check.py --suiying View01
bash Tools/jinglan_study.sh --suiying Lesson01 retry
python3 -B Tools/jinglan_check.py --suiying Lesson01 retry
bash Tools/jinglan_study.sh --suiying Time01 timing
python3 -B Tools/jinglan_check.py --suiying Time01 timing
```

如需重建，使用没有旧导出结果的工作目录。先编译开发版，关闭编辑器，运行 `bash Tools/suiying_export.sh`，再运行 `node Tools/suiying_bake.mjs` 和 `node Tools/suiying_bake.mjs --check`。脚本需要 sharp，生成文件在 `Saved/Suiying`。第二次计算按字节核对本机结果。

首次导入使用 UE Python 命令行执行 `Tools/suiying_water.py`，带上 `-JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiSuiyingApply`。已有数据贴图不会自动覆盖。更新网格后须在编辑器中将新的 `T_SuiyingBank.png` 重新导入同名贴图。再次执行材质脚本时去掉 `-JinCiSuiyingApply` 可只读检查材质、参数和贴图连接。

## 1.157 漪石 · 水镜台浅池的折射与池底光纹

[水镜台](../Source/JinCi/TempleWalk.cpp)加载独立的 [M_YishiWater](../Content/Yishi/M_YishiWater.uasset)，缺失时沿用纹金等旧版材质。开发版加 `-JinCiOldYishi` 即可回看 1.156。新资源已列入打包目录。水池尺寸仍为 796 × 1008 厘米，移动和碰撞仍由原有路面处理。水下石板与水深服务于游戏画面，未按文物实测复原。

### 从水面看到石板

- [漪石材质脚本](../Tools/yishi_water.py)使用观察方向和扰动法线计算折射。表现水深由边缘 0.45 厘米过渡到中心 13.45 厘米，折射采样限制在池壁以内。为使近景石缝能随水面弯曲，折射使用的法线横向分量放大至 2.45 倍，倒影仍按原有幅度扰动。
- 石板保留 82 × 56 厘米的错缝铺法。按横纵两个方向分别过滤石缝，叠加近岸苔色与缝边沉积。水越深，红光衰减越明显，石面偏青绿。池底光纹复用风浪的方向与时间参数，加入慢速横向扰动，降低斜视和远景的强度。
- 水面上方的板岩边高 1.1 厘米，铜条上边缘高 2.3 厘米，距侧岸水线 4.5 厘米。材质根据反射方向和这些距离估算近岸遮挡与暖色反光。光纹和水线均为着色器近似。远景仍然使用原环境图，无法实时反射路过的主角与摇动的草叶。
- 保留纸偶正反两面、两组脚步波和漏接回响的独立波源，仍然使用五张贴图。[生成器](../Tools/yingling_water.py)回读材质节点，检查贴图、七个向量参数与着色器代码。显式传入 `-JinCiYishiApply` 才会写入新材质。已有材质只更新折射、池底和倒影三个自定义表达式。

### 实机检查

Mac UE 5.9 开发版在 1280 × 800 下按固定 30 帧每秒采集。场景测试 `Pair03` 包括走近戏台、纸偶倒影、池底、临岸和回望山门五个机位。两个版本各录制 450 帧，逐帧核对相机、截图编号与纸偶动作。两版的步道均有 4412 个构件、136 个碰撞支撑。只有水面使用不同材质。

取三个固定区域，用 0 至 255 的灰度值统计相邻帧的像素亮度绝对差。数值增加表示该区域变化更明显，无法单独说明写实程度。

| 区域 | 旧版平均 | 新版平均 | 旧版第 99 百分位 | 新版第 99 百分位 |
| --- | ---: | ---: | ---: | ---: |
| 纸偶倒影 | 1.151 | 1.322 | 16 | 17 |
| 浅池石板 | 0.610 | 1.141 | 3 | 7 |
| 贴近池沿 | 1.949 | 2.331 | 17 | 18 |

教学测试 `Retry01` 每版 180 帧，在第一个时机漏接，第二次接回回响。波源位于纸偶脚边的池内坐标 (−105, 0)，经过 30 次有效更新后关闭。第 129 帧的教学状态均为 7，警示计时归零，生命保持 100，锁定目标保持为 23。测试通过角色动作调用复现流程，未覆盖物理键盘的输入延迟。

### 纸偶近景帧耗

`Steady01` 固定在纸偶近景，1920 × 1080，关闭垂直同步与帧率上限，不录制截图。每轮取 720 帧，前 240 帧预热，后 480 帧统计。表内时间单位为毫秒。

| 顺序 | 版本 | 帧耗中位数 | P95 | 最慢帧 | GPU 中位数 | 预热段超过 50 毫秒 | 统计段超过 50 毫秒 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1.156 | 21.89 | 23.25 | 37.57 | 21.33 | 4 | 0 |
| 2 | 1.157 | 22.13 | 25.33 | 27.04 | 21.68 | 4 | 0 |
| 3 | 1.157 | 21.99 | 23.81 | 27.45 | 21.51 | 4 | 0 |
| 4 | 1.156 | 21.44 | 23.43 | 61.04 | 20.99 | 3 | 1 |

按每版两轮中位数的平均值比较，新版增加约 0.40 毫秒。该机位尚未达到每帧 16.67 毫秒的目标。旧版第四轮出现一次慢帧，无法据此判断新版解决了卡顿。

### 复测

在工程根目录运行[录制脚本](../Tools/jinglan_study.sh)和[检查脚本](../Tools/jinglan_check.py)。每项使用新的输出目录，图片检查需要 Pillow 和 NumPy。

```sh
bash Tools/jinglan_study.sh --yishi View01
python3 -B Tools/jinglan_check.py --yishi View01
bash Tools/jinglan_study.sh --yishi Lesson01 retry
python3 -B Tools/jinglan_check.py --yishi Lesson01 retry
bash Tools/jinglan_study.sh --yishi Time01 timing
python3 -B Tools/jinglan_check.py --yishi Time01 timing
```

## 1.155 铸字 · 水镜台的归字拓印

### 从池边看笔画

站在水镜台向拓印点看，旧版的横折是几根圆柱相交。斜看时能看见圆形端盖、撇画上的一道亮线和右下角的交叉缝。这个“归”字是为游戏设计的解谜线索，形制、尺寸和磨损由本项目设定。

[步道构建代码](../Source/JinCi/TempleWalk.cpp)在原有石板上生成三块相连笔画的轮廓，分别对应左竖、长撇和右侧带折角的部分。左竖收尖，长撇向池边弯出。右侧三横与竖画共用一块字面。66 个轮廓点沿四层截面生成 264 个顶点和 456 个三角面，合并到同一个网格段。顶面以平面多边形剖分，侧面分三段倒角，朝下开口藏在板面下方 3 毫米。字顶高出石板 2.03 厘米。石板中心、拓印判定、柱础、铜边与水面沿用上一版。步道少了 7 个圆柱实例，新增 1 个无碰撞网格，136 处支撑保持不变。

[铜字材质](../Content/Wenjin/M_ZhuziBrass.uasset)使用[可重建的材质图](../Tools/zhuzi_brass.py)。沿倒角展开纹理，在约 1.55 厘米的水平投影上保留约 2.98 厘米的截面长度。字面使用 13 厘米和 52 厘米两档纹理，叠加细小凹坑法线。靠石面的接缝偏暗，折边较亮，氧化区更粗糙。沿用工程内的两张纹理，三次采样，无自发光。该材质只用于铜字，石板和池沿铜边未换材质。两者薄边仍可见少量纵向纹理拉伸。

### 实机核对

Mac UE 5.9，`low02` 和 `inlay02`。固定 1280 × 800 和每秒 30 帧，独立用户目录。低机位拍摄新旧各一张，玩家和俯视机位每版分别拍摄 90 帧，总计 362 张。全部通过相机、角色位置、帧号、大小、材质和碰撞核对。玩家和俯视机位检查了纸偶的反射姿态。

- 从 (−19555, 763, 3668) 斜看字面，右下角的端盖、断缝和撇画上的亮线已消失。第 126 帧有 105,583 个像素的 RGB 最大通道差超过 12 级。画面上方 200 行的最大通道差均值为 0.08 级。该数据用于判断变动范围。
- 俯视字板，90 帧里中横和邻近石面的平均灰度分别为 128.07 和 51.13，范围为 0 至 255。字面比之前的亮金色更暗，各帧两处的灰度差均大于 18。字板位置和拓印提示保留。
- 从玩家位置 (−20450, 0, 3692.15) 看浅池，全图平均灰度绝对差为 0.0279。纸偶倒影采样区两版的平均灰度均为 129.797，相邻帧平均绝对差均为 0.683。

主线在水镜台取到第 2 枚拓片，回访后集齐 6 枚。主线和潜行、两个独立存档进程、四种终战、41 张场景截图及 183 项离线测试通过。离线检查覆盖了新旧铜字混用、碰撞误开、截面展开长度和轮廓边反向等异常。

### 低角度计时

`Profile01` 在同一个斜视机位以 1920 × 1080 窗口交错运行，不截图、不锁帧、关闭垂直同步。每次记录 220 帧，统计第 60 至 219 帧。单位为毫秒。

| 启动次序与版本 | 帧耗中位数 | P95 | 最慢帧 | GPU 中位数 |
| --- | ---: | ---: | ---: | ---: |
| 原版 01 | 15.42 | 18.75 | 29.36 | 14.93 |
| 铸字 02 | 14.67 | 15.95 | 41.92 | 14.26 |
| 铸字 03 | 15.05 | 17.08 | 26.99 | 14.69 |
| 原版 04 | 15.87 | 18.61 | 28.04 | 15.31 |

新版两次帧耗中位数均略低于原版，但其中一次峰值更高。每版仅两次短测，只能说明这台 Mac 在这个机位未出现持续的帧耗上升。

### 复测与重建

在 Mac 上编译开发版后关闭其他 UE 实例。每轮使用独立标签，图片对照需要 NumPy 与 Pillow。加 `-JinCiOldZhuzi` 可恢复 1.154 圆柱笔画，材质未能加载或字面剖分失败时也沿用圆柱。旧版沿阶和初光的采集脚本保留各自的字形。

```sh
bash Tools/jinglan_study.sh --zhuzi LowRepeat01 low
python3 -B Tools/jinglan_check.py --zhuzi LowRepeat01 low
bash Tools/jinglan_study.sh --zhuzi InlayRepeat01 inlay
python3 -B Tools/jinglan_check.py --zhuzi InlayRepeat01 inlay
bash Tools/jinglan_study.sh --zhuzi ProfileRepeat01 timing
python3 -B Tools/jinglan_check.py --zhuzi ProfileRepeat01 timing
```

材质已入库。仅在资产缺失时使用 `-JinCiZhuziApply` 创建，检查现有材质时省去此开关。两种模式都核验采样、材质输出和非自发光设置。

```sh
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -JinCiZhuziApply -run=pythonscript -script="$PWD/Tools/zhuzi_brass.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.152 纹金 · 水镜台远景和倒字

从山门方向走近纸偶，右侧水面在低角度下容易糊成一整块蓝灰色。原来水面法线和天空倒影都按地面上每像素覆盖的厘米数过滤。远端地面纵向跨度较大，导致横向的柱影和风纹也被抹平。

[纹金材质](../Tools/wenjin_water.py)分别计算沿风向和横风方向的像素跨度，用来过滤三组波纹。在远处以低角度观察时，改用观察方向的仰角变化估算 4096 × 1024 环境图的采样范围。纸偶的正反面投影、两组脚步波源、漏接回响的独立波纹和水下石板沿用镜澜。建筑和山林倒影仍使用预先采集的环境图，无法实时反映路过的角色或树枝的摆动。

### 倒字与拓印

俯看水镜台右岸，原来的“归”字上方被柱础遮住。柱础中心在 (−19252, 695)，半径 79.54 厘米。将[字板](../Source/JinCi/TempleWalk.cpp)从 (−19366, 707) 移至 (−19442, 687)，外沿缩为 201 × 208 厘米，距柱础约 10 厘米。七段笔画嵌进石面，保留原来的字形。字板中心距[拓印点](../Source/JinCi/RiverNotes.h)约 165 厘米，仍在 175 厘米可交互范围内。交互点、收集顺序、存档格式和教学铜环保持原样。

两条池沿嵌线和七段笔画使用同一份无自发光的铜材质。铜绿与磨损按世界坐标采样，避免纹理跟着长笔画拉伸。深色字板沿边刻两道细线，复用石灰石颜色与法线贴图。刻线和氧化层属于材质细节。水面、嵌铜和字板均不参与碰撞。实机加载步道时记录 4419 个构件、136 个碰撞支撑，与上一版相同。

### 新旧版本对照

在 Mac UE 5.9 开发版用独立测试目录录制，固定每秒 30 帧，1280 × 800。通过 `-JinCiOldWenjin` 回到镜澜。以下画面编号从零开始。

- `Inlay03` 每版 180 帧。前 90 帧用带界面的玩家相机，角色位于 (−20450, 0, 3692.15)。后 90 帧定机位俯看拓印点，检查遮挡和材质。
- `Pair03` 每版 450 帧。从正面、纸偶旁、斜侧、池沿和回望山门五个角度观察。
- `Retry01` 每版 180 帧。脚本触发施印，第一轮漏接后在第二轮回响，逐帧核对波纹、锁定目标、生命值和教学进度。

以 0 到 255 灰度计算，取玩家视角下纸偶右侧水面，横坐标 686 至 804，纵坐标 500 至 567。平均亮度由 128.84 变为 129.81。相邻帧绝对差均值从 0.43 增至 0.68，第 99 百分位从 1 增至 6。相隔半秒的绝对差均值从 2.57 增至 6.18。这些数值描述水面变化幅度。新版字板中间横笔采样区的平均灰度为 189.61，下方空白石面为 50.31。 纸偶近景沿用上一版的右侧采样区，两版的相邻帧绝对差均值均为 1.15，相隔半秒的绝对差均值均为 9.30。

低机位贴近池岸看字板时，薄边上的竖向纹理稍有拉伸。笔画仍由七段圆柱拼合，转折处可见接缝。字板与浅池是游戏线索和教学空间的美术设计。

`Profile01` 在正面机位 (−20730, −56, 3780) 交错测四轮，1920 × 1080，关闭垂直同步，无截图、操作和存档。每轮 220 帧，舍弃前 60 帧。下表单位为毫秒。

| 轮次 | 帧耗中位数 | P95 | 最慢帧 | GPU 中位数 |
| --- | ---: | ---: | ---: | ---: |
| 镜澜 1 | 21.85 | 23.27 | 24.30 | 21.36 |
| 纹金 2 | 21.64 | 23.22 | 24.02 | 21.10 |
| 纹金 3 | 21.64 | 23.50 | 26.85 | 21.18 |
| 镜澜 4 | 21.64 | 23.12 | 27.04 | 21.14 |

按每版两轮取均值，帧耗中位数相差约 0.11 毫秒，纹金的 P95 高约 0.17 毫秒。单机短样本只用于检查此机位是否出现明显开销。上一节镜澜的测试机位靠近纸偶，不能与本表直接比较。

### 复现

[三份材质](../Content/Wenjin)已列入打包目录。以下命令检查已生成的资源。首次创建缺失资源需额外加 `-JinCiWenjinApply`。编译工程后用新目录名录制。画面检查使用 NumPy 和 Pillow。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/wenjin_water.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinglan_study.sh --wenjin TabletRepeat01 inlay
python3 -B Tools/jinglan_check.py --wenjin TabletRepeat01 inlay
bash Tools/jinglan_study.sh --wenjin ViewsRepeat01
python3 -B Tools/jinglan_check.py --wenjin ViewsRepeat01
bash Tools/jinglan_study.sh --wenjin RetryRepeat01 retry
python3 -B Tools/jinglan_check.py --wenjin RetryRepeat01 retry
bash Tools/jinglan_study.sh --wenjin ProfileRepeat01 timing
python3 -B Tools/jinglan_check.py --wenjin ProfileRepeat01 timing
```

## 1.151 镜澜 · 水镜台教学浅池

从山门顺着石道走近水镜台，教学池原本在第三人称视角下接近一整块灰色镜面。旧版按像素在池面上覆盖的范围减小法线扰动。视线贴近水面时，长波也会同时减弱。[镜澜水面](../Tools/jinglan_water.py)沿用[鉴波的戏台环境图](#164-鉴波--水镜台前的浅池)，分别过滤三组不同方向和尺度的风纹。波纹在岸边减弱，池沿叠加一组短波。水下石板沿用 82 × 56 厘米的错缝铺法，加入分块色差，增强接缝、泥沙与浅岸的层次。

[纸偶倒影](../Tools/yingling_water.py)继续读取纸偶的升降和转向，使用正反两张图近似服饰轮廓。新版减小了反射中服饰的摆幅，避免图案和教学环同时破碎。池面仍是 796 × 1008 厘米，沿用现有五张贴图和两处脚步波源。碰撞仍由路面提供。环境图不会实时更新行人和草木，近侧视角的纸偶倒影仍会淡出。浅池深度按游戏画面设计。

### 漏接回响

[操作策划](../Design/01-角色与操作.md)规定新手漏接不受伤，水面轻震。旧版播放水声和提示，未向材质发出水波。[教学逻辑](../Source/JinCi/FirstSteps.cpp)现在收到 `Event.Missed` 时，通知[水镜台](../Source/JinCi/TempleWalk.cpp)从纸偶脚下发出一次波纹。新参数 `LessonPulse` 在池心相对坐标 (−105, 0) 厘米处开始计时，波峰以每秒 202 厘米向外扩散，约 1.02 秒后清除。波源不占用脚步槽位，暂停时停止推进，不写入存档。回响窗口、生命值和下一步教学条件保持原样。

### 实机核对

Mac UE 5.9 开发版，1280 × 800，固定每秒 30 帧。两版均用独立用户目录。开发参数 `-JinCiOldJinglan` 恢复原材质。

- `Retry01` 通过实际的施印动作和回响计时逻辑验证重试，使用脚本触发操作。每版 180 帧，从 0 编号。第 9 帧施印命中，第一轮不作回应，第 69 帧漏接并重新倒计时。新版逐帧回读材质参数，第 99 帧波源复位。第 126 帧开始回响，第 129 帧成功。全程保持锁定和 100 点生命值。新旧两版的动作、提示时刻和教学进度一致。
- `Pair02` 每版五组镜头各 90 帧，依次为正面接近、纸偶定机位、浅池斜视、池沿近景和回望山门。检查相机、倒影姿态和截图顺序。

取纸偶定机位右侧的水面区域，横坐标 1010 至 1239，纵坐标 365 至 749。按 0 到 255 灰度计算，平均亮度从 70.91 变为 70.11，相邻帧平均绝对差从 0.73 变为 1.15，差值的第 99 百分位从 10 变为 16。相隔半秒的平均绝对差从 3.84 变为 9.30。倒影运动更明显，细节的逐帧变化也有所增加。此项只测画面变化幅度。

用常规游玩相机复核，近景的柱影和池底接缝已经清楚。从山门正面接近时，纸偶右侧至池远端仍有一块水面偏平。池沿的黄铜嵌线与倒字笔画也偏亮。下轮用带界面的 `JinCi_WaterStage` 和近景 `Lip` 交叉检查，同时保留铜环的辨识度。

另在纸偶机位以 1920 × 1080 交错运行四轮，不截图、不输入、不存档，关闭垂直同步。每轮 220 帧，剔除前 60 帧。单位为毫秒。

| 轮次 | 帧耗中位数 | P95 | 最慢帧 | GPU 中位数 |
| --- | ---: | ---: | ---: | ---: |
| 旧版 1 | 21.12 | 22.57 | 23.99 | 20.69 |
| 镜澜 2 | 21.05 | 22.59 | 24.67 | 20.69 |
| 镜澜 3 | 21.11 | 22.73 | 25.21 | 20.68 |
| 旧版 4 | 21.10 | 22.52 | 24.21 | 20.74 |

两轮中位数取平均，旧版 21.11 毫秒，镜澜 21.08 毫秒。镜澜的 P95 平均高约 0.12 毫秒。采样只覆盖本机固定视角下的常态水面，未测漏接瞬间的峰值或整段游玩性能。

### 重建与复拍

[材质资源](../Content/Jinglan/M_JinglanWater.uasset)已加入打包目录。以下命令默认只检查已有资源。首次创建缺失材质时给 UE 命令增加 `-JinCiJinglanApply`。编译开发版后使用新的目录名复拍。画面检查需要 NumPy 和 Pillow。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/jinglan_water.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinglan_study.sh PairRepeat01
python3 -B Tools/jinglan_check.py PairRepeat01
bash Tools/jinglan_study.sh RetryRepeat01 retry
python3 -B Tools/jinglan_check.py RetryRepeat01 retry
bash Tools/jinglan_study.sh ProfileRepeat01 timing
python3 -B Tools/jinglan_check.py ProfileRepeat01 timing
```

## 1.149 殿影随波 · 鱼沼高水位

从献殿门内望向圣母殿。原先水中朱柱和灯笼混成大片粉灰色，移动到池心时也很难分辨。原材质根据单个像素覆盖的水面宽度选取庭院全景图的细节等级。视线贴近水面时，沿视线方向的覆盖范围增大，柱影横向细节也被一起滤掉。

[映波材质](../Tools/yingbo.py)在池心掠视角按视线仰角的屏幕变化选取细节等级，保留远处滤波。只在读取 `T_Court` 时收窄反射方向的摆幅，最大收窄 49%，略微加强背阴木色。近岸、荷叶和俯视区域渐退到原有采样，水位降到 −450 厘米时新效果完全退出。风纹、接触阴影、桥柱和入水事件沿用原有路径。庭院反射仍取自预先生成的全景图，不能实时映出经过的角色，也不能保证在每个侧向机位都与建筑完全对齐。

[精细版场景](../Source/JinCi/Court.cpp)成对使用 [静水](../Content/Yingbo/M_YingboPool.uasset)和[踩水](../Content/Yingbo/M_YingboWake.uasset)材质，任一缺失就成对回退。开发版加 `-JinCiOldYingbo` 可单独切回轻舞。没有新增纹理采样、碰撞或存档字段。[生成脚本](../Tools/yingbo_import.py)默认检查现有资源，用 UE Python 命令行加 `-JinCiDetail -JinCiYingboApply` 创建缺失材质。重新启动后检查到静水无脚步参数，踩水保留四个事件参数。

### 同机位实机对照

Mac UE 5.9，`Pair01`，1280 × 800，固定每秒 30 帧。每版依次记录入口静看、向池心推进和定机位退水各 90 帧。逐帧核对相机、水位与岸墙湿痕参数。测试镜头用 90 帧展示退水，游戏中的退水时长不变。

入口取横坐标 335–799、纵坐标 358–416 的灰度图，范围 0 至 255。对 90 帧均值图计算横向相隔四像素的平均亮度绝对差，用来观察竖向柱影的对比。另在各帧原图上测量时间变化。

| 版本 | 平均亮度 | 柱影区域横向差 | 相邻帧平均差 | 相邻帧差第 99 百分位 | 间隔半秒平均差 |
|---|---:|---:|---:|---:|---:|
| 轻舞 | 95.254 | 2.177 | 0.697 | 5 | 4.546 |
| 映波 | 94.957 | 4.732 | 0.747 | 6 | 5.126 |

柱影更清楚，水纹的逐帧亮度变化也略有增加。退水最后 15 帧，两版全画面亮度平均绝对差为 0.0033。上述差值只用于比较这个测试镜头。

另用 `-JinCiPortraits -JinCiHuitanStudy` 和独立的 `-UserDir` 录制 270 帧台阶入水过程。固定每秒 30 帧，从 0 编号。第 26 至 43 帧提示危险，第 44 帧入水并开始计时，第 63 帧可见角色身后的环形波纹。第 133 帧累计 3 秒，第 134 帧回到岸上，计时归零。第二次入水后按游戏的 3.5 秒曲线退水，水线与浸水状态一致。

### 入口帧耗与复测

`Profile01` 单独测量满水入口。1920 × 1080，关闭垂直同步和帧率上限，不截图、不锁步。每次测 220 帧，取最后 160 帧，单位为毫秒。

| 顺序 | 版本 | 帧耗中位数 | 第 95 百分位 | 最大值 | GPU 中位数 |
|---|---|---:|---:|---:|---:|
| 01 | 轻舞 | 18.52 | 19.09 | 19.47 | 18.13 |
| 02 | 映波 | 17.75 | 18.16 | 20.07 | 17.34 |
| 03 | 映波 | 18.36 | 19.03 | 19.70 | 17.93 |
| 04 | 轻舞 | 18.40 | 19.05 | 21.20 | 17.95 |

本机入口视角没有观察到持续的帧耗上升。每版仅两次，不能推断其他设备或完整游玩路线的性能变化。编译开发版后使用新的目录名复测，图像检查需要 Pillow 和 NumPy。

```sh
bash Tools/yingbo_study.sh PairRepeat01
python3 -B Tools/yingbo_check.py PairRepeat01
bash Tools/yingbo_study.sh ProfileRepeat01 timing
python3 -B Tools/yingbo_check.py ProfileRepeat01 timing
```

## 1.148 鱼沼水痕 · 飞梁两侧岸墙

### 从桥心看圣母殿

鱼沼退水后站在莲纹中央。原来左右岸墙上都有间隔很近的竖向斑纹。核对[砌石生成器](../Tools/tingying_shore.py)，不同层的石块长短和接缝位置有变化。[网格导出](../Tools/pilgrim_shapes.py)每 38 厘米给出一个纹理单位，[原材质](../Tools/taiting_import.py)再乘 0.27，使细节每约 141 厘米重复一次。桥心视角中，左右两块墙面都有约 31 像素的重复周期。

[水痕石材](../Content/Shuihen/M_ShuihenStone.uasset)用同一张石灰岩纹理分三种尺度取色。大块石纹和渗水痕沿世界坐标展开，细孔和切线法线共用扰动后的表面坐标。第一轮在斜视时仍显出成片的斜纹。第二轮改变大块纹理的方向和间距，减轻低处苔色，并在压顶石标高 127 至 131 厘米处弱化原顶点色里的浅色直线。岸墙使用四次纹理采样，原版为三次。

[场景绑定](../Source/JinCi/Court.cpp)沿用一个动态实例，八块近景岸段、整岸和高处模型共享同一水位。潮线附近的暗色和水膜粗糙度读取 `Waterline`，露出的石材根据石纹和离水高度保留湿痕。旧水线固定在高水位附近。没有引入时间蒸发、额外存档字段或新的碰撞。池面仍使用轻舞的预采样庭院反射，不能实时映出所有运动物体。参数 `-JinCiOldShuihen` 可单独恢复原石材。

### 实机检查

Mac UE 5.9，`Pair02`，1400 × 850，固定每秒 30 帧。每版十张原图，含两个玩家视角、三张固定细节图和五个同机位退水时刻。检查了高处、整岸和八块近景模型的切换。退水持续 3.5 秒，含首尾共 106 个采样点。从 +125 到 −830 厘米，水面位置、岸墙与飞梁材质参数各自与水位曲线相符，允许 0.002 厘米的日志舍入差。水位与建筑尺度按关卡设定。

第 174 帧取横坐标 100–370 和 930–1289、纵坐标 358–466 的两个窗口。对每行的 RGB 均值减去 17 像素移动平均，比较相隔 31 像素的亮度残差，再检查 17 至 124 像素内有无新的强峰。相关系数仅衡量指定方向的重复程度。

| 岸墙 | 原版 31 像素 | 新版 31 像素 | 新版区间最高 | 亮度标准差，原版 → 新版 |
|---|---:|---:|---:|---:|
| 左侧背光 | 0.365 | 0.011 | 0.116 | 16.00 → 13.74 |
| 右侧受光 | 0.376 | 0.045 | 0.078 | 24.93 → 22.13 |

两侧的纹理重复减弱，局部明暗对比也有所降低。近距离仍能看出砌石棱角较齐，部分接缝偏黑。

### 帧耗与复测

另以 `Profile01` 交替运行四次 1920 × 1080 的桥心固定视角。关闭垂直同步和帧率上限，不截图、不锁步，每次共 220 帧，统计最后 160 帧。单位为毫秒。

| 顺序 | 版本 | 帧耗中位数 | 第 95 百分位 | 最大值 | GPU 中位数 |
|---|---|---:|---:|---:|---:|
| 01 | 原版 | 20.45 | 21.49 | 23.12 | 20.08 |
| 02 | 水痕 | 20.45 | 21.22 | 21.47 | 20.13 |
| 03 | 水痕 | 20.39 | 21.03 | 24.04 | 20.11 |
| 04 | 原版 | 20.39 | 21.04 | 21.93 | 20.06 |

每版两次的帧耗中位数范围相同。新版 GPU 中位数平均高约 0.05 毫秒。样本只覆盖这台机器的桥心视角。

[材质生成脚本](../Tools/shuihen_import.py)默认只读，配合 `-JinCiDetail -JinCiShuihenApply` 只在材质缺失时创建。工程已包含材质并登记打包目录。完成开发版编译后，选择新的目录名运行以下命令。图像比对需要 Pillow 和 NumPy。

```sh
bash Tools/shuihen_study.sh PairRepeat01
python3 -B Tools/shuihen_check.py PairRepeat01
bash Tools/shuihen_study.sh ProfileRepeat01 timing
python3 -B Tools/shuihen_check.py ProfileRepeat01 timing
```

## 1.125 泉漪 · 南院量泉池

沿山门中轴进入南院，从铜杯旁斜看三块刻度碑。原先低视角下，池心有大面积灰白反光。新版以晋祠泉水的青碧色和浅岸露石为美术参考，取材说明见下方的溪砾章节。泉涌的位置和频率按游戏视距设计。

- 只在 `TempleWalk.cpp` 的三座刻度池使用 `/Game/Quanyi/M_QuanyiWater`。九池共用远山反射轮廓。南院长池、北院和中轴等另外六池维持秋影材质。没有改变铜杯的水位、刻度、操作或碰撞，鱼沼退水逻辑也未改动。
- 两组风纹按各自传播方向的屏幕采样间距淡出，石岸附近收弱。三池各有一处向外扩散的波纹，中心避开刻度碑的中轴。掠射角的反光带青色，近岸的折射仍取自卵石高度图。
- 菖蒲倒影沿用 `GardenLife.cpp` 的三排根部和株高。根据反射方向取相邻的三丛，以叶丛的明暗轮廓近似。随机伸出的穗头没有逐根复现。远处的细叶会淡出。水面仍使用材质估算反射，不增加额外场景相机。
- `Tools/quanyi_import.py` 在原有秋影图上生成独立材质。UE Python 加 `-JinCiQuanyiApply` 时才创建缺失资源，默认只读核对节点与参数。开发版加 `-JinCiOldQuanyi` 回看原水面。
- 执行 `bash Tools/qianjie_study.sh --quanyi`。入口、斜看三池、睡莲和菖蒲各 90 帧，另拍北院对照帧。画面、日志和两段 12 秒录像分别在 `Saved/Quanyi` 下，单版为 `Quanyi.mp4`，并排版为 `compare.mp4`。

并排复查使用 1280 × 800 的原始帧。北院对照中，两个像素的任一颜色通道差值达到 10。石道视角按三块碑面各自的高度检查，避开下沿的水中倒影。量泉铜杯和碑面的检查均通过。第 100 帧还能看到池后长檐与墙顶之间的透空，后续可从侧面检查檐下构件。

## 1.120 轻舞 · 献殿前的鱼沼风纹

在精细地图 `/Game/Maps/L_JinCi_Detail` 的献殿入口，透过木柱看向圣母殿。原先在睡莲附近有一段接近水平的明暗分界，远处的倒影也比近景平静得多。用同一机位依次观察原光照、关闭雾效、关闭雾效和动态阴影、只关闭动态阴影四种状态。关雾后分界仍在，关阴影后减弱。正式版本保留原本的雾效与动态阴影。

[水面脚本](../Tools/qingwu.py)在池心叠加四组方向和速度不同的波，波长约 1.4 至 4.9 米。利用每个像素覆盖的水面宽度，逐步淡出过小的细节。中远处用少量天光补足水色，减弱水面漫反射对阴影边界的敏感度。距离主池边缘 8.2 米以内开始衰减，3.2 米以内完全退出，避免改动石岸回波和浅阶。睡莲下面和退水末段也减弱风纹。

[导入工具](../Tools/qingwu_import.py)沿用细澜的岸影、石缝轮廓、睡莲接触和滴水。静水和踩水共用风纹函数，踩水保留入水和三道脚步事件。缺少任一新版材质时，整组回退到细澜。开发参数 `-JinCiOldQingwu` 可以单独关闭这轮调整。建筑倒影仍沿用预先生成的庭院全景，不能实时反映所有移动物体。

### 同机位检查

[逐帧校验](../Tools/qingwu_check.py)对比新旧两版各 270 帧。1280 × 800，30 帧每秒。先在献殿入口停留 3 秒，然后沿中轴向池心推进 3 秒，最后固定斜视机位录制 3 秒退水。逐帧核对实际机位、水面材质和池壁湿痕高度，最后一段水位从 125 厘米降至 −830 厘米。

在入口的 90 帧中取横坐标 335 至 799、纵坐标 358 至 416 的水面。灰度范围为 0 至 255。先对 90 帧取平均图，再将第 376 至 393 行的每一行与下方第 8 行逐像素比较，取每行平均绝对差的最大值。

| 入口水面 | 细澜 | 轻舞 |
| --- | ---: | ---: |
| 区域平均灰度 | 94.01 | 95.26 |
| 相隔 8 行的最大平均差 | 11.52 | 9.10 |
| 相邻帧平均绝对差 | 0.54 | 0.70 |
| 相邻帧绝对差的第 99 百分位 | 2 | 5 |
| 相隔半秒的平均绝对差 | 1.04 | 4.55 |

分界减弱约 21%，水波运动更明显。这里测量的是该机位的明暗变化，无法排除其他角度的反光闪烁。帧时见[性能记录](Performance.md)。

### 复现

从工程目录执行。缺少材质时将 `-JinCiQingwu` 改为 `-JinCiQingwuApply`。复拍结果位于本地 `Saved/Qingwu/Qingwu.mp4` 和 `Saved/Qingwu/compare.mp4`。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiQingwu \
    -run=pythonscript -script="$PWD/Tools/qingwu_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --qingwu
```

需要定位光照影响时，另起独立进程，在复拍命令的 `-JinCiQingwuStudy` 后加 `-JinCiOldQingwu -JinCiMistProbe`。该进程每种状态只采集 16 帧，文件保存在 `Saved/Qingwu/probe`，与正常录像分开。

## 1.105 收澜 · 灯座与门楼的反射计算

[收澜材质](../Content/Shoulan/M_Shoulan.uasset)沿用涟波的波面、颜色、门楼尺寸和灯座轮廓。旧材质在每次找到更近的表面时都计算颜色。新材质先在 3 组共 16 个包围盒中寻找最近交点，保留表面编号、中心、尺寸和穿过表面的距离，最后只求一次局部坐标、颜色和边缘透明度。反射距离达到 880 厘米时权重已降为零，搜索也在这里结束。水面接触波纹独立计算，即使没有命中门楼也能保留。两版共用[生成代码](../Tools/lianbo.py)。

执行 `bash Tools/qianjie_study.sh --shoulan`，用 [UE 复拍检查](../Tools/lianbo_check.py)核对两版各 270 帧，再[逐像素比较 RGB](../Tools/shoulan_motion.mjs)。每组 90 帧，分辨率 1280 × 800。平均绝对差以各色通道 0–255 计，末列统计最差一帧里任一通道变化达到 10 级的像素比例。

| 镜头 | 平均绝对差 | 最大单帧平均绝对差 | 最大像素占比 |
| --- | ---: | ---: | ---: |
| 白阶转向 | 0.015316 | 0.073260 | 0.193% |
| 灯座近景 | 0.000814 | 0.000904 | 0% |
| 绞盘退水 | 0.000215 | 0.000343 | 0% |

在近灯下方的固定选区内，90 帧中每帧暖色亮点覆盖 2138 至 2562 个像素，检查通过。两次退水的水位、门楼显露、点灯、局部倒影开关和通行解锁时机一致。微小差异可能包含跨进程渲染波动。性能另见[同进程对照](Performance.md)。

开发版使用 `-JinCiOldShoulan` 切换回涟波，`-JinCiOldLianbo` 关闭局部倒影。原 `--lianbo` 复拍和 `lianbo` 基准保留 1.104 的材质。用 [UE 材质脚本](../Tools/lianbo_import.py)加 `-JinCiShoulanCheck` 回读收澜，缺少资源时可加 `-JinCiShoulanApply` 创建。已有资源不会被覆写。

## 1.104 涟波 · 退水时的侧洞倒影

从东北白阶往下看，水宫门楼出水时，倒影会从檐下向观察者方向延伸。灯框、灯罩与门梁用不同明度，贴柱的细波把亮部打散。原来的水面以庭院全景、池岸和浮叶为主，对照中两座石灯下方缺少对应的暖光。

[材质代码](../Tools/lianbo.py)把观察方向沿水面法线反射，再与简化的瓦顶、梁、柱、吊灯和石灯相交，取离水面最近的命中位置。先检测光线是否穿过门梁或左右灯柱组的包围盒。跳过不相交的组，灯座完全在水下时也跳过它的求交计算。石灯的灯座、框、灯罩、上盖分别处理。局部波面与现有鱼沼共用三组水波法线采样方向、尺度与速度，在柱身和灯座附近叠加弯曲的波纹。倒影使用游戏门楼的尺寸近似，不能反映移动角色或任意场景物件。若改动门楼布局，需要同步修改材质中的位置与尺寸。

[场景装配](../Source/JinCi/Court.cpp)只在带侧洞瓦顶的精细版鱼沼加载[独立材质](../Content/Lianbo/M_Lianbo.uasset)。透明平面随鱼沼升降，位于原水面上方 0.75 厘米，无碰撞、投影和导航影响。水位高于或等于 −219 厘米、低于或等于 −700 厘米时隐藏，中间沿水位和边界渐隐。原有平静水面、落水波纹与两翼浅阶材质保持不变。开发版加 `-JinCiOldLianbo` 可单独关闭该层。

执行 `bash Tools/qianjie_study.sh --lianbo` 可在 `Saved/Lianbo` 生成两段 9 秒视频。第一镜从白阶转动视角，第二镜贴近灯座，水位分别固定在 −507.53 和 −647.31 厘米。第三镜由北绞盘动作驱动正常退水。[逐帧检查](../Tools/lianbo_check.py)比较两版各 270 帧的机位、水位、门楼、灯光和解锁状态。帧号从 0 开始，退水镜头在第 199 帧启用局部水面，第 237 帧关闭。

[画面对照](../Tools/lianbo_motion.mjs)按 0–255 灰度统计。灯座近景选区中约 21.1% 的像素亮度变化达到 10 级，水位高于瓦顶时全屏平均绝对差小于 0.01 级，池底露出后低于 0.02 级。该检查用于发现丢失的倒影、画面停滞或退水残影。光影质量另看近景视频，[绘制成本](Performance.md)另列。

将分组前后两个版本的 270 帧分别配对，按全屏 0–255 灰度比较。白阶转动、灯座近景和绞盘退水的平均绝对差分别为 0.0145、0.0011 和 0.00035 级。最差一帧中亮度变化达到 10 级的像素占 0.030%。

[UE 导入工具](../Tools/lianbo_import.py)默认核对已有材质。仅在缺少该资源时使用 `-JinCiLianboApply`。完整工程可直接编译后复拍。

## 1.98 泽脉 · 四向水痕

[关卡策划](../Design/02-关卡与谜题.md)把东南白阶旁的水痕作为飞梁桥墩的观察线索。打开 `/Game/Maps/L_JinCi_Detail`，转动绞盘，沿东南阶下到池底。站在拓印台旁转向桥心，可以看到四道浅水痕在莲座之间交会。开发版加 `-JinCiOldZemai` 可回看 1.97。

[池底材质](../Content/Zemai/M_ZemaiBed.uasset)只替换主院 60 米见方、顶面标高 −700 厘米的淤泥地面。水位降到地面以下后，材质继续使用岸墙和飞梁的水位参数。低洼处比高处留水更久。两组不同尺度的沉积纹理打散岸缘，砾石从薄水层中露出，余水沿固定路径留下细波。反射使用庭院全景，并按反射方向和桥臂覆盖范围压低桥下天光。没有新增水体碰撞，池底仍按淤泥通行。浅沟是视觉表现，没有改变实际地形或模拟水流。

[生成脚本](../Tools/zemai_import.py)默认只读。仅在资源缺失时使用 UE Python 命令行工具并传入 `-JinCiDetail -JinCiZemaiApply`。关闭编辑器后在工程根目录运行同机位对照。

```bash
bash Tools/qianjie_study.sh --zemai
```

`Saved/Zemai/compare.mp4` 左侧是 1.97，右侧是 1.98。两组各 270 帧，前 3 秒在白阶旁转动玩家镜头，中间 3 秒观察桥墩和浅水，末 3 秒从上方慢放退水曲线最后 32%。[复拍校验](../Tools/zemai_check.py)逐帧检查水位、材质读数、镜头角度和截图完整性。

[逐帧对照](../Tools/zemai_motion.mjs)在固定的俯视镜头内选取池底左下区域，按 0–255 灰度计算相邻帧的平均绝对差。退水末段的峰值由 18.63 降至 9.30，两版峰值都在第 206 帧（从 0 计数）。第一次试做仅更换干地材质，峰值升至 20.19，因此最终版增加了随水位变化的残水过渡。不同镜头的数值不能直接类比。水面尚未退到池底时，新旧版池面选区的平均绝对差低于 0.01 级，白阶和桥墩上部的对照区也低于 0.01 级。详见[桥下近景性能](Performance.md)。

## 1.97 余润 · 飞梁退水

在 `/Game/Maps/L_JinCi_Detail` 转动绞盘，等鱼沼退水后站到莲纹中央，面向正殿。先看桥面接缝和石板反光，再从栏边看桥墩底部的湿痕。开发版加 `-JinCiOldYurun` 可回看 1.96。

[飞梁石材](../Content/Yurun/M_YurunStone.uasset)只接管桥墩、栏座和桥面三个网格的 `Stone` 槽。三个网格共享一个实例，在现有水位同步时读入与岸墙相同的 `Waterline`。保留木构、彩绘、铜嵌、桥面碰撞和原有的水下隐藏规则。材质沿用石灰岩的顶点色、法线、地衣和沉积纹理。石缝按[原铺装](../Tools/yuzhao.py)的 150 × 100 厘米网格和侧翼 5 厘米偏移计算，避开中央莲纹。更换石板尺寸或移动整座桥时需一并调整世界坐标遮罩。

贴近水线的石面颜色变深，粗糙度下降。退水后按石纹和接缝保留局部水膜，在低角度叠加庭院全景反光。反光使用已有静态采样，不能映出移动角色。残留湿度由水位和石纹决定，同一水位读档后外观一致，尚未模拟按时间蒸发。

[材质生成脚本](../Tools/yurun_import.py)默认只读。缺少资源时，在 UE Python 命令行工具中传入 `-JinCiDetail -JinCiYurunApply` 生成，保留已存在的资产。关闭编辑器后在项目根目录执行同机位复拍。

```bash
bash Tools/qianjie_study.sh --yurun
```

`Saved/Yurun/compare.mp4` 左侧为 1.96，右侧为 1.97。两组各 270 帧，每秒 30 帧。前 3 秒是玩家俯看桥心，中间 3 秒是桥面低角度，最后 3 秒按退水曲线采样桥墩。最后一段用 90 帧走完水位范围，实际游戏的退水时长保持原值。测试逐帧读取实例参数并核对池面高度，从 125 到 −830 厘米，误差小于 0.01 厘米。

[画面对照](../Tools/yurun_motion.mjs)以 0–255 灰度衡量指定区域。玩家视角桥面、石板近景和退水末段桥墩分别平均降低 7.84、10.25、3.75 级。桥墩仍在水下的前 15 帧，所测池面区域平均绝对差小于 0.01 级。远处殿面或旁侧台阶的对应区域平均绝对差低于 0.1 级。数值用于定位材质变化范围。[桥心性能复测](Performance.md)另列。

## 1.91 远阶 · 浅水远近切换

从献殿门内望向对岸，鱼沼两端的水下石阶在屏幕上只占很小的区域。[远景材质](../Content/Yuanjie/M_YuanjieSteps.uasset)沿用洄滩的静水波纹、岸影、透光和散射，省去像素法线折射与四道交互波。主池保持原样，任一交互波仍活跃时，两侧踏步都使用近景材质。两组水面都随退水隐藏，不投影、不碰撞、不参与寻路。

[距离判断](../Source/JinCi/PondRange.h)量取相机到两块 250 × 840 厘米水面的最近距离，计入当前水位，再乘以水平视角一半的正切值。90° 视角下，离开到 12.4 米以外切远景，回到 10.4 米以内恢复近景。窄视角会在更远处保留完整折射。两条线之间保持已有状态，避免来回切换。

### 切换连续性

初版在进入西阶近景的第 77 帧露出干石阶。仅预先绑定两组材质后，问题仍在。现在[场景代码](../Source/JinCi/Court.cpp)提前准备近景和远景平面，恢复近景时让远景水面多显示一帧，随后关闭。近景转到远景时直接切换。此策略在本机 Metal 上验证，其他平台还需确认交接帧有无双重透光。

逐帧比较 1.90 与 1.91 的 8 位灰度画面。第 77 帧与全程折射版相差至少 6 级的像素由修复前的 11,174 个降至 185 个，浅水保持可见。第 243 帧开始拉远切换，差异集中在水线。第 100 至 230 帧近景段的全画面平均绝对差最大为 0.00098。远处的水下踏步轮廓会比开启折射时更直。数值只衡量画面变化，不用于评价整体画质。

### 本地复拍

Mac 上构建精细版，关闭编辑器后先只读检查材质。仅当材质缺失时，在 UE 命令中加入 `-JinCiYuanjieApply` 生成。需保留洄滩的三个材质和之前的贴图。复拍依赖 Python 3、Node.js 的 sharp 和 Xcode 的 Swift 编译器。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/yuanjie_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --yuanjie
```

对照组加 `-JinCiOldYuanjie` 保持全程折射。两组各 270 帧，1280 × 800，30 FPS。前 30 帧为献殿玩家机位，接着以 72° 水平视角推近西阶 120 帧，再切到东阶拉远 120 帧。原帧在 `Saved/Yuanjie/before` 和 `after`，单画面为 `Yuanjie.mp4`，并排对照为 `compare.mp4`。短片中的切镜由复拍脚本控制。详见[材质和机位检查](../Tools/yuanjie_check.py)、[逐帧比较](../Tools/yuanjie_motion.mjs)及[入口性能](Performance.md)。

## 1.90 洄滩 · 飞梁两端的水线与倒影

在 1.89 中，从池中回看飞梁两端，水下石阶已经可见，但墙面倒影、接触阴影和回波仍沿原矩形池岸通过台阶入口，留下笔直的黑带。现在[岸线计算](../Tools/huitan.py)沿东西两端各宽 840 厘米的开口向内延伸。近岸波纹取决于水面到岸角、侧壁和当前踏步的距离。每级高 30 厘米、进深 50 厘米，在前后两级交替露出时平滑移动水线。池面退至桥面下方后恢复原池壁。

[场景实现](../Source/JinCi/Court.cpp)同时加载[静水、涉水波纹和浅水折射材质](../Content/Huitan)。三份材质共用岸线计算，任一缺失时回退到上一版。沿用原有浅水平面、四道波、深水范围、碰撞和存档格式。着色器根据反射方向和开口内可见的水面范围减弱墙影，仍使用原有庭院全景和岸墙贴图近似反射。主池保持不透明，第三人称接近时仍可辨认深浅水交界。

### 实机对照

每个版本按同一轨迹录制 270 帧，从第 0 帧起算。第 26–43 帧显示预警，第 44 帧开始计时，第 134 帧超时返回。第 152 帧起由复拍程序重置角色位置，切换东侧机位并触发退水。两组位置、预警、深水时间和退水进度逐帧一致。

[画面检查](../Tools/huitan_motion.mjs)沿原岸线选取斜向窄带，计算它与相邻池水的平均灰度之差的绝对值。两版使用相同的取样位置，范围为 0–255。这个差值仅用于跟踪原有黑带，不能代表整张画面的质量。

| 机位与帧号 | 1.89 处于暗带的区域 | 1.90 同一区域 | 1.89 与相邻水面之差 | 1.90 与相邻水面之差 |
| --- | ---: | ---: | ---: | ---: |
| 西阶 62，仍有脚步波纹 | 25.64 | 41.65 | 19.03 | 0.24 |
| 西阶 109，波纹消退 | 27.05 | 41.27 | 17.69 | 0.53 |
| 东阶 155，开始退水 | 33.20 | 72.77 | 35.12 | 3.73 |
| 东阶 165，下一级石阶露出 | 34.23 | 73.10 | 40.48 | 1.31 |

第 155、173、178、265 帧的两版全图平均绝对灰度差依次为 10.0774、4.7469、0.2855、0.0102。退水后两组画面趋于一致。另见[献殿入口和四道波叠加近景的实测](Performance.md)。

### 复现

Mac 上完成 UE 5.9 开发版构建后关闭编辑器。先使用[材质脚本](../Tools/huitan_import.py)只读核对，再用[复拍脚本](../Tools/qianjie_study.sh)录制。仅在新材质缺失时为第一条命令加入 `-JinCiHuitanApply`，它将复用已有的踏波、浅阶和池岸资源。复拍需要 Python 3、Node.js 的 sharp 和 Xcode 的 Swift 编译器。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/huitan_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh --huitan
```

本地输出在 `Saved/Huitan`。原帧分别存入 `before`、`after`。`Huitan.mp4` 为新版单画面，`compare.mp4` 为左旧右新的同步对照，均为 30 FPS、9 秒。对照视频上方另留标题区，两侧保留完整的 1280 × 800 游戏画面。

## 1.89 浅阶 · 飞梁两端的水下石阶

从献殿下到鱼沼，水下能看清浅处的踏面和立面，越往深处越难看清。东西两段各宽 840 厘米、长 250 厘米，共用一个 [M_QianjieWater](../Content/Qianjie/M_QianjieWater.uasset) 动态实例。落水和三道脚步波与主池共用位置、时间和强度，最后一道波消散时清空参数。主池切回静水后，台阶仍能透光。材质未加载时沿用浸阶版。碰撞、预警区、深水边界和存档格式沿用原有设置。

[材质脚本](../Tools/qianjie_import.py)用 DepthFade 估算水面到首个可见不透明表面的深度差，取样范围为 200 厘米。深度差越大、视线越贴近水面，透射越弱。将世界空间波纹法线转到切线空间，用像素法线偏移做屏幕空间折射，深度偏移为 2 厘米。在台阶两侧和主池接缝处减小偏移。在 1.89 对照组，主池仍不透明，斜向回看西侧石阶时水面交界处还能看到一条暗带。

### 实机复拍

在 Mac 上构建精细版，关闭编辑器。第一条 UE 命令只读核对材质。仅在资源缺失时加入 `-JinCiQianjieApply` 创建，需保留工程中的苔汀岸线和漪荷接触贴图。复拍使用 Python 3、Node.js 的 sharp 和 Xcode 的 Swift 编译器。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/qianjie_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/qianjie_study.sh
```

[复拍脚本](../Tools/qianjie_study.sh)以每秒 30 帧分别录制浸阶版和浅阶版。输出在 `Saved/Qianjie/before` 和 `after`，另生成 9 秒的 `Qianjie.mp4`。每组 270 帧，1280 × 800，从第 0 帧起算。开头使用第三人称镜头，后半段由测试程序切机位、重置角色位置并触发退水。

| 帧号 | 机位及检查 |
| --- | --- |
| 26–43，44 | 玩家走下西侧石阶，先出现预警，第 44 帧才开始深水计时 |
| 63、86、109 | 从池内回看西阶，检查水下轮廓和波纹，第 134 帧超时返回 |
| 155、165、173、182 | 从东侧看退水，亮处的踏步依次露出 |
| 195、265 | 对照干燥石阶，检查退水后是否还有水面残留 |

[逐帧记录检查](../Tools/tabo_check.py)确认两组位置、警告、计时和退水进度相同。[画面对照](../Tools/qianjie_motion.mjs)中，西侧踏步采样区三帧的平均绝对灰度差为 24.01、23.67、23.40，远处水面采样区均为 0.00。东侧第 165、173、195、265 帧的全图差值从 13.4680、4.8794 降至 0.2448、0.0158。灰度范围为 0–255，这些数值用于确认变化范围和消退时机。

## 1.88 浸阶 · 飞梁东西两端

献殿台阶的最后五级低于鱼沼高水位。原水面在台阶脚下结束，走近能看见一道竖直的截面。现在东西两端各接一块宽 840 厘米、长 250 厘米的水面，沿原关卡六级台阶中的下五级铺开。站在石阶上时看前方深水警告，脚踩入浅水会荡起小波，越过池边才开始深水计时。朝岸边退回，计时立刻清零。

[场景实现](../Source/JinCi/Court.cpp)将两个平面挂在现有水体上，使用与池面相同的世界坐标着色和同一个动态材质实例。水位下降时踏步按原高度逐级露出，退到桥面以下时关闭两个平面。两块水面都不投影，不参与碰撞、寻路或重叠检测。静态网格来自 `/Engine/BasicShapes/Plane`，工程打包设置已包括该目录。1.88 对照组的水面使用不透明材质，遮住水下踏步。

沿用下方的[踏波复拍脚本](../Tools/tabo_study.sh)。`Saved/Tabo` 中保留三组 270 帧的同路线录像帧。开发参数只用于画面对照，三组采用相同的深水边界和计时。

| 目录 | 参数 | 查看内容 |
| --- | --- | --- |
| `before` | `-JinCiOldQianjie -JinCiOldTabo` | 岸边警告和深水计时，关闭交互波纹和踏步水面 |
| `pond` | `-JinCiOldQianjie -JinCiOldJinjie` | 保留池内波纹，关闭踏步水面 |
| `after` | `-JinCiOldQianjie` | 启用浅水、踏步波纹和池内波纹 |

对照第 31、38、47 帧，可以看到池水与踏步的交界。第 155、166、174、182 帧展示退水。角色跑下西侧石阶时，浅水触发两圈波纹。前后位置、预警、深水计时、超时返回和退水进度逐帧相同。东端通过组件尺寸、同步水位、材质、碰撞和双向 C++ 边界测试核对，镜头实拍走的是西端。

## 1.87 踏波 · 鱼沼的深水预警和退水

[关卡策划](../Design/README.md)要求在岸上提前提示危险。角色走近高水位鱼沼，先看到一圈轻波和金色预警。站在岸上不扣时间。脚进入池内的水下才会出现红色倒计时。离开水体即清零，连续浸水超过 3 秒后返回安全点。靠近机关时保留交互提示。

[接触判定](../Source/JinCi/PondWake.h)与[鱼沼水面](../Source/JinCi/Court.cpp)共用 3.5 秒退水曲线，水位从 125 厘米降至 −830 厘米。角色胶囊半高 90 厘米，保留 5 厘米容差。高水位入水阈值仍为角色中心低于 210 厘米，退水时随水面下降。清除先前退水中站在干桥面仍然计时的情况。桥面活动、机关、退水和旅程数据继续走原来的游戏逻辑。波纹只保存在当前运行时，不写入旅程。

[材质生成](../Tools/tabo_import.py)沿用滴露水面的倒影、睡莲和水珠。一次落水单独保留一道波，另外三道循环记录脚步，间隔约 82 厘米。各道波向外传播，波峰之后附带细小波列。静止后 1.2 秒内衰减，自动换回常态水面。波纹通过法线扰动反射，未模拟水花颗粒或衣物湿润。

### 生成和验证

从工程根目录运行。第一条 UE 命令只核查已保存的材质。首次创建缺失材质时追加 `-JinCiTaboApply`。随后使用开发版、Node.js 的 sharp 和 Xcode 的 Swift 编码工具复拍。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/tabo_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/tabo_study.sh
xcrun --sdk macosx clang++ -std=c++17 -Wall -Wextra -Werror -pedantic Prep/UE59/test_pond.cpp -o Saved/Tabo/pond_test
Saved/Tabo/pond_test
```

`Saved/Tabo/Tabo.mp4` 为 1280 × 800、30 帧每秒、时长 9 秒的开发版演示。先用角色移动组件从献殿走下石阶，拍摄入水和超时返回。随后把角色放到淹没的桥面，触发正常退水流程。[对照检查](../Tools/tabo_check.py)核对开关特效时全部 270 帧的位置、时间和机位，[画面检查](../Tools/tabo_motion.mjs)抽查水波与平息后的差异。第 26 至 43 帧显示岸上预警，第 44 帧开始计时，第 133 帧为整 3 秒，第 134 帧已返回。第二段退水第 0.80 秒，脚底脱离判定范围，计时清零。帧号从 0 开始。另用独立 C++ 测试覆盖 30、60、120 帧每秒下的退水边界。

## 1.83 滴露 · 鱼沼睡莲

从献殿沿南廊向鱼沼看，留意花丛边缘的水纹。靠近水面时能看清水珠在卷起的叶尖聚拢、离开叶片、落进水中，红柱和树冠的倒影随之弯曲。开发版可加 `-JinCiOldDilu` 单独关闭本轮水珠和圈波。使用当前游玩地图 `/Game/Maps/L_JinCi_Detail`。

- [落点和时序](../Tools/dilu.py) 从现有睡莲网格读取翻折边，在十丛睡莲各挑一个朝向开阔水面的叶尖。沿叶缘向外约 1.8 厘米是落点。水珠各自按 5.31 至 8.13 秒的周期生成，同一丛的节奏固定。它是环境细节，和机关、天气及玩家输入无关。
- [水珠](../Tools/dilu_beads.py) 合为一个网格，共 1,360 个三角面、一个材质槽。顶点按叶尖高度和自由落体时长移动，表面以天空亮斑和叶色近似透光。只在睡莲近景显示，跟随水面一起下降。无独立碰撞、导航或动态投影。
- [材质](../Tools/dilu_import.py) 复用苔汀岸石和现有睡莲接触图。落水后的 1.76 秒内，圈波沿水面扩散并随距离衰减，遇到叶片减弱。改变的是参与倒影、浅水焦散和光照计算的法线。水体网格高度仍由退水机关控制。水位降至 −665 厘米时水珠和圈波都已关闭，睡莲继续跟随原来的退水规则。

### 同机位复拍

在工程根目录运行 `bash Tools/dilu_study.sh`。脚本要求编译后的 JinCiEditor、Node.js 的 sharp 模块和 macOS Swift。采集 11 组前后对照，另录 360 帧、30 fps 的四段实机画面，生成 `Saved/Dilu/Dilu.mp4`。各段依次展示卷边水珠、花丛圈波、廊柱倒影、整个退水过程。静帧的 `Path` 在岸上，`Bead` 和 `Rings` 是专门复核细节的贴水机位。

[装配与显隐检查](../Tools/dilu_check.py) 校验远近切换、满水、半水和池底露出时的画面、水位与相机参数。[逐帧检查](../Tools/dilu_motion.mjs) 追踪水珠高光和落水前后的局部变化，另对比干池和同机位安静区域。[帧时间记录](Performance.md) 使用花丛近景。

### 资产重建

仓库已有可用的 `Content/Dilu`。只读复核使用以下第二条命令。需要在已有苔汀、漪荷资源的工程中补建缺失资源时，先用 Blender 导出，再为第二条命令加 `-JinCiDiluApply`。已有资源只校验，不覆盖。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/dilu_beads.py
"/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/dilu_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 取材范围

[中国天气网山西站的晋祠介绍](https://shanxi.weather.com.cn/sxsy/tygjmls/09/1976422.shtml)记录了圣母殿的黄绿琉璃剪边和木雕盘龙。[《祠庙典范》圣母殿条目](https://szzy.7lue.cn/read/5ebd4b9a643351f42e005f050ce1eaab/Text-chapter5.xhtml)描述了拱眼的旋纹、卷草和花卉。[故宫博物院收录的研究](https://www.dpm.org.cn/Uploads/File/pdf/ac/b0/93/acb0938e00ab2543a36eef5f22a7c910.pdf)涉及圣母殿外檐拱眼壁彩画。根据这些特征，用青绿、土朱和赭金重新组织了适合游戏尺寸的卷草花带，应用于斗拱和梁枋。配色、图案、磨损和植被均为原创近似，未对文物逐件测色或扫描。

| 位置 | UE 材质 | 近看时的细节 |
| --- | --- | --- |
| 柱、棂、木道 | Lacquer、Timber、Posts、Boards | 顺构件长轴的木纹、节疤、长裂和渐露木底的朱漆 |
| 筒板瓦与檐口 | Earthen、Glaze、Gilt、Coping | 脊瓦有起伏与雨痕，灰瓦漫反射较强，琉璃和鎏金保留亮边 |
| 斗拱、额枋 | Scroll | 卷草、八瓣花、边线，依面高调整纹样比例，色层有缺损 |
| 鱼沼、石栏、台基 | Limestone、Bank、Plaster、Silt | 双尺度斑驳、裂纹和凹坑，低处的水迹、苔斑及湿石反光，池底有独立沉积层 |
| 水面 | Spring | 两层不同速度的波纹，随视线变化的反射，接岸渐变 |
| 树丛、山体 | Spray、Leaf、Ridge | 弯曲树干、分叉枝条、柏叶遮罩、林下细草和远山雾色 |

## 实现与边界

- 七组 1024 像素的可平铺贴图。C 的 RGB 存线性基色或顶点色乘数，A 存粗糙度。N 是切线空间法线。另有柏枝遮罩、涟漪法线和 4096 × 1024 庭院反射环境。
- 水面从鱼沼中心上方拍摄的半球环境取样。按池岸范围修正视差，法线随时间变化。倒影包含静态建筑和树群，动态角色、收放木桥和门扇变化没有实时进入环境图。退水时逐渐淡出倒影。潮痕按高水位留下，未模拟水分蒸发。
- 角色、机关标记仍为原型。植被不阻挡通行。尚未为不同设备制作独立树木 LOD 和风动。移动主要建筑或树群后应重烘焙倒影。

## 从干净工程重建

只有需要重新生成素材时才执行。先保留第一版建筑地图，使用没有 Courtyard 目录和材质地图的工程副本，避免覆盖人工修改。脚本会复用已有几何和贴图，且在检测到目标地图时中止。以下使用 macOS、Python 3 加 NumPy 和 Pillow、Blender 5.2 与 UE 5.9。

```bash
python3 Tools/pigments.py
/Applications/Blender.app/Contents/MacOS/Blender -b -t 5 --factory-startup --python-exit-code 1 -P Tools/surface_mesh.py
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ini:Engine:'[ConsoleVariables]':Interchange.FeatureFlags.Import.FBX=False -ModelContextProtocolPort=8611 -run=pythonscript -script="$PWD/Tools/build_surfaces.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh proof surface
bash Tools/jinci.sh test surface
```

材质编辑请先在 UE 中复制目标材质。单独运行 surface_materials.py 会重建同名节点。建模脚本复用 jinci_art.py 的构件，资源导入由 surface_import.py 执行。surface_map.py 只为新地图设置材质及灯光。实机截图由正常 Metal 渲染进程产生，空渲染进程负责关卡生成和路径验证。

## 近景复核

在上面的终端环境中运行下面的命令，可独立输出八张 1920 × 1080 的材质观察图。取景时隐藏临时横桥与风眼，拍摄桥墩与桥面时隐藏水面。相机与可见性调整仅存在于该渲染进程。输出路径为 `Saved/SurfaceProof`。带 `JinCi_` 前缀的四张图则由真实游戏流程的截图模式采集。

```bash
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8611 -run=pythonscript -script="$PWD/Tools/surface_studies.py" -unattended -AllowCommandletRendering -nosound -nop4 -NoSplash -NoLiveCoding
```

## 1.59 青阶 · 山门至南北两院

沿山门中轴观察门洞里外的明暗，再到南院横道看两侧水池。原先两处都使用墙面灰泥，侧道每排横跨整条路。现在中轴铺七列，南北两院的四条入口和两条横道各铺五列。中轴在三道水渠处断开，保留原坡道、水面和压边。石板尺寸和磨损按游玩视距调整，未按文物实测复原。

[TempleWalk.cpp](../Source/JinCi/TempleWalk.cpp) 以厘米生成 10 段、1,834 块石板，合计 73,360 个三角面。每块由三圈八边形和中心点构成。板长约 166 厘米，隔列错开半块，接缝沿铺设方向小幅错动，四角单独切去 1.4 至 5.6 厘米。每段合为一个组件。表面最高约 1.42 厘米，沿用下方平整碰撞。铺石不单独投射动态阴影，不参与导航与碰撞。

两院大面积地坪用 90 × 52 厘米的材质分缝。两种材质都复用 Courtyard 的石灰岩颜色、粗糙度和法线。第一轮 137 厘米正交铺纹在侧院形成重复的深斑。复拍版将 161 厘米细纹旋转并轻微扰动，叠加 617 厘米的矿物色差。相机贴地时按像素覆盖范围淡出细缝。

[地面遮罩](../Tools/qingjie_mask.py) 按关卡世界坐标生成 2,048 × 2,048 的线性纹理。红通道控制柱脚、灯座、树根和墙根的暗部，绿通道控制九座浅池与三道水渠的湿色和粗糙度，蓝通道表示门楼与树冠的遮蔽。遮罩固定，不能追随移动物件或动态水位。改动布置后需同步脚本、重新生成并显式更新资产。鱼沼退水和庭院外地坪沿用既有实现。

### 浅渠近景复核

`Rubbing` 和 `Channel` 画面中的黑色椭圆来自 [TempleWalk.cpp](../Source/JinCi/TempleWalk.cpp) 在三道渠面摆放的扁平 `Bead`，按顺序分别有 2、5、9 枚，使用 `Ink` 材质。这些标记与渠尺拓印台是分开的物件。浅渠仍使用 `M_Spring`，没有接入九座浅池的材质。后续调整应对照 [山门渠尺笔记](../Source/JinCi/RiverNotes.h) 和终局文字，保留墨迹的辨识度，核查第一道渠的拓印和三条坡道的通行。

### 复拍与重建

开发版附加 `-JinCiOldQingjie` 可回到 1.58。运行以下命令会分别保存 14 组 1600 × 1000 的前后对照和五段运镜。对照页检查机位、40 组植被网格、板数和地面支撑。视频以每秒 30 帧合成，不能用来判断实时帧率。

```bash
bash Tools/quanting_study.sh before --qingjie
bash Tools/quanting_study.sh after --qingjie
node Tools/qingbo_compare.mjs --qingjie --check
bash Tools/qingbo_reel.sh --qingjie
```

项目已包含 [UE 材质和遮罩](../Content/Qingjie)。从缺少该目录的工作副本重建时，先确保 Courtyard 石灰岩贴图可用。导入脚本只创建缺失资产，第二轮去掉 `-JinCiQingjieApply` 可只读检查。编辑器与工程路径按本机调整。

```bash
python3 -B Tools/qingjie_mask.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiQingjieApply \
    -run=pythonscript -script="$PWD/Tools/qingjie_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.60 溯痕 · 山门三渠

[关卡与谜题](../Design/02-关卡与谜题.md) 要求玩家从山门走向水镜台时，看见三道浅渠由清变浊，墨迹逆水而行。本版只改三道渠。左侧石尺与拓印台沿用原模型，仍可按 E 记下手记。水镜台前独立的水面、九座浅池和鱼沼保持原状。

### 水与墨

[TempleWalk.cpp](../Source/JinCi/TempleWalk.cpp) 在三个原有无碰撞水面上分别创建 [M_SuhenWater](../Content/Suhen/M_SuhenWater.uasset) 的动态实例。向量参数 `Channel` 依次存放中心 X、半宽、墨迹数量和浑浊程度。

| 浅渠 | 中心 X 厘米 | 墨痕 | 浑浊参数 |
| --- | ---: | ---: | ---: |
| 近山门 | −27900 | 2 | 0 |
| 中段 | −26400 | 5 | 0.49 |
| 近水镜台 | −24900 | 9 | 1 |

三渠半宽均为 109 厘米。原来的 16 个扁球只在回看旧版或加载失败时显示。坡道形状、行走支撑、渠尺交互范围和存档字段保持不变。

[材质脚本](../Tools/suhen_water.py) 将两层水纹沿 Y 正向推进，在渠边叠加回波。墨痕的中心区域留在原刻度附近，内部纹理以每秒 16 厘米向反方向移动。分叉的宽度、倾斜和尾部浓度随位置变化，远处淡出细丝。渠底按坡道估计深度，最深 30 厘米。用折射方向查找淤泥纹理和程序化卵石，深色水域逐渐遮住底部。

水面使用不透明材质。卵石和墨迹由着色器绘制，不能独立碰撞。古柏倒影按当地树位与八向树冠图集投影，墙面、铜边按几何位置近似计算，远处用环境贴图补色。倒影没有动态人物、灯座和全部沿岸建筑。逆流表现限于水面，未制作沿槽壁攀升的墨线、角色涉水扰动或真实流体模拟。

### 实机复核

开发版加 `-JinCiOldSuhen` 回看青阶。先复拍两版，再打开 `Saved/ArtReview/JinCi-Suhen-1.60.html` 或观看同目录的短片。近景 `InkPair` 用于检查两条墨痕和渠底，`SiltGauge` 检查拓印台附近的视线，`Five` 和 `Nine` 对照后两道渠。短片第三段固定机位。运动检查比较该段 90 帧未压缩画面的相邻帧和间隔一秒的平均灰度差，仅用于发现冻结或明显跳变。

```bash
bash Tools/quanting_study.sh before --suhen
bash Tools/quanting_study.sh after --suhen
node Tools/qingbo_compare.mjs --suhen --check
bash Tools/qingbo_reel.sh --suhen
node Tools/suhen_motion.mjs
python3 -B Prep/UE59/test_garden.py
```

### 资产重建

工程已有材质。以下命令默认只读核验，缺失时在 `-JinCiDetail` 后加 `-JinCiSuhenApply` 创建。已有材质不会自动覆盖。需要 Courtyard 的水纹与淤泥、Detail 的环境贴图、Baiyin 的树冠图集。

```bash
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/suhen_water.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.79 秋影 · 金叶树落在水中的轮廓

走到北院池边向东看，岸上金叶树和青柏的倒影可以分别追溯到各自的树干。再从南池回望石拱门，或在水镜台与山门间沿浅池走动，看波纹如何切开金叶、朱柱和灯笼。九座浅池共用[秋影水面](../Content/Qiuying/M_QiuyingWater.uasset)，各自只取方向和位置合适的树。教学池与退水鱼沼保持原有表现。

### 从实机网格到倒影

1. [步道生成逻辑](../Source/JinCi/GardenLife.cpp)沿用[秋枝的实景参考和树形](GardenLife.md)。开发版串行生成时可以逐株导出树皮、独立扇叶和叶簇在本次生长中追加的三角面。导出发生在地面落叶生成之前，保留真实方位、尺寸、顶点色与遮罩坐标。正常游玩不写这些缓存，发行版不编入导出代码。
2. [图集生成器](../Tools/qiuying_bake.mjs)按树高归一化，沿八个方位分别进行深度测试并用林汀的扇叶遮罩去掉枝间空隙。每个方向在 512 × 512 格内采样，缩小后每格 256 × 256。八株树共用一张 [2048 × 2048 图集](../Content/Qiuying/T_QiuyingTrees.uasset)。八行依次对应山门两株、水镜台、北亭侧后方、北池、南池、南院三池尽头和献殿前的金叶树。全部 64 格均检查了叶缘到边界的留空。
3. [水面材质](../Tools/qiuying_import.py)根据池心选出两至三株候选树。以相机到树干的方位在相邻两格间插值，再用波面法线计算反射线与树干所在平面的交点。树梢叠加轻微摆动，树根保持固定。反射线没有落入树冠范围时跳过图集采样。山门和水镜台遮住后方的部分枝叶，近处柏影、池岸和睡莲仍按原有顺序叠加。

这是静态网格的多角度近似。每格使用相同的仰角，贴岸仰视、两株树冠重叠或从建筑侧面斜看时，叶片位置和遮挡可能与实景有差异。风动没有逐片复制岸上的实时变形。更改树位、树高或分枝算法后需重做图集并复核材质中的树位表。

### 复核

开发版加 `-JinCiOldQiuying` 回看 1.78。离线页 `Saved/ArtReview/JinCi-Qiuying-1.79.html` 包含 22 组 1600 × 1000 同机位实拍。八株树的实际网格、步道地被和远景树冠校验值在两版中保持一致。北池、南院、水镜台、山门和贴水近景的像素变化分别为 4.88%、3.96%、3.50%、2.62% 和 10.44%。按任一颜色通道差值大于 8 统计，新版串行与并行复拍在五个机位的最大差异为 0.00019%。[北池贴水性能记录](Performance.md)单独测量水面占据大部分画面时的开销。

短片 `Saved/ArtReview/JinCi-Qiuying-1.79.mp4` 包含上述五个机位，每段 90 帧，共 15 秒。[动态检查](../Tools/yunbo_motion.mjs)在 1280 × 800 原帧的中央水面与对岸分开抽样。水面邻帧平均绝对亮度差的中位数为 0.754 至 0.866，五个镜头都高于对应的岸上区域。没有检出水面停滞或邻帧亮度突跳。另通过了主线与潜行路线、键盘跨进程存读档、四种终战及 41 张实机截图检查。

### 复现

从工程根目录执行。使用已提交的 UE 资源时只需运行下面的检查。拍摄前关闭其他 UE 游戏实例。图集与画面检查使用 sharp，页面检查另需 Playwright。

```bash
set -e
bash Tools/jinci.sh build
python3 -B -m unittest discover -s Prep/UE59
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/qiuying_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --qiuying
done
node Tools/qingbo_compare.mjs --qiuying --check
bash Tools/qingbo_reel.sh --qiuying
node Tools/yunbo_motion.mjs --qiuying
```

在缺少秋影资源的工程副本中，编译后先运行以下三步，再给上面的 UE 材质命令追加 `-JinCiQiuyingApply`。现有图集不会被脚本覆盖。若只更新材质图，可在副本中同时传入 `-JinCiQiuyingApply -JinCiQiuyingRebuild`。

```bash
python3 -B Tools/linting_fan.py
JINCI_BAKE_TREES=1 bash Tools/quanting_study.sh before --qiuying
node Tools/qiuying_bake.mjs
node Tools/qiuying_bake.mjs --check
```

## 1.77 檐波 · 长池、院门与北亭

沿中轴走到长池，先顺着水面看献殿两侧的红柱和格扇，再回头看水镜台。北院可以对照亭前的两排柱子和六盏灯。山门背面只映出深色门板和中间的通道。九座浅池使用同一个[檐波材质](../Content/Yanbo/M_YanboWater.uasset)，具体能看到哪些构件取决于视线、池岸与水波。水镜台教学池和会退水的鱼沼继续使用各自的材质。

### 建筑轮廓

- [寺院构件](../Source/JinCi/TempleWalk.cpp)给出门楼、侧门和北亭的位置。中轴三座门楼的 X 坐标为 −29300、−18800、−6530 厘米。南北侧门取 Y = ±2500，北亭在 Y ≈ 6830。[建筑取材和游戏化调整](Detail.md)沿用现有方案。
- [材质脚本](../Tools/yanbo_import.py)沿水波偏转后的反射方向分别求出门板、前后柱列、梁底和灯笼的位置。斜看时这些构件有不同的视差。正面格扇与背面深色面板分开着色，保留通道中间的天光。
- 屋顶沿进深取六个截面，按[原屋面](../Tools/jinci_art.py)的半进深 1110、半宽 1170 厘米、起坡和檐角曲线计算剪影，再应用各单体的缩放。水镜台单独增加下层挑檐。先计算山、云、墙和建筑，再叠加近处柏影与水生植物，保留原有浅底折射。
- 这是随视角变化的简化投影。每条反射线只选一处建筑，沿墙斜看时可能遗漏相邻屋顶。倒影略去人物、匾文、细小斗拱和部分树木，门扇也不会跟随机关开合。变更建筑布局或模型尺寸时需同步调整脚本。没有额外的场景捕获相机。

### 同机位检查

开发版加 `-JinCiOldYanbo` 回看 1.76。离线对照页 `Saved/ArtReview/JinCi-Yanbo-1.77.html` 含 22 组 1600 × 1000 实拍。前五组依次为献殿、水镜台、北亭、侧门和回望山门。新旧版单通道差值超过 8 的像素占画面 7.57% 至 14.15%，同版串行与并行复拍差异最多为 0.00119%。水镜台左上方树枝存在风动差异，单独核对中右侧屋面，同时检查完整上部画面。这些比例用于定位改动范围，不代表画质评分。

短片 `Saved/ArtReview/JinCi-Yanbo-1.77.mp4` 包含这五个机位，每段 90 帧，共 15 秒。对 1280 × 800 原帧中央的第 490 至 649 行抽样，邻帧绝对亮度差的中位数在 0.640 至 0.883 之间，五个机位均高于同镜头上方对照区。另核查了主线、潜行路线、跨进程读档、四种终战和 41 张实机截图。[南院帧时记录](Performance.md)另列。

### 复现

在工程根目录执行。材质脚本默认只读，在工程副本中首次生成资源时加 `-JinCiYanboApply`。复用云波和溪砾脚本。画面对照与动态检查使用 sharp，离线页交互检查使用 Playwright。

```bash
set -e
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/yanbo_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
python3 -B Prep/UE59/test_yunbo.py
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --yanbo
done
node Tools/qingbo_compare.mjs --yanbo --check
bash Tools/qingbo_reel.sh --yanbo
node Tools/yunbo_motion.mjs --yanbo
```

## 1.76 云波 · 浅池里的山影与天光

从南院长池向西看，最靠近对岸的是院墙、深色瓦顶和柏树倒影，往近处看能看到几道山脊与随水纹散开的云块。转向东面，山势降低，水面露出更多天光。场景沿用[岚岫版的山形与朝向](Detail.md)和[晋祠难老泉的实景参考](https://www.xinhuanet.com/politics/20250812/0c8b820a66e749ba8ef0cfec204a09d4/c.html)。本轮覆盖中轴四座长池、北院一池和南院四池。鱼沼、水镜台的教学浅池和山门水渠仍使用各自的材质。

### 水面怎样对应实景

- **山脊**　[远山生成器](../Source/JinCi/DistantRange.cpp)和水面共用三层山脊的计算函数。步道生成时，各池共享一张 1281 × 3 的半精度浮点数据纹理，记录归一化半径、高度与朝光程度。每个池面的材质实例回读纹理绑定。每次重建步道时重新创建，未写入存档。
- **视差**　[云波材质](../Tools/yunbo_import.py)从实际水面位置出发，按波面法线求反射方向。每层先用标称半径估算相交方位，再读局部半径校正一次。由远向近比较山脊与反射方向的仰角。东侧山势降到水面以下时保留天空。高仰角跳过山体计算。
- **云层**　反射光线与世界高度 460 米的云层面相交。[共用着色代码](../Tools/lanxiu_sky.py)控制天空与倒影的风速、两层云纹、颜色和透明度。水面按像素覆盖范围过滤细碎云纹，减少掠射方向的闪烁。日轮高光沿用场景灯光。
- **遮挡**　根据[步道墙段](../Source/JinCi/TempleWalk.cpp)的边界、高度、门洞宽度和壁柱节距，先算反射光线离开所在院落的位置，再叠加瓦顶、灰泥与墙脚颜色。柏影、亭柱、刻度碑、睡莲、分块石岸与折射卵石沿用原来的局部算法。倒影中的远山只近似坡面颜色，墙面不逐瓦反射，部分屋顶、金黄树冠和门洞后方的建筑没有完整镜像。水面没有增加场景捕获相机。

### 实机验收

开发版加 `-JinCiOldYunbo` 回看岚岫版，保留相同山体和天空。离线页 `Saved/ArtReview/JinCi-Yunbo-1.76.html` 包含 20 组 1600 × 1000 画面。五个新增机位重点比较画面下部的倒影，前四个镜头同时检查画面上部的天空和建筑。最后一个镜头俯视睡莲，水面占据几乎整幅画面。近看「水下卵石」检查云影下的石粒和水色，再看「水镜台」与「南院」确认机关提示和通道。

[数值对照](../Prep/UE59/test_yunbo.py)在每座池的中心与四角投射到三道山脊的线段中点，按半精度存储模拟两次查询。34,650 组样本中，仰角绝对误差 P95 为 0.00677°，最大值 0.09361°。该检查只评估轮廓采样误差，不含着色、波纹、坡面遮挡或屏幕像素误差。[南院帧耗](Performance.md)

短片 `Saved/ArtReview/JinCi-Yunbo-1.76.mp4` 包含南院长池、中轴、向东回望、北院及睡莲五个机位，每段 90 帧，共 15 秒。[帧间检查](../Tools/yunbo_motion.mjs)在原始帧下部水域抽样，五段相邻帧平均亮度绝对差的中位数为 0.95 至 1.75 级，首尾帧差为 7.87 至 10.84 级。未检测到采样区域内的停滞或突变。该检查不能排除局部像素闪烁。

### 复现

在工程根目录执行。材质脚本依赖溪砾版浅池、岚岫版云场和现有柏影贴图，默认只读。工程副本缺少云波材质时给材质命令追加 `-JinCiYunboApply`。离线对照与帧间检查使用 sharp，浏览器交互检查另需 Playwright。

```bash
set -e
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/yunbo_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
python3 -B Prep/UE59/test_yunbo.py
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --yunbo
done
node Tools/qingbo_compare.mjs --yunbo --check
bash Tools/qingbo_reel.sh --yunbo
node Tools/yunbo_motion.mjs
```

## 1.73 溪砾 · 石岸下的浅水

**取景与范围**　[新华社对晋祠难老泉的现场报道](https://www.xinhuanet.com/politics/20250812/0c8b820a66e749ba8ef0cfec204a09d4/c.html)记录了古木、青碧水道与从石缝涌出的清泉。取其清浅水色与树荫明暗，游戏中的九座反照池、卵石分布、水深与岸石尺寸均为关卡设计。新版本覆盖中轴四座狭长池、北院一池与南院四池。水镜台的教学浅池、山门的三条水渠和鱼沼退水仍走各自的材质与逻辑。

**岸石**　[步道构建](../Source/JinCi/TempleWalk.cpp)沿每段池岸按约 105 厘米的节距取整，长边占据转角，短边嵌入两条长边。四层轮廓形成水下底部、石壁、倒角和石面，每块各有缺角、轻微倾斜与独立色差。九池共 714 块、39,984 个三角面，每池一个程序网格。原先贯通的绿条换成随水线变化的湿痕和局部苔色。石块不参与碰撞、导航和单独投影，拼缝后退的连续石基承担阴影。石壁的内侧面距池边中心线 21.5 厘米，倒影用同样的分段数、边宽和石材投射坐标估计缝的位置。反射没有逐块追踪缺角和轻微倾斜。

**水色与卵石**　[数据生成器](../Tools/xili_relief.mjs)使用固定种子，在 256 × 256 厘米的周期区域中摆放 6,209 个不同大小、形状及朝向的卵石。1024 × 1024 线性纹理的四个通道记录起伏、矿物明度、朝光坡度与缝隙阴影、石面覆盖率。生成器按环绕坐标放置跨边界的石子。贴近时，[浅池材质](../Tools/xili_import.py)根据视线和波面法线估算折射位置，用第一次采样的高度修正第二次采样的位置。按估计深度分别衰减三色，越向池心和低掠视角，卵石越淡。卵石由材质表现，无独立碰撞。强斜视角的遮挡和石底光照均为近似。沿长岸仍可能看到纹理重复。

**水草根部**　首轮在「菖蒲根部」机位看见方形暗边。南院三排菖蒲各有 12 丛，横向间隔 36 厘米，纵向位置随植株序号摆动。只取横向最近的一丛会把相邻的暗部截断。现在[着色器](../Tools/xili_stems.py)同时评估左右邻株，在平面内取最近距离。未参与计算的另一丛最少相隔 54 厘米，超过 38 厘米的暗部半径。[数值测试](../Prep/UE59/test_garden.py)将三处池岸的每一处交界及两端与 12 丛全量计算对比。

### 实机对照与回归

开发版使用 `-JinCiOldXili` 回看雨垣版。运行时检查九座池的水面、分段岸石、45 组睡莲、树位、步道支撑与区域加载次数。采集脚本保留新旧两个版本的镜头参数，并核对 40 批植被的网格和碰撞。两版均保留雨垣院墙和檐影投影。

```bash
set -e
for side in before after serial
do
    bash Tools/quanting_study.sh "$side" --xili
done
node Tools/qingbo_compare.mjs --xili --check
```

输出 `Saved/ArtReview/JinCi-Xili-1.73.html`。19 组 1600 × 1000 实拍包括中轴窄池、南院三池、岸石转角、俯看池底、低角度水线、菖蒲、柏树倒影和水镜台。对照检查要求四个浅岸重点镜头中，任一颜色通道相差超过 8 级的像素占比在新旧版本之间超过 2.5%，在新版本的并行与串行复拍之间低于 0.5%。[南院固定视角的性能记录](Performance.md)

### 数据生成与材质导入

工程已包含 `Content/Xili` 的三件 UE 资产。以下命令在工程根目录运行，先生成未压缩的四通道数据，再补齐缺少的资产。省略 `-JinCiXiliApply` 可只读核对已有资产。若明确要重建当前两张材质图，备份材质编辑后在 Apply 参数外加 `-JinCiXiliRebuild`。已有纹理不会被覆盖，调整生成器后需在干净副本中重新导入纹理。

```bash
set -e
node Tools/xili_relief.mjs
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiXiliApply \
    -run=pythonscript -script="$PWD/Tools/xili_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.70 映伶 · 水镜台的纸偶倒影

玩家从山门走来，先看到裙边倒映在金环内侧。绕到戏台下回望山门，水中能看到背面的蓝色衣褶。从侧面经过时，剪影随视线变窄。未改变水深、锁定点、通行碰撞、教学提示环或原有的双重趟水波纹。水镜台前的教学浅池是游戏设计的一部分。

[原始纸偶模型](JinCi_Prelude.blend) 高 195 厘米、厚约 8.84 厘米。[烘焙脚本](../Tools/yingling_bake.py) 用 Blender 的正交相机从模型两侧分别渲染一张 512 × 512 的透明纹理，覆盖 208 厘米见方的范围，保留袖口、头饰与裙摆的间隙。两张图与[反射材质](../Content/Yingling/M_YinglingWater.uasset) 已接入 UE 工程。

[纸偶组件](../Source/JinCi/RiverNotes.cpp) 完成动画后，[水镜台](../Source/JinCi/TempleWalk.cpp) 将脚下原点和两个局部轴传给动态材质。每个水面像素按扰动后的法线计算反射射线，求它与纸偶中心平面的交点，在纸偶局部坐标里取得服饰颜色和透明度。射线方向决定显示哪一面。接近侧视时渐隐，避免两面在狭小区域反复切换。波纹、视角、角色趟水和纸偶升降都会影响倒影。戏台与院墙继续复用鉴波环境图。

这套做法适合薄片式纸偶。极斜视角下无法还原各层衣片之间的视差。纸偶纹理的照明来自烘焙，玩家、教学环和其他移动物体仍未加入这块水面的反射。开发版加 `-JinCiOldYingling` 回看柏骨。

### 复拍与检查

```bash
set -e
for side in before after serial; do
    bash Tools/quanting_study.sh "$side" --yingling
done
node Tools/qingbo_compare.mjs --yingling --check
bash Tools/qingbo_reel.sh --yingling
node Tools/suhen_motion.mjs --yingling
```

在 `Saved/ArtReview` 打开 `JinCi-Yingling-1.70.html` 或 `JinCi-Yingling-1.70.mp4`。12 组实机对照采用相同的镜头参数。旧版、新版与串行复拍的 40 组步道网格保持一致。按任一 RGB 通道差值大于 8 计，「纸偶脚下」1600 × 1000 图像的下半部有 91,740 个变化像素，上半部仅有 1 个。「回望山门」下方 400 行有 35,312 个变化像素，其余部分为 2 个。南北两院、隔水看柏与蒲草机位均未检出超过该阈值的变化。固定与行走镜头的对照见[性能记录](Performance.md)。

### 材质重建

已有 UE 资产时只需运行第二条命令检查材质。缺少资产的工程副本可先执行烘焙，再在 `-JinCiDetail` 后追加 `-JinCiYinglingApply` 创建缺失的纹理与材质。脚本保留已有 UE 资产和 Blender 源文件。鉴波的环境贴图、淤泥贴图和水波法线必须已存在。

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background Art/JinCi_Prelude.blend --python-exit-code 1 --python Tools/yingling_bake.py
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/yingling_water.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

## 1.64 鉴波 · 水镜台前的浅池

沿山门中轴走到戏台，先在池外观察两侧的柱影，再走向纸偶，斜看金环外侧的水纹和池底石缝。走到右侧拓印架前，水面能映出红柱和灯窗。从台下回望山门时，能看到来路和天光。水镜台前的可涉水浅池属于游戏的纸偶教学空间，尺寸和水深服务于玩法。

### 反射和浅水

- [水镜台](../Source/JinCi/TempleWalk.cpp) 的浅池中心为 (−19695, 0, 3603.9) 厘米，水面大小为 796 × 1008 厘米。沿用原有水面网格与石道碰撞。水面不参与碰撞和导航，不新增支撑。山门三渠、九座镶边池、鱼沼和退水机关保持原样。
- 从池心上方 6.1 厘米处采集朝向东、西、南、北和天顶的五幅 UE 实景。每幅 1536 × 1536，视场角为 94°。采集时排除教学道具、提示圈和拓片。将相邻方向的重叠区在线性空间混合，得到 4096 × 1024 的[上半球环境纹理](../Content/Jianbo/T_JianboDome.uasset)。游戏中按观察方向、局部水面法线、戏台立面和两侧院墙估算反射位置。门洞内部向远景过渡。
- [水面材质](../Tools/jianbo_water.py) 用两组不同尺度、不同方向的法线表现水纹，在岸石前叠加短波与接触阴影。水下石板由矿物纹理和错缝图案生成，斜视时通过折射方向偏移采样。近岸露出浅色石面，中间偏青绿，远处逐渐减弱细纹。
- 玩家踩入池内、落地或在水中水平移动约 88 厘米时产生波纹。每道波以约 164 厘米每秒向外扩散，约 0.94 秒后消退。材质只保留最近两个波源。暂停时停止推进波源年龄，离开山门段后随场景释放。这个视觉反馈不写入存档，也不参与锁定、回响或闪避判定。

静态环境倒影不包含玩家、纸偶、教学环和实时树叶风动。门洞边缘和贴近池角时可能看到投影位置偏差。水深为着色近似，与角色行走高度分开。若调整戏台、灯笼、树位或日照，应复核环境纹理。侧看纸偶仍可见纸片状轮廓。

### 同机位复核

开发版加 `-JinCiOldJianbo` 回看栖叶版。依次采集旧版、新版与串行生成画面，检查植被位置和网格一致性，再生成对照页与短片。

```bash
bash Tools/quanting_study.sh before --jianbo
bash Tools/quanting_study.sh after --jianbo
bash Tools/quanting_study.sh serial --jianbo
node Tools/qingbo_compare.mjs --jianbo --check
bash Tools/qingbo_reel.sh --jianbo
node Tools/suhen_motion.mjs --jianbo
python3 -B Prep/UE59/test_garden.py
```

在 `Saved/ArtReview` 打开 `JinCi-Jianbo-1.64.html` 和 `JinCi-Jianbo-1.64.mp4`。12 组同机位对照中，`StageMirror` 看中轴进场，`Echo` 和 `Apron` 核对金环、柱影与池底，`Lip` 和 `Carving` 核对岸线与倒字，`ReturnStage` 回看山门。短片第 90 至 179 帧采用固定机位。对金环外的水面区域采样，60 对相隔一秒的帧平均灰度绝对差为 3.549（范围 0 至 255）。这段实拍展示自然波动。两条通关路线另从日志核对玩家趟水波源的范围与交替顺序。[性能记录](Performance.md)

两次带界面的完整复拍还可以生成 `JinCi-Jianbo-Play-1.64.html`。用栖叶版和鉴波版分别运行 `bash Tools/jinci.sh proof`，两次之间先将旧版的 `Saved/DetailProof` 保存在另一目录。以下命令读取旧版、新版两个目录中的日志和截图，生成可拖动的离线对照页。

```bash
python3 -B Tools/jianbo_play.py Saved/Jianbo/previous Saved/DetailProof
```

- **走近戏台**　从正常第三人称机位看远处金环轮廓和左右柱影。正面看池水的中间区域仍比较平静。
- **锁定纸偶**　检查施印后的青色回响圈和金环能否与背景分开。本次正面路线记录到 16 次波源更新，潜行路线为 9 次。自动路线使用无渲染模式核对触发，尚未单独录制脚步入水过程。

### 重建环境纹理和材质

工程已包含烘焙结果。需要重建时，先编译开发版，在项目根目录运行 [采集脚本](../Tools/jianbo_probe.sh)。脚本调用 [投影工具](../Tools/jianbo_dome.py)，需要 Python 3、NumPy 和 Pillow，输出在 `Saved/Jianbo`。下列 UE 命令默认只读检查材质。若副本中没有对应资产，在 `-JinCiDetail` 后添加 `-JinCiJianboApply` 创建缺失资产，不自动覆盖已存在的纹理或材质。

```bash
bash Tools/jianbo_probe.sh
E="/Users/Shared/Epic Games/UE_5.9/Engine"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/jianbo_water.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```
