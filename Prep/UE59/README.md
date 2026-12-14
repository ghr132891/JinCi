# JinCi ｜ GitHub 案例解析与 UE 5.9 接入准备

2026-12-14 · macOS / Apple Silicon · 对应[鱼沼祭宫关卡解读](../../JinCi-UE5-关卡解读.md)

**建议先用 Codex 连接 UE 5.9 自带的 Unreal MCP，配合 C++ 规则、蓝图场景和编辑器 Python。** 第一轮以献殿视角的高低水位对照为验收目标。先验证能连对工程、能读回修改、能在游戏中走通，再决定是否增加第三方插件。下述 AI 都用于制作与验证，玩家运行游戏时无需连接语言模型。

## 1　GitHub 的实战证据

区分三类证据。工程仓库可以查看源码、配置或资产。开发日志适合了解作者的具体做法和失败经验。接入工具只能说明接口能力。以下未在本机复现第三方游戏，记录中的构建成绩均来自原作者。

### A　最接近本机平台的三个 5.9 项目

[chongdashu/unreal-5.9-skill](https://github.com/chongdashu/unreal-5.9-skill#the-games-it-built) 记录了多个实际游戏。作者公开的是方法、脚本和游戏链接，未公开这些游戏的完整工程。[启动记录](https://github.com/chongdashu/unreal-5.9-skill/blob/main/.claude/skills/unreal-5-9/references/setup-and-lifecycle.md) 中的 Mac 验证环境是 M4 Max、UE 5.9.0 CL 60351404，与当前 M4、CL 61469031 有差异。

| 项目 | 具体做法或教训 | JinCi 采用方式 |
|---|---|---|
| Rooftop Rally | 先用基础体块、可模拟输入和规则检查完成对局，再导入角色、运动、声音和 UI。打包后出现过编辑器中没有的材质显示问题 | 用引擎基础形体做桥、池、门、走廊。首批带材质构件导入后，提前检查一次 Mac 开发包 |
| One More Take | 跑酷场景里需要不断调整灯光、输入和节奏，多次编辑、重启会干扰正在试玩的人 | 对 UE 写操作串行排队。先确认是否正在试玩，测试用独立地图，不强制关闭他人的编辑器 |
| Sweeper Keeper | 有庭院、池水、风格化材质和程序化布局，记录了水面与不同构建效果的复查 | 将黑水外观、通行判定、水位进度分离。同一相机检查高水遮桥、低水露桥、桥下入口与风眼的可读性 |

具体查看 [MCP 通信实现](https://github.com/chongdashu/unreal-5.9-skill/blob/main/.claude/skills/unreal-5-9/scripts/uemcp.py) 和 [可驱动测试方法](https://github.com/chongdashu/unreal-5.9-skill/blob/main/.claude/skills/unreal-5-9/references/drivable-game.md)。值得借鉴的是把输入、可观察状态和画面对应起来。比如钟楼交互结束后，除了接口返回成功，还应读到低水位、门锁解除、入口和风眼可用，并看到玩家确实通过了门。

### B　HypeCubeJam ｜ UE 5.9 的 C++ 与完整流程测试

[mariuz/HypeCubeJam](https://github.com/mariuz/HypeCubeJam) 是作者用 Claude Code 协助完成的 3D 多人游戏，公开 C++、配置和测试，部分第三方美术、声音资源不在仓库中。它把空间连接与布局生成从 UE 世界中抽出，同一个种子生成相同布局，可比较校验值。

阅读了实际的 [playthrough.py](https://github.com/mariuz/HypeCubeJam/blob/main/docs/tools/playthrough.py)。它会启动独立进程，分别采集日志，从带事件名和字段的记录中检查场景结果，通过退出码报告成败。支持无渲染跑规则，也支持检查打包程序。脚本包含 Windows 路径，直接照搬无法验证本机 Mac 构建。

**本次已经采用其拆分思路。** [FishPondRules.h](FishPondRules.h) 只描述状态、事件和允许的路线，不依赖 UE 世界。低水后无论先完成哪条分支，主门始终可达，奖励分别记录。后续 UE 中需要把规则与真实碰撞体、角色位置和事件相连。模拟器算出“门开”仍可能遇到残留碰撞，所以还要验证角色穿过门后触发区。

### C　Embermere ｜ 最接近 JinCi 制作流程的 RPG

[disbitski/embermere-rpg](https://github.com/disbitski/embermere-rpg) 使用 Codex、Unreal MCP 和 Blender MCP。其 [工程描述](https://github.com/disbitski/embermere-rpg/blob/main/Embermere.uproject) 明确是 5.8，列有运行时模块、ModelContextProtocol、AllToolsets、PythonScriptPlugin、EnhancedInput。它保留玩法规则，把建筑、NPC 外观等做成可替换资产。作者的 [开发日志](https://github.com/disbitski/embermere-rpg/blob/main/JOURNEY.md) 记录了 HUD 对象存在但实际界面空白、热更新后编辑器仍只发现旧测试等具体问题。

迁移到晋祠时，先给门、风场和水闸稳定的标识与碰撞边界。斗拱、屋瓦、桥墩可以替换，机关关系和出生点不应随模型一起被重建。新资产先看比例、朝向、轴心、材质、碰撞和站立面，再进入主地图。模型导入后重新检查献殿至屋面的第一跳与退水后的过桥路径。该项目绑定的 Xcode 和端口属于其本机环境，不继承。

### D　两个可检查工程和两个开发日志

| 来源 | 作者实际展示的结果 | 对鱼沼的启示 |
|---|---|---|
| [rhyolyn/unreal_mcp_tester](https://github.com/rhyolyn/unreal_mcp_tester) · UE 5.8 蓝图实验 | Claude Code 生成场景、材质和球体运动逻辑。第一次因组件为 Static 无法运动，切为 Movable 后生效。节点布局经过人工整理 | 对门叶、平台、水面在 PIE 中测开始和结束变换，检查组件可移动性，避免庞大的自动生成蓝图 |
| [protektiq/firstproject](https://github.com/protektiq/firstproject) · UE 5.8 Windows | 60 秒小游戏，C++ 承担规则，蓝图放资产和可调参数，仓库有 MCP 配置、测试与重开流程 | 先做能从失败回到起点的小循环，重试时检查落水计时和平台位置。其 MCP 配置只证明支持 AI 辅助编辑，无法证明全游戏由 AI 生成 |
| [Banned Lab 制作日志](https://gist.github.com/waterhan0493-tech/836d05ece0a2fc1e4291aab17b6a99f2) · UE 5.8 | Blender 生成构件，编辑器脚本按 CSV 和 JSON 布置房间。出现过模型比例错误、PIE 中导入不完整、重复保存未改变资产等问题 | 组件清单保存单位和稳定 ID。重复运行时只更新变化项。先故意断开一处机关验证测试能正确失败 |
| [Cut Loose 制作日志](https://gist.github.com/spragginsdesigns/ba720ac8c82c015e313ea02897a472af) · UE 5.8.2 | 运行时场景变化同时影响碰撞。布局验证通过后仍需真人完整跑过打包关卡 | 桥面可见、碰撞可走、玩家知道路在哪是三个不同验收项。最后一项需要从玩家相机和真实试玩判断 |

### E　为什么先用引擎原生接口

[Flopperam 的建筑工具](https://github.com/flopperam/unreal-engine-mcp) 展示了按整段建筑生成城镇、桥梁和楼梯的做法。可借鉴“生成一段带柱廊的回廊”这种批处理，而具体的晋祠开间、斗拱和屋面关系要由自己的构件定义。其 [旧版 Mac 接入说明](https://github.com/flopperam/unreal-engine-mcp/blob/main/LOCAL_SETUP.md) 涉及改引擎 SDK 配置。本机 5.9 的版本范围已覆盖 Xcode 27.2，未做此类改动。

[Hayba](https://github.com/zajalist/hayba) 的 5.9 发布安装流程以 Windows x64 为目标。[IvanMurzak 示例工程](https://github.com/IvanMurzak/Unreal-MCP-Example) 演示单独安装第三方插件的最小接入条件。二者都不能直接证明当前 Mac 需要额外插件。首版保留原生接口，遇到明确能力缺口后再评估具体扩展。

## 2　本机与接入方式

| 项目 | 已确认 | 仍需验证 |
|---|---|---|
| Mac | Apple M4、24 GiB、macOS 27.2、arm64 | [Epic 的 Mac 要求](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine)列出最低 16 GB、建议 32 GB。初期只开一个编辑器，先测核心区内存 |
| Apple 工具链 | Xcode 27.2、macOS SDK 27.2、metal 和 metallib 可用。系统 Python 3.9.6 可跑准备脚本 | 本机 Engine/Config/Apple/Apple_SDK.json 的版本范围 15.2.0–27.9.0 覆盖当前 Xcode，仍需实编 UE 模块和着色器。参阅 [5.9 发行说明](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes) |
| 引擎 | 安装目标 /Users/Shared/Epic Games/UE_5.9，Build.version 显示 5.9.0 CL 61469031 | 准备时仍在下载。文件到齐后以 Launcher 校验、编辑器启动和构建为准 |
| 协作 | Git 和 Codex CLI 已存在，未发现 git-lfs 命令 | 首次提交大型二进制资产前再确定版本管理方式，无需为 MCP 预装 Git LFS |

### 接入顺序

1. **确认安装。** 在工作区运行下方文件检查。退出码 2 表示参考文件不全或版本需核对，下载时属于预期。检查脚本不会启动引擎。
2. **创建项目。** 待下载完成，用 5.9 的 C++ 模板创建 JinCi，优先引入第三人称移动。模板不可用时可从空白 C++ 项目开始。保留实际生成的目标设置。先编译 JinCiEditor Mac Development，再打开独立的测试地图。当前没有创建 .uproject。
3. **选择编辑器工具。** 按 [Epic Unreal MCP 文档](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor) 确认 Unreal MCP、相应工具集和 Toolset Registry。可使用 All Toolsets 完成发现，也可按需开启 Editor Toolset 等。需要编辑器脚本时核对 Python Script Plugin。这个实验性服务默认仅本机访问、无认证，保持回环地址，不对外开放。写操作按顺序执行。
4. **只读握手。** 以 Output Log 实际端口为准，默认 8000。运行下方带 --project 的命令。它只请求 initialize、notifications/initialized 和 tools/list，先验证服务名、5.9 版本和完整工程路径。若同名工程来自其他目录，停止。它不会执行 tools/call。脚本针对 2025-06-18 协议和默认 Tool Search 模式，协议变化或关闭搜索需重新核对，不能据此断言编辑器损坏。参考 [MCP 传输规范](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)。
5. **让 Codex 识别服务。** 外部 Codex 可在已信任项目使用项目级 .codex/config.toml。引擎控制台命令为 ModelContextProtocol.GenerateClientConfig Codex。已存在该文件时保留原内容，只核对相应表项，避免覆盖。参考 [Codex MCP 文档](https://developers.openai.com/codex/mcp/) 与[未激活的示例](codex-unreal.toml.example)。如在 Unreal Assistant 面板内使用 Codex，Epic 提供由面板管理连接的路径，和外部工作区配置分开。两种方式选其一即可。
6. **核对真实能力。** 在 Codex 中实际列出工具集、描述工具签名，回读当前地图、选中对象与 PIE 状态。默认四个发现工具可见只证明协议就绪。先在测试图生成一个有独立标签的立方体，保存、重开并读回变换。然后让角色走上平台并留下一张游戏视角截图。对磁盘文件、连接、世界编辑、PIE 和打包分别记录结果。

从 JinCi 工作区根目录执行。最后一条命令以将来工程实际位置和日志端口为准。

```bash
python3 -B Prep/UE59/check_ue59.py
bash Prep/UE59/test_offline.sh
python3 -B Prep/UE59/check_ue59.py --project "$PWD/JinCi.uproject" --port 8000
```

## 3　已经能跑的准备工作

- [文件及握手检查](check_ue59.py) 默认只查安装目录。指定工程后改为本机 MCP 只读检查。没有后台进程，不扫描端口。
- [连接测试](test_check.py) 用本地模拟响应验证正常发现、错误版本、同名异目录、错误服务、身份缺失和工具不完整，共 6 项。没有连接真实编辑器。
- [关卡规则](FishPondRules.h) 与 [C++ 测试](test_pond.cpp) 已在本机独立编译，59 条断言通过。覆盖顺序、重复触发、读档恢复、3 秒边界、三个出口和四种支线准备组合。顺序不同应产生相同的准备结果。
- [复测入口](test_offline.sh) 只使用系统 Python 与 Xcode，在临时目录编译，不下载第三方代码。

暂定方案沿用上一份解读。南偏殿开通横向路线，北绞盘进入退水过渡，演出结束后开放三个出口，读档遇到过渡态直接恢复为已退水。地表仅单向退水。铜楔和盘龙柱记录为可用机会，未定义单支线的最终伤害数值。连续浸水时长由未来的碰撞组件提供，当前只验证严格大于 3000 毫秒的条件。

## 4　首次接入的实机验收

| 验收位置 | 自动回读 | 人眼或操控复核 |
|---|---|---|
| 献殿初见 | 高水危险生效，入口和风眼关闭 | 能看见对面圣母殿，能辨认第一处上升气流 |
| 南机关 | 横向通路开，三个低水出口仍关闭 | 角色确实能搭乘或跳过天井 |
| 北钟楼 | 退水只触发一次，跳过演出也进入同一状态 | 同机位比较退水前后，十字桥与下行入口清楚 |
| 桥心 | 地表危险关闭、主门可过、水宫可进、风眼可用 | 角色实际穿过正门、进入地下、到达三层并可折返 |
| 读档与重试 | 两项支线准备分别恢复，地表与地下池状态互不覆盖 | 不会出生在封闭空间，重试时能再次操作平台 |

接入成功的首个证据是正确工程中的可读写测试地图与可复查的运行结果。下载目录、服务端口或自动化脚本单独通过都不足以证明这一点。

### 5.9 中文编辑器启动自检

2026 年 12 月 15 日，Mac 版 5.9.0-61469031。打开精细地图前，编辑器日志有 13 条 `LogAutomationTest: Error: Condition failed`。在启动参数中临时加入 `"-LogCmds=LogAutomationTest Log"`，即可看到每组断言对应的测试名。用同版引擎和不含游戏模块、资产的空工程在 Metal 离屏模式下分别启动，语言、区域和文化参数一起切换。两次都正常退出。

| 引擎启动自检 | 简体中文失败条数 | 英文失败条数 |
| --- | ---: | ---: |
| `FUnifiedErrorTest_CreateErrorMessage` | 7 | 0 |
| `FUnifiedErrorTest_CreateErrorMessageWithContext` | 4 | 0 |
| `FStructuredLogFormatTest` | 2 | 0 |

`Engine/Source/Runtime/Core/Tests/Experimental/UnifiedError/UnifiedErrorTests.cpp` 的部分断言直接比较英文字符串。中文日志打印“空错误”，英文打印“Empty error”。结构化日志测试在同级的 `Logging/StructuredLogFormatTest.cpp` 中也有本地化文本和英文预期值的比较。对照记录在本机 `Saved/Xianyin/SmokeControl/metal-zh-Hans.log` 和 `metal-en.log`。首次尝试用 NullRHI 打开空编辑器时，初始化在会话统计处异常结束，表格只使用两次完整的 Metal 运行结果。

本轮保留原语言设置和错误输出。JinCi 的地图检查、材质编译、挂件净空和试玩路线逐项验收。以后若报错数量或测试名变化，需另查新日志。
