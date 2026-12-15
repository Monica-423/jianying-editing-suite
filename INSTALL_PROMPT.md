# 一句话接入与安装清单

[English](INSTALL_PROMPT.en.md)

本文件同时提供面向用户的复制即用提示词，以及面向 AI Agent（Antigravity、Codex、Claude Code、Cursor、OpenCode、WorkBuddy 等）的确定性部署执行步骤。

## 给 AI Agent 的一句话

### 接入与自检

> 请从 https://github.com/Monica-423/jianying-editing-suite 获取剪映剪辑技能套件，按 INSTALL_PROMPT.md 部署并挂载到当前 Agent。用合成素材验收，导入测试草稿并在剪映专业版首页确认可见、可打开、可播放。汇报各项结果和待配置项。

### 日常调用示例

> 使用 `jianying-editing-suite` 处理 `<素材文件夹>`，目标时长 `<时长>`，输出编号素材包与可编辑剪映草稿并登记到首页。

> 使用 `jianying-draft-import` 将 `<Jianying-draft.zip>` 校验并导入剪映首页，命名为 `<草稿名>`。

## Agent 执行步骤

以下流程适用于 Windows 11 x64。准备 PowerShell 7、Python 3.11+、Git 和剪映专业版，先打开剪映一次以初始化本机草稿目录。运行时依赖准备约需下载 1 GB，并建议预留 6 GB 磁盘空间。下面以英文短路径 `D:\JES` 为例，可替换为任意可写目录。

### Agent 额度

一次 Windows 冷启动实测中，Codex 从安装到合成验收累计约 2,063 万 token，补做剪映首页登记后全程约 2,410 万 token。全程中缓存输入约 2,062 万，未缓存输入与输出合计约 347 万。该样本包含下载续传与原生草稿排障，具体分项见[实测记录](VERIFICATION.md#新设备冷启动实测)。如果计划让 Agent 全程安装并排障，建议按相近场景预留约 2,500 万累计 token 的余量，并按平台的缓存、用量和配额口径核对可用额度。额度紧张时可按下列命令分段执行，保留已完成的工作区、锁定下载缓存和验收目录，供下一次接着运行。

### 1. 获取源码

- **Git 仓库路径**。首次克隆时，让源码和部署运行时使用独立目录。已有源码时进入对应仓库，以所需提交作为 `stage --ref` 的输入。

```powershell
$root = 'D:\JES'
$repo = Join-Path $root 'repo'
$deploy = Join-Path $root 'app'
New-Item -ItemType Directory -Path $root -Force | Out-Null
git clone https://github.com/Monica-423/jianying-editing-suite.git $repo
if ($LASTEXITCODE -ne 0) { throw '源码获取失败' }
Set-Location -LiteralPath $repo
```

- **Release 源码 ZIP 路径**。从 GitHub Releases 下载目标版本源码 ZIP 与 `SHA256SUMS.txt`，用 `Get-FileHash -Algorithm SHA256` 核对后解压。将下列命令的 `$deploy` 和 `$source` 均设为解压根，继续运行安装和验收。

### 2. 暂存快照并安装运行时

Git 安装在仓库根目录暂存指定提交。

```powershell
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref HEAD | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw '部署源码准备失败' }
$source = $stage.source
```

使用上一步得到的 `$source` 和 `$deploy` 安装。

```powershell
$setup = Join-Path $source 'scripts/setup.ps1'
$run = Join-Path $source 'scripts/run.ps1'
& $setup -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw '运行时安装失败' }
```

- 持有本地离线依赖缓存时，为 `setup.ps1` 追加 `-Offline -ArchiveCache <缓存目录>`。
- 首次下载中断后，在同一工作区重新执行 `& $setup -Workspace $deploy -Repair`。保持缓存目录一致，安装器会重用已通过哈希校验的归档，并尝试续传已有下载。
- 使用自定义剪映安装位置时，为 `setup.ps1` 与 `run.ps1` 传入 `-App <剪映安装目录>`。
- 安装器进入合成检查后若报告草稿创建失败，保留 `.local/runtime/state/smoke-*/` 下的预览和 `draft-plan.json`。可以在新的输出目录用 `run.ps1 -Tool draft` 的 `create --plan <draft-plan.json> --output <调试目录> --destination <拟安装目录>` 单独复现并读取子命令错误。如果旧部署报临时目录被占用，从包含原生桥接修复的提交重新暂存，复用原工作区执行安装。

### 3. 执行只读探测与合成验收

在新目录依次检查工具链、剪映原生读写及合成输出。重试时重新生成 `$check`。

```powershell
$check = Join-Path $deploy ('private/check-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
New-Item -ItemType Directory -Path $check -Force | Out-Null
$acceptance = Join-Path $check 'acceptance'
& $run -Workspace $deploy -Tool draft -SuiteArgs @(
    'probe', '--required', 'read', 'create', '--output', (Join-Path $check 'native')
)
if ($LASTEXITCODE -ne 0) { throw '剪映原生探测失败' }
$doctor = & $run -Workspace $deploy -SuiteArgs @('doctor') | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$doctor.tools.ready -or $doctor.jianying.status -ne 'ready') {
    $doctor | ConvertTo-Json -Depth 8
    throw '环境自检失败'
}
& $run -Workspace $deploy -SuiteArgs @('acceptance', $acceptance)
if ($LASTEXITCODE -ne 0) { throw '合成验收失败' }
```

确认 `doctor` 回执中的 `tools.ready` 为 `true`、`jianying.status` 为 `ready`。合成验收应生成可完整解码的 `preview.mp4` 和剪映原生读回成功的 `draft/`，并在 `smoke.json` 中记录。

### 4. 在剪映首页验收可编辑草稿

保存当前编辑后完全退出剪映专业版。将合成验收草稿打包，然后导入剪映当前的实际草稿根目录。

```powershell
$zip = Join-Path $check 'Jianying-draft.zip'
$draftName = 'JES 首次安装验收 ' + (Get-Date -Format 'yyyyMMdd-HHmmss')
& $run -Workspace $deploy -SuiteArgs @('pack', (Join-Path $acceptance 'draft'), $zip)
if ($LASTEXITCODE -ne 0) { throw '验收草稿打包失败' }
& $run -Workspace $deploy -SuiteArgs @('import-draft', $zip, '--name', $draftName)
if ($LASTEXITCODE -ne 0) { throw '首页草稿登记失败' }
Write-Host $draftName
```

检查导入回执中的 `registered: true` 和 `native_read: passed`。重新打开剪映专业版，在首页找到刚才的草稿卡片，打开后确认画面、旁白测试音、配乐、字幕各有一轨，并播放到结尾。把首页可见性和播放结果纳入首次安装验收。Agent 无法操作剪映界面时，由使用者完成这两项确认。

如果草稿只登记在调试用的隔离目录，使用上面的 `import-draft` 补登到实际草稿根。如果实际索引已登记但首页未刷新，完全退出并重新打开剪映，再核对导入回执路径和剪映当前的草稿保存位置。

### 5. 挂载多端技能并核验

Git 部署验收通过后，激活该提交并核对挂载状态：

```powershell
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
if ($LASTEXITCODE -ne 0) { throw '技能激活失败' }
python -B .\scripts\deploy.py --workspace $deploy status
if ($LASTEXITCODE -ne 0) { throw '技能状态校验失败' }
```

- `activate` 默认挂载 `~/.agents/skills/` 以及本机已存在的 `.codex`、`.claude`、`.cursor`、`.workbuddy`、`.gemini/config` 技能目录，并将客户端列表写入 `deployment.json`。
- 如需仅挂载特定客户端或技能，可重复传入 `--client <agents|codex|claude|cursor|workbuddy|antigravity>` 与 `--skill <技能名>`。
- 若当前会话尚未重新扫描用户级技能目录，可直接读取 `Join-Path $stage.source 'skills/<技能名>/SKILL.md'` 继续执行任务。

源码 ZIP 安装可直接读取解压目录中 `skills/<技能名>/SKILL.md`。需要用户级技能入口时，使用上述 Git 部署和激活步骤。

### 6. 配置可选 Agent Plan 凭据

在 `$deploy\.local\runtime\.env`（源码 ZIP 模式为 `$workspace\.local\runtime\.env`）中配置 `VOLC_AGENT_API_KEY`，即可解锁视频内容理解、语音转写与云端旁白合成；如需指定视频理解模型，设置 `VIDEO_MODEL`（默认沿用 `VISION_MODEL`）。套件在 `analyze` 阶段优先提交带原片时间码的视频片段；若接口仅接受图像，自动转为带原片时间码的序列帧视觉分析。

## 完成后向用户汇报

执行完毕后，向用户简明汇报以下四项结果：

1. **版本与目录**：部署提交哈希（或 Release 版本号）、源码快照路径与部署工作区路径。
2. **挂载状态**：已激活的客户端列表、技能数量与 `deploy.py status` 校验结果。
3. **自检与验收**。报告 `doctor`、原生 `probe`、合成 `acceptance`、实际首页登记、首页卡片和编辑器播放的状态。等待使用者操作的界面项标为待确认。
4. **当前可用能力**：立即可用的离线能力，以及配置 `VOLC_AGENT_API_KEY` 后可启用的云端分析与配音能力。
