# 水宫 · 异象与机关

[可编辑模型](JinCi_Grotto.blend)　·　[UE 资源](../Content/Grotto)　·　[场景生成](../Tools/grotto.py)　·　[导入与复测](../Tools/grotto_import.py)

## 读图

门梁和浮雕采用上方的水滴、下方的三道涟漪作为共同标志。水轮正面使用同一图案，低处靠近的玩家可以看到发光的铜圈。盲渊巨鲵的背印将水纹翻转到朝上的水平面，供站在高台上的玩家辨认落印位置。铜与青绿的配色延续[钟楼机关](Pilgrim.md)。水宫中的雕饰、机关与异象为游戏原创。

远看时，盲影的眼部被布带完全遮住，面颊留两滴冷光。背钟水鬼有一顶朱色笠帽，背后有带橙光的铜钟和两条红绸。盲渊巨鲵的轮廓取扁头、宽躯与侧扁长尾，前足四趾、后足五趾。两侧的褶皱和背部的疣粒沿躯干横截面布置。

### 退水时的伏地姿态

盲渊巨鲵的脚掌底面在模型局部 Z=0。池底同样位于第三层原点的 Z=0。原先退水后仍有 1 至 15 厘米的上下漂动。1.7 中，水位离模型起浮高度不足 36 厘米时逐渐收小浮动，退水后脚掌落地。中水位和高水位沿用原有高度，背印的位置、净化判定和回响时机不变。当前仍使用完整网格。用[固定近景](CharacterReview.md)中的 NewtProfile 对照足底，以 NewtHead 检查面部细节。

## 尺寸与约定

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

## 从源文件复现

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
