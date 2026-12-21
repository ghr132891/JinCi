# 按缺口选工具

## 环境或外部依赖变更

1. 只读核对 OS、架构、CPU、GPU、图形后端、显存或统一内存、内存、可用磁盘、引擎与 DCC 版本、编译链和项目插件。Apple Silicon 的统一内存只算一次。区分已安装、可执行和已通过项目实测。
2. 对每个缺口先给现有方案，再选一个最低成本的替代。按任务查上游文档、发行版、平台支持与许可，记录网址、版本、日期及证据。不要从演示推断引擎插件或编造接口。无法证实的条件列为待核。
3. 给出环境结论、最小工具集、不选其他工具的原因、安装步骤、峰值额外空间与卸载办法。空间计入下载包、解压、模型权重、构建缓存、转换副本及安全余量，缺数字就注明。新安装按用户已有授权执行，未授权时先确认方案。核实后再把实际命令写入项目使用说明。
4. 代码、第三方依赖、数据、模型权重、生成结果、素材分开核对。记录来源、许可原文、商用与再分发范围、署名、是否允许修改或训练。免费可下载不能推出可打包分发。涉及付费、商业许可或外传项目前说明费用、上传内容、接收方和保留风险，确认授权范围。优先本地或用无敏感数据的最小样本。
5. 本地资源不足时先考虑减小样本、离线烘焙或已有资产，再考虑在线方案。需要 CUDA 的工具先核实硬件和后端，切勿直接套用文章给出的安装命令。导入引擎前完成一次格式往返测试。

## 候选目录

以下是用户提供的调研线索，尚未逐项核实，也不表示本项目已安装或已获授权。只打开与当前缺口有关的官方页面。

| 缺口 | 候选与筛选依据 |
| --- | --- |
| 第一人称手部、角色原型 | [Handcraft](https://kevintngo.github.io/handcraft/)、[Humanoit](https://github.com/azakhary/humanoit)。核对骨架层级、导出格式和镜头视角。 |
| 第三人称绑定、动作 | [Mesh2Motion](https://mesh2motion.org)、[AccuRIG](https://actorcore.reallusion.com/auto-rig)、[Mixamo](https://www.mixamo.com/)、[SkinTokens](https://github.com/VAST-AI-Research/SkinTokens)。先做一个弯肘和一轮步态的往返测试。 |
| 写实表面、HDRI、模型 | [Poly Haven](https://polyhaven.com/)、[ambientCG](https://ambientcg.com/)、[3D 资产目录](https://github.com/ToxSam/open-source-3D-assets)。逐项核验实物尺度、贴图通道、许可和来源。 |
| 图像生成三维 | [TRELLIS.2](https://github.com/microsoft/TRELLIS.2)。先核对显存和后端，再查拓扑、UV、碰撞和生成结果权利。 |
| 水体、间接光 | [Tidewater](https://github.com/dgreenheck/tidewater)、[Speedball GI](https://github.com/norio/speedball-gi)。先判定海面还是浅池。跨引擎只提炼适用原理，另查移植成本。 |
| Web 3D 或 Godot 的实现样例 | [Three.js 示例](https://threejs.org/examples/)、[Godot 示例](https://github.com/godotengine/godot-demo-projects)。对齐项目版本与渲染后端。 |
| 关卡、灰盒、低模 | [LDtk](https://ldtk.io/)、[Tiled](https://www.mapeditor.org/)、[TrenchBroom](https://trenchbroom.github.io/)、[Blockbench](https://www.blockbench.net/)。先试一间房的坐标、碰撞和导入链。 |
| 压缩、渲染诊断 | [glTF Transform](https://gltf-transform.dev/)、[RenderDoc](https://renderdoc.org/)。先核对资源格式和捕帧后端，Metal 项目优先验证现有分析工具。 |
| 音效 | [Sonniss](https://sonniss.com/)、[Freesound](https://freesound.org/)。检查具体素材包、作者、署名、分发与模型训练限制。 |
| 生成流程和玩法参考 | [3D Skills](https://github.com/zhuyansen/awesome-3d-skills)、[Claude Game Pipeline](https://github.com/msveshnikov/claude-game-pipeline)、[Game Programming Patterns](https://gameprogrammingpatterns.com/)、[Red Blob Games](https://www.redblobgames.com/)。先审核脚本、权限和适配成本，勿直接执行仓库里的自动化。 |
