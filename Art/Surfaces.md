# 晋祠庭院材质

打开 `/Game/Maps/L_JinCi_Surface`。在内容浏览器的 `Courtyard` 下查看 Geometry、Materials、Textures。材质和贴图均已存入 UE 资源包，试玩不需要 Blender、Python 或 Saved 中的缓存。原始白盒、第一版建筑地图和展示用 .blend 与 .glb 保持原样。

## 1.363 涟影 · 鱼沼中景倒影与南廊停步

使用精细地图 `/Game/Maps/L_JinCi_Detail`。从西阶风盘乘风上南廊，向前和侧向观察水中的圣母殿、对岸廊柱和树冠。参照[晋祠实景与场景取舍](Detail.md#实景依据与关卡取舍)，让玩家还能看清倒影中的屋檐和柱列。南廊断口与铜羽是游戏设计。

开发版单次关闭动态阴影后，池中横向暗部依然可见。原图先过滤反射法线，又将远处建筑的采样方向向平面倒影收拢。涟影保留第一次过滤，对每像素覆盖约 3 至 78 厘米的区域逐渐减轻第二次过滤，让原水波带动檐口倒影起伏。朝向视线的波面在暗部补少量青色散射光。保留近岸、荷叶、柱脚和极远处的处理。水面从 94 厘米降到 −110 厘米时逐渐恢复原效果。没有新增纹理采样或场景捕获。

两个材质沿用壁纹的五张纹理。交互版本保留一次入水和三次步波的参数。任一资源缺失时成对回退到壁纹。开发构建加 `-JinCiOldLianying` 同时回退倒影和南廊停步提示。

角色后退离开铜羽的预留助跑区后，如果仍在快速倒退，先提示松开对应按键。原有助跑距离、空格起跳时机、失足救援、风盘和退水时序保持不变。正向回退和面朝池面的侧移分别验证 S 与 D。

### 涟影复测

在项目根目录先运行 `bash Tools/jinci.sh build`。材质随项目提供。重建时关闭编辑器，使用 UE 5.9 命令行依次创建和读回。已有材质只检查，保留旧版资产。

```sh
ed="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for mode in Apply Check
do
  "$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript "-script=$PWD/Tools/yingbo_import.py" "-JinCiLianying$mode" -unattended -nullrhi -nosound -nop4 -NoShaderCompile -NoLiveCoding "-UserDir=Saved/Lianying/$mode" -stdout -FullStdOutLogOutput || exit 1
done
```

使用带 NumPy 与 Pillow 的 Python。每次换用新标签，独立测试目录位于 `Saved/Lianying`。南廊 32 对画面包含起跳前后、停步、越过断口和开桥。西阶 94 对画面覆盖走近水边、转身、撤离、风盘、退水和回程。帧耗测试关掉截图，按旧、新、新、旧各采 550 帧。

```sh
for mode in views keys timing
do
  label="Study01_$mode"
  bash Tools/guosun_study.sh "$label" "$mode" Lianying || exit 1
  python3 -B Tools/lianying_check.py "Saved/Lianying/$label" "$mode" || exit 1
done
bash Tools/guiting_study.sh --lianying Return01 landing
python3 -B Tools/lianying_check.py Saved/Lianying/Return01 landing
```

## 1.360 疏蒲 · 西阶蒲叶与北侧乘风

在精细地图 `L_JinCi_Detail`，从风盘向鱼沼西阶走，跟随蒲叶的轮廓看石沿和水面。原来各处最外侧的五片垂叶使用同一组长度和落差。现在 `MakeYinpu` 沿用 14 处草丛的原根位，按叶丛相位分别控制疏密、高度和倾斜。蒲叶中脊随叶段起伏，向叶尖逐渐展开和扭转，外层有少量枯黄叶。沿用原有叶片材质、根部权重和石缝支撑。没有新增三角面、材质槽或碰撞体。水面仍使用壁纹版的静水和交互材质。

高水位时到西阶北侧，侧身向北，按 D 退离鱼沼。在石道内继续快速横移，原指引会在几帧内先后给出 D、S、A。现在先提示松开移动键，停稳后根据实际位置给出沿岸按键或绕过阶脚的方向。键鼠复测在离开水边后第 3 步松开 D，停下后按 S 到风盘，再按 E 乘风上廊。角色的速度、判定距离和机关状态保持原样。

开发构建用 `-JinCiOldShupu` 回退到壁纹版。运行 `bash Tools/guiting_study.sh --shupu Bank01 landing`，再用装有 NumPy 和 Pillow 的 Python 执行 `python3 -B Tools/shupu_check.py Saved/Shupu/Bank01 landing`。共 94 对实机画面，新增 7 个北侧返回风盘的机位。两条命令一起换用独立批次名和 `keys` 或 `profile`，分别复查原有键鼠路线或风盘接近与乘风帧耗。

在 macOS 开发构建中，两条命令都换用新批次名和 `sky` 可复测天空光。两组均以疏蒲版植被直接进入庭院，Base 使用运行时天空光，New 使用现有预过滤天空光。检查前 320 帧天空光、着色器、纹理和网格的状态变化，另列出两段乘风的最大帧耗及渲染目标池峰值。若编译和加载状态不同，单独记录，不把耗时差归因于某一项。

## 1.359 壁纹 · 西阶水线倒影和临水退离

在精细地图 `L_JinCi_Detail` 的西阶两侧面向鱼沼，靠近岸石后停步。旧水面按统一的方形池壁估算反射，高水位时该平面到池心的距离为 29.56 米。新岸石迎水面在 29.76 米，压顶退入 3.5 厘米。壁纹在反射光线朝向西阶时根据交点和高度修正距离。沿用原来的岸边纹理，用三层岸石的错缝和高差调整暗部，让靠近石壁的细波和水线亮斑随时间变化。效果在水位降低时逐渐淡出，保留池心和远岸的反射。模型位置、绞盘时序与实际水位不变。

静水和交互水面分别使用 `/Game/Biwen/M_YingboPool` 和 `/Game/Biwen/M_YingboWake`。两者仍各用五张纹理，交互水面保留落水和三个步波参数。任一资源缺少时切回岸波的成对材质。用 UE 5.9 的 Python 命令行执行 `Tools/yingbo_import.py`，首次加 `-JinCiBiwenApply`，重启后加 `-JinCiBiwenCheck` 读回。开发构建用 `-JinCiOldBiwen` 对照收沿版。

复测时执行 `bash Tools/guiting_study.sh --biwen Bank01 landing`，再用装有 NumPy 和 Pillow 的 Python 执行 `python3 -B Tools/biwen_check.py Saved/Biwen/Bank01 landing`。两侧各有 140 步按键和转身，随西阶与风盘路线一起对照 87 个机位。按 W 靠近水面后停步，分别左右转身 90 度，南侧按 A、北侧按 D 退向石道。退离期间保留水面方位，右上角暂停显示风盘导航按键，离开警告范围后恢复。另选新批次名，把两条命令的模式一起改为 `keys` 复测键鼠，或 `profile` 复测两侧接近和乘风帧耗。

## 1.358 收沿 · 西阶岸石与再次乘风

在精细地图 `L_JinCi_Detail` 的西阶面向鱼沼，沿岸走到风盘附近再退回石道。原来两边的压顶石宽 81 厘米，下面的石块宽 50 厘米，靠岸一侧悬出 34.5 厘米。新模型在原位置分三层砌石，下面两层向岸内延伸到距压顶后缘 2.5 厘米。每层两块，横缝错开。两块内衬挡住退水后石缝里的透光。新石角有斜切面，靠近水线的立面压暗。保留朝水的 3.5 厘米石沿以支撑蒲草。尺寸依据场内踏步、铺石和草根位置确定，属于游戏场景调整。

`Tools/chengfang_stone.py` 使用原始庭院副本，先执行角铺的筛选，再由 `Tools/shouyan.py` 仅替换两侧的六个旧石块。核对其余面的顶点、法线、颜色和 UV。石台从 17,880 增至 18,552 个三角面，仍用原来的石灰岩材质和场内碰撞。使用 Blender 5.2.2 执行 `blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/chengfang_stone.py -- --shouyan`。输出到未占用的 `Saved/Shouyan/mesh`。用 UE 5.9 的 Python 命令行运行 `Tools/jiaopu_import.py`，首次加 `-JinCiShouyanApply`，重启加 `-JinCiShouyanCheck` 核对。资产缺失时保留角铺石台，开发构建使用 `-JinCiOldShouyan` 同时对照石台和引导。

在风盘西侧沿石道按 S 退离，松开后按 W 走回。原方向提示只覆盖距风盘横向 135 厘米内的区域，临水停步路线偏离 146 厘米。新增引导延伸到 160 厘米，在同一个方向键能安全进入圆内时保持该按键，镜头转向后根据朝向调整。E 提示和乘风仍由实际交互判定控制。

运行 `bash Tools/guiting_study.sh --shouyan Bank01 landing` 后，用装有 NumPy 和 Pillow 的 Python 执行 `python3 -B Tools/shouyan_check.py Saved/Shouyan/Bank01 landing`。72 个机位含退离后不重置角色的往返路线和两侧岸石退水对照。两条命令一起改用新批次名和 `keys` 或 `profile`，分别复测键鼠路线和两侧接近、飞行帧耗。

## 1.354 岸波 · 西阶两段水线

在精细地图 `L_JinCi_Detail` 从西阶风盘面向鱼沼，看蒲叶下方的倒影和临水石沿。南侧下阶与外层岸石前后相差约 20.6 厘米。回波按两段岸线计算，入射波和反射波沿石岸同向移动，垂直岸线的速度相反。贴石处保留暗部，向池心逐渐恢复原有波面。水面世界高度从 122 降到 60 厘米之间时，新增反光和波纹逐渐淡出。浮叶和远景降低细波强度。

静水与交互水面分别使用 `/Game/Anbo/M_YingboPool` 和 `/Game/Anbo/M_YingboWake`，沿用西漪的五张纹理和交互水面的四路事件。任一材质缺失时成对回退到西漪。两组资源均按路径动态加载，已加入 `Config/DefaultGame.ini` 的烘焙目录。用 `-JinCiOldAnbo` 对照。UE Python 命令行运行 `Tools/yingbo_import.py` 时用 `-JinCiAnboApply` 生成缺少的资产，再用独立进程加 `-JinCiAnboCheck` 读回。已有资产只核对，修改材质源码后需另存一版并重新生成。

用 `bash Tools/guiting_study.sh --anbo Bank01 landing` 拍摄两版，再用装有 NumPy 和 Pillow 的 Python 执行 `python3 -B Tools/anbo_check.py Saved/Anbo/Bank01 landing`。两段近岸各取两个时刻，沿用南隙乘风与过桥路线。路线结束后单独复位并触发绞盘，由游戏时钟执行退水，逐帧核对 150 步水位及通路状态。另选新批次名，将两条命令的模式一同换成 `keys` 核对键鼠操作，或 `profile` 对照西岸帧耗。

## 1.353 南隙 · 风盘水岸与西阶南侧

在精细地图 `L_JinCi_Detail` 的西阶风盘附近观察水岸。高水位时沿石道走到风盘，分别向右横移和按住左 Ctrl 向左缓行，停稳后按 E 乘风上廊。退水后沿北岸绕回西阶，再从桥口回望南侧。近景检查蒲叶根部、下垂的叶尖、石缝和水边阴影，玩家视角同时检查铜环、风盘提示、落点和桥面通路。

南侧步道盖住了一部分压顶，`SM_Puxian4` 又覆盖了南向约 843 厘米以外的下层石沿。`MakeYinpu` 中 11 组南侧植物按实际支撑位置分开。两组高草移到外露的 3.5 厘米宽石沿，收窄土垫，让叶片向水面舒展。另两组高草落在外层岸石的两道横缝里。两组利用压顶横缝，其中一组避开下方石脊。其余五组沿铺石收边和板缝生长。保留独立随机序列、风动、穗和弯垂叶片，继续使用原有水岸材质与无碰撞网格。开发构建使用 `-JinCiOldNanxi` 回退至栏隙。没有调整正常游玩的水位、交互半径和角色参数。

用 `bash Tools/guiting_study.sh --nanxi Bank01 landing` 拍摄两版，再用安装了 NumPy 和 Pillow 的 Python 执行 `python3 -B Tools/nanxi_check.py Saved/Nanxi/Bank01 landing`。每次两条命令使用相同的新批次名和模式。专项回放共 37 个镜头，包括两个水面近景、风盘和南廊、北岸转角及西阶到桥心。对照 420 步乘风与 395 步过桥的位置、朝向、提示和落点。用 `keys` 核对完整键鼠路线，`profile` 复测两种水位下的西岸帧耗。旧版 `--lanxi` 对照固定南侧原有根位。

## 1.352 栏隙 · 西阶临水草和压顶接缝

在精细地图 `L_JinCi_Detail` 退水后沿西岸走向桥头，观察右手边靠近红栏的压顶石。北侧三簇水岸草由 `MakeYinpu` 生成，与西阶铺地的十组缝草分开。两簇移到北向 661 至 663 厘米的横缝，一簇移到东向 −3062 至 −3060.5 厘米的纵缝。土垫连同外缘抖动留在缝内。每片蒲叶沿用八排叶脉，第一排收窄形成直立的叶基，露出石面后再向外展开。散叶和苔土沿缝分布。保留原始随机种子、材质、根部固定权重和无碰撞设置，没有新增资源包。使用 `-JinCiOldLanxi` 对照上一版。回退西阶时也会恢复旧根位。

复测用 `bash Tools/guiting_study.sh --lanxi Edge01 landing`，再用装有 NumPy 和 Pillow 的 Python 执行 `python3 -B Tools/lanxi_check.py Saved/Lanxi/Edge01 landing`。两条命令使用同一个新批次名和模式。专项回放从退水后的北岸开始，原地预热 150 帧以加载庭院材质，复用西阶路线前后两段的 395 步键鼠输入和 17 个镜头。它跳过此前的庭院行程，需在该批次内对照新旧版本。用 `keys` 回归完整交互路线，用 `views` 输出整条路线画面，用 `profile` 复测两种水位。后者按 CSV 实际视点跳变帧，分别列出切换前后各五帧中最慢一帧的总时长、GPU、渲染线程、阴影和可见性等待，单位为毫秒。独立计时项可能重叠。

## 1.351 西阶 · 铺石收口与退水后过桥

从北岸转向西岸，最后两块大板分别占据北向 480 至 784 厘米、787 至 1091 厘米。西阶最外侧踏步延伸到北向 420 厘米。桥口的两块压顶石比上段宽，保留它们和石阶开口。复用[角铺](../Tools/jiaopu.py)的石材、投影和随机种子，前 44 块保持原样。入口按压顶石轮廓另铺 11 块，交错排列，包含一块收口短石。

[庭院草叶](../Source/JinCi/GardenLife.cpp)在此段沿缝生长。原始草根沿 X = −3077 厘米一线排列，十个种植点均与新石板顶面重叠。按步道和压顶石的几何边界，把北向 1093 厘米以内的四组放在 X = −3061.25 厘米，其余六组放在 X = −3074.7 厘米。根茎在窄缝内直立，至倒角上方再弯曲。三丛伴生草沿缝错开，主丛与伴生草共 143 片草叶，保留原有的随机序列、顶点数和材质批次。重新铺石后应先复核根茎与缝宽，再检查朝向西阶和桥心的画面。西阶步道比角铺增加 482 个三角面，仍用原有的六个材质槽及碰撞层。尺寸按关卡丈量，分块是游戏美术设计。

在 Blender 5.2.2 中从工程根目录运行 `blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baijie_walkways.py -- --xiguang`，输出到未占用的 `Saved/Xiguang/mesh`。在 UE 5.9 的 JinCi 工程使用 `-JinCiDetail -run=pythonscript -script="<工程绝对路径>/Tools/jiaopu_import.py" -JinCiXiguangApply -unattended -nullrhi` 导入，另起进程把最后的 Apply 改为 Check 读回。导入器只创建缺少的资产。新网格缺失时复用角铺步道，启动参数 `-JinCiOldXiguang` 可以同时回退铺石和西阶接近提示。

退水后沿北侧石道向南行进，落差提示结束后跟随按键到西阶。快速接近中线时先回中，再按镜头方向过桥。停止、倒走或斜向横穿不会强制保留快速回中提示。已沿用战斗、交互、手柄和存档分支的原有优先级。连续回放从西北角走到西阶，经中线转向东侧，进入桥面。

用 `bash Tools/guiting_study.sh --xiguang West01 views` 和 `python3 -B Tools/xiguang_check.py Saved/Xiguang/West01 views` 对照 361 个机位。检查脚本需要 NumPy、Pillow。每次使用新批次名，两条命令同步替换模式。可选 `keys` 核对按键，`profile` 测两种水位的西岸路线，`timing` 测北台绞盘，`sky` 则固定新版模型并在庭院直入路径对比天空光。单独复测角铺版可以配对使用 `--jiaopu` 和 `Tools/jiaopu_check.py`。

北台计时保留原始验收入口。天空光对照额外启用 `-JinCiCourt`，仅基线组设置 `-JinCiOldGateSky`，核对[庭院预过滤光照](Daylight.md#1316-庭光--庭院天空光与石墩通行)是否启用。两组各运行两次，可用 `JINCI_REVERSE_TIMING=1` 反转顺序。分别统计高水停留、退水、回台的帧耗、渲染图步骤和等待。记录超过 80 毫秒的帧及渲染通道超过 1000 的帧，两个计数分开报告。不同入口的数据不得混为同一基线。

## 1.350 角铺 · 西北转角铺石与北岸回退

沿鱼沼北岸向西转弯。从西北池角往回看，旧步道顶面高 153 厘米，下面还露出顶面高 150 和 151.5 厘米的旧盖板。[砌石和蕨丛](GardenLife.md#1.349 西蕨 · 西北临水蕨丛与退水回岸)已经提供临水边界。按[庭院实景与关卡取舍](Detail.md#实景依据与关卡取舍)保留跨水视线，分块与尺寸按游戏里的既有地坪布置。

[角铺生成器](../Tools/jiaopu.py)在白阶步道与承枋石台的副本上各移除七块板。转角铺 12 块石，沿西岸向石阶方向延伸约 15.3 米，分三排错缝铺 32 块，止于平台前的完整石板。共 44 块铺石有折角、磨边和向水侧的缓坡，石纹保持 187 × 238 厘米的投影尺度。其余表面逐面比对顶点、颜色、UV 和法线。步道增加 1,940 个三角面，石台减少 84 个，沿用原材质槽、远岸、台阶和通行碰撞。任一新网格缺失时退回白阶与承枋组合。用 `-JinCiOldJiaopu` 复查西蕨版。

在工程根目录使用 Blender 5.2.2 依次执行以下命令，每次使用未占用的输出路径。两份 FBX 位于 `Saved/Jiaopu/mesh`，生成脚本不会覆盖已有文件。

```sh
blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/baijie_walkways.py -- --jiaopu
blender -b --factory-startup Art/JinCi_Detail.blend --python-exit-code 1 -P Tools/chengfang_stone.py -- --jiaopu
```

用 UE 5.9 命令行参数 `-JinCiDetail -run=pythonscript -script="<工程绝对路径>/Tools/jiaopu_import.py" -JinCiJiaopuApply` 导入，另启进程替换为 `-JinCiJiaopuCheck` 读回。对照原网格检查材质顺序、面数差、包围盒与碰撞。

退水后沿北岸西段斜向接近落差，朝西提示 A，向池外转 45 度后提示 W+A。从北岸转向西岸时，以池角外侧为回退方向。连续走过转角的 210 步键盘回放中，先朝西走，提示从 A 切到 W+A。转身朝南后提示 S+A，沿西岸恢复 A。按提示退回石道，目标恢复为过桥入殿。检查 Bend 的 8 个机位和既有 344 个机位。保留西岸提示和高水位的三秒深水警告。运行 `bash Tools/guiting_study.sh --jiaopu Range01 views` 和 `python3 -B Tools/jiaopu_check.py Saved/Jiaopu/Range01 views`。检查脚本需要 NumPy 与 Pillow。换一个未占用的批次名，同时将两条命令的模式改为 `keys`、`profile` 或 `timing` 可检查按键、两种水位的西岸帧耗或北台退水帧耗。

## 1.347 西漪 · 西岸浅水与乘风路线

从鱼沼西北、西南两侧沿石道看向水面。原先砌波的浅滩逐渐淡出，西岸转角水面容易出现成片的亮绿色。西漪在西岸近水减弱直射光对池底颜色的影响，用同一片区域里的倒影、起伏波面与离岸距离补回散射光。压顶石脚下加深一小段接触暗部。西阶中央、睡莲、脚步波心、低水位和远景逐渐退出这层调整。庭院倒影仍来自原全景贴图。沿用南澜和蒲照的五张纹理、四个脚步事件及水位逻辑。

运行 UE 5.9 命令行 `-JinCiDetail -run=pythonscript -script="<工程绝对路径>/Tools/yingbo_import.py" -JinCiXiyiApply`。用新进程换成 `-JinCiXiyiCheck` 核对 `/Game/Xiyi` 的静水与脚步水材质。缺件时成对回退至南澜。用 `-JinCiOldXiyi` 复现西墩版。

初次上廊前，玩家仍站在西岸石沿、角色中心已越过水域边界时，右上方目标与临水撤离键一致。退回岸上再沿石道向风眼跑，靠近时提前提醒停步。E 仍由原有交互范围决定。已开启南机关、涉水、退水和归岸中的提示沿用原流程。

使用 `bash Tools/guiting_study.sh --xiyi Range01 views`，随后用装有 NumPy 与 Pillow 的 Python 执行 `Tools/xiyi_check.py Saved/Xiyi/Range01 views`。批次名每次更换。两条命令同时换成 `keys` 复查两端靠近、停步、按 E 和落地，换成 `profile` 测西岸转角，换成 `timing` 测北台退水。后两种模式不截图。

## 1.346 西墩 · 西岸转角石与临水撤离

在 `/Game/Maps/L_JinCi_Detail` 从西北角向南走，再从西南角向北走。两面墙的压顶末端在 2,950.96 厘米，下面八层的末端在 2,950.76 厘米，离池角都还差约半米。按游戏模型的层高补齐两个转角，沿用灰缝、湿痕、石纹比例和动态水线。每角增加 606 个三角面。西南第 0 区共 45,330 面，西北第 2 区共 24,428 面。原有通行碰撞和远景不变。

用 Blender 5.2.2 执行 `blender -b --factory-startup --python-exit-code 1 -P Tools/fenan.py -- --xidun`。脚本从[垂蔓源文件](JinCi_Chuiman.blend)读取两个分区，在[转角石生成器](../Tools/jiaodun.py)内按朝向调整绕序和石纹投影，检查闭合、法线与原网格属性，输出到 `Saved/Xidun/mesh`。在 UE 5.9 命令行运行 `-JinCiDetail -run=pythonscript -script="<工程绝对路径>/Tools/beipu_import.py" -JinCiXidunApply`，用另一个进程改为 `-JinCiXidunCheck` 读回。运行时可用 `-JinCiOldXidun` 对照北蒲版。

在高水位沿西岸靠水横移，停在角色中心越过水域边界、脚下仍有支撑的位置。向南看按 A，向北看按 D。向水面转 45 度后分别改按 S+A、S+D。撤离时收起按键。西阶范围、腾空、入水和退水后不启用这组补充提示。入水计时与玩家存档格式不变。

运行 `bash Tools/guiting_study.sh --xidun Range01 views`，再用带 NumPy 和 Pillow 的 Python 执行 `Tools/xidun_check.py Saved/Xidun/Range01 views`。每批使用不同目录名。两条命令可同时切换为 `keys` 检查键鼠路线、`profile` 测西岸或 `timing` 测北台退水。

## 1.344 北墩 · 东北池角与临水转向

在 `/Game/Maps/L_JinCi_Detail` 沿东岸北行，开机关后沿北岸东行，退水后再走一次东岸。两条岸线的压顶都在 2,950.96 厘米处结束，下面八层的端头在 2,950.76 厘米。以工程中的 3,000 厘米池角为基准，在第 3 区拼入九层转角石和内退灰缝。坐标和层高取自游戏模型。新增 606 个三角面，共 23,136 个，沿用原有三个材质槽、动态水线和投影。源分区已有顶点、法线、石纹与垂叶不变，碰撞仍归关卡。

从工程根目录用 Blender 5.2.2 执行 `blender -b --factory-startup --python-exit-code 1 -P Tools/fenan.py -- --beidun`。从 [垂蔓源文件](JinCi_Chuiman.blend) 读取第 3 区，沿用[角墩](../Tools/jiaodun.py)的石层与倒角，沿 Y 轴反向、翻转面绕序，并按目标朝向投影。脚本检查边闭合、顶面朝向及原网格属性，输出到 `Saved/Beidun/mesh`。

在 UE 5.9 命令行运行 `-JinCiDetail -run=pythonscript -script="<工程绝对路径>/Tools/yanan_import.py" -JinCiBeidunApply`，另起进程换用 `-JinCiBeidunCheck` 读回。保留原来的第 3 区，缺件或材质槽异常时回退。用 `-JinCiOldBeidun` 对照东根版。

角色在石沿停住时，身体中心有时会越过水域边界，脚下仍有支撑。东北角高水位下，在边界内侧 50 厘米范围按最近干岸显示撤离键，停下转身时随视角更新。腾空、浸水、退水、已经离岸时不显示这组按键。机关交互优先，水面接触和存档格式不变。

执行 `bash Tools/guiting_study.sh --beidun Range01 views`，再用带 NumPy 与 Pillow 的 Python 运行 `Tools/beidun_check.py Saved/Beidun/Range01 views`。每次换新批次名。两个命令的模式均可改为 `keys` 跑键鼠回放，`profile` 测东北岸直行，`timing` 测北台退水。设置 `JINCI_REVERSE_TIMING=1` 可交换新旧版本的采集顺序。

## 1.342 角墩 · 东南转角石与四角撤离

东岸和南岸的最后一块压顶石各止于沿岸坐标 2,950.96 厘米，墙体转角在 3,000 厘米处。复用[岩岸](#1338-岩岸--压顶石缺口与提前到盘)分区，在鱼沼东南角补九层倒角砌石与内收的灰缝。压顶、浅色水位痕迹和下层石面分别对齐邻墙的标高。近景第 1 区新增 606 个三角面，共 28,556 个，沿用平石材质、水位参数和原有投影设置。远岸轮廓和通行碰撞保持原样。尺寸取自关卡模型，属于游戏场景补缝。

从根目录用 Blender 5.2.2 运行 `blender -b --factory-startup --python-exit-code 1 -P Tools/fenan.py -- --jiaodun`。[生成脚本](../Tools/jiaodun.py)检查新增石块的边是否成对闭合。保留 [Chuiman 源文件](JinCi_Chuiman.blend) 和岩岸资源。在 UE 5.9 命令行用 `-JinCiDetail -run=pythonscript -script="<工程绝对路径>/Tools/yanan_import.py" -JinCiJiaodunApply` 创建独立分区。另起进程换为 `-JinCiJiaodunCheck` 读回。资源缺失或槽位异常时沿用岩岸。用 `-JinCiOldJiaodun` 切回苔壤版。

高水位下，四个池角共用最近岸点与镜头朝向计算。东北角倒退靠水后向前撤离，西北与西南角向左横移后向右撤离，东南角向右横移后向左撤离。离岸后取消按键，机关交互仍优先。原有直岸、阶口与退水状态继续沿用各自规则。

运行 `bash Tools/guiting_study.sh --jiaodun Range01 views` 后，用带 NumPy 和 Pillow 的 Python 运行 `Tools/jiaodun_check.py Saved/Jiaodun/Range01 views`。复拍换批次名。两端同时换用 `keys` 复测键鼠，`profile` 复测东岸行走帧耗，`timing` 复测北台退水帧耗。

## 1.339 平石 · 石顶纹理与归风盘铜环

鱼沼岸墙的两层大尺度纹理原来沿岸线和高度展开。压顶石的顶面起伏很小，朝水面的方向只能取到一条很窄的纹理。平石材质用插值后的顶点法线 Z 分量选择投影。高度超过 141 厘米且法线 Z 大于 0.68 时，沿世界 XY 平面以两个角度分别铺开岩层与细斑。立面的渗水、原有石孔 UV、法线、退水后的水痕和动态水位沿用渗青。共用三次颜色和一次法线采样。

在 UE 5.9 Python 命令行用 `-JinCiDetail -run=pythonscript -script="<项目绝对路径>/Tools/shuihen_import.py" -JinCiPingshiApply` 创建 [M_PingshiStone](../Content/Shuihen/M_PingshiStone.uasset)，另起进程改用 `-JinCiPingshiCheck` 核对已保存的节点。沿用已列入打包范围的 /Game/Shuihen，保留原资源。材质缺失时回退到渗青。用 `-JinCiOldPingshi` 对照岩岸版的场景和交互。

北台绞盘启动后，原地面露出一圈青铜嵌纹。铜环半径 155 厘米，标出归风盘的交互半径。退水时仅作指引，盘面升起后按 E 乘风。环面和 24 片铜饰共 1,440 个三角面，复用风绶材质，关闭碰撞和投影。横桥留桥、进入其他区域和乘风后不显示待机环。

在根目录运行 `bash Tools/guiting_study.sh --pingshi Range01 views`，随后用带 NumPy、Pillow 的 Python 运行 `Tools/pingshi_check.py Saved/Pingshi/Range01 views`。两端均可改用 `keys` 跑键鼠回放，或 `timing` 关闭截图测量退水和回台。每次使用新批次名。

如果归风盘升起后盘沿仍有差异，保留原图，另跑 `bash Tools/guiting_study.sh --pingshi-still Static01 views` 关闭该批次的抗锯齿。在原来的 views 检查命令后加 `--still Saved/Pingshi/Static01`。检查会逐项核对正常画面与独立对照组。无历史的对照组要求盘面在开启时一致。正常画面还要检查变化是否集中在原铜环位置，乘风后是否消退。

## 1.338 岩岸 · 压顶石缺口与提前到盘

鱼沼南岸东段的压顶石原先由五个三角面跨接前沿和石背。凹口处的高度差会沿长斜面向后延伸。[岩岸](../Tools/yanan.py)在十二块石头的缺口后方各补五个顶点，将磨损限制在靠水的一侧。新增 120 个三角面，复用原有石材、垂蔓、木料和渗青水位参数。远景沿用原有轮廓。石沿属于装饰层，行走碰撞仍归地图。

使用 Blender 5.2.2 在工程根目录执行 `blender -b --factory-startup --python-exit-code 1 -P Tools/fenan.py -- --yanan`。脚本从 [原始场景](JinCi_Chuiman.blend) 读取第 1 分区，输出到 `Saved/Yanan/mesh`。原位校验边界、顶面朝向、UV 和面数。用 UE 5.9 Python 命令行运行 [导入脚本](../Tools/yanan_import.py)，首次创建添加 `-JinCiYananApply`，另启进程用 `-JinCiYananCheck` 读回。已有资源只复查，不覆盖。资源缺失时回退到 SM_Chuiman1。用 `-JinCiOldYanan` 对照汀垫版。

北台按 E 转动绞盘，沿左前方到归风盘。水未退尽时按 E 给出等待反馈。转身离盘再退回，水退尽后按 E 乘风落到飞梁，早先的按键不会自动触发。运行 `bash Tools/guiting_study.sh --yanan Range01 views` 后，用已安装 NumPy 和 Pillow 的 Python 执行 `Tools/yanan_check.py Saved/Yanan/Range01 views`。复跑时换批次名。两端均可改用 `keys` 或 `timing`，分别复测键鼠路线或关闭截图测量帧耗。

## 1.336 南澜 · 南岸水光与临水转向

在精细地图的南廊朝鱼沼走，先看对岸屋檐的倒影，再低头看脚下的石岸。沿用[廊漪](#1328-廊漪--东廊水光与锁定反馈)的材质和取景依据。[南澜](../Tools/nanlan.py)减弱南侧水面的细碎扰动，让较长的斜向波在岸边与短回波交错。按水面到石岸的距离压暗接缝，浅滩颜色和碎光随波形变化。退水时淡出，保留睡莲和脚步周围的扰动。浅滩由材质模拟，全景倒影仍有视差局限。水深、碰撞和通行范围保持原样。

[导入脚本](../Tools/yingbo_import.py)支持 `-JinCiNanlanApply` 生成静水与脚步两份材质，用 `-JinCiNanlanCheck` 在新进程读回。任一材质缺失时成对回退到廊漪。`-JinCiOldNanlan` 可对照上一版水面和撤离提示。

执行 `bash Tools/guiting_study.sh --nanlan Range01 views`，再用已安装 NumPy 和 Pillow 的 Python 运行 `Tools/nanlan_check.py Saved/Nanlan/Range01 views`。复跑时更换批次名。检查开桥前后两段高水位路线。向前靠近南岸，距边缘约一米时松开 W，面朝水面仍应提示 S。向左转九十度应提示 A，向右转应提示 D。开始远离时恢复普通深水警告。退水另用 `timing` 模式复核。

## 1.328 廊漪 · 东廊水光与锁定反馈

在精细地图上开桥后沿东廊向北走，回望树影下的水线。延续[山门浅渠的晋祠水系取景依据](#1166-澄砾--山门浅渠的水下石砾)与[蒲照](#1313-蒲照--鱼沼西岸倒影与靠水提示)的水色。廊道、波向与浅水范围按关卡设计。

[廊漪](../Tools/langyi.py)在池面正 Y 一侧叠加斜入射波、岸石回波与较短的交叉细波。视距拉远时先减弱短波，水位降低时逐渐淡出。以原有岸石边界估算离岸距离，压暗贴石水线，再以变化的浅青色和碎光衔接树影。只改变水面斜率与颜色，沿用原有全景倒影、睡莲接触、脚步扰动和水下碰撞。未重建池底，侧面斜视时仍会受全景投影精度限制。

[导入脚本](../Tools/yingbo_import.py)同时生成 [静水](../Content/Langyi/M_YingboPool.uasset) 和 [波纹](../Content/Langyi/M_YingboWake.uasset)。每份沿用原五张纹理，波纹保留四组脚步参数。任一材质缺失时整对退回蒲照。项目打包清单已补入 Langyi 和动态加载的北楼柏梢 Shushao。开发版加 `-JinCiOldLangyi` 回到履木版本。

### 东廊回望复测

高水位首次接近阵卫，在距离外或背向目标时按 F 显示“未锁定阵卫”。正对目标快速重试，成功后立即撤去失败提示。主动解除时才显示“自由视角”。此修改仅针对尚未学习锁定时的东廊键鼠引导。

在工程根目录运行。材质已在仓库时用 Check 回读。仅在需要补建时将 Check 改成 Apply。使用新目录名、UE 5.9 Mac Development 和带有 NumPy 与 Pillow 的 Python。回放从廊心设置起点，固定角色位置，转动第三人称镜头检查岸线、背向按键与快速重试。Plank 检查走近阵卫，Cove 检查原地转身。计时另走北台等待、退水和回台路线。

```sh
bash Tools/jinci.sh build
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/yingbo_import.py" -JinCiLangyiCheck -unattended -nullrhi -nosound -nop4 -NoShaderCompile -NoLiveCoding -UserDir=Saved/Langyi/Reread
bash Tools/guiting_study.sh --langyi EastPond views
python3 -B Tools/langyi_check.py Saved/Langyi/EastPond views
bash Tools/guiting_study.sh --langyi PondTime timing
python3 -B Tools/langyi_check.py Saved/Langyi/PondTime timing
```

## 1.322 渗青 · 池壁湿痕与转向回台

在精细地图 `/Game/Maps/L_JinCi_Detail` 走上北台转动绞盘，向南看鱼沼池壁。刚离水的石面颜色较深，细长的湿痕沿墙面向下延伸，旧水位附近留下断续的浅色沉积。低处的石面保留较多水膜。机关退水和苔斑分布沿用关卡美术设计。

[渗青石材](../Content/Shuihen/M_ShenqingStone.uasset)复用[鱼沼水痕](#1148-鱼沼水痕--飞梁两侧岸墙)的四次纹理采样。渗水纹沿池岸横向收窄，竖向拉长。当前水位驱动边缘和近水湿膜，旧水位固定为 125 厘米。纹理、高度和水位决定读档时的外观，不记录流逝时间。各块岸墙和远景仍共用动态材质实例，未改变几何、碰撞或倒影。新资源与原材质同在已有打包目录 `/Game/Shuihen`，资源缺失时沿用水痕石材。

[转向判断](../Source/JinCi/Chengbo.h)优先保留桥沿回中提示。如果站在安全范围内，但按最接近回台方向的键一直走会偏出安全带，目标栏会给出鼠标左转或右转提示。退水中保留进度，退水结束且横桥仍托住角色时提示离桥即收。朝向恢复后显示对应的移动键。角色的移动、视角和桥面收回条件不变。

### 渗青复测

UE 5.9 开发版用 `-JinCiOldShenqing` 对照碎沫版。以下命令检查材质节点，再以独立目录核对 20 条路线、58 组同机位画面及帧耗。仅在新材质缺失时将 `-JinCiShenqingCheck` 换为 `-JinCiShenqingApply` 创建，随后另起进程只读检查。脚本不覆盖已有材质。

```sh
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/shuihen_import.py" -JinCiShenqingCheck -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/guiting_study.sh --shenqing StonePair views
python3 -B Tools/shenqing_check.py Saved/Shenqing/StonePair views
bash Tools/guiting_study.sh --shenqing StoneTime timing
python3 -B Tools/shenqing_check.py Saved/Shenqing/StoneTime timing
```

按键复测可将第一组的两个 `views` 换为 `keys`。在原有木桥路线之外，分别向左、右横移后偏转镜头 18 度，跨过退水结束时刻，再转回并按 S 回北台。计时组关闭截图，默认异步编译。各场在操作绞盘前多停留 240 个模拟帧，分开记录启动高水位、退水和回程。等待只存在于计时回放。

## 1.314 阶澜 · 飞梁水阶与浅水折返

在精细地图从献殿走向鱼沼。高水位时停在西阶，观察石沿下的碎光和两侧压顶石的阴影。按 S 倒退入水前先转身面朝献殿，站稳后按 W 回岸。在东阶面朝 Y 正方向，按 D 横移入水，按 A 返回。转动镜头时，目标栏会换成对应的组合键。下方继续显示深水方位、距离和三秒时限。回到干地后恢复原有路线指引。

[水阶材质](../Tools/zhaojie_import.py)按视线和场景深度估计水底交点。用关卡中踏面进深 50 厘米、级高 30 厘米的尺寸确定亮面与背光面，保留融阶在池口的渐变。水下视线打到立板时，深度取样可能在两级之间跳动。让两侧的亮度平滑趋于同一个值，避免立板出现断续横纹。随水面高度移动的亮边贴住第一处露出水面的立板。波纹法线、侧墙距离与水深分别控制断续的高光、两角阴影和透光衰减。只替换飞梁两端的两块近水面，沿用四组入水波纹和蒲照的池面倒影。使用现有深度范围 200 厘米，斜视下较深的台阶仍会被倒影遮住。尺寸来自游戏场景。

[上岸方向](../Source/JinCi/Zhaojie.h)只在前往风眼的高水位阶段、键鼠角色踏在浅水阶面时生效。先试最接近岸线法向的方向，再试相邻两个方向。按直线推算到岸上时，角色中心必须留在距中轴 375 厘米以内。该提示不控制角色移动，不修改碰撞、落水救援和存档。开发参数 `-JinCiOldJielan` 同时关闭新提示与材质。缺少阶澜资产时材质回退到融阶。

### 阶澜复测

使用 UE 5.9 Mac Development、精细地图和带 NumPy、Pillow 的 Python。仓库已包含水阶材质。关闭编辑器并选取未使用的目录标签。键鼠回放覆盖西阶倒退、东阶横移以及两岸转动镜头后斜向返回。画面测试对比 32 个采样点，性能测试按旧、新、新、旧顺序关闭截图并核对相机轨迹。

```sh
bash Tools/jinci.sh build
for mode in keys views timing; do
  tag="Step01_$mode"
  bash Tools/yinpu_study.sh --jielan "$tag" "$mode" || break
  python3 -B Tools/jielan_check.py "Saved/Jielan/$tag" "$mode" || break
done
```

独立核对材质时使用 Check。仅在需要创建缺失资产时改用 Apply。脚本保留现有包，并检查折射、透光、散射和波纹参数。

```sh
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/zhaojie_import.py" \
  -JinCiJielanCheck -unattended -nullrhi -nosound -nop4 -NoShaderCompile -NoLiveCoding "-UserDir=Saved/Jielan/Inspect01"
```

## 1.313 蒲照 · 鱼沼西岸倒影与靠水提示

从献殿前阶向南走，面朝风盘按 A 向鱼沼横移。原来下方已经提示左侧深水，目标栏仍有几步显示沿岸按 W。现在[靠水判断](../Source/JinCi/Xiyin.h)在高水位、西岸两端的警戒区内根据横移速度和镜头给出离水方向。朝北时提示按 D，反向时提示按 A。停下后恢复回中指引，沿岸直行、离岸、风盘交互及涉水计时沿用原流程。按键提示不接管移动。

[西岸草丛](GardenLife.md#1312-水岸--鱼沼西岸香蒲根部与贴边折返)原来在近岸倒影图的采集范围之外。现在将运行时的叶片和苔垫共 11,700 个三角形导出，在[岸线投影](../Tools/tingzhao.py)里单独处理西岸南半段。按石面深度遮住根部，四个子样本合成一个像素。从汀照的 2048 × 1024 岸线图生成 /Game/Puzhao/T_PuzhaoShore，改变第 1430 至 1792 列、第 558 至 573 行内的 722 个像素。其他岸线保留原值。

仅有倒影时玩家在岸上背向石墙，主要能看见对岸景物。沿[香蒲叶尖与水位的交点](../Tools/qibo.py)在 Y 约为 −1424、−1658、−1857 厘米的三组草下加入局部遮光和随波变化的反光。降低水位时按每组叶尖的最低点衰减。位置取自关卡模型，未按实物测绘。倒影使用静态草叶轮廓，随水面法线与视线变化，未包含实时风动和角色镜像。

[静水与波纹](../Tools/yingbo_import.py)沿用各五张纹理，替换岸线图。两份材质须同时可用，否则回到砌波的原有组合。预载路径随实际选中的组合切换。开发参数 `-JinCiOldPuzhao` 保留 1.312 的草丛与贴边返回，关闭蒲照材质和提前退回提示。

### 蒲照复测

仓库内包含三份 UE 资产。使用 UE 5.9 Mac Development、精细地图和已安装 NumPy、Pillow 的 Python。关闭编辑器，使用新的目录标签。四条键鼠回放覆盖靠水、鼠标纠偏、贴边与乘风。画面测试核对 32 个机位，性能测试按旧、新、新、旧分段比较沿岸、登廊、临水和退水。

```sh
bash Tools/jinci.sh build
for mode in keys views timing; do
  tag="Rush01_$mode"
  bash Tools/yinpu_study.sh --puzhao "$tag" "$mode" || break
  python3 -B Tools/shuian_check.py "Saved/Puzhao/$tag" "$mode" --puzhao || break
done
```

仅需重新生成时，先按[汀照](#1248-汀照--鱼沼西岸倒影与临水波纹)准备 Saved/Tingzhao/mesh/T_TingzhaoShore.png。输出目录保留历史源文件。投影拒绝覆盖同名 PNG，导入仅创建缺失的资源。已具备资产时可直接运行 Check。

```sh
bash Tools/yinpu_study.sh --puzhao Mesh01 bake
python3 -B Tools/tingzhao.py Saved/Puzhao/Mesh01/keys/Saved/puzhao.bin --south
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
for mode in Apply Check; do
  "$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/yingbo_import.py" \
    "-JinCiPuzhao$mode" -unattended -nullrhi -nosound -nop4 -NoShaderCompile -NoLiveCoding "-UserDir=Saved/Puzhao/${mode}01"
done
```

## 1.308 汀径 · 长池内岸与两院岔路

在实机地图 `/Game/Maps/L_JinCi_Detail` 从水镜台走向献殿，留意石道两侧的长池。[庭院植被](../Source/JinCi/GardenLife.cpp)里的 `LaneRushes` 给每岸排了八簇挺水植物，岸石偏在茎叶侧面，根部落在较低的苔土。沿路留出水面空隙，从较低的机位可以看到叶片交叠和叶尖弯曲。两岸共增加 12,640 个三角形，步行区合计 2,403,312 个三角形，仍为 40 批，沿用原有碰撞。

[汀径水面](../Content/Tingjing/M_TingjingWater.uasset)沿用滩纹的九处纹理引用、五组浮叶和深度剖面。[生成脚本](../Tools/tingjing_water.py)从种植表读取两岸坐标，按水面位置和视线估算倒影，茎脚附近压暗并改变水面法线。近岸倒影没有逐叶追踪。仅东侧两池使用新材质，回退至滩纹，西池沿用蒲泽。对照开关 `-JinCiOldTingjing` 同时关闭岸草、材质切换和岔路引导。

[键鼠引导](../Source/JinCi/FirstSteps.cpp)先提示走过长池，接近院门时按镜头方向显示左右按键。进院后停步仍显示通往碑前或石案的方向。反向走出时恢复回程提示，方向状态仅在内存中。漏拓第二页时可返回水镜台北柱。直行仍通向献殿金环。

### 汀径复测

在工程根目录构建，关闭其他编辑器实例。提交的材质可以直接加载。如需只读复核，在 UE 5.9 编辑器命令行使用以下参数。仅在缺少汀径资源并需要新建时追加 `-JinCiTingjingApply`，已有资源与表格不符会报错。

```sh
bash Tools/jinci.sh build
ed="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -run=pythonscript "-script=$PWD/Tools/tingjing_water.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
for mode in keys views timing; do
    label="Test01-$mode"
    bash Tools/tingjing_study.sh "$label" "$mode" || break
    python3 -B Tools/tingjing_check.py "Saved/Tingjing/$label" "$mode" || break
done
```

每次选新目录名。检查器依赖 NumPy 与 Pillow。keys 模式用隔离目录进行五次无渲染输入回放，验证正反视角下的两条院路、缓行瓦声事件、倒水前后水量、补拓与手记。views 模式全程从山门起步，记录 15 个游玩视角和 6 个固定近景，核对路径、机位和画面后只留新版。timing 模式不切近景，按旧、新、新、旧记录四轮帧耗时和 GPU 耗时。重点检查第 1020 至 1336 帧的长池段。

## 1.305 履石 · 山门到水镜台

从山门沿中轴走到水镜台，原来的石灰岩纹理在相邻石板间连续，晴天一眼望过去接缝格外齐整。沿用[青阶](../Tools/qingjie_import.py)的四处贴图引用、庭院遮罩、碰撞及网格。每块石板已有独立的随机值，新[石道材质](../Content/Lushi/M_LushiRoad.uasset)用它为细石纹和大块矿斑分别选择起点，保留每块石板上的连续采样。减少整块冷暖跳变，增强石纹变化和缝边积灰。中轴常走区域略微磨亮，减弱表面起伏，湿润与遮蔽区减弱这种变化。磨损分布按路宽和石面估算，不记录玩家走过的位置。

[石道](../Source/JinCi/TempleWalk.cpp)仍有 10 段、1,834 块石板、73,360 个三角形。新材质包含两院小路，磨亮的通行区域只在中轴。铜嵌条、渠岸、脚印和石灯不变。开场预载与实机使用同一材质路径，加载失败回退青阶。

沿[三渠路线](../Source/JinCi/FirstSteps.cpp)经过纸偶后，走向北柱时显示台门倒字方向、按键和距离。靠近后按 E 取得第二张拓片，按 Tab 可回看手记，也可直接去献殿。纸偶位于身后时收起练习面板。转身面向纸偶可继续练习，锁定和回响期间保留原提示。回访和手柄操作不受影响。

### 履石复测

UE 5.9 Mac Development，精细地图，1400 × 850。关闭编辑器后在项目根目录运行。复测需要 NumPy 和 Pillow。材质已随项目提供，下列命令默认只回读核验。首次创建缺失的副本时才加 `-JinCiLushiApply`。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/lushi_road.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Lushi$(date +%Y%m%d%H%M%S)"
for mode in keys views timing; do
    bash Tools/lushi_study.sh "${tag}_$mode" "$mode" || break
    python3 -B Tools/lushi_check.py "Saved/Lushi/${tag}_$mode" "$mode" || break
done
```

[复测](../Tools/lushi_check.py)从山门直接开始，启动后使用模拟键盘，途中不重置位置。第 32 步开始接受输入。核对渠尺、三次出入水、12 次落脚、纸偶锁定和解除、第二次拓印和手记开关。键盘模式另跑一次跟随北柱提示的路线。画面对照覆盖 26 个时刻。计时模式依次测试 1.303、1.304、两次当前版、1.304 和 1.303 的场景开关，禁用截图。整体版本对照还包含西池和提示的变化，不宜将所有耗时差异归因于单一材质。`-JinCiOldLushi` 回到蒲泽，`-JinCiOldPuze` 同时关闭蒲泽的植被倒影和湿印预热。

## 1.304 蒲泽 · 西池水线与纸偶引导

[水镜台前两座长池](GardenLife.md#1303-蒲汀--水镜台前的西池与石灯)的西端现在有四组蒲草。原来的接触阴影仍按四个池角的椭圆估算，第二排草根像浮在水面上。新材质从[莲曲](../Tools/lianqu_water.py)复制，沿用九处纹理引用、五组荷花的位置和池岸纹理。没有加反射相机和碰撞体。

[生成脚本](../Tools/puze_water.py)使用精细地图实测的 22 组根部坐标和株高。坐标以西端为横向零点，以池心为纵向零点，单位为厘米。水面按根部距离调整散射和波纹，沿反射方向估算下部散叶和上部叶鞘的遮挡。原来的荷花倒影保留。蒲影随水面法线变化，在远处和池心渐隐。它只拟合每丛的外形，无法逐叶反映风动。修改根部布局后须重新核对 `JC_PUZE_ROOT` 的坐标和尺寸。

[前院](../Source/JinCi/TempleWalk.cpp)只给中心在 (−22600, ±1020) 的两座西池加载[蒲泽](../Content/Puze/M_PuzeWater.uasset)。加载失败时回退到原西池水面。东池继续使用滩纹。对照开关 `-JinCiOldPuze` 保留蒲汀的植被和绕灯路径。

从第三渠上岸后沿石道靠近青衣纸偶。进入 7.8 米教学范围前，右上角显示到纸偶的水平距离。按 F 锁定后，主目标提示可以再次按 F 退出，右侧试印面板保留施印与重试提示。学完后如果还没取得第二张拓片，提示寻找台门北侧柱旁的倒字。回访和手柄沿用原来的引导。

从浅渠上岸时，[湿脚印](../Source/JinCi/Shiyin.cpp)原本要在第一脚才创建半透明网格。在这台 Mac 上，用原地停留、延后起步、提前显示树冠、关闭界面和关闭湿印逐项对照后，只有关闭湿印消除了上岸长帧。单独请求管线预缓存仍能重现停顿。现在前院第一次干燥更新时先用原网格提交一次透明的鞋底区域，下一次干燥更新即隐藏。首次真实落脚复用顶点和索引，不写入虚拟脚印或存档。这会增加一部分开场工作。检查时分别记录开场时间、首次落脚与行走阶段的峰值，确认真实脚印数量、落点、水量和干燥后的可见性。

### 蒲泽复测

UE 5.9 Mac Development，精细地图，1400 × 850。先关闭编辑器。画面检查使用 NumPy 和 Pillow。材质已随项目保存，命令默认只读验证。首次生成缺失副本时加 `-JinCiPuzeApply`，不会覆盖已有资产。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/puze_water.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Puze$(date +%Y%m%d%H%M%S)"
for mode in keys views timing start hud; do
    bash Tools/yingqu_study.sh --west "${tag}_$mode" "$mode" || break
    python3 -B Tools/puze_check.py "Saved/Puze/${tag}_$mode" "$mode" || break
done
```

[路线检查](../Tools/puze_check.py)复用蒲汀的 9 路绕灯、连续键鼠和 20 个画面。在四轮计时中关闭截图，对照相同的相机和路线。`start` 对照正常走路、延后 75 帧起步与静止。`hud` 对照显示与隐藏界面。两组诊断记录第 69 帧和第 144 帧的整帧时间、GPU 时间、镜头位置和渲染线程等待。

## 1.302 洄光 · 第三渠水色与灯座绕行

从山门一路走向水镜台，第三渠的水最浑。原先从第二渠上岸时，石道中央只能看见一道暗灰色水带，走近后树影与波纹之间的反差也偏低。沿用[晋祠水系的取景依据](#1166-澄砾--山门浅渠的水下石砾)，保留游戏里的浊水和九道墨痕。

[洄光材质](../Content/Huiguang/M_HuiguangWater.uasset)从墨洄版本派生。[生成脚本](../Tools/huiguang_water.py)只更新三段代码。长波穿过石道中段，短波从岸边反向传回，远处细波随像素覆盖范围淡出。坡脚透光随水下距离和沉积物变化，浑水继续跳过清水渠底的卵石计算。细碎反光随波面倾斜和视角变化。沿用六处贴图采样、九道墨痕、石灯倒影、双脚水线和三次落脚的波源。

[运行时绑定](../Source/JinCi/TempleWalk.cpp)只替换第三渠，资产缺失时沿用墨洄。打包目录已登记，未验证打包版。旧的第一、第二渠材质与草丛不变。

### 第二渠上岸后绕灯

原先从灯外侧向石道横移时，左右两条路线都在灯座处停住。两对灯座距离各自的上岸位置不同。[位置判断](../Source/JinCi/Shequ.h)按当前路段选择对应灯座，外侧先沿石道方向避开灯座，转弯后再向中线移动。[键盘提示](../Source/JinCi/FirstSteps.cpp)按镜头方向换算，回中时保留返回第二渠的按键。玩家自行控制移动，灯座碰撞和存档结构不变。

### 洄光复测

关闭编辑器后，在 UE 5.9 Mac Development 工程根目录执行。复测需要 NumPy 和 Pillow。材质已随工程保存，默认只读核验，首次创建缺失的副本时加 `-JinCiHuiguangApply`。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/huiguang_water.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Huiguang$(date +%Y%m%d%H%M%S)"
for mode in keys views timing; do
    bash Tools/huiguang_study.sh "${tag}_$mode" "$mode" || break
    python3 -B Tools/yingqu_check.py "Saved/Huiguang/${tag}_$mode" "$mode" --third || break
done
```

[复测入口](../Tools/huiguang_study.sh)复用映渠路线。对照进程加 `-JinCiOldHuiguang` 恢复第三渠原有的水面与提示。[检查脚本](../Tools/yingqu_check.py)核对 17 个固定画面、跃过与涉水的轨迹、空拓片状态下九条模拟键盘路线，以及不截图时的四次交替计时。

新版两次从灯外侧起步，过水时离中线最多 29.04 厘米。八条侧向路线各触发一次回中提示，直行路线的 142 条记录与旧版一致。九条路线通过后都保持零拓片。第三渠与第二渠的墨痕分布、树影位置不同，第三渠近景按前景单独一缕墨丝和树影右侧的水面取样，另外核对玩家视角的墨色和脚步波纹。

### 第三渠帧耗与可见性调度

无截图复测采用旧、新、新、旧的顺序。越渠远景的 GPU 帧耗第 95 百分位从两轮旧版的 18.73 和 18.60 毫秒变为新版的 18.81 和 18.68 毫秒。前 45 帧之后仍有第 69、161、401 帧三次停顿。第 401 帧角色尚未下水，渲染线程在可见性等待项上记录了约 32 至 33 毫秒。

可用下列命令检查调度变化是否会改善整帧耗时。每次启动只在该进程设置 `r.Visibility.TaskSchedule`，使用相同的最新材质和路线。先异步，再连续两次主要由渲染线程执行，最后恢复异步做对照。脚本回读控制台取值，检查相机、动作、完整的第 45 至 476 帧和两个 60 帧窗口。

```sh
tag="Visibility$(date +%Y%m%d%H%M%S)"
bash Tools/huiguang_study.sh "$tag" visibility &&
    python3 -B Tools/yingqu_check.py "Saved/Huiguang/$tag" visibility --third
```

本机四轮对照的慢帧编号完全一致。改用渲染线程调度后，可见性等待计数变为零，同一帧的绘制指令启动延迟仍在 34.58 至 35.38 毫秒之间。第 69 帧仍约 102 至 104 毫秒。调度选项未改善实际停顿，工程保持原有配置。

## 1.301 映渠 · 第二渠的树影和石灯

沿山门石道走向第二渠，远处先看见水色和墨痕，靠近岸边才看清水下的卵石。沿用[晋祠水系与石砾的参考](#1166-澄砾--山门浅渠的水下石砾)，将第二渠处理成第一渠清水与第三渠浑水之间的过渡。三渠的清浊顺序与五道墨痕属于剧情设计。

[第二渠材质](../Content/Yingqu/M_YingquWater.uasset)从 `M_ShequWater` 派生。两组斜波错开，水下沉积色随水深过渡，树影和岸石的反光随波面变化。五道逆流墨痕保留原来的位置区间，墨丝交替向两侧分岔，边缘逐渐散开。继续使用原有六处贴图采样、靴边水线和三次落脚的波源。[关卡](../Source/JinCi/TempleWalk.cpp)只在第二渠加载新材质，缺失时回退到涉渠材质。[打包配置](../Config/DefaultGame.ini)已加入目录，尚未实测打包版。

[两岸植被](../Source/JinCi/GardenLife.cpp)保留原有的 32 处石缝草丛，改成高低相间的小群落，两边错开。嫩叶竖起，宽叶向外弯曲，枯叶偏暖。沿用原有叶脊网格和风动权重，中央石道保持畅通。三渠石缝地被合计仍为 96 个种植点、132 丛草、144 颗碎石、130176 个三角形。

### 灯座旁的回中提示

旧版从第一渠两端沿石道外缘向前，可能正好顶在石灯底座上。现在[路标](../Source/JinCi/FirstSteps.cpp)根据[角色相对灯座的位置](../Source/JinCi/Shequ.h)和镜头朝向给出键盘提示。人在灯外侧时先纵向绕开灯座，再横移回中。离中线超过 4.4 米时触发，回到 1.15 米内解除，避免斜视时反复切换按键。保留碰撞和移动控制，方向状态不写入存档。

### 第二渠复测

UE 5.9 Mac Development，关闭编辑器后在工程根目录运行。材质随工程提供，下面的命令只读核对。首次创建缺失的副本时才给[生成脚本](../Tools/quchi_water.py)加 `-JinCiYingquApply`。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/quchi_water.py" -JinCiYingqu \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Yingqu$(date +%Y%m%d%H%M%S)"
for mode in keys views timing; do
    bash Tools/yingqu_study.sh "${tag}_$mode" "$mode" || break
    python3 -B Tools/yingqu_check.py "Saved/Yingqu/${tag}_$mode" "$mode" || break
done
```

[复测脚本](../Tools/yingqu_study.sh)在精细地图上使用独立用户目录。对照组加 `-JinCiOldYingqu` 恢复第二渠原有材质、草丛和提示。[检查脚本](../Tools/yingqu_check.py)用 NumPy 和 Pillow 核对跳跃、涉水两条路线及 17 张同机位画面，计时另开四次进程并关闭截图。

九种模拟键盘起步均走到对岸。旧版左右两次直行会停在灯座前，新版两次过水时离中线最多 30.3 厘米。四种斜视的回中提示各出现一次，沿中线直行的 142 次位置和提示记录与旧版一致。

四次关闭截图的同路线测试采用旧、新、新、旧的顺序，跃过和涉水分别取 60 帧。1400 × 850 下，旧版越渠镜头的 GPU 帧耗第 95 百分位为 18.71 和 18.91 毫秒，新版为 19.85 和 19.15 毫秒。涉水近景的同一指标都在 11.53 到 11.97 毫秒间。四次近景最慢的一帧都在第 401 帧，此时角色刚到岸边，尚未入水。整帧耗时约 36 毫秒，渲染线程记录为 44 到 45 毫秒，GPU 约 11 毫秒。各线程可并行，具体等待原因有待进一步定位。数据来自固定步进的开发版，不能据此推断打包版帧率。

## 1.300 渠水 · 第一渠水色与拓印后的去路

从山门穿过门洞，第一把渠尺在石道左侧。原先从玩家视角俯看，清水里两道逆流墨痕连成很深的黑条，岸边有一条宽度几乎不变的暗带，清晰的斜波只出现在远离石道的位置。沿用[澄砾的晋祠水系取景和水下卵石依据](#1166-澄砾--山门浅渠的水下石砾)，逆流墨痕属于剧情线索。

[新材质](../Content/Quchi/M_QuchiWater.uasset)从第一渠原来的 `M_ShequFanWater` 复制而来。[生成脚本](../Tools/quchi_water.py)保留六份贴图、第一渠漂叶、三次落脚的波源和靴边水线，调整四处着色代码。

- 把斜向水波延伸到玩家走过的中段，岸边加入受回流影响的细波。远处细节按像素覆盖范围淡出。
- 保留两道墨痕各自的中心和逆流速度，让细丝随涡流摆动，尾端逐渐消散，水面反光仍可穿过较深的墨色。
- 结合沉积物、碎石颜色和水面斜率，调整水下坡脚的浅色散射、岸边阴影与细碎反光。

[关卡](../Source/JinCi/TempleWalk.cpp)只将新材质接到第一渠。第二渠和第三渠仍分别用 `M_ShequWater` 和 `M_MohuiWater`。保留原始水面、渠岸几何、碰撞和拾取范围。缺少新材质时第一渠回退到涉渠版本。[打包配置](../Config/DefaultGame.ini)已加入新目录，尚未验证打包后的运行表现。

### 过渠与折返

[路标提示](../Source/JinCi/FirstSteps.cpp)在拓下第一张水痕后，先按视角提示横移绕过尺座，留出转弯空间再进入浅渠。未拓印就涉水时，过渠反馈结束后同时显示去第二渠和回渠尺的方向，避免把折返当成必走步骤。尝试涉水但退回出发岸时，按当前视角给出重新过第一渠的按键。[读档复测](../Source/JinCi/ArchiveRoute.cpp)从隔离存档恢复后，走过第三、第二渠，在第一渠下水又退回原岸，再试一次回到山门一侧。

### 第一渠复测

在 UE 5.9 Mac Development 工程根目录关闭编辑器后执行。Python 检查使用 NumPy 和 Pillow。材质已随工程保存，命令默认只读核验。首次创建缺失的副本时加 `-JinCiQuchiApply`。不能覆盖已有资产。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/quchi_water.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Quchi$(date +%Y%m%d%H%M%S)"
for mode in keys views timing; do
    bash Tools/quchi_study.sh "${tag}_$mode" "$mode" || break
    python3 -B Tools/quchi_check.py "Saved/Quchi/${tag}_$mode" "$mode" || break
done
```

[复测脚本](../Tools/quchi_study.sh)沿用精细地图和原有涉渠路线。对照进程加 `-JinCiOldQuchi` 回到引尺阶段的水面与过渠提示。[验收](../Tools/quchi_check.py)分别比较 1400 × 850 玩家画面和缓行近景、关闭截图的帧耗，以及四种视角的模拟键鼠拓印和两个进程的存档恢复。两种渲染路线都采用固定 30 帧步进，关闭异步着色器编译。

### 第一渠实测

四种正交视角均从山门按键移动，在第一把渠尺按 E 拓印。第 155 次更新开始绕开尺座，第 165 次更新转向第一渠，第 180 次更新涉水，第 190 次更新收到上岸提示。未拓印的路线在上岸反馈结束后显示“W 去第二渠 · S 回渠尺”。读档折返走完 1660 次更新，保留两张拓片、三次教学进度和 100 点生命。

第一渠的画面在相同位置、相同相机朝向下取样，以 0 至 255 的 RGB 平均值比较。第 48 帧，近岸暗带的平均亮度由 47.8 变为 55.7。第 62 帧，两道墨痕区域的亮度第 5 百分位由 18.7 分别变为 36.3 和 34.3，与各自中位数仍相差 9.7 和 11.3。第 191 帧近景核对靴边水线、落脚环波与水下墨痕。

关闭截图，按旧、新、新、旧各走一遍，取每轮玩家视角和缓行近景各 60 帧。GPU 耗时中位数依次为 14.05、14.60、14.14、14.21 毫秒，帧时间第 95 百分位为 18.12、18.19、18.24、18.12 毫秒。本机部分帧超过 16.67 毫秒，尚未稳定达到每秒 60 帧。

## 1.293 阶荫 · 院门铺地与金环指引

在精细地图中从南北院穿过灯笼下方，沿石道走回中轴。在东池石灯后向两侧看，检查砾石与石板交接的阴影、湿痕和石缝。沿用[晋祠水系与院落的取景依据](Detail.md#实景依据与关卡取舍)，土丘的数量和位置取自关卡内的种植带。

[石露](#1272-石露--侧道石面与池边反光)沿用了苔根的遮罩。院门石丛和后来的根床并未写进这张遮罩。[地坪脚本](../Tools/qingjie_mask.py)按 [GateIslands](../Source/JinCi/GardenLife.cpp) 的四组种子、朝向和跨度计算 20 个土丘的中心与大小。石肩下的接触阴影向外渐淡，湿痕比阴影向外延伸得更远。两种痕迹分别写入 R、G 通道，保留 B 通道原有的屋檐和树冠遮蔽。2048 × 2048 遮罩中有 7,936 个像素变化。新增痕迹离回程测试线至少 3.66 米。

[材质脚本](../Tools/jieyin_import.py)复制石露，只替换地面遮罩。保留三张石材纹理、材质节点、90 × 52 厘米的石板尺度和原有碰撞。运行时沿用四个纹理采样和六处铺地实例。新材质缺失时回退到石露。开发版加 `-JinCiOldJieyin` 可同时回看上一版铺地和回程提示。

### 梁廊落雨机位的右侧彩绘

1400 × 850 的落雨验收机位中，巡逻羽人会经过旧的右侧采样框。羽翼颜色与梁廊相近，动画相位能让旧检查在相同彩绘下得到不同结果。按两次同机位画面定位到最右侧阴影中的固定栏板，在 X 1210–1394 分别检查 Y 450–509 和 530–649 两条青色纹带。每条都有独立的最低像素数，合计仍需至少 1,500 个像素。用暗部的青色差排除灰色占位材质，左侧和进场机位的条件保持不变。

[回归脚本](../Prep/UE59/test_shilu.py)验证暗部纹带可见、巡逻区域全灰时通过。分别将上、下纹带改成灰色，在旧翼部区域填入青色，每种情况都应失败。

### 阶荫复测

UE 5.9 Mac Development，精细地图，1280 × 800。关闭编辑器后在工程根目录执行。工程包含[地坪材质](../Content/Jieyin/M_JieyinCourt.uasset)和[遮罩](../Content/Jieyin/T_JieyinGround.uasset)。下列导入命令默认只回读资源，需要首次创建缺失的资源时才加 `-JinCiJieyinApply`。画面检查使用 NumPy 和 Pillow。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
bash Tools/jinci.sh build
python3 -B Tools/qingjie_mask.py --jieyin
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/jieyin_import.py" \
  -unattended -nullrhi -nosound -stdout -FullStdOutLogOutput -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
tag="Ground$(date +%Y%m%d%H%M%S)"
for mode in keys bank views timing; do
    bash Tools/quanan_study.sh --jieyin "${tag}_$mode" "$mode" || break
    python3 -B Tools/chijiao_check.py "Saved/Jieyin/${tag}_$mode" "$mode" || break
done
```

`keys` 核对两岸和两院的操作、六处地坪绑定及 20 个土丘的实机坐标。`bank` 复拍两岸各 30 对画面。`views` 从两院回到中轴，每侧 44 对画面，包含转向金环的连续取样。`timing` 关闭截图后按旧、新、新、旧顺序采样，每次 570 帧。

### 阶荫实测

从石灯回看第 71 帧，取纵坐标 150–652 内 RGB 均值下降超过 10 的像素。北岸有 35,204 个，均值从 109.36 降至 90.07。南岸有 25,533 个，从 77.46 降至 62.57。两院出门第 176、188 帧，两侧都能看到铺地阴影，角色区域未见遮挡。一次北池复拍的远处倒影变化超限，按原路线和原阈值完整复拍后通过，波动原因待查。

以下为同机位帧耗时中位数与第 95 百分位，单位为毫秒。新版穿门的中位数约 20.2 毫秒。两次新版在表中三个区段都没有超过 33.33 毫秒的帧。旧版第四次回放去金环时有一帧达到 179.22 毫秒，同帧 GPU 用时 16.14 毫秒。仅凭这组数据无法判断偶发停顿是否与材质有关。

#### 阶荫计时第 1 组

|路段|旧 1|新 2|新 3|旧 4|
|---|---:|---:|---:|---:|
|穿门 16–199|20.02 / 22.97|20.20 / 23.45|20.23 / 22.40|19.83 / 21.92|
|回中轴 205–294|18.54 / 20.89|18.58 / 20.57|18.47 / 20.38|18.96 / 21.85|
|去金环 340–464|17.00 / 19.98|16.83 / 18.53|16.70 / 18.77|17.51 / 22.42|

### 梁廊截图核对

室内场景可能在着色或网格准备完成之前就截到灰色占位材质，PNG 文件仍然完整。使用 Pillow 检查精细地图 1400 × 850 的入场和落雨机位，逐侧核对青绿色彩绘。它只适用于这两个固定机位。重拍时可启用工程已有的同步编译选项，日常试玩仍用默认设置。

```sh
JINCI_BATCH_GARDEN=1 bash Tools/jinci.sh proof
python3 -B Tools/check_playtest.py --scene --paint
```

## 1.291 滩纹 · 东池水线与沿岸通行

在精细关卡里从水镜台沿中轴走至长池东端，面向水面横移。看香蒲脚下的反光、两丛草之间透出的卵石和远处倒映的屋檐。沿用[晋祠水系与庭廊的取景依据](Detail.md#实景依据与关卡取舍)，草丛位置和石灯旁的可走区域按游戏路线布置。

[滩纹脚本](../Tools/tanwen_water.py)从[池边种植](../Source/JinCi/GardenLife.cpp)的 `PondEnd` 读取八组草根坐标。北池以 1110 厘米为局部纵向原点，南池先镜像种植点再反向布置，所以两池能共用同一组局部坐标。以压顶石内侧为起点，按草高估算每处根脚的遮光范围，降低草间高光。借用睡莲波纹已有的水面坐标导数，使细波沿根脚边缘弯曲。远处逐渐淡出这层细波。草间开口仍能看见水底，水位和碰撞保持原样。

[新材质](../Content/Tanwen/M_TanwenWater.uasset)复制涵岸，修改四个自定义节点，复用九个纹理引用、五组睡莲参数和岸线剖面。[前院](../Source/JinCi/TempleWalk.cpp)只为两座东池加载它，缺失时仍可用涵岸。两座西池继续使用莲曲。开发版加 `-JinCiOldTanwen` 可同时回看涵岸水面和原路线提示。

UE 5.9 Mac Development，1280×800。沿池横移第 26 帧，北岸和南岸近岸窗口的 RGB 均值分别从 79.22、82.73 降到 78.50、81.69。该窗口包含水面、卵石与植被。第 48–50 帧停步时，两次帧间平均绝对差都落在 0.64–0.73 范围，池心远景的反光变化很小。南岸在强反光方向仍能看到一块与草丛分离的石头。

四次回程各录制 570 帧。旧版穿门段帧时间第 95 百分位为 17.57、17.33 毫秒，新版为 17.40、17.93 毫秒。新版回中轴为 16.11、16.20 毫秒，去金环为 14.83、14.65 毫秒。三个采样区段都未测到超过 33.33 毫秒的帧。数据来自南院回程，不涵盖贴近水面横移的开销，也未验证打包版和全程稳定 60 帧。

### 滩纹复测

从工程根目录执行，先关闭编辑器。材质包已包含在工程内，下面的命令只读核对节点、参数、贴图和种植点。首次生成缺失的材质包时才加 `-JinCiTanwenApply`。材质回读无法检出平台着色器的编译错误，必须继续在图形模式中核对。检查脚本使用 NumPy 和 Pillow。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
bash Tools/jinci.sh build
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/tanwen_water.py" \
  -unattended -nullrhi -nosound -stdout -FullStdOutLogOutput -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
tag="Shore$(date +%Y%m%d%H%M%S)"
for mode in keys bank views timing; do
    bash Tools/quanan_study.sh --tanwen "${tag}_$mode" "$mode" || break
    python3 -B Tools/chijiao_check.py "Saved/Tanwen/${tag}_$mode" "$mode" || break
done
```

`keys` 校验键盘输入、位置、提示和进入献殿的条件。`bank` 先单独复查灯座侧面通行，再从两岸池端连续走过灯后、石道和金环。每岸 26 对画面，其中 9 对沿岸横移。北岸停在金环，南岸按 E 进殿。`views` 从两院回到中轴，每条路线 39 对画面。`timing` 关闭截图，按旧、新、新、旧的次序测量穿门、回中轴和走向金环的帧时间。

## 1.276 墨洄 · 第三渠逆流与折返

精细关卡中，从水镜台沿中轴返回山门，在第三渠下坡前低头看水。三道渠的墨痕由两道增至五道、九道，供玩家辨认水流异常。浅渠外观沿用[涉渠的水系参考](#1204-涉渠--山门三道浅渠)，逆流、间距和浓淡为游戏设定。

[材质脚本](../Tools/mohui_ink.py)从涉渠水面复制出 [M_MohuiWater](../Content/Mohui/M_MohuiWater.uasset)。每段 135 厘米保留一道墨痕，取原有旋流和种子改变转折、粗细与拖尾。沿用每秒 16 厘米的逆向相位，远处淡出细丝，减轻墨迹对反光的遮蔽。保留三次落脚的波源、两靴水线和原贴图。[前院](../Source/JinCi/TempleWalk.cpp)仅第三渠替换材质，缺失时回退到涉渠。无新增几何、碰撞与反射相机。

开发版用 `-JinCiOldMohui` 一起回看原墨痕和折返提示。两组使用同一份[工程输入配置](../Config/DefaultInput.ini)，只解除 F5 和 F9 的两个调试绑定。保留引擎文件和其他调试键。

UE 5.9 Mac Development 实机，1280×800。停在原岸时取 15 帧，水面中段窗口的灰度第 5 百分位从 32.67 提高到 46.33，六处可见墨痕与周围水色仍有 8.67 至 15 级的明暗差。九道墨痕的参数通过实机绑定核对，画面只检查视野中未被人物、树影与高光遮挡的部分。转向后右上角由 W 换为 D，转回后恢复 W。

关闭截图，按旧、新、新、旧复走同一路线，GPU 中位数为 13.74、13.79、13.92、14.10 毫秒，帧时间第 95 百分位为 20.46、20.34、20.43、20.66 毫秒。单看再次下水至上岸，第 95 百分位为 12.59、12.42、12.39、12.29 毫秒。整体差异落在本次测量波动内，全程未稳定每秒 60 帧，未验证打包版。

### 墨洄复测

在工程根目录关闭编辑器后执行。工程已含材质包，下面的命令默认只读核验节点及贴图，首次生成缺失副本时加 `-JinCiMohuiApply`。检查脚本需要 NumPy 与 Pillow。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/mohui_ink.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Ink$(date +%Y%m%d%H%M%S)"
for mode in archive canal timing; do
    bash Tools/quanan_study.sh --mohui "${tag}_$mode" "$mode" || break
    python3 -B Tools/mohui_check.py "Saved/Mohui/${tag}_$mode" "$mode" || break
done
```

`archive` 用独立旅程写档并重启读取，两组均复查纸偶重锁、键鼠存读档、折返与过渠。核对三份隔离存档的内容、校验和与存档顺序。`canal` 加拍手动保存前后及返程关键帧。第 622–636 帧在原岸停步观察墨迹，第 666–705 帧再次入水并上岸。`timing` 关闭截图，按旧、新、新、旧采样。比较 790 帧走位和相机位置，统计其中第 10–777 帧。

## 1.275 石罅 · 东池压顶石与第三渠

沿用[庭院与水系的取景依据](Detail.md#实景依据与关卡取舍)。东长池的压顶石为游戏动线设计。从献殿向西走，在两岸分别绕过石灯、转身看水。原来的水线和石缝已有对应关系，石块上方的圆角和磨损却较一致。

[前院](../Source/JinCi/TempleWalk.cpp)沿用溪砾原有的四圈顶点与每块石头的种子，按四角崩口大小分别调整上肩退让、斜面法线和顶面高差。[截面](../Source/JinCi/Shixia.h)保留水下基脚、外壁平面及砌缝节距，涵岸的石沿倒影仍能对应。每池 100 块，3,300 顶点、5,600 三角形。九池共 714 块、39,984 三角形。原支撑、阴影代理和通路不变。压顶石仍无碰撞。

[石材脚本](../Tools/shixia_bank.py)从溪砾复制出 [M_ShixiaBank](../Content/Shixia/M_ShixiaBank.uasset)，复用三次石灰岩纹理采样。石面凹坑、石缝距离和单块种子控制湿暗范围、苔斑与粗糙度。仅两座东池换材质，缺少涵岸水面或石罅材质时保留原压顶石。其余长池、浅渠和鱼沼未换材质。开发版用 `-JinCiOldShixia` 同时回看原石沿和原浅渠提示。

UE 5.9 Mac Development，1280×800。每侧 640 帧，逐帧核对走位和镜头。第 342–362 帧，近处石沿窗口中灰度变化超过 8 级的像素占比北岸 14.64%、南岸 21.92%，池心窗口两侧均不足 0.01%。砌缝处有深浅不一的苔迹，顶面仍留干石，直线砌筑的轮廓保留。关掉截图，按旧、新、新、旧顺序测第 35–604 帧，GPU 中位数为 15.33、15.33、15.32、15.31 毫秒，帧时间第 95 百分位为 17.46、17.48、17.60、17.50 毫秒。没有稳定每秒 60 帧，未验证打包版。

### 石罅复测

在工程根目录关闭编辑器后执行。工程已含材质包，下面的命令默认只读核验节点及贴图，首次生成缺失副本时加 `-JinCiShixiaApply`。检查脚本需要 NumPy 与 Pillow。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/shixia_bank.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Rim$(date +%Y%m%d%H%M%S)"
for mode in keys views timing archive canal; do
    bash Tools/quanan_study.sh --shixia "${tag}_$mode" "$mode" || break
    python3 -B Tools/shixia_check.py "Saved/Shixia/${tag}_$mode" "$mode" || break
done
```

`archive` 和 `canal` 都用随机测试旅程和独立用户目录，后者另存读档后的实机关键帧。先复查 F5、F8、F9 和纸偶重锁，再从水镜台后退、小幅侧移、转身，按 W 趟过第三渠。核对手动档、上一份自动档和山门自动档，确认进入第二渠引导。

## 1.274 涵岸 · 东池浅滩与返程存档

沿用[晋祠水系与庭廊的取景依据](Detail.md#实景依据与关卡取舍)。中轴的长池位置与水底起伏由游戏设计决定。沿献殿至水镜台的石道，平视时右池水面偏灰，俯视时两岸的浅滩像等宽窄带。核对实机后确认东、西四池共用莲曲，教学池另有材质。

[涵岸材质](../Tools/hanan_water.py)复制莲曲图，用沿岸坐标、矿物纹理与池底起伏调节浅水范围和折射深度。石沿下方按两边可见度的较小值估算遮蔽，按像素覆盖范围软化边界。掠射方向减少天空暖色和过强的反光，保留波面斜率对远景倒影的影响。沿用九个纹理引用、睡莲变换、枝叶与建筑反射，未加反射相机或碰撞体。

[前院](../Source/JinCi/TempleWalk.cpp)只给 X 为 −12650 厘米的南北两座东池绑定 `M_HananWater`。西池保留莲曲，鱼沼、量水池和水镜台教学池不变。缺少新材质时东池回退到莲曲。开发版 `-JinCiOldHanan` 可对照旧水面及旧写档方式，已写的第 6 版返程记录仍按新规则读回。

UE 5.9 Mac Development，1280×800。两岸分别沿同一路线走 640 帧。第 342–362 帧俯看，北岸和南岸近处砾石窗口平均灰度分别从 96.41、90.27 升至 101.73、94.13，对岸水线从 46.11、43.15 降至 44.48、41.94。近岸最贴石处也略亮，仍比砾石带暗。池心窗口标准差从 15.01、22.06 增至 15.55、23.44。水面窗口相邻帧平均绝对差从 0.542、0.643 到 0.567、0.681。画面中树影边缘随波变化略多。窗口包含反射和水底，读数不代表实际水深。

同一路线关闭截图，旧版与新版按旧、新、新、旧顺序计时。第 35–604 帧 GPU 中位数依次为 15.36、15.30、15.31、15.35 毫秒。帧时间第 95 百分位依次为 17.52、17.59、17.54、17.46 毫秒。新版俯视段第 95 百分位为 16.83、16.42 毫秒，略高于旧版的 16.23、16.35 毫秒。未验证打包版或稳定每秒 60 帧。

### 涵岸复测

[材质包](../Content/Hanan/M_HananWater.uasset)随工程提供。使用 UE 5.9 的 PythonScript 命令读取材质。首次在缺少副本的工作树中创建时才加 `-JinCiHananApply`，已有资产只读核对。测试时退出编辑器，在工程根目录使用带 NumPy 与 Pillow 的 Python。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/hanan_water.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
tag="Shelf$(date +%Y%m%d%H%M%S)"
for mode in keys views timing archive; do
    bash Tools/quanan_study.sh --hanan "${tag}_$mode" "$mode" || break
    python3 -B Tools/hanan_check.py "Saved/Hanan/${tag}_$mode" "$mode" || break
done
```

`archive` 使用随机测试旅程和两套独立用户目录。新旧各自启动写入与读取进程，设置回访站位和拓印，再通过键鼠事件验证施印、漏接、F 解除、F5 保存、F8 读取、重锁和 F9 切回自动档。手动档一页，自动档两页。核对站位、学习进度和第三渠目标，详见[关卡与谜题](../Design/02-关卡与谜题.md)。

## 1.272 石露 · 侧道石面与池边反光

沿用[青阶的石板尺度](#159-青阶--山门至南北两院)和[晋祠水系的取景依据](Detail.md#实景依据与关卡取舍)。从献殿回到水镜台，石灯附近的侧道和长池连成一条亮带。石露让侧面铺地的高光散开，水面仍保留原来的反光，树根下的湿痕和暗缝以苔根的遮罩定位。

[生成脚本](../Tools/shilu_court.py)从苔根的庭院材质复制出 [M_ShiluCourt](../Content/Shilu/M_ShiluCourt.uasset)。改变石板交界处的错动与破边，按原有矿物纹理变化缝宽。把湿处最低粗糙度从 0.31 提高至 0.48，增强细小凹凸。保留同一张树根遮罩和三处石灰岩纹理采样。共用一个材质的六块地坪一并更新，七列中轴石道的 1,834 块石板、池水、灯光和支撑体沿用原版。

[前院](../Source/JinCi/TempleWalk.cpp)优先使用新材质，资源缺失则回到苔根。开发版用 `-JinCiOldShilu` 同时复原原版铺石和纸偶练习。项目已包含资源。下面的命令只核验现有资源，需要在缺少副本的工作树中创建时才加 `-JinCiShiluApply`。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/shilu_court.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

### 石露复测

沿用 UE 5.9 Mac Development 和安装 NumPy、Pillow 的 Python。两岸各跑 640 帧，留下移动中的连续 19 帧及岔路、池边和回望等机位。另一路取卷、施印并走到第三渠，保留按键和动作前后的关键帧。计时组关闭截图。

```sh
bash Tools/jinci.sh build
tag="Stone$(date +%Y%m%d%H%M%S)"
for mode in keys views timing rubbing; do
  bash Tools/quanan_study.sh --shilu "${tag}_$mode" "$mode" || break
  python3 -B Tools/shilu_check.py "Saved/Shilu/${tag}_$mode" "$mode" || break
done
```

在 1280 × 800 下统计截图的 RGB 通道均值，亮度范围 0–255。第 84–102 帧右侧铺地的亮度 P95 从 206 降至 200。第 175 帧石灯左侧区域（x 910–1089，y 416–509）高于 220 的像素占比从 5.02% 降至 0.07%。第 350 帧北池中段的均值从 73.390 变为 73.396，南池两版都是 87.577。这些数值仅描述所选区域。

北岸每轮取 700 帧，对齐行走轨迹，以下为总帧时 P95，单位为毫秒。

| 路段 | 汀麓一 | 石露一 | 石露二 | 汀麓二 |
| --- | ---: | ---: | ---: | ---: |
| 献殿岔路 40–163 帧 | 18.64 | 18.55 | 18.65 | 18.56 |
| 靠近池岸 305–361 帧 | 16.56 | 16.62 | 16.70 | 16.44 |
| 池边转身 362–416 帧 | 16.32 | 16.01 | 16.56 | 16.04 |
| 石道行走 35–604 帧 | 17.74 | 17.66 | 17.67 | 17.73 |

石道行走开销相近，池岸两次略高，岔路的 P95 仍超过每秒 60 帧所需的 16.67 毫秒。

## 1.270 莲曲 · 长池睡莲与拓印

沿用[晋祠水系取景依据](Detail.md#实景依据与关卡取舍)。中轴长池和睡莲布置是游戏里的取舍。原来每座长池五丛花沿长边等距排开，转身面对池岸时很容易看出重复。这一版在四座长池分别留下不同大小的空水面，让树影和台门倒影从花丛之间露出来。

[花位表](../Source/JinCi/Lianqu.h)以每座池中心为原点，记录花心、大小和朝向。[前院](../Source/JinCi/TempleWalk.cpp)用同一个变换摆放 `SM_QuantingLily` 并给水材质写入花心和带缩放的局部轴。[莲曲水材质](../Tools/lianqu_water.py)在池纹副本中替换原先按等距推算花位的节点，保留九个纹理引用、岸石、叶缘波纹、接触遮蔽及花苞倒影。按相邻两丛花心的横坐标中点分区。最小间隔 230 厘米，两侧各留出超过 108 厘米的局部倒影范围。保留原有 45 个实例和无碰撞设置，另五池的 25 丛花仍用原位置。未增加盛放数量或逐帧蓝图操作。

### 莲曲复测

在项目根目录执行。先运行 `bash Tools/jinci.sh build`。独立材质已入库，下面的 UE 命令默认只读，首次创建时添加 `-JinCiLianquApply`。以池纹资产为来源，运行时新材质缺失则一并退回旧花位和水面。开发版传入 `-JinCiOldLianqu` 可回看 1.269。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/lianqu_water.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

复用 NumPy 和 Pillow。东西两段各在第 330、350、365 帧比较原水面与新花位。拓印回放在第 900 帧看路中分支，第 946 帧看交互，第 960、993 帧按 E，第 1055 帧确认第三渠距离。

```sh
tag="Lily$(date +%Y%m%d%H%M%S)"
for mode in keys views timing junction rubbing; do
  bash Tools/quanan_study.sh --lianqu "${tag}_$mode" "$mode" || break
  python3 -B Tools/lianqu_check.py "Saved/Lianqu/${tag}_$mode" "$mode" || break
done
```

### 花位与帧时

在 UE 5.9 Mac Development，1280 × 800 下，两条石道各用 640 帧核对角色、镜头、目标和花位。第 350 帧，西段中间的一丛睡莲靠近镜头，另两丛缩小并分开，东段两丛花之间露出树影。与上版相比，西段有 7,858 个像素、东段有 4,623 个像素至少一个 RGB 通道变化超过 16。该数值只用于复核变更范围。

关闭截图后，每段各跑四轮，每轮采集 700 帧。表内是总帧时 P95，单位为毫秒。

| 路段 | 疏光一 | 莲曲一 | 莲曲二 | 疏光二 |
| --- | ---: | ---: | ---: | ---: |
| 西段池岸 305–361 帧 | 13.41 | 13.32 | 13.31 | 13.37 |
| 西段转身 362–416 帧 | 19.43 | 18.78 | 18.96 | 18.88 |
| 西段行走 35–604 帧 | 14.59 | 14.49 | 14.33 | 14.51 |
| 献殿岔路 40–163 帧 | 18.28 | 18.15 | 18.21 | 18.40 |
| 东段池岸 305–361 帧 | 16.20 | 16.13 | 16.12 | 16.07 |
| 东段行走 35–604 帧 | 17.49 | 17.30 | 17.48 | 17.31 |

两条石道整体帧时接近原版，西段转身和献殿岔路仍会超出 16.67 毫秒。不能把小幅波动归因于替换花位。

## 1.267 池纹 · 中轴长池与回程

沿用[晋祠水系和庭廊的取景依据](Detail.md#实景依据与关卡取舍)。回访中轴的两对长池属于游戏动线。从献殿面向水镜台时，右侧池水的亮斑连成一片，远处分不清树梢与廊檐的倒影。走到池沿再回路中，原来的回访目标也会消失。

[池纹](../Tools/chiwen_water.py)从 `M_QiuyingWater` 复制独立材质，保留原来的九个纹理引用、水底折射、荷叶接触、草丛和廊檐倒影。水面增加两个方向的短波，按像素在各自传播方向上覆盖的长度削弱远处细纹。波形在荷叶和植被附近减弱，岸边叠加向池心衰减的回波。迎光面根据坡度和距离调整粗糙度。

[前院](../Source/JinCi/TempleWalk.cpp)只在水镜台东侧两池（4410 × 845 厘米）和西侧两池（2780 × 610 厘米）绑定新材质。四处各自写入中心、半尺寸和原岸线纹理。三座量水池、听音池、南院另一座池与台前教学池沿用原材质。没有新增反射相机、碰撞或触发体。新材质缺失时回退至原长池材质。

### 池纹复测

在工程根目录运行。默认只检查已有材质。首次生成添加 `-JinCiChiwenApply`，更新现有副本时备份后同时添加 `-JinCiChiwenApply -JinCiChiwenRebuild`。开发版运行时用 `-JinCiOldChiwen` 对照 1.266。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/chiwen_water.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

编译后使用 NumPy 和 Pillow 校验。键鼠回放覆盖两段石道和南北两侧池岸。画面分别对照两段石道朝北看池的路线。第 210 帧看斜光，第 260 帧开始向池岸移动，第 350 帧转向池面俯看，第 420 帧回到石道，第 470 帧继续走。计时单独从献殿回访，依次运行旧、新、新、旧四轮。

```sh
tag="Bank$(date +%Y%m%d%H%M%S)"
for mode in keys views timing; do
  bash Tools/quanan_study.sh --chiwen "${tag}_$mode" "$mode" || break
  python3 -B Tools/chiwen_check.py "Saved/Chiwen/${tag}_$mode" "$mode" || break
done
```

### 实机结果

UE 5.9 Mac Development，1280 × 800。东段第 180–255 帧取右侧迎光水面（横坐标 1065–1144，纵坐标 412–441）。每帧先把每个像素的 RGB 取平均，再统计区域均值与超过 230 的像素数。76 帧的区域均值中位数由 218.90 降至 211.78，2400 个像素中超过 230 的数量中位数由 156 降至 0。相邻行平均绝对差由 1.82 降至 1.65，细波对比也略有减弱。

第 342–362 帧的近岸碎石区域（横坐标 650–859，纵坐标 374–413）均值中位数由 104.84 降至 88.95，相邻列平均绝对差由 1.88 降至 1.85。岸边变暗，后续调整树荫时需留意水下石块的可辨度。以上数字只描述东段这两个取样区。

东段关闭截图后，每轮采集 700 帧，对齐 640 帧行走轨迹。下表为总帧时，单位为毫秒。

| 路段与指标 | 旧版一 | 池纹一 | 池纹二 | 旧版二 |
| --- | ---: | ---: | ---: | ---: |
| 迎光水面 164–269 帧中位数 | 15.67 | 15.70 | 15.73 | 15.71 |
| 迎光水面 P95 | 16.48 | 16.55 | 16.43 | 16.42 |
| 俯看近岸 321–379 帧 P95 | 15.72 | 16.00 | 16.00 | 15.78 |
| 行走 35–604 帧中位数 | 15.52 | 15.57 | 15.59 | 15.54 |
| 行走 P95 | 17.66 | 17.77 | 17.90 | 17.59 |

近岸与整段帧时略有增加。两次新版在岔路口的 P95 为 18.40 和 18.59 毫秒，仍未达到稳定 60 帧。西段只验证画面和路线。

## 1.266 潋光 · 水镜台逆光与拓印回波

沿[晋祠的建筑与水系参考](Detail.md#实景依据与关卡取舍)继续调整水镜台前的教学池。石板浅底、纸偶和卷轴是关卡设计。视角从献殿转向山门，走到北侧柱旁，旧版纸偶右侧常有一片连续的亮斑。在这个机位检查水面、纸偶轮廓与卷轴指引，随后走过浅池到第三渠前。

[水面材质](../Tools/lianguang_water.py)复用[穗影](#1158-穗影--水镜台池沿草丛的倒影)的六张贴图、浅底折射、风动草影与纸偶正反面。两组较短的斜波随风浪偏转，根据每个像素在波传播方向上覆盖的实际长度逐渐减弱。用两组较长的波形和已有法线贴图打散等距条纹。表面坡度和像素覆盖调节粗糙度，将直接光的材质镜面参数由 0.047 调成 0.028。只在台前 796 × 1008 厘米的池面生效，未调整场景曝光、其他池水和鱼沼。

[首次取得倒字](../Source/JinCi/FirstSteps.cpp)时，[前院](../Source/JinCi/TempleWalk.cpp)将卷轴落点限制在池沿内侧 12 厘米处。波源相对池心位于 (345, 492) 厘米，波峰每秒传播 188 厘米，1.35 秒后停用。独立的 `PrintWave` 参数保留两道脚步波和教学回响。返程引导按玩家朝向换算键位。到石道上后显示与第三渠中心的纵向距离，越过 X = −23600 厘米时恢复原浅渠提示。回身向东走可以退出返程引导。

### 潋光复测

在根目录运行。仅读取已有材质时直接执行下方命令。缺少新材质时另加 `-JinCiLianguangApply`，复用既有穗影贴图。如要用脚本重建已有潋光材质，备份后同时指定 `-JinCiLianguangApply -JinCiLianguangRebuild`。开发版用 `-JinCiOldLianguang` 回看 1.265。找不到新材质时仍可载入穗影。

```sh
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
"$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
  -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -run=pythonscript -script="$PWD/Tools/lianguang_water.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
```

先编译 UE 工程。复测沿用 NumPy 和 Pillow，每次使用新目录。键鼠回放包括取卷、再看与略过。截图分别录制旧版、新版和只关拓印波的新版，验证回波能单独在画面中观察到。计时关闭截图，按旧、新、新、旧四次启动。角色从水镜台东侧的中轴起步，沿用献殿返回前院的状态。第 150 帧按 A，第 200 和 248 帧各按一次 E，第 268 帧按 D，第 320 帧按 W 穿过台前浅池。

```sh
tag="Ripple$(date +%Y%m%d%H%M%S)"
for mode in keys views timing; do
  bash Tools/quanan_study.sh --lianguang "${tag}_$mode" "$mode" || break
  python3 -B Tools/lianguang_check.py "Saved/Lianguang/${tag}_$mode" "$mode" || break
done
```

UE 5.9 Mac Development，1280 × 800。第 188 至 256 帧选取 12 个相同机位的时刻，在纸偶右侧的池面区域（X 为 935 至 1199，Y 为 520 至 679）统计 RGB 均值超过 230 的像素。中位数由 10829 降至 1596.5，亮斑仍能随波面移动。该统计只代表此机位。额外对照中只关闭拓印波，第 210 帧卷轴附近有 4000 个像素的最大通道差超过 8，第 243 帧及第二次查看后的第 256 帧均为 0。

四轮关闭截图并对齐相机、角色与操作，核验每轮 660 帧中的 600 帧。浅池段（第 120 至 369 帧）帧耗中位数依次为 14.18、14.21、14.20、14.19 毫秒，第 95 百分位为 15.05、15.09、14.94、14.88 毫秒。全段行走（第 35 至 545 帧）的中位数为 13.96、14.02、13.99、14.01 毫秒。以上为本机开发版的短路线数据。

## 1.257 砌波 · 西岸回波与南段引路

沿[晋祠鱼沼的石岸和庭廊](Detail.md#实景依据与关卡取舍)观察，近岸的石缝和草叶、稍远的树影、对岸朱柱应能同时辨认。上一轮西风眼的玩家视角里，石岸与开阔水面之间有一片变化很小的暗绿。原有板石回波在近岸两米左右减弱，池中风浪在离岸约三米处已经淡出。

[砌波](../Tools/qibo.py)沿用石缝位置、风浪法线、荷叶遮挡和庭廊倒影。入射波和回波方向、间距不同。靠近石岸时压暗水线，避开草叶后再加入偏暖的浅水色和随法线变化的碎光。范围仅在西岸两段，向桥口、转角、池心和低水位淡出。用离岸距离和水位近似深浅，保留原先的岸线烘焙。没有新增反射相机或角色镜像。

静水和波纹两份材质各复用原五张纹理。沿用 `/Game/Tingzhao` 的烘焙配置，新增 `Qibo` 子目录。只有两份材质都能加载才会启用，否则整对回到汀照。实际游玩沿用常驻波纹材质，水阶仍使用原本的独立材质。开发参数 `-JinCiOldQibo` 可对照上一版。

**南侧回盘**　首次实测从西岸南侧向北看，按 A 靠水，右上角和深水提示都指向左侧。[西岸引路](../Source/JinCi/Xiyin.h)现在先提示离开水边。回到安全石道后，按当前镜头方向检查直行能否进入风眼范围。深水提示随视角转动，向水边走仍然显示，沿石道远离水面则收起。南北两段共用临水波纹的触发和复位距离，沿岸坐标保持角色当前的正负号。

### 砌波复测

沿用 UE 5.9 Mac Development 和已安装 NumPy、Pillow 的 Python。仓库包含材质。以下命令回读现有资源，缺少材质时先将 `-JinCiQiboCheck` 换成 `-JinCiQiboApply` 生成，再重新回读。每次复测用新的标签。

```sh
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/yingbo_import.py" \
  -JinCiQiboCheck -unattended -nullrhi -nosound -nop4 -NoShaderCompile -NoLiveCoding -UserDir=Saved/Qibo/Read01
for mode in keys views timing; do
  bash Tools/yinpu_study.sh --qibo "West01_$mode" "$mode" || break
  python3 -B Tools/qibo_check.py "Saved/Qibo/West01_$mode" "$mode" || break
done
```

两版各 630 帧。南段横移的波心原先偏离玩家 258.58 厘米，现在波心与玩家的沿岸坐标均为 −1850 厘米。北段复走时为 1850 厘米。两次乘风分别在第 217、628 帧着地。第 300 至 389 帧为独立观察镜头，退水加速，水位从 125 降到 −830 厘米。第 352 和 385 帧用 RGB 单通道差值大于 8 检查，未发现残留水纹。

本机 1280 × 800 关闭截图，四轮依次运行旧、新、新、旧版。石道步行中位帧耗为 12.99、13.64、13.58、13.67 毫秒，临水近景 GPU 中位耗时为 11.57、12.51、12.52、12.33 毫秒。新版近景增加了着色开销。未测其他平台和发行包。

## 1.254 留痕 · 莲纹湿铜与返回区

在精细地图 `/Game/Maps/L_JinCi_Detail` 里，从献殿一侧走向圣母殿。原有[晋祠实景资料](Detail.md#实景依据与关卡取舍)用于核对水系和桥身环境。铜莲、机关退水和返回点属于关卡设计。

[铜莲材质脚本](../Tools/guilian_import.py)沿用归莲的三次纹理采样、铜绿和锤纹。水位降低时，凸起的铜筋和莲子先显出较干的表面，凹处保留深色湿斑。以花瓣上距中心 240 厘米处的磨亮铜痕提示返回区边界。保留原来的停步确认亮纹。湿痕由高度、粗糙度纹理和当前水位推算，重复读档时能重现，不模拟逐滴流动。

[飞梁](../Source/JinCi/Fengsui.cpp)的 Metal 槽与浮雕共用[新材质](../Content/Jilu/M_LiuhenBronze.uasset)的一个动态实例。水位沿用[桥面石材](#1253-积露--飞梁石缝与西桥口)的更新时机。范围限于莲座，三条岔路的铜标不沾湿。网格、碰撞、通路与存档格式保持原样。开发版 `-JinCiOldLiuhen` 可切回 1.253。

### 退水时的材质准备

Mac 开发版的固定画质回放关闭了异步着色器编译。桥身、渠口和门前装饰随水位分批显露，首次可见时可能让游戏线程等待编译。用进程采样核对到 UE 的着色器工作线程循环中有约 100 毫秒的等待。同步模式只在第零帧、初次生成庭院时检查相关的 22 个材质路径，使用已有资源准备着色器，不读入缺失资源。开销可能移到首帧，要连同启动段一起看。

默认异步模式保持引擎原有的调度。试验中在游戏运行时重新缓存材质，Metal 在绑定统一缓冲区时触发资源释放断言，已移除这条路径。用 `async` 在同一高水位多停留 240 帧，核对默认模式和对照版都没有主动重新缓存。该组的启动段与 `timing` 不等长，帧耗只在各自组内比较。打包版不编入此项材质准备逻辑。

### 复核莲座和返回提示

在工程根目录运行。缺少新材质时先用 `-JinCiLiuhenApply` 创建，再以 `-JinCiLiuhenCheck` 启动独立进程只读检查。每次复测都换用新标签，分析依赖沿用 NumPy 和 Pillow。

```bash
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/guilian_import.py" -JinCiLiuhenCheck -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
for mode in keys views timing async; do
    bash Tools/yinpu_study.sh --liuhen "Lotus_$mode" "$mode" || break
    python3 -B Tools/liuhen_check.py "Saved/Liuhen/Lotus_$mode" "$mode" || break
done
```

### 实机复查记录

UE 5.9 Mac Development，精细地图，1280 × 800，固定每秒 30 个模拟步。西阶用测试事件拉动北绞盘，退水由游戏推进 3.5 秒。前后各 630 帧，水面和铜材质水位最大偏差 0.001 厘米。第 10 帧的高水位对照和第 140、200 帧的石阶与桥面没有明显差异。第 25 帧可见水下桥面色调短暂变化。走到第 299 帧，莲瓣和外缘有深浅不一的湿色，铜筋保留亮部。两版的键鼠轨迹、落脚高度和返回点启用时机一致。

- 面向圣母殿时，停在莲心以西 256.55 厘米处。外圈看起来已经踩到，实际上还差 16.55 厘米。此时显示“返回区 0.2 m · 按 W”，不亮确认纹。
- 背向桥心时，提示按 S 前进 2.7 米。进入范围后提示停步，第 622 帧启用返回点，确认纹随之亮起。测试过程中只触发一次，没有自动代按保存键。

无截图计时交替跑旧、新、新、旧四次，每次对齐 389 帧。同步回放旧版两轮各有 9 帧超过 90 毫秒，最长 104.29 和 104.20 毫秒。新版两轮最长 21.67 和 22.22 毫秒。新版预先提交任务耗时约 11 毫秒，含启动的前段耗时分别为 16.27 和 16.33 秒，对照为 16.15 和 15.17 秒，未确认总启动时间有改善。

默认异步模式另跑四次，两版在对齐段内均没有超过 40 毫秒的帧。退水时新版第 95 百分位为 20.62 和 20.39 毫秒，对照为 20.30 和 20.08 毫秒。同步回放的改善不能外推到普通游戏帧率、其他平台或打包版本。

## 1.253 积露 · 飞梁石缝与西桥口

从献殿一侧望向圣母殿，退水后沿石阶走上鱼沼飞梁。原[余润](#197-余润--飞梁退水)已有潮线、湿色和掠射反光。复看西阶的退水镜头，水面落下时桥面明暗较均匀，远处的石缝很快就看不清。以[原有庭院和水系参考](Detail.md#实景依据与关卡取舍)为背景，保留本作机关水位与铺设尺度。

### 材质与范围

[材质脚本](../Tools/yurun_import.py)复用石灰岩颜色、法线和庭院环境图，在[独立桥面材质](../Content/Jilu/M_JiluStone.uasset)中，按[铺装](../Tools/yuzhao.py)每块 150 × 100 厘米的网格定位接缝。缝边保留较窄的水膜，板面低处用石纹和缓变起伏打散湿区。水位下降时先减弱大面积反光，最后留下零散湿斑。靠近地面斜看时，湿斑能映出庭院里的明暗变化。倒影取自预采样环境图，无法实时映出玩家。湿度取决于水位，回到同一水位时会重现相同的湿痕。

[运行时](../Source/JinCi/Court.cpp)只替换 SM_YuZhaoDeck 的 Stone 槽。新增效果用高度和半径掩码避开桥心莲座。铜饰、桥墩、栏座、岸墙、返阶及其他地图沿用原材质。没有增加网格、碰撞、采样贴图或存档字段。材质缺失时桥面继续使用余润。开发版 `-JinCiOldJilu` 可对照 1.252。

### 复测

在工程根目录运行。UE 5.9 编辑器命令默认只检查，缺少积露材质时改用 `-JinCiJiluApply` 创建，再开新进程只读复查。键鼠、画面和帧耗分别使用全新标签，分析需要 NumPy 和 Pillow。

```bash
ed="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/yurun_import.py" -JinCiJiluCheck -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
for mode in keys views timing; do
    bash Tools/yinpu_study.sh --jilu "Review_$mode" "$mode" || break
    python3 -B Tools/jilu_check.py "Saved/Jilu/Review_$mode" "$mode" || break
done
```

### 实机结果

在 UE 5.9 Mac Development 精细地图中，从西阶触发北绞盘的测试事件，游戏自身用 3.5 秒推进退水。旧版和新版各记录 630 帧。两版位置与朝向一致，桥面材质参数与池面高度最大偏差 0.001 厘米。第 45 帧石板刚露出时，缝边可见碎反光。第 205 帧走在桥上，第 345 帧贴近桥面，湿斑在斜视时更明显。第 394 帧背向桥面，献殿台阶对照区域没有超过 8 色阶的差异。

低水位靠北站在西阶边上时，先按 D 从偏离中线 330 厘米处横移至 76.55 厘米处，随后按 S 倒退上桥。面向圣母殿时按 W 直行，两条路线均可抵达桥心附近。引路条件与白阶的交接见 [Zhuji.h](../Source/JinCi/Zhuji.h)。

Apple M4，1280 × 800，关闭截图，按旧、新、新、旧各测 450 帧。桥面行进段的 GPU 中位数依次为 20.16、20.16、20.19、20.10 毫秒，低角度为 16.73、16.67、16.67、16.70 毫秒。四轮在低水位切换后的第 124 至 127 帧都有持续约 102 至 104 毫秒的单帧耗时。第 125 至 127 帧渲染线程的事件等待约 100 毫秒。尚未定位等待来源，也未在发行包中复测。

## 1.250 融阶 · 两岸水阶与深水方位

从献殿下阶，面向圣母殿停在鱼沼前，过去会看见一道横贯入水口的暗带。沿用[庭院实景依据](Detail.md#实景依据与关卡取舍)的殿池关系。台阶尺寸、水位和深水倒计时取自本作的机关设计。

### 水下石阶

[原有踏面](../Tools/build_court.py)每级进深 50 厘米，高差 30 厘米。满水时最靠近主池的两级分别没入水下 125 和 95 厘米。[照阶](Detail.md#1216-照阶--鱼沼水下石阶)在阶口 36 厘米内就完成了透光过渡。从殿前看，这一段覆盖的像素很少，台阶暗部和明亮的水面倒影紧贴在一起。

[融阶材质](../Content/Jierong/M_HuitanSteps_Jierong.uasset)让这个过渡随水位变化。水面高度达到 123 厘米后，过渡横跨最深的两级，延伸至第三级前 22 厘米。退水时逐渐收窄，降到 30 厘米后恢复 36 厘米。保留靠岸浅处的石纹、焦散、折射和四处交互波。主池、远景、左右两块水面网格及碰撞未变。通过[原导入脚本](../Tools/zhaojie_import.py)生成独立资产，纳入 Cook 目录。材质缺失时[运行时](../Source/JinCi/Court.cpp)仍能加载照阶。

### 出殿、入水和折返

从献殿中轴按 W 下阶，按 A 转向风眼，按 E 登廊。两版以相同输入和机位各走 630 帧。对照第 85 至 95 帧，在 1280 × 800 的画面上避开角色，取横坐标 610 至 799 的五个分区。以暗带中心五行和两侧各六行的平均亮度差衡量暗带，先取各分区中位数，再取各帧中位数。这一机位的差值由 18.86 降到 1.66 色阶。第 307 和 327 帧从侧面看，浅阶和主池的交界不再有原先那条暗线。第 371 和 385 帧退水后，检查区没有超过 8 色阶的像素差异。

[键鼠提示](../Source/JinCi/Zhaojie.h)沿用原来的垂直距离和向下取整规则。只有方位跟随镜头。西阶面朝献殿按 S 后退，东阶面朝北按 D 横移，两次都在距深水边界 146.55 厘米处停下。旧版均显示「前方深水」。新版分别显示「后方深水 1.4 m」和「右侧深水 1.4 m」。按 W 或 A 原路回到岸上，先显示浅水折返，再解除警告。浅水停步期间没有触发三秒倒计时。

### 性能记录

Mac UE 5.9 Development，1280 × 800，关闭垂直同步和截图。按旧、新、新、旧的顺序独立启动四次，各采集 450 帧。按机位对齐，取第 68 至 130、160 至 225、302 至 329、330 至 365 帧。下表为 GPU 时间中位数与第 95 百分位数，单位为毫秒。

| 版本 | 出殿看水 | 乘风 | 石阶近景 | 退水 |
| --- | ---: | ---: | ---: | ---: |
| 1.249 第一次 | 18.14 / 18.61 | 10.41 / 16.42 | 12.88 / 13.99 | 11.00 / 17.40 |
| 1.250 第一次 | 17.98 / 18.65 | 10.34 / 16.61 | 12.86 / 13.81 | 10.68 / 15.94 |
| 1.250 第二次 | 18.08 / 18.75 | 10.30 / 16.60 | 13.23 / 13.68 | 10.44 / 13.08 |
| 1.249 第二次 | 18.15 / 18.63 | 10.37 / 16.39 | 12.81 / 13.21 | 11.11 / 17.74 |

出殿时主池和对岸建筑同屏，GPU 时间仍约 18 毫秒，超过每秒 60 帧对应的 16.67 毫秒。石阶近景第二次比第一次高 0.37 毫秒。退水只取了 36 帧，耗时波动较大。这组数据只代表本机这条短路线。

### 复测

下列命令从工程根目录执行。Mac 上先构建 UE 5.9 Development，再关闭编辑器。第一条 UE 命令只读核对，只有缺少融阶资产时才把 `-JinCiJierongCheck` 换为 `-JinCiJierongApply` 生成，然后用新进程复查。路线检查依赖 Pillow 和 NumPy。每组使用新标签，输出在 `Saved/Jierong`。对照启动参数 `-JinCiOldJierong` 恢复照阶和旧提示。

```bash
ed="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ed" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/zhaojie_import.py" -JinCiJierongCheck -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
tag=Inlet01
for mode in west east views sideways timing; do
  bash Tools/yinpu_study.sh --jierong "${tag}_$mode" "$mode"
  python3 -B Tools/jierong_check.py "Saved/Jierong/${tag}_$mode" "$mode"
done
```

## 1.248 汀照 · 鱼沼西岸倒影与临水波纹

在精细地图 `L_JinCi_Detail` 的鱼沼西岸，九道压顶石缝里的苔草和湿石现在会映入池水。沿岸远望时仍以朱柱和古柏的倒影为主。[鱼沼与砌岸的实景参考](Detail.md#实景依据与关卡取舍)沿用前版，草叶位置取自[湾汀的实际网格](GardenLife.md#1247-湾汀--西岸石缝与深水方位)。

### 岸线投影

1.247 的材质只读取苔汀的静态岸线。新草叶下方会出现一条连续的浅色石岸。现在由 [WestWaterline](../Source/JinCi/GardenLife.cpp) 在局部坐标重算前导出两批网格中的 11388 个新增三角面。[投影脚本](../Tools/tingzhao.py)按西岸从北到南的方向和顶点高度定位，按深度遮住藏进石墙的根部。每个像素取四个子样本，按覆盖度合成。新图保留 2048 × 1024 尺寸，只有西岸 2878 个像素变化，其他三岸逐像素相同。

[导入脚本](../Tools/yingbo_import.py)为静水和波纹建立同一套岸线引用。两份材质各用原有五张纹理中的四张，替换第五张岸线图。新资源组位于 `/Game/Tingzhao`。启动时成对检查材质，缺少其中之一则回到原映波材质。用 `-JinCiOldTingzhao` 同时回看旧岸线和旧波心。进入鱼沼时请求新岸线的清晰层级，退出和退水规则不变。倒影随水面法线和视线变化，草叶轮廓取烘焙时的静止姿态，未包含实时风动或角色镜像。

### 临水反馈

1.247 在警戒带外缘就激起波纹，波心沿池心方向缩放。实测从西岸向水边横移，角色 Y 为 1850 厘米，波心却在 1591.42 厘米。现在进入警戒带时继续提示深水方位，在西岸北段走到距可走边界 1.5 米以内才触发波纹。波心沿岸坐标保持 1850 厘米。退至 2.2 米以外才允许再次触发。岸边来回小步不会重复起波。水阶涉水、脚步、落水计时和存档数据不变。

### 实机和性能

两版从同一起点按 W 和 E 登廊，近景观察高水位和退水，再按 A 靠岸、D 离岸、S 折返、E 乘风。每版 630 帧，角色轨迹一致。第 303 帧的中央草束下方有 21313 个像素变化。第 385 帧露石后的画面检查区没有残余变化。第 401 帧在游玩镜头下能看到靠岸波纹位置变化。另走西阶入水、横移和上岸路线，检查两次落地及四张水面贴图的预载请求。

Mac UE 5.9 Development，1280 × 800，固定模拟步长。关闭截图和垂直同步，按启动顺序记录 GPU 中位数 / P95，单位毫秒。

| 顺序 | 沿岸步行 | 乘风 | 水岸近景 |
| --- | --- | --- | --- |
| 1.247 | 12.29 / 13.08 | 10.34 / 11.25 | 9.89 / 14.18 |
| 1.248 | 12.44 / 13.03 | 10.31 / 11.17 | 9.67 / 13.61 |
| 1.248 | 12.41 / 13.40 | 10.31 / 11.22 | 9.77 / 10.63 |
| 1.247 | 12.38 / 13.22 | 10.42 / 11.25 | 9.69 / 12.24 |

新版两次步行的中位数略高。近景 P95 跨进程波动较大，这组样本不足以判断全关卡性能。

### 复测和重建

在工程根目录执行。每轮使用新标签。检查器使用已有的 NumPy 和 Pillow。stairs 走西阶涉水与风眼路线，keys 用无渲染模式复核按键和波心，views 录制同机位，timing 单独采样。

```bash
tag=WestMirror01
for mode in keys stairs views timing; do
  bash Tools/yinpu_study.sh --tingzhao "${tag}_$mode" "$mode"
  python3 -B Tools/xiyin_check.py "Saved/Tingzhao/${tag}_$mode" "$mode" --tingzhao
done
```

现有资源可直接运行。仅在需要重建时，先确认 `Saved/Taiting/mesh/T_TaitingShore.png` 可用。若缺失，用 Blender 依次执行 [taiting.py](../Tools/taiting.py) 的生成和 `--check` 导出。脚本核对原图像素，拒绝覆盖已有输出。将 UE 设为本机编辑器可执行文件。仅在需要创建缺失的包时使用 Apply，之后用 Check 在独立进程中读回。

```bash
bash Tools/yinpu_study.sh --tingzhao Mesh01 bake
python3 -B Tools/tingzhao.py Saved/Tingzhao/Mesh01/keys/Saved/tingzhao.bin
for mode in Apply Check; do
  "$UE" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    "-JinCiTingzhao$mode" -run=pythonscript -script="$PWD/Tools/yingbo_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
done
```

## 1.244 阶漪 · 木梯柱脚浅水与侧洞停步

实机入口是 `/Game/Maps/L_JinCi_Detail`。退水后站到飞梁下，沿两列木梯柱脚之间向东北白阶走。经过第一排时看铜箍下方的暗影，第二排看碎石与草叶旁断开的水边。上到白阶后回头对准门前两盏石灯，停步时看右上角。按提示下阶，进入青圈后按 E 进水宫。

### 积水如何贴住柱脚

旧版已有桥墩反射，新增的六个八角石座却横穿水膜。[阶漪](../Tools/jieyi.py)在原池痕材质上叠加这六处局部计算。石座中心与折阶共用同一布局，横向为 902、1098 厘米，纵向为 570、1450、2330 厘米。按八边形边距压暗湿泥，借原有泥沙噪声和碎石分布打断积水边缘，向柱外侧留出草缝。影响范围在距中心 96 厘米处归零，两列中线保持原有水膜。

从波纹法线偏转后的视线估算石座、铜箍与木柱的倒影，保留原有桥墩、鞋印扰动和六个贴图采样。这个近似只覆盖固定柱脚，移动人物没有实时镜像。新增独立材质包 `/Game/Gongying/M_JieyiBed`，保留旧包。启动时用 `-JinCiOldJieyi` 可对照 1.243。

### 同路线验收

1. 两版各录制 420 帧，1280 × 800。从池底穿过柱间走上白阶，终点均为 (1446.36, −6.79, 92.15) 厘米。第 42、108 帧画面下部的变化像素分别为 11906、9824（任一通道差值大于 8），第 280、344 帧该区域均为 0。另测直撞后横移脱离、外侧绕行及上层木梯返桥。
2. 白阶下段朝侧洞停步，78° 至 102° 共 90 帧均显示向前下阶。能按 E 时目标显示「水宫侧洞 · 可进入镇水前殿」。复查进出、返桥、拓印及独立存档读回，池底仍禁止保存。
3. 桥下固定机位高度 −436.39 厘米，1920 × 1080，关闭垂直同步。每次开独立进程，记录 220 帧，舍去前 60 帧。表内为帧耗中位数 / P95，单位为毫秒。

| 轮次 | 旧版第一次 | 阶漪第一次 | 阶漪第二次 | 旧版第二次 |
| --- | --- | --- | --- | --- |
| 1 | 20.56 / 46.69 | 19.23 / 21.41 | 20.28 / 39.69 | 21.90 / 24.91 |
| 2 | 24.00 / 32.38 | 21.55 / 24.77 | 18.77 / 19.38 | 18.84 / 19.75 |

两版均未达到 60 帧所需的 16.67 毫秒预算。首轮阶漪第二次在第 116 帧耗时 720.89 毫秒，同帧游戏线程等待 714.69 毫秒、GPU 73.02 毫秒。第二轮未复现同级停顿，但阶漪仍有 118.19 毫秒的长帧。尚不能判断长帧成因或据此断言性能提升。

### 复测命令

在工程根目录执行，UE 指向本机编辑器可执行文件。已有材质用 Check 只读核对。仅在包缺失、需从源码创建时把 `-JinCiJieyiCheck` 换为 `-JinCiJieyiApply`，完成后另起进程执行 Check。回放脚本使用独立目录，每次更换 tag。

```bash
"$UE" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
  -JinCiJieyiCheck -run=pythonscript -script="$PWD/Tools/nizong_import.py" \
  -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
tag=Wet01
for mode in views keys timing archive; do
  bash Tools/guilian_study.sh --jieyi "${tag}_$mode" "$mode"
  python3 -B Tools/jieyi_check.py "Saved/Jieyi/${tag}_$mode" "$mode"
done
bash Tools/nizong_study.sh --chihen "$tag" --keys
python3 -B Tools/jieyi_check.py "Saved/Chihen/$tag" canal
```

## 1.212 余湿 · 山门石道

从山门向水镜台走，缓行穿过第一渠，看两只靴子离水后留下的深浅变化。走进第二渠再退回原岸，等短提示消失。原先会重新提示「跨过三道浅渠」，现在朝水镜台时显示「W 去第二渠  ·  S 回第一渠」，镜头转向侧面时键位随之变化。靠近渠尺仍优先提示拓印。方向由所在岸和镜头朝向决定，读档后无需重走路线。

[浅渠水线](../Source/JinCi/TempleWalk.cpp)用本帧两只靴子的触水量分别补水，抬脚没碰到水的那一侧保持干燥。复用[鱼沼湿印](Detail.md#1208-湿印--鱼沼返阶)的鞋底材质、左右脚纹理方向和六枚脚印共用的动态网格。只有脚掌支撑且角色在平地移动时才留印。每次落脚消耗该脚剩余水量的 30%，同时每秒自然减少 0.45，每枚印记最长保留 3.6 秒。停步不重复盖印，腾空越过水面不额外补水。暂停冻结计时，单步位移超过 150 厘米时清除旧印，存档不记录脚印。

[脚印范围](../Source/JinCi/Shiyin.h)沿用主路七排石板的设计尺寸。落脚中心距中轴最多 440 厘米，避开铜条、渠岸压顶石与坡面，贴近岸边的印记裁到距渠心 146 厘米处。用高度 3601.65 厘米的薄面覆盖路砖，保留砖面原有纹理。未逐条切分石缝，也未模拟水流进缝隙。路外土面不显示湿印。沿用现有材质与网格，没有增加碰撞和水面采样。开发版用 `-JinCiOldYushi` 恢复上一版的路面和指引。

### 余湿复测

在项目根目录运行，复测另用新标签。需要 NumPy 和 Pillow。沿用下节七段键鼠路线，两个近景改看出水端石板。两版都启用履波，末段多停四秒检查网格隐藏。

```sh
bash Tools/shequ_study.sh Keys01 keys Yushi
python3 -B Tools/shequ_check.py Saved/Yushi/Keys01 keys --yushi
bash Tools/shequ_study.sh Pair01 views Yushi
python3 -B Tools/shequ_check.py Saved/Yushi/Pair01 views --yushi
bash Tools/shequ_study.sh Time01 timing Yushi
python3 -B Tools/shequ_check.py Saved/Yushi/Time01 timing --yushi
```

七段键鼠路线各跑两版，每版 750 个输入采样，按 15 帧每秒保存 375 张 960 × 600 画面。直走、缓行、跳过、走过、反向停步、横向连过三渠、原岸折返分别落下 3、1、0、1、2、10、2 枚脚印。19 枚印记都能追溯到同一只靴子在相应渠道的水线。跳过时画面中部无新增痕迹。对照组和新版都保留了 20 次靴边起波。复用网格的鱼沼东西阶另测，四段仍分别有 8、3、2、3 枚脚印，折返后正常干燥。

Mac Metal 使用 1280 × 800，无截图、无垂直同步。每组四次独立启动，各采 236 帧，核对每次直行和缓行第 40 至 99 步的相机坐标。两组均按原版、余湿、余湿、原版的顺序测试。将上面两条计时命令中的 `Time01` 同时改为 `Time02` 即可复测第二组。表内为 GPU 耗时中位数与 P95，单位为毫秒。

| 组别与顺序 | 直行 | Ctrl 缓行近景 |
| --- | --- | --- |
| 首组 原版 01 | 22.31 / 24.41 | 10.07 / 11.02 |
| 首组 余湿 02 | 22.18 / 22.95 | 9.92 / 11.59 |
| 首组 余湿 03 | 25.47 / 29.38 | 10.47 / 12.72 |
| 首组 原版 04 | 22.72 / 24.30 | 10.06 / 12.15 |
| 复测 原版 01 | 21.88 / 22.62 | 9.42 / 10.66 |
| 复测 余湿 02 | 21.13 / 21.62 | 9.24 / 10.08 |
| 复测 余湿 03 | 21.07 / 21.63 | 9.00 / 9.76 |
| 复测 原版 04 | 21.13 / 21.59 | 9.44 / 10.29 |

首组第三轮直行偏慢，首枚湿印出现后的 GPU 耗时中位数达到 27.59 毫秒。第二组同一时段两次新版为 21.22 和 21.16 毫秒，原版为 21.75 和 21.14 毫秒。复测未重现首次波动，原因尚未确定。

## 1.211 履波 · 浅渠落脚

从山门走向水镜台，观察第一渠的入水点。缓行时脚边先泛起小圈，抬脚后旧波留在水里，原地停住不会继续溅水。到第二渠试着助跑跳过，再从岸上走进水里原路退出。前一种落地后提示下一道渠，后一种提示「已退回原岸」，不计为过渠。反向回山门也会区分方向。

沿用[涉渠](#1204-涉渠--山门三道浅渠)的渠底、水流、岸边回波和三组波源。原先按角色中心左右偏移 9 厘米估算落脚点，跨步时波纹可能出现在双脚之间。现在按以下顺序处理。

1. [涉水逻辑](../Source/JinCi/Shequ.h)按胶囊位置、步距和冷却时间筛选可能的落脚帧。未找到触水的脚时保留这一步，等待后续姿态。
2. 更新姿态后，[靴边水线](../Source/JinCi/PilgrimVisual.cpp)从本帧脚踝和膝关节求水面交点。触水量取踝部入水深度加 9 厘米，除以 10 厘米后限制在 0 到 1，兼顾靴底厚度。只接受触水量至少 0.16、位于渠内且距角色中心小于 72 厘米的点。双脚都符合时优先选触水较深的脚，上一只脚的选择权重降为 0.6。
3. [场景水面](../Source/JinCi/TempleWalk.cpp)将选中的位置写入现有材质，[脚步水声](../Source/JinCi/Court.cpp)在同一点播放。波幅和声音随触水量从 66% 增到 100%，连续使用同一只脚时再乘 0.74。Ctrl 缓行的基础波幅为 0.49，声音增益上限从 0.42 降到 0.17。每渠最多三组波，1.14 秒内淡出。

开发版用 `-JinCiOldLvbo` 恢复原步点和提示。未改碰撞、存档、角色资产或水面渲染方式。水面仍为不透明材质，倒影为近似效果。无声测试核对触发位置与增益，混音尚未试听。

### 履波复测

在项目根目录运行，每次换用新标签。需要 NumPy 和 Pillow。省略末尾的 `Lvbo` 和 `--lvbo` 时复测下节的旧版涉渠。

```sh
bash Tools/shequ_study.sh Keys01 keys Lvbo
python3 -B Tools/shequ_check.py Saved/Lvbo/Keys01 keys --lvbo
bash Tools/shequ_study.sh Pair01 views Lvbo
python3 -B Tools/shequ_check.py Saved/Lvbo/Pair01 views --lvbo
bash Tools/shequ_study.sh Time01 timing Lvbo
python3 -B Tools/shequ_check.py Saved/Lvbo/Time01 timing --lvbo
```

七段键鼠输入覆盖第一渠直行与缓行、第二渠跳过与走过、第三渠反向停步、侧视连过三渠、第二渠入水后原岸折返。两版各记录 750 步，按 30 Hz 运行，每两步截一张，得到 375 对 960 × 600 同机位画面。旧版 26 次起波中有 7 次同帧没有靴边水线，另外 19 次距最近水线的水平偏差中位数为 25.57 厘米。新版 20 次均与同帧水线一致，按日志精度比较到 0.01 厘米。跳过时没有起波。折返时没有过渠计数。

Mac Metal 单独以 1280 × 800 测四轮，每轮 236 帧，取两段第 40 至 99 步的相同机位。下表给出 GPU 帧耗时中位数和 P95，单位为毫秒。缓行两次读数有波动，尚不能据此判断性能提升。

| 顺序 | 直行 | Ctrl 缓行 |
| --- | --- | --- |
| 原版 01 | 25.83 / 29.12 | 13.12 / 16.03 |
| 履波 02 | 25.45 / 26.80 | 14.38 / 16.84 |
| 履波 03 | 25.41 / 27.03 | 13.11 / 14.54 |
| 原版 04 | 25.29 / 26.73 | 12.89 / 14.84 |

## 1.204 涉渠 · 山门三道浅渠

在精细关卡，从第一道渠的石尺沿中轴走向水镜台。旧版即使双脚已经没入水中，水面仍只随风和漂叶起伏，提示也一直让人按空格。现在从缓坡直接走下去，脚边会起短波，顺着水流漂移后在岸边折返。缓行时波纹和水声一起减弱。停步后，旧波逐渐消散，靴边仍留一圈水线。助跑跳过不会凭空出现水花。

沿用[澄砾](#1166-澄砾--山门浅渠的水下石砾)记录的晋祠水系、卵石与树荫参考，水深、步幅和波速按游戏设定。三道渠保留 2、5、9 道逆流墨痕、由清变浊的渠底和第一渠的漂叶。[UE 材质脚本](../Tools/shequ_import.py)以回澜和澄砾为源，复制出 `M_ShequFanWater` 和 `M_ShequWater`。每个水面由一个动态材质实例驱动。没有增加碰撞面、渲染相机或反射探针。

- [涉水逻辑](../Source/JinCi/Shequ.h)在渠内按角色胶囊底部与水面的相对高度判断入水。第一步立即触发，之后按移动距离与冷却时间交替留波，静止时不重复触发。每条渠最多保留三个波源，1.14 秒内淡出。步点用移动位置加横向偏移估算。水线单独读本帧踝、膝骨骼与水面的交点，保持现有动画和模型。
- [上岸指引](../Source/JinCi/TempleWalk.cpp)按镜头朝向给出前往水镜台和返回山门的两组键位。面朝水镜台时显示 W 和 S，反向时互换，侧视时可用 A 和 D。到对岸落地才显示过渠反馈，原路退出不计。提示移到右上角，让开角色脚下。没有新增必做目标或存档字段。
- 材质扰动法线、倒影和折射，提供局部亮边。水面仍为不透明的近似反射，不能看见真实水下腿部。两个新材质有任一个缺失时沿用旧版。开发版加 `-JinCiOldShequ` 可整体回退。用 UE Python 运行 `Tools/shequ_import.py` 可只读校验，创建缺失资源需加 `-JinCiShequApply`。

### 涉渠复测

在项目根目录运行。每组使用未用过的标签，Python 检查需要 NumPy、Pillow。实机测试在独立目录运行，按 30 Hz 模拟键鼠输入。先直行过第一渠，再以 Ctrl 缓行过同一处。第二渠依次跳过和走过，第三渠反向走入，在水中停住再上岸。最后朝侧面看，按住 A 从第一渠前连续走到第三渠另一侧。只在两段近景改用固定镜头。

```sh
bash Tools/shequ_study.sh KeyCheck keys
python3 -B Tools/shequ_check.py Saved/Shequ/KeyCheck keys
bash Tools/shequ_study.sh ViewCheck views
python3 -B Tools/shequ_check.py Saved/Shequ/ViewCheck views
bash Tools/shequ_study.sh TimeCheck timing
python3 -B Tools/shequ_check.py Saved/Shequ/TimeCheck timing
```

同路线两版各 660 帧，1280 × 800。相机位置、角色位置、落地状态和缓行输入逐帧匹配。新版本记录 23 次触水脉冲。第二渠跳跃时没有波源，第三渠停步期间没有重复脉冲。连续横穿三渠时，角色沿 X 正向移动约 38.5 米，水中依次给出 A 去水镜台、D 回山门的提示。两版画面在去掉 HUD 后，按任一通道相差超过 16 级、每四帧取样，三段横穿的峰值依次为 6,315、6,019 和 9,185 像素，空格跃过时为 0。音频关闭，检查了事件及响度参数，未听测混音。

本机另开四次 UE 5.9 进程关闭截图，固定同一路线与相机位置，普通步速和缓行近景各取 60 帧。GPU 耗时如下，单位毫秒，中位数 / P95。

| 次序 | 正常过渠 | 缓行近景 |
| --- | ---: | ---: |
| 旧版 1 | 22.200 / 23.223 | 11.810 / 12.344 |
| 涉渠 2 | 22.392 / 23.252 | 11.889 / 12.694 |
| 涉渠 3 | 22.255 / 22.993 | 11.768 / 12.375 |
| 旧版 4 | 22.039 / 23.164 | 11.762 / 12.903 |

正常过渠两次中位数的均值上升约 0.20 毫秒，缓行近景上升约 0.04 毫秒。样本只代表这台机器的两段路线，未验证打包版或其他平台。macOS 可用仓库内的 Swift 工具导出完整 22 秒实机对照。输出路径须未使用。

```sh
base=Saved/Shequ/ViewCheck
xcrun swiftc Tools/mire_reel.swift -o "$base/encode"
"$base/encode" "$base/after/Saved/Shequ" "$base/Compare.mp4" Shequ 660 --compare "$base/before/Saved/Shequ" "原浅渠水面" "涉渠　水纹与上岸指引"
```

## 1.231 池痕 · 鱼沼柱脚浅水与过柱方向

前一阶段在[二十处柱础](GardenLife.md#1230-柱矶--退水柱脚与阶顶转向)加入砾石和湿草。从池底行走时，石座外的泥面仍然偏干。参考[鱼沼飞梁的柱础与水系](Detail.md#实景依据与关卡取舍)，让积水在退水时向低洼处聚拢。水下步道和积水的分布按游戏关卡设计。

### 浅水边缘与反射

[材质生成脚本](../Tools/zemai_import.py)复用泥踪的六次采样、当前水位和脚步记录。用[池痕](../Tools/chihen.py)计算像素到最近八角形石座的距离，按石座所在一侧、泥沙起伏、碎石和原有浅沟分布调整水膜。第一版浅水沿整圈石座连续出现，在掠射角下过亮。第二版让浅水留在局部低处，外缘被泥沙分割，迎光一侧能看见潮湿的泥面。

水膜的法线受原有细波和鞋底冲击影响。用反射方向在石座上方 12、42 和 91 厘米处取三个截面，近似石座、莲瓣外缘和柱身遮住的天光。它不会映出角色和动态敌人，石座外 107 厘米以外仍使用原有地表。局部水痕没有额外碰撞和落水判定。高水和收桥过程仍由原有鱼沼驱动。

### 生成与回退

[新材质](../Content/Gongying/M_ChihenBed.uasset)与泥踪共用已纳入打包设置的目录。脚本在资产不存在且显式指定 `-JinCiChihenApply` 时创建，已有资产使用 `-JinCiChihenCheck` 独立回读。开发版加 `-JinCiOldChihen` 可回到柱矶版的材质与方向提示，材质缺失时仍能使用泥踪。以下命令在工程根目录执行，`UE` 为 UE 5.9 的 UnrealEditor 路径。每次复测换用新的本地目录名。

```sh
"$UE" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail -JinCiChihenCheck   -run=pythonscript -script="$PWD/Tools/nizong_import.py" -unattended -nullrhi -nosound -nop4 -NoLiveCoding
bash Tools/jinci.sh build
bash Tools/nizong_study.sh --chihen Pair02
python3 -B Tools/chihen_check.py Saved/Chihen/Pair02 views
bash Tools/nizong_study.sh --chihen Keys01 --keys
python3 -B Tools/chihen_check.py Saved/Chihen/Keys01 keys
bash Tools/nizong_study.sh --chihen Time01 --timing
python3 -B Tools/chihen_check.py Saved/Chihen/Time01 timing
```

### 柱间双向通行与帧耗

**键鼠**　旧版在角色仍处于桥下时会显示过桥入殿。新版以可见石座和原关卡碰撞之间的交集判定空隙，为半径 35 厘米的胶囊保留余量。镜头偏转可能使行进路线撞上柱脚时，会提示先对准柱间。角色从 X=20.60 米、Y=0.55 米开始缓行，第 78 步提示按 W 穿过柱间，到第 79 步交给原有阶前指引。另一次从 Y=−0.55 米开始按 S，走到 −11.87 米。两侧的方向和过渡均通过。自动路线分别测试朝两侧穿柱，另起一段检查取拓上桥。

**同机位**　Mac Metal，1280 × 800。两版各 360 帧，第 20 帧柱间缓行，第 135 帧贴近石座，第 204 帧观测白阶两侧，第 295 帧登桥后没有像素差值超过 12。逐步核对角色位置、速度、缓行和脚印状态均一致。新材质经独立进程回读，原有六个脚印和水位参数仍可用。未验证发行包。

**性能**　关闭截图，按旧、新、新、旧的顺序单独启动。每轮采集 236 帧，在两段相同相机路径中各取 52 帧，单位为毫秒。

| 轮次 | 柱间 GPU 中位数 / P95 | 柱脚 GPU 中位数 / P95 |
| --- | --- | --- |
| 旧 1 | 11.85 / 13.00 | 11.06 / 12.69 |
| 新 2 | 11.65 / 12.51 | 10.90 / 11.79 |
| 新 3 | 11.18 / 12.38 | 10.83 / 11.93 |
| 旧 4 | 11.19 / 12.25 | 10.74 / 11.84 |

两版测量值有重叠，本轮没有测出稳定的帧耗变化。

## 1.199 泥踪 · 鱼沼退水后的脚步

在鱼沼东南角沿水痕走到白阶。退水后，原先的深水脚步涟漪会停下，露出的池底只剩随时间流动的反光。角色爬上石阶时，前两级还会触发淤泥减速。沿用[拱影](#1160-拱影--鱼沼白阶下的退水倒影)的桥下反射、残水分布和石脚遮挡。退水与池底行走是关卡设计，足迹尺寸按游戏鞋底设定。

- [泥踪材质](../Tools/nizong.py)在原来六次采样上读取水膜和泥沙颗粒。干处压暗鞋跟和前掌，鞋沿露出一道浅泥边。浅水里从前掌向外展开两道波峰与波谷，扰动水面法线和拱口反光。碎石、草根与干燥处的水纹随水膜减弱。没有增加贴花、网格或反射相机。
- [脚印记录](../Source/JinCi/SiltTrail.h)沿用角色动画已经计算的脚掌落点与鞋头方向。只在低水位的实际泥床上，移动中的支撑脚落地时更新。最多保留六处，1.48 秒后淡出，暂停时冻结。快速连续迈步会替换最早的一处。重置旅程会清空，存档不包含临时足迹。
- [移动与关卡装配](../Source/JinCi/Court.cpp)用实际承重组件区分泥床和石阶。淤泥上限为每秒 420 厘米，踏上白阶恢复到 600 厘米。Ctrl 缓行仍为每秒 240 厘米。高水计时、退水曲线与机关条件不变。

### 制作与复测泥踪

新材质 `/Game/Gongying/M_NizongBed` 复用已纳入打包的拱影目录。缺少新资产时，装配依次尝试拱影、浅痕和泽脉。开发版加 `-JinCiOldNizong` 可同时回到原来的地面材质与移动规则。下面的 UE Python 命令只读检查。仅在缺少新材质时追加 `-JinCiNizongApply` 生成，随后去掉开关回读。使用带 NumPy 和 Pillow 的 Python 运行对照脚本，每次换新标签。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiDetail -run=pythonscript -script="$PWD/Tools/nizong_import.py" \
    -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/jinci.sh build
bash Tools/nizong_study.sh Walk01
python3 -B Tools/nizong_check.py Saved/Nizong/Walk01
bash Tools/shuye_study.sh --nizong Tide01 tide
python3 -B Tools/nizong_check.py Saved/Nizong/Tide01 --tide
bash Tools/nizong_study.sh Time01 --timing
python3 -B Tools/nizong_check.py Saved/Nizong/Time01 --timing
```

### 鱼沼路线记录

2026 年 12 月 21 日，Mac UE 5.9 Development，Metal。新旧各 300 帧，1280 × 800，固定每秒 30 步。前两段按住 Ctrl + W 走过同一条浅沟，一段用跟随镜头，另一段从低处观察鞋底。每段记录五次交替着地。近景第 3、4 步分别在着地后第 4、11、17 帧测量。以鞋前掌为圆心，比较 12–18、24–30、36–42 厘米三个环带，两次都是由内圈到中圈再到外圈依次出现最多的变化像素。正常跟随视角下水纹较细，近景看得更清楚。

第三段沿东南白阶上桥。按 E 后飞梁桥墩只拓印一次，画面上方显示已拓印。新旧角色在第 55 步的落脚位置一致，角色中心高程 −594.14 厘米。新版当步的速度上限从 420 恢复到 600 厘米每秒。走完同样时长后，两版都到达桥面，新版多走 54 厘米。石阶上没有新增泥印，残余印记在到达桥面前消退。脚印只表示短时受压，泥床的几何和碰撞没有凹陷。

另在无人走动时复拍拱影的 270 对画面。新旧版机位、材质水位、池底水草显隐一致。退水末段 90 对画面中，没有任一 RGB 通道相差超过 10 级的像素。

用同样的 1280 × 800 机位关闭截图，每次在两个镜头中各取移动过程的 52 帧，记录 UE 的 GPU 耗时。为对齐脚步仍用固定模拟步长，不能据此换算自由运行帧率。单位为毫秒。

| 顺序 | 跟随中位数 | 跟随 P95 | 近景中位数 | 近景 P95 |
| --- | ---: | ---: | ---: | ---: |
| 旧 1 | 12.98 | 14.08 | 10.14 | 12.71 |
| 新 2 | 13.46 | 14.47 | 10.04 | 11.03 |
| 新 3 | 13.50 | 14.38 | 10.37 | 11.48 |
| 旧 4 | 15.58 | 17.03 | 12.75 | 14.08 |

跟随视角的两次新版中位数较第一轮旧版高约半毫秒，但低于第四轮。样本波动大，无法把差异单独归因于足迹。近景更容易看出泥印，普通跟随镜头主要靠水面波纹辨认落脚位置。

## 1.193 莲摇 · 浮叶与接触阴影

南院三座量泉池里，原有 42 片无花浮叶现在随水面轻移和倾斜。近看时，叶面绕叶柄起伏，叶缘抬高处的接触阴影随之变浅。沿用上一版的布局和水岸参考，运动幅度为游戏画面调校值。

### 生成和回退

- [程序植被](../Source/JinCi/GardenLife.cpp)把每个顶点相对叶柄的位置写进第二组 UV。只标记 42 个中心和对应的 24,570 个顶点。批次、三角面、碰撞和导航不变。
- [波形](../Tools/lianyao_wave.py)在叶片与水材质中使用同一游戏时钟、叶柄世界坐标和两组波相。叶缘以距叶柄的距离计算倾斜，向下位移受静水面限制。水材质沿反方向移回采样点，保持开口和接触阴影随叶片移动。运动是着色器近似，不模拟流体和物体碰撞。
- [材质脚本](../Tools/lianyao_import.py)从现有资产复制并核对两个独立材质。保留旧材质。开发版加 `-JinCiOldLianyao` 可回到 1.192 的静态叶盘。调整布局或波幅后同步复测叶缘间距、采样边界和水面投影。

### 实机对照

复核 UE 5.9 Metal 的同机位录制。旧、新各 360 帧，入口游玩、西池贴水、中池横移和东池俯视各 90 帧，另查北院控制图。六片可连续跟踪的叶心原本移动不到 0.1 像素，现在各自的移动范围为 7.10 至 8.95 像素，最大单帧位移 0.44 像素。三处水面样区均通过连续性检查。入口、铜杯和碑面仍可辨认。

中池贴水基准每版两轮交错启动，共计 1,600 个预热后样本。单位为毫秒。

| 指标 | 静态叶盘 | 动态叶盘 |
| --- | ---: | ---: |
| 平均帧耗 | 13.552 | 13.910 |
| 中位数 | 12.579 | 12.571 |
| P95 | 17.973 | 19.258 |
| 峰值 | 66.593 | 69.838 |

第二轮两版各有一帧超过 50 毫秒。合并 P95 增加 1.285 毫秒，不能由这组数据断定开销全部来自着色器。后续在相同画质和设备负载下复测。该结果只代表中池特写。

### 复测莲摇

以下示例使用未占用的标签。已有材质时直接复核。仅当资产缺失且需要从源生成时，给第一条 UE 命令增加 `-JinCiLianyaoApply`，完成后再去掉该参数回读。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/lianyao_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/baiyu_study.sh StudyA --lianyao
bash Tools/gate_sky.sh lianyao-bench PerfA
bash Tools/gate_sky.sh lianyao-reverse PerfB
python3 -B Tools/quanyi_check.py --lianyao Saved/Lianyao/StudyA --bench Saved/Lianyao/PerfA Saved/Lianyao/PerfB
```

## 1.192 莲盘 · 南院浮叶

在[蒲清](#1191-蒲清--南院水面帧耗)的贴水镜头里，蒲草前方几片无花浮叶相互穿插，水下连成一团暗影。这批叶片来自南院的程序植被，与带花苞、花茎和四片浮叶的[莲隙](#1188-莲隙--南院睡莲水线)网格分开。水色和岸边植被沿用[泉漪](#1125-泉漪--南院量泉池)的参考。浮叶位置按游戏量泉池设计，未按实地逐叶测绘。

### 叶片和水线

- 保留三池、每池两组、每组七片。在[布局表](../Source/JinCi/SouthPads.h)里给每片叶子指定中心、半径、缺口方向与叶龄。半径 10 至 20 厘米，按两组位置和三座池的序号旋转。在叶缘取最大外扩量时，任意两片叶子仍至少相距 2 厘米。六组共用一套相对布局，近处叶面随朝向变化。
- [程序网格](../Source/JinCi/GardenLife.cpp)原有两圈、20 段。首版借用北池的六圈叶盘，叶脉过于均匀。第二版改成八圈、72 段，在不等间距的主脉两侧增加细脉、起伏和反卷边。老叶局部泛黄，外缘有细小缺口。中心高度由随机抬升改为高出静水面约 0.15 厘米。
- [水材质](../Tools/lianpan_water.py)从同一布局表生成接触阴影。只在两组附近反向旋转采样点，选取最近的叶盘，按叶柄开口、两侧叶瓣和近水边缘压暗。细小缺刻和卷起的边缘仍有近似误差。叶片保持静态，水波与岸边倒影继续运动。
- 每片由 60 增至 1,080 个三角面，42 片共增加 42,840 个。沿用现有 40 批植被，无新增碰撞。保留原有的植被随机序列，三座池导出的蒲草网格与蒲镜烘焙输入逐字节相同。

### 同机位对照

Mac UE 5.9 Development，Metal。入口游玩、西池水线、中池沿岸横移 2.1 米、东池俯视各 90 帧，1280 × 800，每秒 30 帧。另取北院控制图。第 115 帧可查叶间水面、老叶缺口与蒲草倒影，第 225 帧可查近岸叶缘，第 310 帧可查俯视分布。

两版共 720 帧。40 组植被仅第 36 组改变，顶点数从 160,462 变为 183,226，索引数从 597,192 变为 725,712。铜杯和三块碑面通过遮挡检查，入口全画面任一通道差异达到 10 的像素平均占 0.027%。北院控制图中没有达到这一差值的像素。

下表按三处水面样区计算相邻帧 RGB 平均绝对差，范围 0 至 255。分散后的叶片露出更多水面，几个样区的帧间变化均有增加。横移包含相机运动，数值并非单独的闪烁测量。三个镜头均未触发单帧突变检查。

| 机位 | 原版 P95 | 新版 P95 | 新版峰值 |
| --- | ---: | ---: | ---: |
| 西池 | 0.622 | 0.947 | 1.084 |
| 中池横移 | 5.480 | 7.917 | 8.115 |
| 东池 | 0.405 | 0.511 | 0.532 |

### 性能与验证

中池低机位，53 度视场角，1920 × 1080，关闭垂直同步及帧率上限。旧版为 1.191，未纳入首版浮叶试作。每次采样 520 帧，去掉前 120 帧。每版合计 1,600 帧，下表单位为毫秒。

| 启动顺序 | 原版平均 | 新版平均 | 原版 P95 | 新版 P95 |
| --- | ---: | ---: | ---: | ---: |
| 旧、新、新、旧 | 15.032 | 15.423 | 16.787 | 17.332 |
| 新、旧、旧、新 | 13.836 | 14.506 | 15.654 | 16.525 |
| 合并 | 14.434 | 14.964 | 16.442 | 17.003 |

两组均有额外开销，合计平均增加 0.530 毫秒，P95 增加 0.561 毫秒。预热后最高帧耗从 24.302 升至 34.945 毫秒，均未超过 50 毫秒。预热期间最高记录为旧版 89.52、新版 109.18 毫秒。这组测量只覆盖浮叶近景。首版试作中有一次到采样第 319 帧仍未记录天空光照就绪，未采用试作的任何帧耗数据。最终版另行采样，八次均通过天空光照、机位和几何校验。

UE 5.9 开发版编译、两条键鼠路线、两次独立存档进程、四种终战、41 张全流程截图、3 组 C++ 与 241 项 Python 测试均通过。对照页可切换旧版与首版试作，右侧固定为最终版。单版和并排视频各解码验证 360 帧、12 秒。未制作发行包。

### 复测

编译开发版后在工程根目录使用未占用的采集目录。默认只读核验材质，附加 `-JinCiLianpanApply` 仅创建缺失的独立资源。使用 `-JinCiOldLianpan` 可单独查看 1.191 布局。逐帧检查使用 NumPy 和 Pillow。可附加 `--reference Saved/Puqing/Pair01/after.log` 核对基线网格。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/lianpan_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/baiyu_study.sh StudyA --lianpan
bash Tools/gate_sky.sh lianpan-bench PerfA
bash Tools/gate_sky.sh lianpan-reverse PerfB
python3 -B Tools/quanyi_check.py --lianpan Saved/Lianpan/StudyA --bench Saved/Lianpan/PerfA Saved/Lianpan/PerfB
```

## 1.191 蒲清 · 南院水面帧耗

[蒲镜](#1190-蒲镜--南院蒲草倒影)的贴水镜头中，旧扇影即使被网格倒影完全覆盖，也会计算三丛蒲草的方向、叶脉、颜色和风动。新材质仅在扇影参与混合时才走这条路径。四次倒影采样共用两组方位和仰角，保留原来的 120 个视图、穗头颜色、角度过渡与水面波形。仍然使用静态网格烘焙和近似风动。

- [南院材质](../Tools/puqing_water.py)将三座量泉池共有的朝向和区域判断固定下来，让编译器剔除北院、入口和中轴专用的分支。世界坐标、三池各自的树影、池底、碑面、睡莲及水波仍采用实景参数。
- [场景绑定](../Source/JinCi/TempleWalk.cpp)仅对中心位于 Y = −6940、X 分别为 −14220、−12650、−11080 厘米的刻度池启用。原材质保留，可用 `-JinCiOldPuqing` 对比。若移动或增设池子，须复核这些坐标以及材质分支的适用范围。
- 复用 `/Game/Pujing/T_PujingBank`。资源目录仅新增 `M_PuqingWater`，没有增加贴图、场景网格、碰撞或渲染相机。

### 同机位画面

Mac UE 5.9 Development，Metal，1280 × 800，每秒 30 帧。分别在玩家入口、西池水线、中池沿岸六米横移和东池俯视录制各 90 帧，另取北院控制图。逐帧检查铜杯、碑面、睡莲、植被与阴影状态。

逐像素计算新旧版 RGB 三个通道中的最大绝对差，范围为 0 至 255。三处水面样区里，所有帧都没有差值达到 8 的像素。下表取每帧的区域均值，再列出每个镜头中最大的那一帧。相邻帧变化取水面样区连续两帧 RGB 平均绝对差的第 95 百分位，横移一项包含相机运动。

| 镜头 | 单帧区域平均差的最大值 | 相邻帧变化 P95，原版 → 新版 |
| --- | ---: | ---: |
| 西池 | 0.22905 | 1.544 → 1.544 |
| 中池横移 | 0.11093 | 13.729 → 13.729 |
| 东池 | 0.03812 | 1.526 → 1.526 |

入口铜杯和碑面通过遮挡检查。新旧两版各 40 组植被网格、细节切换和阴影状态与上次蒲镜录制记录一致。北院控制图没有任一通道相差达到 10 的像素。

### 贴水性能

中池沿用 1.190 的机位与 55 度视场角，1920 × 1080，关闭帧率上限与垂直同步。每次启动采集 520 帧，剔除前 120 帧。两版各计 1,600 帧。只在同一轮对照内比较，表内以毫秒计。

| 启动顺序 | 原版平均 | 新版平均 | 原版 P95 | 新版 P95 |
| --- | ---: | ---: | ---: | ---: |
| 旧、新、新、旧 | 16.540 | 15.221 | 21.998 | 17.796 |
| 新、旧、旧、新 | 16.222 | 13.100 | 20.494 | 14.263 |
| 合并 | 16.381 | 14.161 | 21.524 | 16.851 |

预热后最高帧耗从 59.673 降到 39.597 毫秒，超过 50 毫秒的帧数从 1 减为 0。启动预热期间仍有峰值，旧版 94.53、新版 80.28 毫秒。两轮的平均和 P95 都下降，但首轮两次旧版平均帧耗分别为 19.933 和 13.147 毫秒，首轮新旧版中位数相差仅 0.008 毫秒。启动间波动较大，不能把合并均值的全部差异归因于材质，也不能推断全场稳定提速或卡顿消失。

UE 5.9 开发版编译、普通与潜行路线、两次独立存档进程、四种终战、41 张全流程实机截图、3 组 C++ 与 238 项 Python 测试均通过。本地查看页可切换 1.189 扇影、1.190 网格倒影与 1.191 专用材质，两条视频各 360 帧、12 秒。未制作发行包。

### 复测

在工程根目录编译开发版并使用未占用的目录名。默认只读核验材质与连线。只有缺少新材质时才使用 `-JinCiPuqingApply` 创建，原版资产须已存在。图像检查依赖 NumPy 与 Pillow，如存有 1.190 的同机位记录，可附加 `--reference Saved/Pujing/Pair01/after.log`。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/puqing_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/baiyu_study.sh StudyA --puqing
bash Tools/gate_sky.sh puqing-bench PerfA
bash Tools/gate_sky.sh puqing-reverse PerfB
python3 -B Tools/quanyi_check.py --puqing Saved/Puqing/StudyA --bench Saved/Puqing/PerfA Saved/Puqing/PerfB
```

## 1.190 蒲镜 · 南院蒲草倒影

在量泉池边蹲低观察，原水面把每丛蒲草压成一团暗色扇影，漏掉了高处的褐穗。沿用[泉漪的晋祠水色参考](#1125-泉漪--南院量泉池)，倒影形状取自本作[蒲纹的三排实机网格](GardenLife.md#1189-蒲纹--量泉池边的蒲草)。

- 西、中、东三池各导出 12 丛蒲草，每池 19,224 个三角面。以静水面为零点，离线裁去水下部分，按深度保留可见的叶片、细秆和穗头。每池取 8 个方位、5 个仰角，每个像素采样四次。120 个视图共享一张 4096 × 4096 的线性遮罩，分别存储叶秆覆盖率、穗头覆盖率和明暗。
- 水面沿波纹扰动后的反射方向求取与蒲草中心面的交点，再把同一交点投到四个相邻视图。穗头和叶秆分开着色，叶尖随风偏移，近水处减弱偏移。石沿遮挡和睡莲水线沿用莲隙。其余六池、鱼沼退水、铜杯和刻度碑保持原状。
- 该方法没有新增捕捉相机或运行时网格。斜角、远景和背向观察时会渐变回简化倒影。烘焙的是静态网格，横跨水面的长叶与穗头在大角度或强风下仍可能有位置偏差。水中风动是近似计算，无法逐叶同步。

### 实机对照

2026 年 12 月 18 日，Mac UE 5.9 Development，Metal。两版各录 360 帧，1280 × 800，30 帧每秒。入口、西池低机位、中池六米横移、东池俯视各 90 帧。第 115 帧可比较睡莲后方的穗尖，180 至 269 帧可观察横移。另拍两张北院控制图。

下表用相同水面区域计算相邻帧 RGB 平均绝对差的第 95 百分位，通道范围 0 至 255。第三列与第四列仅在同一机位内比较。横移包含相机运动，数值不能直接解释为闪烁幅度。

| 画面 | 区域宽 × 高 | 1.189 | 1.190 |
| --- | ---: | ---: | ---: |
| 西池 | 388 × 270 | 1.376 | 1.544 |
| 中池 | 650 × 282 | 13.224 | 13.729 |
| 东池 | 672 × 241 | 1.147 | 1.526 |

水面局部的帧间变化有所增加，东池最明显。三组未触发单帧突变检查。北院对照图中没有任一通道相差 10 以上的像素。入口铜杯与碑面通过遮挡检查。两版 40 组植被与 1.189 存档画面的网格记录一致，同路线远近细节和投影切换一致。

### 性能与回归

中池贴水固定镜头，1920 × 1080，关闭垂直同步和帧率上限。每次启动取 520 帧，去掉前 120 帧。下表以毫秒计。

| 启动顺序 | 原版平均 | 新版平均 | 原版 P95 | 新版 P95 |
| --- | ---: | ---: | ---: | ---: |
| 旧、新、新、旧 | 13.123 | 13.909 | 14.068 | 15.967 |
| 新、旧、旧、新 | 13.441 | 14.336 | 14.537 | 16.196 |
| 合并 | 13.282 | 14.123 | 14.442 | 16.114 |

两版各计 1,600 帧。新水面在此近景平均增加 0.841 毫秒，P95 增加 1.672 毫秒。预热后最高帧耗从 28.794 升至 68.221 毫秒，超过 50 毫秒的帧数从 0 变为 1。第二轮 GateNew2 的第 350 个样本记录到渲染线程耗时 64.82 毫秒，其中可见性事件等待 32.84 毫秒，下一行 GPU 计时为 72.46 毫秒。单次记录不足以将这次尖峰归因到具体着色器。预热阶段第 1 至 119 号样本峰值为旧版 155.74、新版 259.19 毫秒。后续优先检查全屏水面下的取样与可见性等待。

UE 5.9 开发版编译、两条键鼠路线、跨进程存档恢复、四种终战、41 张实机截图、3 组 C++ 和 237 项 Python 测试均通过。两条视频均解码验证为 360 帧、12 秒。本次未制作发行包。

### 复测

工程包含独立材质和遮罩，运行游戏不依赖本地中间文件。旧材质及新材质目录均列入 [打包配置](../Config/DefaultGame.ini)。使用空的导出目录、已编译的 JinCiEditor 和安装了 sharp 的 Node 环境，可在工程根目录复现遮罩。导出和烘焙都会拒绝覆盖已有输出。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
mkdir -p Saved/Pujing/stands
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -DisablePython \
    -JinCiCourt -JinCiQuantingBench -JinCiPujingBench -JinCiBench -JinCiVerifyBeds \
    -JinCiSerialBeds -JinCiOldPujing -JinCiPujingBake -benchmark -fps=30 -seconds=5 \
    -RenderOffscreen -windowed -ResX=1280 -ResY=800 -nosound -unattended -NoSplash -NoLiveCoding
node Tools/pujing_bake.mjs
node Tools/pujing_bake.mjs --check
```

[导入脚本](../Tools/pujing_import.py)默认只读，只有附加 `-JinCiPujingApply` 才会创建缺失资源。下列命令先读回图节点与连线，再通过实际游戏进程检查着色器和画面。选择未用过的采集目录名。图像检查依赖 NumPy 和 Pillow，可附加 `--reference` 指向 1.189 的 `after.log` 核对历史网格。

```bash
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/pujing_import.py" -unattended -nullrhi -nosound -nop4 -NoSplash -NoShaderCompile -NoLiveCoding
bash Tools/baiyu_study.sh StudyA --pujing
bash Tools/gate_sky.sh pujing-bench PerfA
bash Tools/gate_sky.sh pujing-reverse PerfB
python3 -B Tools/quanyi_check.py --pujing Saved/Pujing/StudyA --bench Saved/Pujing/PerfA Saved/Pujing/PerfB
```

## 1.188 莲隙 · 南院睡莲水线

在南院量泉第二座刻度池旁，贴近水面看花苞。原先细茎压着一块黑斑，花苞的倒影悬在下方，四片浮叶的外侧也有整圈宽黑边。沿用[泉漪](#1125-泉漪--南院量泉池)的晋祠水色参考，水线尺寸取自游戏里实际摆放的[睡莲模型](../Tools/quanting_lily.py)。

- 旧材质用半径 9 和 4 厘米的圆估算花和花苞接触水面的区域。新版按花茎穿过水面的位置和 0.72 厘米的局部半径计算接触阴影，另外沿反射方向估算花苞与水面之间那段细茎的倒影。
- 四片浮叶各自按朝向、扁度、半径和裂口角度计算水线。收窄边缘高光、弯月面和阴影，减弱贴叶处的细波。叶缘褶皱与花瓣仍用近似轮廓，未逐三角面追踪反射。
- 仅三座刻度池的 15 组睡莲使用新版水面。另外六池、量泉铜杯、鱼沼退水均沿用原方案。没有增加渲染相机或场景几何。若加载不到新版材质，回退到泉漪。开发版以 `-JinCiOldLianxi` 对照 1.187。

### 同机位检查

2026 年 12 月 18 日，Mac UE 5.9 Development，Metal。两版分别录制铜杯入口、三池斜视、睡莲近景和浅岸菖蒲，每个镜头 90 帧，共 720 帧，1280 × 800，每秒 30 帧。第 230 帧可对照花茎下的倒影和右下方的浮叶缺口。另拍两张北院对照图。场景回读确认三池材质绑定、九池反射轮廓、45 组无碰撞睡莲、40 组植被网格和投影切换记录。

睡莲近景中，花茎入水点周围 35 × 13 像素的 RGB 通道均值从 58.66 提高至 71.34。睡莲周围 385 × 134 像素内，连续 90 帧的相邻帧平均绝对色差取第 95 百分位，从 1.684 变为 1.793，未触发突变检查。画面左侧选取的开阔水域及北院对照图中，任一 RGB 通道差值达到 10 的像素占比均低于 0.001%。铜杯及三块碑面通过遮挡检查。

### 帧耗与回归

睡莲近景固定机位，1920 × 1080，取消帧率上限与垂直同步。每次启动采样 520 帧，剔除前 120 帧，新旧版各保留 1,600 帧。下表以毫秒计。

| 启动顺序 | 原版平均 | 新版平均 | 原版 P95 | 新版 P95 |
| --- | ---: | ---: | ---: | ---: |
| 旧、新、新、旧 | 11.527 | 11.561 | 13.041 | 13.069 |
| 新、旧、旧、新 | 12.023 | 11.547 | 13.177 | 13.069 |
| 合并 | 11.775 | 11.554 | 13.158 | 13.069 |

预热后最高帧耗从 15.26 毫秒升至 20.31 毫秒，两版均没有超过 50 毫秒的帧。第 1 至 119 帧内的峰值分别为 86.31 和 89.52 毫秒。两轮平均帧耗变化方向不同，未见持续回退，无法据此认定整体提速。

UE 5.9 开发版、普通与潜行两条路线、跨进程存档恢复、四种终战、41 张实机截图、3 组 C++ 和 235 项 Python 测试均通过。新版和并排视频分别解码验证 360 帧，时长 12 秒。未验证发行包。

### 复测

[材质生成脚本](../Tools/lianxi_import.py)根据[水线计算](../Tools/lianxi_water.py)检查独立资源 `/Game/Lianxi/M_LianxiWater`，默认只读。只有资源缺失且显式传入 `-JinCiLianxiApply` 时才从泉漪材质复制生成。图节点回读不检查平台着色器编译，仍须实机验证。编译开发版后使用新目录名依次执行，图像检查需 NumPy 与 Pillow。

```sh
bash Tools/baiyu_study.sh PairA --lianxi
bash Tools/gate_sky.sh lianxi-bench BenchA
bash Tools/gate_sky.sh lianxi-reverse BenchB
python3 -B Tools/quanyi_check.py --lianxi Saved/Lianxi/PairA --bench Saved/Lianxi/BenchA Saved/Lianxi/BenchB
```

## 1.178 回澜 · 第一渠的斜向水波

从山门沿石道走到第一道渠，向银杏一侧转身，沿水面望向院墙。1.177 在这个角度会出现成排的浅色横线。现在远处墙脚的倒影会被短波分开，前景仍能看见水下的石砾。沿用下文的晋祠水系和难老泉参考。波速、波长及水渠尺度按游戏镜头设计。

[水面材质](../Tools/huilan_water.py)从[浮杏](#1175-浮杏--第一渠的漂叶与水纹)复制出 `/Game/Piaoxing/M_HuilanWater`，14 个自定义节点只改动水波法线。原水波有一组等间距的波峰，低视角下小波纹渐隐后横带格外明显。新版让这一组波峰沿横向弯曲，再叠加三组不同方向的斜波。根据一个像素覆盖的水面范围逐渐混入斜波，最远处再次衰减，避免高频闪烁。离主路中线 540 厘米内保留原波形，540 至 780 厘米间平滑过渡。新增斜波在岸边减弱，最后仍按同一时间计算漂叶接触边和尾波。

[关卡](../Source/JinCi/TempleWalk.cpp)只在第一渠使用新材质。如果新材质缺失，会回退到原漂叶水面。第二、三渠、鱼沼退水、碰撞、关卡存档与交互范围不变。仍由材质近似倒影，不会实时反射经过的角色。资源已保存在原有强制打包目录内，UE Python 脚本默认只读核对，加 `-JinCiHuilanApply` 仅在目标资源缺失时创建。

### 实机取样

每版 33 张 1400 × 850 实机图，含游玩视角、8 个固定机位和间隔 0.1 秒的 24 帧低角度水面。三次采集均与 1.177 的 40 批植被网格哈希一致。

[图像检查](../Tools/huilan_check.py)取低角度画面左上起算 X 260 至 644、Y 250 至 420 的开阔水面。对 RGB 三通道取均值，减去各像素的时间均值，计算每一行平均变化的标准差与全部像素变化标准差之比。同一行大范围同时变亮时，比值会上升。该比值只用于同机位水波的比较。

| 取样 | 行均值与像素变化的标准差比 | 区域平均亮度（0–255） | 相邻帧平均绝对差 |
| --- | ---: | ---: | ---: |
| 1.177 | 0.257 | 121.45 | 0.99 |
| 初稿 | 0.384 | 119.98 | 1.34 |
| 定稿 | 0.174 | 121.10 | 1.06 |

初稿中宽波叠在一起，形成同步移动的暗斑。定稿缩短横向波长并降低波幅。逆流墨迹、漂叶俯视和第二道渠的两版图像，平均每个颜色通道的绝对差分别为 0.0034、0.0040 和 0.0033。玩家机位为 0.1224。

### 性能与通关

Mac 编辑器游戏进程，沿第一渠向院墙看，1920 × 1080。两组顺序相反，每版四次启动，每次 520 帧。去掉前 120 帧后各统计 1,600 帧。平均帧耗时从 10.17 增至 10.22 毫秒，P95 从 10.40 增至 10.81 毫秒，平均帧率从 98.36 变为 97.85。GPU 计时均值从 11.06 变为 10.36 毫秒，组间波动明显。

每轮在天空光更新后都有一帧超过 50 毫秒，已计入统计。另有一次新版启动的第 106 帧耗时 103.43 毫秒，其中可见性等待 82.93 毫秒，位于预热期。旧版和新版启动首段的峰值分别为 121.22 和 126.56 毫秒。

208 项离线测试、两条路线、两个独立存档进程、四种终战和 41 张实机截图均通过复测。未制作发行包。

在工程根目录使用尚未占用的目录名依次复测。旧版自动附加 `-JinCiOldHuilan`，图片检查需要 NumPy 和 Pillow。

```sh
bash Tools/quying_study.sh Pair03 huilan
python3 -B Tools/huilan_check.py Saved/Huilan/Pair03
bash Tools/quying_bench.sh Bench03 huilan
bash Tools/quying_bench.sh Bench04 huilan-reverse
```

## 1.175 浮杏 · 第一渠的漂叶与水纹

从渠尺跨过第一道渠，向左沿银杏树下的石沿走。先看石板上的[干叶](GardenLife.md#1174-落杏--第一渠树下与渠沿)，再低头看水里。贴水的一面颜色较深，扇缘偶尔泛光，两片叶子转动时会各自拖出细波。银杏和秋色沿用[王琼祠前古树的参考](GardenLife.md#1170-疏杏--山门第一道渠旁的银杏)，浅渠里的回流位置和叶片数量按游戏路线设计。

[浅渠](../Source/JinCi/TempleWalk.cpp)沿第一渠树侧布置 6 处回流，相隔 126 厘米，每处漂两片。12 片湿叶共用一个网格，合计 468 个顶点、600 个三角形。复用[地面叶片的扇形轮廓](../Source/JinCi/GardenLife.cpp)，将卷边高度降到原来的 46%。叶片不参与碰撞、导航和投影。没有新增逐帧更新的角色或物理浮体，玩家踩水不会推走漂叶。

[叶片与水面材质](../Tools/piaoxing_water.py)共用时间和位移公式。叶片围绕叶柄摆动、浮沉，水面按叶尖朝向和叶宽计算接触边。初稿在叶柄周围产生整圈波纹，看起来像持续落雨。定稿将波纹改成贴近叶缘的亮线和顺流散开的短尾波。第一渠中心 X 为 −27900 厘米，水面高 3594 厘米。仅在树侧横向偏移超过 26 厘米、Y 在 −1863 至 −1107 厘米之间计算近景水纹，随距离淡出。第二、三渠沿用原水面。若漂叶和水纹材质缺任一份，第一渠也回退至原水面并隐藏漂叶。

两个新材质随工程提交。[打包配置](../Config/DefaultGame.ini)包含 `/Game/Piaoxing`。在 UE 5.9 的 Python 命令行模式下运行 `Tools/piaoxing_water.py` 可只读核验图节点与连线，附加 `-JinCiPiaoxingApply` 只创建缺失的资源。实机复测使用 Mac 编辑器的游戏进程，未制作发行包。

### 实机对照与复测

- 1400 × 850 分辨率下各采集 33 张图，包括玩家视角、8 个固定机位和间隔 0.1 秒的 24 帧俯视序列。两片叶的画面质心净位移分别为 97.9 和 120.5 像素，最大单步位移分别为 5.5 和 6.6 像素。两片叶下游的水面变化均强于上游。逆流墨迹和第二渠机位均未检出新增叶色像素。
- 对照 1.174 的实际采集记录，室外 40 批植被的几何哈希一致，480 片地面落叶的接地检查通过。两条路线、两次存档进程、四种终战和 41 张实机截图通过检查。
- 在顺渠机位按相反顺序做两组对照。每版 4 次，每次 520 帧，去掉开头 120 帧后各保留 1,600 帧。平均帧耗时由 10.14 增至 10.18 毫秒，P95 由 10.46 增至 10.76 毫秒，平均帧率由 98.66 降至 98.21。GPU 计时由 11.04 变为 9.62 毫秒，原版两组读数有波动，不能据此认定提速。两版在天空光更新后仍有单帧峰值，旧版为 60.64 至 64.48 毫秒，新版为 58.19 至 66.00 毫秒，均计入统计。另有启动首段峰值，最高分别为 122.83 和 134.92 毫秒。205 项离线测试通过。

复测使用未占用的目录名，图像检查需要 NumPy 和 Pillow。脚本自动给旧版加上 `-JinCiOldPiaoxing`。

```sh
bash Tools/quying_study.sh Pair03 piaoxing
python3 -B Tools/piaoxing_check.py Saved/Piaoxing/Pair03
bash Tools/quying_bench.sh Bench03 piaoxing
bash Tools/quying_bench.sh Bench04 piaoxing-reverse
```

## 1.169 润坡 · 山门浅渠的出水坡面

站在第三道渠边，从铜条端头斜看水面。1.168 中沿水延伸的浅色长条，落在压顶石与水面之间露出的旧坡上。现在抬头能分辨石灯的暖色倒影，低头可以顺着石缝看见坡脚的湿痕。第一道渠背光时，石坡比上方压顶石更暗。取景延续下文的晋祠中轴和难老泉参考，水线高度依照游戏里的过水路线设定。

[TempleWalk.cpp](../Source/JinCi/TempleWalk.cpp) 以坡顶为零点。压顶石内缘往岸上退 5 厘米，水面外缘在向渠心 11 厘米处，水位低 6 厘米。给每块岸石接上五排、每排四个顶点的湿石面，从压顶石下 7 厘米处跨过坡顶，到渠内 16 厘米处收在水下。接缝沿用上方石块的宽度和材质随机值，临水处逐渐压暗。复用四个石岸材质分段，新增 228 片坡面、5,472 个三角面。顶点、法线、切线、三角面朝向及碰撞检查与压顶石共用。

保留原来的实体缓坡、136 个承托体、4,386 个批量实例和渠水材质。新表面没有独立的碰撞或投影。湿痕按当前固定水位设计，不会随水位动态移动。

### 同机位复测

1. `bash Tools/quying_study.sh Pair01 runpo` 在两次独立进程中分别拍摄 19 张 1400 × 850 实机图。两版都保留分块岸石，旧版附加 `-JinCiOldRunpo`。重跑时使用新目录名。
2. 在 NumPy 和 Pillow 环境运行 `python3 -B Tools/qushi_check.py Saved/Runpo/Pair01 --runpo`。第三渠 Sill 机位沿用 1.168 的斜向选区，RGB 均值超过 130 的像素从 8,125 降至 0。第一渠 Lip 机位背光石坡的 RGB 均值由 48.48 降至 27.29，标准差由 9.16 降至 6.24。该结果仅描述这两个选区。
3. Play 机位两处逆流墨迹与相邻水面的亮度差保持在 33.19 和 25.49。第二、三渠前景墨迹选区的亮度第 85 与第 10 百分位之差分别保持在 23.67 和 21.67。石灯倒影仍偏暖，灯旁浅水比渠心亮 12.02 个色阶。
4. 用 `bash Tools/quying_bench.sh Bench01 runpo` 和 `bash Tools/quying_bench.sh Bench02 runpo-reverse` 交替采样。第一渠西岸固定机位，Mac Metal 离屏渲染 1920 × 1080，每次去掉前 120 帧，保留后 400 帧。

| 第一渠西岸近景 | 渠石平均帧时间 | 润坡平均帧时间 | 渠石 P95 | 润坡 P95 |
| --- | ---: | ---: | ---: | ---: |
| Bench01 | 9.98 ms | 10.05 ms | 10.57 ms | 10.53 ms |
| Bench02 | 9.98 ms | 9.97 ms | 10.59 ms | 10.50 ms |
| 合并，每版 1,600 帧 | 9.98 ms | 10.01 ms | 10.59 ms | 10.51 ms |

固定机位平均每帧增加 0.03 毫秒，P95 下降 0.08 毫秒。新旧版都有个别慢帧，单次运行的最长帧时间介于 57 和 72 毫秒之间。该机位未覆盖移动和转镜。

合并 GPUTime 均值由 9.43 增至 11.21 毫秒。两轮 after1 的第 259 帧和第 248 帧分别记录 1,185.66 和 1,746.01 毫秒的 GPUTime，但对应 FrameTime 只有 9.17 和 9.40 毫秒。八次运行的 GPUTime 中位数均为 9.10 至 9.34 毫秒。表格保留全部有效帧，计时差异的原因待查。

## 1.168 渠石 · 山门浅渠的分块岸石

从山门走到第一道浅渠，向下看铜条两端。石缝从铜片接头向石道延伸。向岸边走，压顶石逐渐脱离铜条，石角有不规则的缺口，草根旁的石面带着青灰色湿痕。取景沿用下文的晋祠中轴和难老泉资料，压顶石的尺寸和排布由游戏通道宽度决定。

[石岸网格](../Source/JinCi/TempleWalk.cpp)覆盖三道渠的六段岸线。每岸长 49.8 米，中央 8 块按 1.3 米间距对齐横向铜片，两侧各 15 块，接缝沿岸错开最多 9 厘米。每块宽 20 厘米，用四圈轮廓刻出侧面、倒角和磨损，铜片下方减小坡度和缺角。原长条下沉，顶面降到 1.26 厘米，遮住缝底。复用庭院池岸的 [M_XiliBank](../Content/Xili/M_XiliBank.uasset) 和[石灰岩纹理采样](../Tools/xili_import.py)，石纹按世界坐标延伸。

四段石道各增加一个材质分段，228 块石共 19,152 个三角面。保留 318 片铜条、4,386 个批量实例和 136 个承托体。石块不增加碰撞和导航障碍，过水坡面保持原样。投影仍由下方的长条承担，水中倒影没有逐缝刻画。第三道渠贴水看向铜条端头时，水与石之间仍有一条偏亮的窄带。后续可单独检查出水坡面与水材质的交界。

### 同机位复测

1. 用 `bash Tools/quying_study.sh Pair01 qushi` 各拍 19 张 1400 × 850 实机图。旧版附加 `-JinCiOldQushi`，两版均检查顶点、法线、三角面朝向、碰撞和材质。重跑时更换输出目录名。
2. 在 NumPy 和 Pillow 环境运行 `python3 -B Tools/qushi_check.py Saved/Qushi/Pair01`。核对机位、渠尺、墨迹、界面和接缝。接缝与端头的铜面取样区均要求新旧版平均绝对色差低于 1 个 RGB 色阶。Joint 镜头沿石面和接缝各取 300 个像素，RGB 平均值之差从 6.66 增到 19.32。Sill 镜头临水选区内，RGB 均值大于 130 的像素从 8,089 增到 8,125，亮带仍在。
3. 用 `bash Tools/quying_bench.sh Bench01 qushi` 和 `bash Tools/quying_bench.sh Bench02 qushi-reverse` 按相反顺序交替采样。第一渠西岸固定机位，Mac Metal 离屏渲染 1920 × 1080，每次丢弃前 120 帧，保留后 400 帧。

| 第一渠西岸近景 | 沉铜平均帧时间 | 渠石平均帧时间 | 沉铜 P95 | 渠石 P95 |
| --- | ---: | ---: | ---: | ---: |
| Bench01 | 11.48 ms | 11.57 ms | 13.07 ms | 13.39 ms |
| Bench02 | 9.79 ms | 9.93 ms | 10.44 ms | 10.52 ms |
| 合并，每版 1,600 帧 | 10.63 ms | 10.75 ms | 12.58 ms | 12.91 ms |

两轮的平均帧时间都略有增加。合并后每帧多用 0.12 毫秒，P95 增加 0.33 毫秒。两轮之间的波动大于各轮版本间的差距，固定机位结果无法代表全程移动的开销。

## 1.167 沉铜 · 山门石道和渠岸压边

从第一道浅渠回望石灯，转身面向水镜台。石道两侧的铜线在阴影里呈暗褐色，向阳处仍能看见磨亮的边沿。靠近水面可以看到剪角、接缝和浅圆钉。渠尺刻度、路边菱形嵌饰、拓印台和石灯沿用原有配色。

取景沿用[《人民日报海外版》介绍的晋祠中轴游览方向](https://paper.people.com.cn/rmrbhwb/html/2024-10/08/content_26083990.htm)。三道浅渠与铜条属于游戏关卡设计，尺寸没有作为真实晋祠的测绘数据使用。

[铺地代码](../Source/JinCi/TempleWalk.cpp)拿掉 8 根纵向和 6 根横向的白盒金色长方体。四段石道原有的程序网格各增加一个材质分段，合计 270 片纵向铜条和 48 片横向铜条。每片有两颗圆钉，含倒角和钉头共 56 个三角面。石道纵条宽约 3.6 厘米，渠边横条宽约 4.1 厘米。转角处按压边石的外缘退让，最后一颗钉头露在石外。复用水镜台[旧铜材质](../Content/Wenjin/M_WenjinBrass.uasset)和[铜锈与磨损计算](../Tools/wenjin_water.py)，按世界坐标采样，长条不会把斑纹拉长。

批量实例由 4,400 减到 4,386，铜条另计 17,808 个程序网格三角面。沿途 1,834 块铺石、136 个承托体和行走碰撞保持不变。铜条不参与导航、碰撞和阴影投射。水面仍用澄砾材质的近岸简化反射，水中的细线不会逐颗呈现钉头或锈斑。

### 同机位复测

1. `bash Tools/quying_study.sh Pair02 chentong` 启动两个独立 UE 进程，各拍 15 张 1400 × 850 实机截图。旧版附加 `-JinCiOldChentong`。两版均启用网格校验，复测时需要换用新目录名。
2. 在 NumPy 和 Pillow 环境运行 `python3 -B Tools/chentong_check.py Saved/Chentong/Pair02`。核对机位、压边、灯影、渠尺和过水路线。接缝镜头在铜条共同顶面取样，RGB 均值从 107.49 降到 51.74，标准差从 2.23 增到 13.88，反映局部色调变暗且斑纹更明显。
3. 第二、三渠镜头取横坐标 500 至 1399、纵坐标 300 至 849 的矩形区域。红色通道大于 210、红蓝差大于 100 且红绿差大于 20 的像素分别由 4,756 和 8,432 降至 0。这个阈值只描述指定画面的亮金色区域，无法据此推断整条路线的视觉注意力。
4. 用 `bash Tools/quying_bench.sh Bench01 chentong` 和 `bash Tools/quying_bench.sh Bench02 chentong-reverse` 分别按旧、新、新、旧和新、旧、旧、新采样。在第一渠双墨迹机位用 Mac Metal 离屏渲染 1920 × 1080 画面，每次去掉前 120 帧，保留之后的 400 帧。

| 第一渠双墨迹近景 | 旧版平均帧时间 | 沉铜平均帧时间 | 旧版 P95 | 沉铜 P95 |
| --- | ---: | ---: | ---: | ---: |
| Bench01 | 13.46 ms | 13.37 ms | 15.03 ms | 15.67 ms |
| Bench02 | 13.32 ms | 13.39 ms | 14.83 ms | 14.90 ms |
| 合并，每版 1,600 帧 | 13.39 ms | 13.38 ms | 14.96 ms | 15.17 ms |

平均帧时间接近，沉铜版合并样本的 P95 高 0.21 毫秒。该结果只代表第一渠固定视角，不覆盖整段奔跑和转镜。

## 1.166 澄砾 · 山门浅渠的水下石砾

从山门石道向右看，第一道渠的斜坡上能看到浅色卵石和泥沙，渠心的水色更深。转向石灯，灯纸的暖光随水纹摇动。往水镜台走，三道渠按策划的顺序由清变浊，逆流墨迹分别有 2、5、9 道。[新华社《晋祠泉复流记》](https://www.xinhuanet.com/politics/20250812/0c8b820a66e749ba8ef0cfec204a09d4/c.html)记录了难老泉的清水、古木和石缝。这里借鉴泉水的色调，三道渠的尺寸、卵石和墨迹是游戏设计。

[水面材质](../Content/Chengli/M_ChengliWater.uasset)由[生成脚本](../Tools/chengli_water.py)从渠影版复制，替换折射、渠底及反光三个节点。[渠床模型](../Source/JinCi/TempleWalk.cpp)的水面低于铺石 6 厘米，最深处水柱高 30 厘米，两侧坡面水平延伸 60 厘米，落差 36 厘米。折射线分别与坡面和水平底面求交，取最近交点，采样范围限制在两端墙脚之间。材质按水下路径长度和每道渠的浑浊度分通道衰减透光。石砾的朝向、大小和泥沙覆盖由渠底坐标决定，远处淡化细小起伏。第三渠水色最浑，沿用旧版泥沙的散射近似，跳过卵石计算，保证逆流的墨迹能从背景中分辨出来。灯纸单独调整暖色反射，避免浅水绿调遮住灯影。

继续使用四张原有纹理，保留墨迹、波纹、古柏、石尺和院墙的投影。水面仍为不透明着色，水下石砾是材质细节，没有增加实体碰撞、场景抓取或人物倒影。只替换山门三道水渠，鱼沼退水和庭院长池沿用各自的材质。

### 新旧水面对照

同一 Mac 上使用 1400 × 850 离屏画面。两版均保留渠苔版完整草簇，沿途 4,400 件构件、136 个承托体。每版 10 个画面和 24 个固定镜头采样时刻。每 0.1 秒记录一次贴水镜头，与渠影版使用相同的院墙倒影范围。

| 画面测量 | 1.165 | 1.166 |
| --- | ---: | ---: |
| 第一渠清水区横向相隔 8 像素的平均亮度差 | 1.55 | 2.01 |
| 第一渠清水与近处墨迹的平均亮度差 | 31.43 | 29.81 |
| 第二渠前景墨迹区域的亮度跨度 | 25.33 | 23.67 |
| 第三渠前景墨迹区域的亮度跨度 | 21.00 | 21.67 |
| 石灯镜头浅岸与渠心的平均亮度差 | 9.33 | 12.43 |
| 灯纸倒影红色与蓝色通道的平均差值 | 34.70 | 29.95 |
| 贴水镜头相邻采样亮度变化第 99 百分位 | 19.33 | 17.67 |
| 相邻采样变化达到 12 个灰阶的像素比例 | 6.71% | 5.08% |

这些数值按截图 RGB 均值近似亮度，量程为 0 至 255。第二、三渠取包含近处墨迹及旁边水面的矩形区域，用亮度第 85 百分位减去第 10 百分位表示跨度。第一渠清水区能看到更多局部变化，前两渠墨迹对比和石灯倒影暖色略低于旧版。静帧结果只覆盖表中机位。

### 重建与验收

1. 在 UE 5.9 Python 命令行用 `-JinCiDetail -JinCiChengliApply` 运行 [chengli_water.py](../Tools/chengli_water.py)。只生成缺失的材质。去掉写入参数重新启动并回读，检查 14 个自定义节点、四张原纹理和古柏位置。首次渲染需要编译材质。
2. 运行 `bash Tools/quying_study.sh Pair04 chengli`，分别启用默认版和 `-JinCiOldChengli`。在装有 Pillow 与 NumPy 的环境运行 `python3 -B Tools/chengli_check.py Saved/Chengli/Pair04`。复测时替换为新目录名。
3. 关闭其他 UE 进程，依次运行 `bash Tools/quying_bench.sh Bench01 chengli` 和 `bash Tools/quying_bench.sh Bench02 chengli-reverse`。在第一渠双墨迹近景用 1920 × 1080 Mac Metal 离屏采样。Bench01 按旧、新、新、旧运行，Bench02 按新、旧、旧、新运行。每次去掉 120 帧预热后保留 400 帧，合并时保留慢帧。

### 第一渠双墨迹近景性能

| 样本 | 旧版平均帧时间 | 澄砾平均帧时间 | 旧版 P95 | 澄砾 P95 |
| --- | ---: | ---: | ---: | ---: |
| Bench01 | 13.82 ms | 13.71 ms | 16.08 ms | 15.86 ms |
| Bench02 | 14.39 ms | 14.32 ms | 16.83 ms | 17.57 ms |
| 合并，每版 1,600 帧 | 14.11 ms | 14.02 ms | 16.48 ms | 16.80 ms |

两版平均帧时间相近。合并样本中，澄砾的 P95 高 0.32 毫秒，平均 GPU 计时从 14.46 增到 15.51 毫秒。两组 P95 的变化方向不同，结果仅描述这个水面占比很高的固定机位。此前试制稿测得平均 22.43 毫秒，同组旧版为 19.02 毫秒。试制稿第三渠墨迹对比也偏低，未采用。最终版本改为远处和浑水跳过细石计算，上表只含最终版本及对应旧版数据。

## 1.163 渠影 · 山门浅渠的近岸倒影

越过山门第一道浅渠后回头，从拓印台对岸看向石尺。石尺和拓印台的轮廓从岸边伸向水面，石灯的暖光在水纹间断续出现。沿水面望向院墙，远处檐口的反光不再形成密集的亮暗硬边。贴水看向渠尾时，原先能从院墙下看见一道亮缝。[山门布置](../Source/JinCi/TempleWalk.cpp)给三道渠的南北两端各补了一块墙脚石，石底落到渠床，仍由原有墙体处理碰撞。

[浅渠材质](../Content/Quying/M_QuyingWater.uasset)从 Taigen 版水面复制。[计算脚本](../Tools/quying_water.py)只改三个节点。水面法线在倒影采样时随像素覆盖范围平滑，院墙与压边按投影高度变化量调节过渡宽度。近岸按反射方向选取一侧石灯，依据[石灯剖面](../Tools/quandeng.py)估算石座、灯笼和檐口。第一渠西岸额外投影[石尺](Prelude.md#1162-渠铭--山门石尺)和向北倾斜的拓印台。石灯、渠尺位置和形状都来自游戏场景，移动道具时须同步调整脚本。

水面沿用四张纹理、原有古柏投影、渠底折射、两层波纹和逆水墨迹。由山门至水镜台仍有 2、5、9 道墨痕。没有增加反射相机或逐帧场景抓取。近岸轮廓使用简化截面，接近平行渠岸的视角会逐渐淡出，人物与怪物没有动态倒影。实机开销见下方固定机位记录。

### 浅渠复测

- UE 5.9 Python 命令行以 `-JinCiDetail -JinCiQuyingApply` 运行 [quying_water.py](../Tools/quying_water.py) 补入缺失材质。去掉写入参数重新启动，核对节点和纹理。已存在的资产不会被覆盖。着色器在启用渲染的实机进程中编译。
- 编译后执行 `bash Tools/quying_study.sh Canal01`。每次使用新目录名。脚本分别运行当前版本和 `-JinCiOldQuying`，各拍摄 10 张实机画面和 24 张固定镜头的连续采样。旧版保留 1.162 渠尺。渠尺单独对照脚本锁定旧水面，以便隔离模型变化。
- 在有 NumPy 和 Pillow 的环境中执行 `python3 -B Tools/quying_check.py Saved/Quying/Canal01`。脚本核对机位、石灯光色、石尺与拓印台暗部、墙脚亮缝和水面动态。两版均有 136 个承托体，批量实例从 4,394 增至 4,400。
- Mac 实机以 1400 × 850、固定 30 帧时间步运行，每隔 3 帧取样一次。选取贴水镜头中横向 320 至 1239、纵向 406 至 629 的倒影区域。以每个像素 RGB 平均值作亮度近似，统计相邻样本变化达到 12 个灰阶的比例。该数据仅代表此机位，不能据此推算整场帧率。

| 同机位实测 | 1.162 | 1.163 |
| --- | ---: | ---: |
| 平均亮度 | 112.16 | 111.82 |
| 相邻样本平均绝对变化 | 5.34 | 3.48 |
| 绝对变化第 99 百分位 | 35.67 | 19.33 |
| 变化达到 12 灰阶的比例 | 15.59% | 6.71% |

### 第一渠固定机位开销

用 `bash Tools/quying_bench.sh Cost01` 依次运行旧、新、新、旧四次。Mac Metal 离屏渲染，1920 × 1080，关闭垂直同步和帧率上限。机位与第一渠双墨痕特写一致。每次记录 520 帧，舍去前 120 帧后以 [frame_report.py](../Tools/frame_report.py) 核对机位并合并每版的 800 帧。

| 实机版本 | 平均帧时间 | 帧时间 P95 | 平均 GPU 计时 |
| --- | ---: | ---: | ---: |
| 1.162 | 13.22 ms | 15.28 ms | 15.34 ms |
| 1.163 | 13.41 ms | 16.08 ms | 14.77 ms |

新版平均帧时间多 0.19 毫秒，P95 多 0.80 毫秒。四轮 GPU 均值在 12.39 至 17.97 毫秒之间，首轮旧版场景实例数也有波动。这组数据不足以判定 GPU 提速，仅用于跟踪同机位开销。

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
