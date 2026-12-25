# 《晋水崇影》协同开发指南

第一次接手工程，建议先用 `main` 编译一次，创建空白旅程，从山门走到水镜台并完成一次交互。确认基线能跑，再切到自己的开发分支。

## 1. 获取仓库

[ghr132891/JinCi](https://github.com/ghr132891/JinCi) 是私有仓库。请用受邀的 GitHub 账号接受邀请，确认能打开仓库首页。只读权限可以拉取，向本仓库发布分支需要写入权限。

**使用 GitHub Desktop**

1. 登录受邀账号，选择 **File → Clone Repository**。在 **URL** 页粘贴 `https://github.com/ghr132891/JinCi.git`，选择一个空目录，点击 **Clone**。
2. 确认 **Current Branch** 为 `main`。已有本地副本时，先检查 **Changes**，妥善保存当前工作，再点 **Fetch origin**。出现 **Pull origin** 时点击拉取。
3. 选择 **Repository → Open in Terminal**。后续命令都在能看到 `JinCi.uproject` 的目录执行。

**使用命令行**

```bash
git clone https://github.com/ghr132891/JinCi.git
cd JinCi
git status --short --branch
git log -1 --oneline
```

已有副本且工作区干净时，用以下命令更新。

```bash
git switch main
git pull --ff-only origin main
```

工程包含地图、模型、贴图和源文件，当前检出内容约 2.7 GiB。请为 Git 历史、引擎及首次编译缓存另留空间。当前仓库直接跟踪 UE 二进制资产，首次拉取无需单独下载素材包。请保留 `.git`，方便后续同步和提交。

## 2. 编译并试玩

这是 UE **5.9** 的 C++ 工程，编辑器目标为 `JinCiEditor`。先关闭本工程正在运行的编辑器和独立试玩窗口。工程插件清单见 [JinCi.uproject](JinCi.uproject)，默认地图和游戏模式见 [DefaultEngine.ini](Config/DefaultEngine.ini)。

### macOS

项目已在 Apple Silicon Mac 上验证。安装 UE 5.9、完整的 Xcode 和 Git。确认当前开发目录指向 Xcode，能找到 C++ 编译器。

```bash
xcode-select -p
xcrun --find clang++
export UE_ENGINE="/Users/Shared/Epic Games/UE_5.9/Engine"
test -f "$UE_ENGINE/Build/BatchFiles/Mac/Build.sh"
bash Tools/jinci.sh build
```

如果引擎安装在其他位置，修改 `UE_ENGINE`，路径最后一级应为 `Engine`。构建日志出现 `Result: Succeeded` 后，选择一种启动方式。

| 目的 | 在工程根目录执行 |
| --- | --- |
| 独立运行，体验完整流程 | `bash Tools/jinci.sh play` |
| 打开编辑器，检查关卡与碰撞 | `bash Tools/jinci.sh editor` |
| 从献殿、水宫或高梁开始练习 | 分别运行 `bash Tools/jinci.sh court`、`bash Tools/jinci.sh palace` 或 `bash Tools/jinci.sh rafters` |
| 直接验证终战 | `bash Tools/jinci.sh sanctum detail 3`，末位改为 `0` 可测试无准备状态 |

### Windows

以下是按仓库中的 [编辑器目标](Source/JinCiEditor.Target.cs) 整理的 Win64 构建步骤，**尚未在 Windows 实机验证**。准备 UE 5.9、支持该引擎的 Visual Studio C++ 游戏开发工具链和 Windows SDK。仓库的 `Tools/jinci.sh` 使用 Mac 路径。Windows 可在 PowerShell 中修改下方引擎目录后运行。

```powershell
$Engine = "C:\Program Files\Epic Games\UE_5.9\Engine"
$Project = (Resolve-Path ".\JinCi.uproject").Path
& "$Engine\Build\BatchFiles\Build.bat" JinCiEditor Win64 Development "-Project=$Project" -WaitMutex
if ($LASTEXITCODE -eq 0) {
    & "$Engine\Binaries\Win64\UnrealEditor.exe" $Project
}
```

### 第一次运行的检查点

1. 编辑器默认打开 [L_JinCi_Detail](Content/Maps/L_JinCi_Detail.umap)。使用默认玩家出生点，点击「播放」并点入视口。角色、机关和部分场景会在运行时生成。
2. 用方向键选择空旅程，按 **E** 开始。避免覆盖已有记录。
3. 从山门用 **WASD** 行走，鼠标转向，空格跳跃。到水镜台附近按屏幕提示交互，确认角色能移动、提示能更新。更多操作见 [试玩说明](README.md#试玩)。

## 3. 从哪里开始改

| 工作内容 | 推荐入口 |
| --- | --- |
| 关卡顺序、目标、谜题与验收条件 | [策划案目录](Design/README.md)、[关卡与谜题](Design/02-关卡与谜题.md)、[制作与验收](Design/05-制作与验收.md) |
| 山门、庭院、战斗与交互 | [FirstSteps.cpp](Source/JinCi/FirstSteps.cpp)、[Court.cpp](Source/JinCi/Court.cpp) |
| 水宫、高梁与旅程存档 | [DepthGameplay.cpp](Source/JinCi/DepthGameplay.cpp)、[HighRoute.cpp](Source/JinCi/HighRoute.cpp)、[Expedition.cpp](Source/JinCi/Expedition.cpp) |
| 可编辑模型、制作脚本与 UE 资产 | [Art](Art/)、[Tools](Tools/)、[Content](Content/) |
| 使用 Codex 或定位已有资源 | [项目指引](AGENTS.md)、[资源索引](RESOURCE_INDEX.md)、[3D 制作流程](Tools/Skills/game-3d-pipeline/SKILL.md) |

只做代码开发或试玩时无需先重建全部美术资产。改动前可用 Python 3.9+ 查找相关入口。新增可复用工具或移动路径后，更新索引并检查引用。

```bash
python3 -B Tools/Skills/game-3d-pipeline/scripts/resource_index.py find 角色动画
python3 -B Tools/Skills/game-3d-pipeline/scripts/resource_index.py check
```

## 4. 多人协作与提交

**先约定分工。** 开工前在任务或 Issue 里写明负责区域、预计修改的地图和资产路径。尤其是 `.umap`、`.uasset`、`.blend`，建议同一时间由一人编辑同一个文件。遇到二进制冲突，先保留双方版本，再由负责人用原编辑器整合并复测。

**一个任务使用一个分支。** 从已更新的 `main` 创建分支。GitHub Desktop 中选择 **Current Branch → New Branch**，完成后核对 **Changes**，只勾选本任务文件，提交到当前分支，再点 **Publish branch** 或 **Push origin**，最后选择 **Create Pull Request**，目标分支选 `main`。

下面以修改水宫交互为例。使用命令行时，请替换分支名、文件路径和提交说明。

```bash
git switch -c feature/palace-interaction
# 修改并测试后
git status --short
git add -- Source/JinCi/DepthGameplay.cpp
git diff --cached --stat
git diff --cached --check
git commit -m "修正水宫机关交互范围并验证折返"
git push -u origin feature/palace-interaction
```

如果团队在此期间更新了 `main`，先提交自己的工作，再在任务分支执行 `git fetch origin` 和 `git merge origin/main`。解决冲突并复测后，执行 `git push` 更新远端分支。

在 [Pull Requests](https://github.com/ghr132891/JinCi/pulls) 中发起合并请求。关联实现、源资产、测试和文档尽量一起交付。大版本由维护者汇总验证，协作者从任务分支提交，避免直接改写 `main` 历史。

**提交前核对文件。** UE 中移动或重命名资产后，检查引用并在内容浏览器修复相关重定向器。保留必要的可编辑源文件，确认新增素材允许团队使用。排除 `Binaries/`、`DerivedDataCache/`、`Intermediate/`、`Saved/`、个人配置、密钥和玩家存档。详见 [.gitignore](.gitignore) 和 [.gitattributes](.gitattributes)。

## 5. 如何验收

先复现改动前的问题，再沿相同路线检查结果。涉及关卡时，至少实际走一次入口、目标、失败恢复和返程。Mac 上可按改动范围选择下列测试，逐项执行，避免多个 UE 进程同时运行。

| 改动范围 | 命令 | 核对内容 |
| --- | --- | --- |
| 主线与支线 | `bash Tools/jinci.sh test` | 正面路线能从山门走到净泉 |
| 潜行与机关 | `bash Tools/jinci.sh sneak` | 绕后解缚、退水、支线与引流 |
| 旅程读写 | `bash Tools/jinci.sh archive` | 写入后退出，重新启动并恢复 |
| 终战与结局 | `bash Tools/jinci.sh endings` | 四种准备组合及结果重载 |

默认地图的路线日志在 `Saved/DetailProof/run.txt` 和 `Saved/DetailProof/sneak.txt`。检查命令退出状态和 `JC_PASS full court`。无渲染测试通过后，涉及画面或手感的改动还需打开试玩窗口核对。

建议在合并请求中填写以下内容，便于其他人复测。

```text
改动目的与关联任务
涉及的关卡、代码、资产或存档格式
验证平台、引擎版本与起始地图
复现步骤、预期结果和实测结果
已执行的测试、未覆盖项和已知问题
```

## 6. 常见问题

| 现象 | 处理方式 |
| --- | --- |
| 克隆时出现 404 或无权限 | 用同一个账号在浏览器打开仓库，检查邀请是否已接受，再核对 GitHub Desktop 或命令行使用的账号。 |
| 提示缺少模块、引擎版本或插件 | 关闭本工程，检查 UE 5.9、编译器与项目插件，再编译 `JinCiEditor`。保留第一条实际编译错误，避免随手修改团队共用的引擎关联或插件清单。 |
| 只看见场景，找不到角色 | 核对默认地图、默认玩家出生点和「播放」状态，确认未进入仅模拟模式。 |
| 拉取提示分支分叉或覆盖本地修改 | 先把自己的工作保存在任务分支，执行 `git fetch origin` 查看远端变化，再和维护者确认合并方式。避免强推或硬重置。 |
| 拉取后出现大量无关改动 | 先看 `git status --short` 和 `git diff --stat`，检查是否误存地图、批量重导或改了换行符。不要整目录提交。 |
