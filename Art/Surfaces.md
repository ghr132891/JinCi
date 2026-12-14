# 晋祠庭院材质

打开 `/Game/Maps/L_JinCi_Surface`。在内容浏览器的 `Courtyard` 下查看 Geometry、Materials、Textures。材质和贴图均已存入 UE 资源包，试玩不需要 Blender、Python 或 Saved 中的缓存。原始白盒、第一版建筑地图和展示用 .blend 与 .glb 保持原样。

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
