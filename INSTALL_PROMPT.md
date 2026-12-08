# 一句话接入与安装清单

本文件同时提供面向用户的复制即用提示词，以及面向 AI Agent（Antigravity、Codex、Claude Code、Cursor、OpenCode、WorkBuddy 等）的确定性部署执行步骤。

## 给 AI Agent 的一句话

### 接入与自检

> 请从 https://github.com/Monica-423/jianying-editing-suite 获取剪映剪辑技能套件，按仓库的 INSTALL_PROMPT.md 在 `$HOME\jianying-editing-suite` 完成部署、运行时检查与合成验收，并挂载到当前 Agent 的技能目录，完成后汇报可用能力和待配置项。

### 日常调用示例

> 使用 `jianying-editing-suite` 处理 `<素材文件夹>`，目标时长 `<时长>`，输出编号素材包与可编辑剪映草稿并登记到首页。

> 使用 `jianying-draft-import` 将 `<Jianying-draft.zip>` 校验并导入剪映首页，命名为 `<草稿名>`。

## Agent 执行步骤

以下流程适用于 Windows 11 x64（需具备 PowerShell 7、Python 3.11+、Git 及本机剪映专业版）。默认部署工作区为 `$deploy = Join-Path $HOME 'jianying-editing-suite'`，与开发仓库路径分离。

### 1. 获取源码

- **Git 仓库路径**：若本地已有克隆目录，切换到最新 `main` 或指定提交；否则克隆到独立源码目录（如 `Join-Path $HOME 'src\jianying-editing-suite'`）：

```powershell
git clone https://github.com/Monica-423/jianying-editing-suite.git (Join-Path $HOME 'src\jianying-editing-suite')
```

- **Release 源码 ZIP 路径**：从 GitHub Releases 下载目标版本源码 ZIP 与 `SHA256SUMS.txt`，核对 SHA-256 一致后解压到目标目录，直接以解压根作为 `$workspace` 并跳至第 2 步的 `setup.ps1`。

### 2. 暂存快照并安装运行时

在开发仓库根目录执行（源码 ZIP 路径直接在解压根执行 `pwsh -NoProfile -File scripts/setup.ps1`）：

```powershell
$deploy = Join-Path $HOME 'jianying-editing-suite'
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw '部署源码准备失败' }
& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw '运行时安装失败' }
$run = Join-Path $stage.source 'scripts/run.ps1'
```

- 持有本地离线依赖缓存时，为 `setup.ps1` 追加 `-Offline -ArchiveCache <缓存目录>`。
- 使用自定义剪映安装位置时，为 `setup.ps1` 与 `run.ps1` 传入 `-App <剪映安装目录>`。

### 3. 执行只读探测与合成验收

使用新输出目录执行三项检查（全部使用合成素材，适合首次安装或升级剪映后校验）：

```powershell
& $run -Workspace $deploy -SuiteArgs @('doctor')
& $run -Workspace $deploy -Tool draft -SuiteArgs @(
    'probe', '--required', 'read', 'create', '--output', (Join-Path $deploy 'private/native-check')
)
& $run -Workspace $deploy -SuiteArgs @('acceptance', (Join-Path $deploy 'private/acceptance'))
```

### 4. 挂载多端技能并核验

Git 部署验收通过后，激活该提交并核对挂载状态：

```powershell
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
python -B .\scripts\deploy.py --workspace $deploy status
```

- `activate` 默认挂载 `~/.agents/skills/` 以及本机已存在的 `.codex`、`.claude`、`.cursor`、`.workbuddy`、`.gemini/config` 技能目录，并将客户端列表写入 `deployment.json`。
- 如需仅挂载特定客户端或技能，可重复传入 `--client <agents|codex|claude|cursor|workbuddy|antigravity>` 与 `--skill <技能名>`。
- 若当前会话尚未重新扫描用户级技能目录，可直接读取 `Join-Path $stage.source 'skills/<技能名>/SKILL.md'` 继续执行任务。

### 5. 配置可选 Agent Plan 凭据

在 `$deploy\.local\runtime\.env`（源码 ZIP 模式为 `$workspace\.local\runtime\.env`）中配置 `VOLC_AGENT_API_KEY`，即可解锁视频内容理解、语音转写与云端旁白合成；如需指定视频理解模型，设置 `VIDEO_MODEL`（默认沿用 `VISION_MODEL`）。套件在 `analyze` 阶段优先提交带原片时间码的视频片段；若接口仅接受图像，自动转为带原片时间码的序列帧视觉分析。

## 完成后向用户汇报

执行完毕后，向用户简明汇报以下四项结果：

1. **版本与目录**：部署提交哈希（或 Release 版本号）、源码快照路径与部署工作区路径。
2. **挂载状态**：已激活的客户端列表、技能数量与 `deploy.py status` 校验结果。
3. **自检与验收**：`doctor`、原生 `probe` 与合成 `acceptance` 的通过状态及发现的环境缺项。
4. **当前可用能力**：立即可用的离线能力，以及配置 `VOLC_AGENT_API_KEY` 后可启用的云端分析与配音能力。
