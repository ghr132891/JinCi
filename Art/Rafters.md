# 高梁戏台 · 木伶与三悬索

[Blender 源文件](JinCi_Rafters.blend)　·　[UE 资源目录](../Content/Rafters)　·　[造型与导出脚本](../Tools/rafters.py)　·　[导入和回读](../Tools/rafters_import.py)

## 从梁廊辨认机关

木伶是游戏中的戏台机关偶。圆轮后的十四条木臂分两侧展开，胸前另有一双迎向水印的手。肘部以铜箍包住深色木轴，掌心和腕部有青绿嵌钉。垂眼戏妆、额心朱记和层叠羽冠构成脸部，朱绸与碧绸垂向裙侧。轮上光点、掌心和胸前的亮色水印把玩家视线引向中央。水滴和三道水纹沿用[地下水宫](Grotto.md)的图案。

飞天羽人的双翼由三层颜色相间的羽片构成，红色解缚结位于背部。三悬索共用同一个结绳模型，正反两面都有铜章，下方悬铃与流苏。配重保留相同的纹样，但轮廓更宽，双耳扣接悬点。如此在远处也能分辨玩家要靠近的悬索和中央落下的配重。配重与用于入殿准备的盘龙柱分别控制。

## 网格约定

单位为厘米。所有原点位于包围盒底面中心，正脸朝向 UE 本地 +X。悬索顶端比放置点高 285 厘米，挂接绳索时按实例缩放换算。下列面数按各一份源网格计算，总计 264,928 个三角面。

| 资源名 | X × Y × Z | 三角面 | 形态 |
| --- | --- | ---: | --- |
| SM_Puppet | 185.3 × 600 × 465 | 144,570 | 十六手木伶与背轮 |
| SM_Feather | 63.3 × 235 × 165 | 31,384 | 展翼羽人 |
| SM_Tassel | 87.7 × 110 × 285 | 47,646 | 双面绳结、铜铃与流苏 |
| SM_Counterweight | 236.9 × 250 × 240 | 41,328 | 青铜配重与顶环 |

四件模型各为一件静态网格，未绑定独立手指、木臂、羽翼和流苏骨骼。运动由游戏变换驱动，关卡另行管理交互与碰撞。采用线性顶点色，复用 Pilgrim 的 Silk、Bronze 和 Lacquer，Ritual 的 Inlay 和 Carving，以及 Grotto 的 Radiance。导入时不新增材质或自动凸包。

## 重建与校验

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
