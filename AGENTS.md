# 晋水崇影 · 生成与验收

开发新功能、制作资产或优化场景前，先查 [资源索引](RESOURCE_INDEX.md)。首轮只读相关性最高的 1–3 个文件或章节。大文件按标题或符号定位。缺少证据时再定向查找对应的调用点、导入链或测试。

```sh
python3 -B Tools/Skills/game-3d-pipeline/scripts/resource_index.py find 水面反射
```

索引是起点。先核对当前分支、未提交改动和实际使用的地图或资产。若旧资源不适配、成本过高或有更合适的实现，先说明替代方案、证据和影响，再按任务授权推进。引入新依赖前核实版本、平台、来源和使用许可。

制作流程见 [game-3d-pipeline](Tools/Skills/game-3d-pipeline/SKILL.md)。保留源文件和用户改动，实验输出使用独立的 `Saved/` 子目录。按同机位、同路线比较前后效果，区分生成、导入和实机验证。新增可复用入口或移动路径后，更新索引并运行 `resource_index.py check`。
