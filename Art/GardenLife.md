# 山门与庭院植被

[AGardenLife](../Source/JinCi/GardenLife.cpp) 按山门至水镜台、两侧院落、主庭院三个区域布置植物，使用厘米坐标。每处种植带使用固定随机种子。树干、叶片和石块在创建时生成，读档和切换区域时保持相同位置。

- **山门与水镜台**　草束沿铺石外沿、渠边接缝和反照池两角生长。保留中间石道、渠尺、拓印台与倒字的视线。低矮松柏衬托原有大柏树，少量暖黄树冠标记转折。
- **北院**　水池角落有浮叶和菖蒲，蕨丛从台基与石缝向外伸。亭子两端坡道、听音砖和穿院石道留空。
- **南院**　草穗和浅色花灌木集中于水岸，三座小池外围用山石收边。两杯、石拱门与三块刻度碑前保留操作空间。
- **主庭院**　以既有古柏为主，只为献殿台脚、廊下与池沿补少量地被，避开桥面和退水区域。

## 1.52 泉汀 · 九座浅池

从水镜台沿石道向东走，先看两侧狭长反照池，再转到北院看亭柱与台基。走到南院三块刻度碑前，沿池边斜看睡莲。九座镶石边的池子使用各自的池心与长宽计算水色和倒影。三条水渠、纸上教学、献殿前的鱼沼和退水路线沿用原来的表现与规则。

- **花和浮叶**　每池五组，保留原花标中心。每组有四片开裂的浮叶、六片萼、三十瓣主花、十八根花蕊和一枚侧苞。45 组共用[一个网格](JinCi_QuantingLily.blend)和一个材质槽，按池位与序号改变旋转和尺寸。单组 3,964 个三角面，使用一个实例化组件。叶面单独展开，压低逆光下的硬亮折线，保留放射状叶脉。花茎从水下伸出，无导航、重叠事件或碰撞。
- **水面**　[浅池材质](../Tools/quanting_water.py)用两层不同方向的法线带动水纹。池岸附近的水色能看到泥沙纹理，浮叶边和水草根部有局部压暗。近处花冠、花苞用简化的椭球估算倒影。调整[摆放](../Source/JinCi/TempleWalk.cpp)或[叶盘](../Tools/quanting_lily.py)的中心和尺寸时，需要同步更新材质里的位置。墙、池唇、刻度碑和亭柱用简化轮廓，远处借用庭院环境图。不会映出移动人物、碑文字形或所有建筑细节。
- **岸边**　[地被材质](../Tools/quanting_leaf.py)将草叶、苔土、石面、花瓣分开处理。叶脉和卷边按像素覆盖范围淡出，叶尖受风，茎、石头与地面固定。两院大柏的枝叶模型沿用清波版。

### 实机复拍

在工程根目录执行。开发版加 `-JinCiOldQuanting` 可回看 1.51。单独加 `-JinCiSerialBeds` 保持新版外观并切回串行生成，供排查首次构建时间。两项控制均不写入存档。

```bash
bash Tools/quanting_study.sh before
bash Tools/quanting_study.sh after
node Tools/qingbo_compare.mjs --quanting --start=Bloom --focus=Bloom,Marker,Fern,Pavilion,Pool --check
bash Tools/qingbo_reel.sh --quanting
```

对照页在 `Saved/ArtReview/JinCi-Quanting-1.52.html`，短片在 `Saved/ArtReview/JinCi-Quanting-1.52.mp4`。14 组画面均从精细地图拍摄，复核机位、水位和 48 组种植带的网格、包围球与碰撞记录。校验将负值 UV 统一为固定表面，不比较材质分类编码。短片每镜 90 帧，每秒 30 帧，按固定步长录制。[性能记录](Performance.md)另用不限帧率的固定机位采样。

### 重建与回读

工程已含 [UE 资源](../Content/Quanting)。下列 Blender 命令将 FBX 和清单写入 `Saved/Quanting/mesh`，保留 Art 中的主文件。UE 命令默认只读，需生成缺失的资产时添加 `-JinCiQuantingApply`。输出文件存在时会检查已有资源。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/quanting_lily.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
for part in leaf water lily_import; do
  "$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/quanting_$part.py" -unattended -nullrhi -nosound -nop4
done
```

## 1.51 清波 · 山门与两院

从山门进场，先沿石道看柏树间透出的天空，再进北院看阶前花丛，最后绕到南院，贴近三座水池观察蒲穗。树位、台阶、听音砖与渠尺没有移动。殿北的周柏和撑天柏仍沿用原模型。

- **大柏**　[柏树源模型](JinCi_QingboCypress.blend)供 20 处树位共用。树身从 10 条根脊起势，28 根主枝逐次分出 140 根侧枝和 294 个末梢木叉。1,764 簇弧形鳞叶朝不同方向伸展。树高 16 米，摆放时按树位旋转并缩放。单株 30,370 个三角面，树皮和枝梢沿用殿北周柏的两种材质。最细的鳞叶边缘仍由透明遮罩裁出。
- **小树和灌木**　其余 21 株由 [GardenLife](../Source/JinCi/GardenLife.cpp) 分枝生成。树下有苔土、短草和零落的枯叶。灌木的枝条分别入土，主花和侧花落在不同高度。每朵花有弯曲的花瓣、花萼和花心。
- **草叶**　长水草、旱草和灌木叶分别沿长度分成 9、6、7 段，叶脊抬起，两边向外卷。叶根固定，末梢随风偏移约一厘米。叶片背光处透出黄绿色，近看能见叶脉，远处淡出细纹以减轻闪动。地被仅在精细阴影下投影。

### 复拍与重建

在精细地图运行 `bash Tools/jinci.sh play`，进入游戏后查看动态种植带。对照上一版可在开发版命令行加 `-JinCiOldQingbo`。同一开关同时切换树木、草花和[鱼沼水面](Detail.md)。两个版本都使用相同的水位和镜头。开发机可在工程根目录执行以下命令。

```bash
bash Tools/qingbo_study.sh before
bash Tools/qingbo_study.sh after
node Tools/qingbo_compare.mjs --start=Avenue --focus=Avenue,Flowers,Pool,Glint,BankHalf --check
bash Tools/qingbo_reel.sh
```

对照页在 `Saved/ArtReview/JinCi-Qingbo-1.51.html`，需要 sharp，自动检查还使用 Playwright。短片在 `Saved/ArtReview/JinCi-Qingbo-1.51.mp4`，由 macOS 上的 Swift 和 AVFoundation 编码，含 5 个 3 秒镜头。输出保存在本机。重新生成前请另存需要保留的同名文件。

工程已包含 [UE 资产](../Content/Qingbo)。下面的 Blender 命令可重新导出 FBX。UE 脚本默认只读，首次建立缺失资产时才加 `-JinCiQingboApply`。脚本会保留已经存在的同名资源。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/qingbo_cypress.py
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
for part in leaf water cypress_import; do
  "$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/JinCi.uproject" \
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
    -JinCiImportPilgrim -JinCiImportGrotto -JinCiImportSanctum -JinCiDetail \
    -run=pythonscript -script="$PWD/Tools/qingbo_$part.py" -unattended -nullrhi -nosound -nop4
done
```

## 1.19　树脚、石沿与门前

保留原来 41 处树位和树冠的随机序列。在主干周围加断续的苔土、短蕨和落叶。另在山门、水镜台、北院亭台和南院石沿布置 12 条种植带，靠石道一侧留矮草，后方成簇长出高蕨和小花。每处树根增 692 个三角面，每条种植带增 1,099 个，共增加 41,560 个三角面，仍合并在原来的 40 组里。主庭院地被不变。殿北的[周柏与撑天柏](Detail.md)是另一套静态网格，由精细地图中的老树位置确定。

## 接入和性能

工程模块与项目启用 `ProceduralMeshComponent`。生成 `AGardenLife` 后调用一次 `Build()` 检查共享材质，此时没有种植网格。`Ready()` 在初始化成功且所有已请求区域的组件数、注册、材质、分段与无碰撞状态都符合预期时返回 true。尚未进入的区域不参与检查。

游戏层通过 `Refresh(Approach, Enabled, Fast)` 控制显示。首次显示某一区域时在该帧完成网格生成与注册，后续切换保留组件、复用网格。状态不变时直接返回。

| 场景 | Approach | Enabled | 首次显示时生成 |
| --- | --- | --- | --- |
| 山门、水镜台和南北两院 | true | true | `walk`，10 片种植带，40 组 |
| 直达献殿或从序章进入主庭院 | false | true | `court`，4 片种植带，8 组 |
| 室内等关闭时段 | 任意 | false | 无，隐藏所有已生成组件 |

每片种植带按近景草叶、中景石丛、枝叶遮罩、树皮合并，每类至多一个网格组件。主庭院已有大树，只生成前两类。四类中心裁剪距离分别以 49、76、127、127 米为基准，半径超过 20 米的长条批次增加相应余量。地被使用 `/Game/Quanting/M_QuantingLeaf`，树梢和树皮使用 `/Game/Detail/Materials/` 下的 M_Spray 和 M_Bark。枝叶遮罩沿 UV 从根部向梢端展开。外层颜色较亮，根部与石底用深色顶点模拟遮蔽。

山门区域给每片种植带分配独立的随机种子和网格数组。十个任务并行生成顶点、索引和局部边界，不访问场景对象。游戏线程按原顺序等待各带完成，用 `SetProcMeshSection` 设置可见性与边界，在注册组件前转移两个数组的所有权。已完成的种植带可以在其余任务仍运行时开始注册。主庭院四片小种植带仍串行生成，复用临时数组并复制到各组件。叶片各段按弯曲方向和卷边计算法线。

不启用 Tick、碰撞、重叠事件、导航或距离场光照。精细档开启种植带投影，流畅档（`Fast=true`）关闭程序化植被投影。枝叶不会阻断移动、镜头和敌人视线检测。叶根 UV 的 V 为 1，叶尖为 0。负 UV 标明石块、花茎等固定部分。

## 核验

每个 `AGardenLife` 实例在首次创建各区时各记一条 `JC_GARDEN_ZONE`。从山门到献殿再返回的路线应依次仅出现 `zone=walk batches=40 triangles=822994`、`zone=court batches=8 triangles=62932`。直达献殿并停留时只应出现后者。`-JinCiBare` 跳过整层创建。两条日志都应有 `ready=1`。

`build_ms` 记录游戏线程本次构建的总耗时。紧随其后的 `JC_GARDEN_COST` 按种植带和网格分段累计，单位为毫秒。下列四项合计与总耗时可能有末位舍入差。

| 字段 | 计时范围 |
| --- | --- |
| `generate_ms` | 串行模式统计网格生成。并行模式统计提交任务与等待完成的游戏线程耗时，后台执行与注册可以重叠 |
| `copy_ms` | 写入组件的耗时。山门并行模式转移数组所有权，其余模式复制网格 |
| `register_ms` | `RegisterComponent` 在游戏线程的同步耗时 |
| `other_ms` | 网格重新定中心、组件创建与配置、临时数组释放、注册校验等剩余工作 |

评估首次进入时的停顿，应单独启动相同模式的进程，比较首次显示的帧。窗口渲染与 `-nullrhi` 分开统计，以上计时不包含后续独立渲染线程或 GPU 的执行时间。重访与切换画质不会重新生成。两区都访问过后，所有组件保留到该实例销毁。评估稳定帧时应预热后在同一机位对照。


## 1.7 采样

Apple M4、UE 5.9 Development、Metal 离屏 1280 × 720。前后各独立运行两次手柄路线，使用同一山门出生位置与 60 Hz 固定步长，记录首次创建的游戏线程耗时。

| 山门首次生成 | 第一次 ms | 第二次 ms |
| --- | ---: | ---: |
| 1.6 | 20.155 | 23.487 |
| 1.7 | 23.194 | 19.127 |

新版两轮的几何生成分别为 6.261 和 5.972 ms，分段拷贝为 5.026 和 3.289 ms，组件注册为 10.422 和 8.514 ms。两组总耗时区间重叠，样本不足以证明稳定提速。40 组植被的数量和 249,658 个三角面均未改变。
