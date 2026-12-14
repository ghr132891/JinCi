# 水宫 · 异象与机关

[可编辑模型](JinCi_Grotto.blend)　·　[UE 资源](../Content/Grotto)　·　[场景生成](../Tools/grotto.py)　·　[导入与复测](../Tools/grotto_import.py)

## 读图

门梁和浮雕采用上方的水滴、下方的三道涟漪作为共同标志。水轮正面使用同一图案，低处靠近的玩家可以看到发光的铜圈。盲渊巨鲵的背印将水纹翻转到朝上的水平面，供站在高台上的玩家辨认落印位置。铜与青绿的配色延续[钟楼机关](Pilgrim.md)。水宫中的雕饰、机关与异象为游戏原创。

远看时，盲影的眼部被布带完全遮住，面颊留两滴冷光。背钟水鬼有一顶朱色笠帽，背后有带橙光的铜钟和两条红绸。盲渊巨鲵的轮廓取扁头、宽躯与侧扁长尾，前足四趾、后足五趾。两侧的褶皱和背部的疣粒沿躯干横截面布置。

### 退水时的伏地姿态

盲渊巨鲵的脚掌底面在模型局部 Z=0。池底同样位于第三层原点的 Z=0。原先退水后仍有 1 至 15 厘米的上下漂动。1.7 中，水位离模型起浮高度不足 36 厘米时逐渐收小浮动，退水后脚掌落地。中水位和高水位沿用原有高度，背印的位置、净化判定和回响时机不变。1.7 的整件网格保留作对照。用[固定近景](CharacterReview.md)中的 NewtProfile 对照足底，以 NewtHead 检查面部细节。

## 盲渊巨鲵精修版

[可编辑源文件](JinCi_NewtDetail.blend)与[生成脚本](../Tools/newt_detail.py)独立保存。造型参考 [JinCi 图板](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23、24 区的怪物海报。躯干以深褐斑纹、湿亮疣粒和横向皮褶表现伏在水底的巨鲵。头部有闭合的眼睑、鼻孔内缘、口角和垂须。四足带有弯曲的趾蹼，前四趾、后五趾，随躯干整体运动。

倒扣的残破方鼎深嵌于脊背。四只中空鼎足向上支出，倾角各异，破口与凸棱使侧影高低错落。鼎壁铸有成对的云雷回纹，深灰铜面散布青绿锈斑。鼎口周围的褐色沉积物与分枝筋络包住器壁，两侧垂下长短不同的残链。鼎、筋络与链条并入主体网格。鼎面中央留出一块菱形落印区，三道水纹约在局部 Z=132 厘米。高台俯视时以水纹辨认落点，最高的残足约在 Z=168.52 厘米。

### 三件装配

以下为 Blender 5.2.2 生成的静止尺寸，单位为厘米，坐标采用 UE 局部空间。三件合计 208,244 个三角面，装配后约 494.59 × 291.06 × 168.52。下文八件旧表保留原版数据，其中的 `SM_Newt` 与精修版分开使用。

| 网格 | X × Y × Z | 三角面 | 最低 Z | 材质槽 |
| --- | --- | ---: | ---: | --- |
| SM_NewtDetail | 395.59 × 291.06 × 168.52 | 165,110 | 0.00 | Lacquer、Carving、Bronze、Inlay、Radiance |
| SM_NewtJaw | 135.57 × 149.15 × 38.26 | 22,468 | 6.95 | Lacquer |
| SM_NewtTail | 160.00 × 72.65 × 77.03 | 20,666 | 3.58 | Lacquer |

UE 5.9 经典 FBX 导入器处理退化三角形后，主体、下颌和尾部分别为 165,058、22,467 和 20,666 面，合计 208,191 面。运行时使用[局部姿态计算](../Source/JinCi/NewtMotion.h)。落印提示环高 186 厘米。最大张颌角 5°，尾摆上限为干池 1.65°、游动 8.9°。预警最后 0.23 秒逐渐收颌，恢复期最后 1.8 秒加深呼吸。四种帧率的水位过渡、预警和恢复测试见[水宫离线测试](../Prep/UE59/test_undercurrent.cpp)。

三个原点同为 `(0, 0, 0)`，鼻尖朝 +X，足底贴 Z=0。装配时保持相同初始变换与统一缩放，保留颌和尾相对躯干的偏移。源文件的 `Hinge_UE_cm` 自定义属性及清单中的 `hinge` 记录局部铰点。给定铰点 H、局部旋转 R 和静止顶点 P，旋转后的顶点为 `H + R(P − H)`。直接旋转网格时可将相对平移设为 `H − R(H)`。

- 下颌绕 `(135, 0, 40)` 转动。UE 中负 Pitch 张口，建议常态在 0 至 −5° 之间变化。Blender 抽查对应的 0、−3、−5、−7、−9° 五个姿态。−5° 时离地约 6.23 厘米，−9° 时仍有 3.05 厘米。
- 尾部绕 `(−115, 0, 40)` 左右摆动。抽查 Yaw 为 0、±5°、±10° 的姿态，最低点均离地约 3.58 厘米。上述两组姿态均检查了关节处的网格重叠，基准为等比例原尺寸和平整池底。

### 材质和复现

FBX 保留 `Col` 线性顶点色与 `River` UV。三件的 Lacquer 槽统一绑定 `M_NewtSkin`，在静态网格自身的局部坐标上叠加斑纹、细孔和湿润高光。Bronze 槽绑定 `M_ChasedBronze`。Carving 与 Inlay 沿用原有 Ritual 材质，Radiance 沿用水宫发光材质。Blender 预览展示基础配色与造型，实际高光和发光以 UE 为准。

在工程根目录运行以下命令。脚本从几何参数重新构建，手工修改过的源文件需要另行保存并单件导出。命令生成 `Saved/Atelier/SM_NewtDetail.fbx`、`SM_NewtJaw.fbx`、`SM_NewtTail.fbx`。清单及四张预览保存在 `Saved/Atelier/newt/`。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --preview
```

`Newt.png` 查看整体与足底，`Face.png` 查看闭口细节，`Jaw.png` 和 `Open.png` 查看张口与摆尾。追加 `--quick` 可仅更新低采样预览。首次创建独立源文件时追加 `--publish`，脚本会保护已存在的同名 .blend。精修版 UE 导入和验收步骤见[角色近景复核](CharacterReview.md)。

## 原版八件的尺寸与约定

UE 单位为厘米。下表八件原始网格的原点都在包围盒底部中心，前向为本地 +X。门洞沿 Y 轴展开，净宽 460，高 420。水轮面朝 +X，轴心在本地 Z 126。下表按源网格各一份计算，总计 240,438 个三角面，未计关卡重复放置。

| 静态网格 | X × Y × Z | 三角面 | 识别特征 |
| --- | --- | ---: | --- |
| SM_Newt | 480.9 × 290.1 × 140.1 | 53,478 | 盲渊巨鲵，背印在原点上方 |
| SM_Shade | 74.5 × 97.9 × 169.8 | 12,606 | 盲影，蒙眼与水纹垂带 |
| SM_Chime | 118.5 × 114.4 × 184.7 | 19,326 | 背钟水鬼，朱笠与暖光 |
| SM_Pump | 118.2 × 191.3 × 221.7 | 43,676 | 双轮缘、十六叶斗、铜印轴心 |
| SM_Cup | 93.2 × 93.2 × 73.0 | 11,064 | 铜鎏金量杯，莲瓣边缘 |
| SM_Arch | 190.1 × 620.0 × 516.0 | 61,856 | 双面石门，深度包括两面挑灯 |
| SM_Lamp | 82.8 × 82.8 × 170.0 | 11,668 | 石灯与四角翘檐 |
| SM_Stele | 51.3 × 370.0 × 420.0 | 26,764 | 线刻云山与水纹浮雕 |

每个对象单独导出 FBX，使用线性顶点色。复用 Pilgrim 下的 Silk、Lacquer、Bronze、Carving、Stone、Inlay，新增 M_Grotto_Radiance 用于灯芯、钟缝和细小发光标志。网格没有自动凸包碰撞，门洞通行与交互判断交给关卡逻辑。当前为整件静态网格，异象的姿态、游动和转向可通过运行时对象变换表现。原始 SM_Pump 保留为合体参考，运转时使用下文拆出的两件。量杯的装饰水面固定，量水数值看交互界面。

## 从原版源文件复现

在工程根目录运行下列命令。预览会写入 Saved/Grotto，生成八个 FBX、parts.json、组合预览 Grotto.png 与巨鲵特写 Newt.png。仅首次生成新源文件时才加 `--publish`，脚本保护已存在的 .blend。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/grotto.py -- --preview
```

若已有 Content/Grotto，直接使用下列只读检查。若在空目标初始化，先准备好原有 Content/Pilgrim 和已编译的项目模块。将最后一行的 `-JinCiCheckGrotto` 改成 `-JinCiImportGrotto` 进行一次导入，然后用原命令重新加载验证。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -JinCiImportPilgrim -ModelContextProtocolPort=8625 \
  '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False' \
  -run=pythonscript -script="$PWD/Tools/grotto_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -JinCiCheckGrotto
```

2026 年 12 月 14 日在 Blender 5.2.2 输出了两张预览。重新打开 .blend 后核对了 8 件模型的尺寸、三角面数、材质槽、顶点色和 UV。UE 5.9.0 独立导入后由另一进程回读。日志给出 JC_GROTTO_IMPORTED 和 JC_GROTTO_READBACK。两次都核对了 8 个网格、7 个材质引用、底部轴心和包围盒。回读还核对了 LOD0 的材质分区数量。

## 可运转的排水轮

[独立源文件](JinCi_Pump.blend)从原始 SM_Pump 拆出两件，保留线性顶点色、UV 与原材质。每台机器使用一套分件。原始合体留在资源目录，不在同一位置叠放。

| 网格 | 局部原点 | 三角面 | 用途 |
| --- | --- | ---: | --- |
| SM_Mount | (0, 0, 0) | 11,612 | 石基、支架、贯通轴与固定印记 |
| SM_Rotor | (0, 0, 126) | 32,064 | 双轮缘、叶斗、轮辐与铆钉。绕本地 X 旋转 |

以机身底面中心作基准，两者保持同一缩放和初始朝向。轮体枢轴沿机身局部 Z 轴抬高 126 厘米。若使用 1.16 倍统一缩放，世界空间抬升为 146.16 厘米。沿 X 轴的自转对应 UE 的 Roll。Blender 重新打开分件源文件后每隔 10° 旋转采样一圈。源尺寸下轮缘半径约 95.68 厘米，底座上表面高 29 厘米，最小间隙约 1.32 厘米。

用 [拆分脚本](../Tools/grotto_pump.py)从原始 .blend 重新生成 FBX 和材质清单。脚本按互相独立的几何岛划分旋转件与固定件，核对旋转半径和拆分前后的三角面总数。首次独立生成 .blend 时可追加 `--publish`。

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P Tools/grotto_pump.py
```

先确保原始 SM_Pump 已存在。在上节 UE 命令中将脚本名改为 [grotto_pump_import.py](../Tools/grotto_pump_import.py)。导入开关只允许新增两个指定网格，目标已存在时会提前退出。核验开关检查两件的尺寸、原点与材质绑定。独立导入与复读均通过，日志分别为 JC_PUMP_IMPORTED 和 JC_PUMP_READBACK。
