# 高梁戏台 · 木伶与三悬索

[Blender 源文件](JinCi_Rafters.blend)　·　[UE 资源目录](../Content/Rafters)　·　[造型与导出脚本](../Tools/rafters.py)　·　[导入和回读](../Tools/rafters_import.py)

## 1.9　倒悬在梁下的千手木伶

[木伶源文件](JinCi_Muling.blend)　·　[UE 网格与材质](../Content/Loom)　·　[分件与组装](../Tools/muling.py)　·　[解索与坠落](../Source/JinCi/MulingPose.h)

对照 [JinCi FigJam](https://www.figma.com/board/PNWXKxLCyifCOk1F9SKIZC/JinCi?node-id=0-1) 第 23、25 区，先把重心放回梁下。拱背在上，额头向前探出，开裂的面具垂向天井。细长木臂从背脊向两侧伸展，肘下悬着经幡与风铃。昏暗的眼缝、微笑的嘴角和青铜冠从玩家站立的高度也能看到。

游戏取六对臂，保留中庭两侧红色绳结的视线。经幡上的图案取自游戏的水滴、三道水纹与门框。配重采用较窄的立式盘龙鼓，和东侧设柱机关分开。梁廊沿用日照场景，原画深暗的殿内气氛、倒爬换位和逐指抓握尚未实现。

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
