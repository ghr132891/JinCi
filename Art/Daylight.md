# 山门与庭院的日光

[Daylight.cpp](../Source/JinCi/Daylight.cpp) 只在精细地图的游戏世界里调整现有日光、地面反光、天空光、高度雾和无界后期体积。原始数值见 [detail_light.py](../Tools/detail_light.py)。不改写地图，编辑器中未开始播放的视口仍显示原始布光。

| 参数 | 地图原值 | 山门、水镜台和两院 | 献殿和鱼沼 |
| --- | ---: | ---: | ---: |
| 日光俯角 / 方位 | 27° / 28° | 24° / 43° | 24° / 43° |
| 日光强度 | 6.78 | 7.60 | 7.60 |
| 反光 / 天空光强度 | 0.79 / 2.33 | 0.64 / 2.04 | 0.72 / 2.21 |
| 高度雾密度 / 起始距离 | 0.036 / 31.9 米 | 0.034 / 27.5 米 | 0.026 / 36.8 米 |
| 动态阴影距离上限 | 171 米 | 146 米 | 138 米 |
| 屏幕空间环境光遮蔽质量 / 半径 | 87 / 86 厘米 | 68 / 64 厘米 | 68 / 64 厘米 |

侧光让檐下和柱列的投影横过石路。按日光强度乘以太阳高度角的正弦估算，水平铺地下的直射光从约 3.08 变为 3.09。山门段比鱼沼高 36 米，两处共用日照方向，分别调整雾和补光。环境光遮蔽的范围收至柱脚和斗拱接缝附近。室外精细档最多三级级联，流畅档最多两级并将投影距离收至 98 米。室内还原地图的四级设置。画质档位和平台可能进一步限制实际质量。

## 对照方法

在项目根目录按次序运行，每次先关掉上一个窗口。两次使用相同的 1920 × 1080 窗口、地图、画质和取景脚本。采图会复用 `Saved/JinCi_*.png`，第二次运行前另存需要对比的图片。

```bash
ED="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -JinCiProof -JinCiLegacyLight -windowed -ResX=1920 -ResY=1080 -NoLiveCoding -nosound -ModelContextProtocolPort=8602
"$ED" "$PWD/JinCi.uproject" /Game/Maps/L_JinCi_Detail -game -JinCiProof -windowed -ResX=1920 -ResY=1080 -NoLiveCoding -nosound -ModelContextProtocolPort=8602
```

- 对照 Mountain、WaterStage、NorthGarden 的匾额、灯笼高光、纸偶面部和柏叶投影，再看 Start、High、Low 中屋檐暗部、柱脚和远处圣母殿的清晰度。
- 区域变化时，`JC_LIGHT` 记录山门 `approach`、鱼沼 `court`、梁廊 `loft`、正殿 `sanctuary` 或地图原光 `original`。水宫使用地图原光。1.18 的正殿压低日照与天空光，让金身、泉灯和墨潮边缘保留明暗层次。结局回望庭院和退出正殿时恢复室外档。若场景光源不齐，保留原布光并输出缺项。
- 每个游戏世界首次启用时查找已有组件，切换区域或阴影档位时写入，不新增投影灯、实时天空捕获或全屏效果。性能对照应另在相同画质和机位预热后测 GPU 帧时间，取景截图与固定步长跑图无法衡量性能收益。
