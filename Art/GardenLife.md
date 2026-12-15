# 山门与庭院植被

[AGardenLife](../Source/JinCi/GardenLife.cpp) 按山门至水镜台、两侧院落、主庭院三个区域布置植物，使用厘米坐标。每处种植带使用固定随机种子。树干、叶片和石块在创建时生成，读档和切换区域时保持相同位置。

- **山门与水镜台**　草束沿铺石外沿、渠边接缝和反照池两角生长。保留中间石道、渠尺、拓印台与倒字的视线。低矮松柏衬托原有大柏树，少量暖黄树冠标记转折。
- **北院**　水池角落有浮叶和菖蒲，蕨丛从台基与石缝向外伸。亭子两端坡道、听音砖和穿院石道留空。
- **南院**　草穗和浅色花灌木集中于水岸，三座小池外围用山石收边。两杯、石拱门与三块刻度碑前保留操作空间。
- **主庭院**　以既有古柏为主，只为献殿台脚、廊下与池沿补少量地被，避开桥面和退水区域。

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

游戏层通过 `Refresh(Approach, Enabled, Fast)` 控制显示。首次显示某一区域时在游戏线程同步生成，后续切换保留组件、复用网格。状态不变时直接返回。

| 场景 | Approach | Enabled | 首次显示时生成 |
| --- | --- | --- | --- |
| 山门、水镜台和南北两院 | true | true | `walk`，10 片种植带，40 组 |
| 直达献殿或从序章进入主庭院 | false | true | `court`，4 片种植带，8 组 |
| 室内等关闭时段 | 任意 | false | 无，隐藏所有已生成组件 |

每片种植带按近景草叶、中景石丛、枝叶遮罩、树皮合并，每类至多一个网格组件。主庭院已有大树，只生成前两类。四类中心裁剪距离分别以 49、76、127、127 米为基准，半径超过 20 米的长条批次增加相应余量。地被使用 `/Game/Qingbo/M_QingboLeaf`，树梢和树皮使用 `/Game/Detail/Materials/` 下的 M_Spray 和 M_Bark。枝叶遮罩沿 UV 从根部向梢端展开。外层颜色较亮，根部与石底用深色顶点模拟遮蔽。

首次构建时，每个区域为各层准备一组临时顶点和索引数组。容量按当前最大种植带预留，后续新增植物仍可继续扩容。每带使用独立随机种子。`SetProcMeshSection` 拷贝完成后，下一带会清空数组内容并重置包围盒，沿用已有容量。全部种植带完成后释放整组临时数组。叶片各段按弯曲方向和卷边计算法线。

不启用 Tick、碰撞、重叠事件、导航或距离场光照。精细档开启种植带投影，流畅档（`Fast=true`）关闭程序化植被投影。枝叶不会阻断移动、镜头和敌人视线检测。叶根 UV 的 V 为 1，叶尖为 0。负 UV 标明石块、花茎等固定部分。

## 核验

每个 `AGardenLife` 实例在首次创建各区时各记一条 `JC_GARDEN_ZONE`。从山门到献殿再返回的路线应依次仅出现 `zone=walk batches=40 triangles=822994`、`zone=court batches=8 triangles=62932`。直达献殿并停留时只应出现后者。`-JinCiBare` 跳过整层创建。两条日志都应有 `ready=1`。

`build_ms` 记录游戏线程本次构建的总耗时。紧随其后的 `JC_GARDEN_COST` 按种植带和网格分段累计，单位为毫秒。下列四项合计与总耗时可能有末位舍入差。

| 字段 | 计时范围 |
| --- | --- |
| `generate_ms` | 准备临时数组和按种植带生成几何 |
| `copy_ms` | `SetProcMeshSection` 整次调用，包括网格拷贝及组件内部更新 |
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
