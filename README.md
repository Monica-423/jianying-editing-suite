# 剪映剪辑技能套件

[English](README.en.md)

面向 Windows 11 x64 的剪映专业版全链路编辑技能套件。可一站式完成素材准备、视频与原声理解、旁白字幕制作、原创配乐混音、视觉素材核验、编号素材包交付、可编辑剪映草稿构建、首页登记及跨路径草稿导入，也可按需单独调用任一专项技能。

[产品发布页](https://monica-423.github.io/jianying-editing-suite/) · [一句话接入](INSTALL_PROMPT.md) · [Agent 双轨指南](docs/AI_AGENT_GUIDE.md) · [仓库维护入口](AGENTS.md) · [架构说明](docs/ARCHITECTURE.md) · [开发指南](docs/DEVELOPMENT.md) · [开发记录](docs/DEVELOPMENT_LOG.md) · [验收记录](VERIFICATION.md)

## 给 AI Agent 的一句话

### 首次接入与自检

将下面这句话直接发给任意支持 Agent Skills 的工具（如 Antigravity、Codex、Claude Code、Cursor、OpenCode、WorkBuddy）：

> 请从 https://github.com/Monica-423/jianying-editing-suite 获取剪映剪辑技能套件，按 INSTALL_PROMPT.md 部署并挂载到当前 Agent。用合成素材验收，导入测试草稿并在剪映专业版首页确认可见、可打开、可播放。汇报各项结果和待配置项。

完整执行步骤见 [安装与接入清单](INSTALL_PROMPT.md)。首次安装需要下载锁定运行时并完成剪映原生草稿验收，可按清单分段执行并保留同一工作区续装。

### 日常调用

接入完成后，替换尖括号内容即可直接委派剪辑或草稿导入任务：

> 使用 `jianying-editing-suite` 处理 `<素材文件夹>`，目标时长 `<时长>`，输出编号素材包与可编辑剪映草稿并登记到首页。

> 使用 `jianying-draft-import` 将 `<Jianying-draft.zip>` 校验并导入剪映首页，命名为 `<草稿名>`。

## 能力与技能索引

所有技能目录均遵循 Agent Skills 规范，可按各宿主习惯通过自然语言指名、`/技能名` 或 `$技能名` 触发。9 个技能共用同一部署区的锁定运行时；本地开发调试时以 [skills](skills) 下的源码 `SKILL.md` 为准。

| 技能名 | 交付物与用途 |
| --- | --- |
| `jianying-editing-suite` | 从原始素材到编号素材包与剪映首页草稿的整片统筹流程 |
| `jianying-media-prepare` | 素材工作副本、SHA-256 哈希、帧时码、采样帧与解码检查结果 |
| `jianying-media-analysis` | 基于 Agent Plan 的原片时间码画面动作分析、语音转写与剪辑证据 |
| `jianying-voice-captions` | 旁白 WAV、分段音轨、对齐时间戳与 SRT 字幕 |
| `jianying-music` | 原创或授权 BGM、旁白避让混音与响度回执 |
| `jianying-visual-assets` | 图页、封面与证据截图的来源清单、哈希核验与覆盖检查 |
| `jianying-draft-build` | 编号素材包、可编辑剪映草稿、首页登记及按需生成的交接 ZIP |
| `jianying-draft-transfer` | 已有剪映草稿封装为便携 ZIP、异路径恢复与可选登记 |
| `jianying-draft-import` | 校验草稿交接 ZIP、重连本地素材并登记到剪映首页 |

## 按角色进入

| 角色 | 起点文档 | 说明 |
| --- | --- | --- |
| 终端用户 | [INSTALL_PROMPT.md](INSTALL_PROMPT.md) | 复制一句提示词完成安装、验收与日常剪辑调用 |
| 使用型 Agent | [docs/AI_AGENT_GUIDE.md](docs/AI_AGENT_GUIDE.md#面向使用型-agent) | 任务路由、工作区定位、`run.ps1` 契约与状态回执说明 |
| 维护型 Agent / 开发者 | [AGENTS.md](AGENTS.md) · [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) · [ASC 2.0 维护](docs/ASC_MAINTENANCE.md) | 源码主权、九个 ASC 套件快照、测试矩阵、多端部署调试与发布晋级 |

## 工作区与端到端流程

产品源码仓库用于开发、调试、验收与发行。产品部署工作区用于固定版本运行和保存任务数据。注册并运行 ASC 套件的工作区由 ASC 自身维护流程管理，和这两个产品目录分别维护。

| 目录 | 职责 |
| --- | --- |
| 开发仓库 | 保存 Git 历史、源码、测试与文档。 |
| 部署工作区（默认 `$HOME\jianying-editing-suite`） | `deployment.json` 指向 `releases/<commit>/` 固定源码快照；`.local/runtime/` 保存锁定 Python、FFmpeg 与音乐环境；`private/jobs/<任务名>/` 保存素材副本、中间缓存与回执。 |

```mermaid
flowchart TD
    Input["用户素材目录"] --> Prep["scripts/run.ps1 · prepare"]
    Prep --> Sources["private/jobs/任务名/sources/ + sources.json"]
    Sources --> Analyze["src/analyze.py · engineering/analysis/"]
    Analyze --> Plan["production-plan.json"]
    Plan --> Build["src/suite.py · build"]
    Build --> Cache["engineering/ · 旁白、配乐、渲染回执"]
    Build --> Stage["delivery/ · 编号素材、草稿、完整预览.mp4"]
    Stage --> Package["原始输入目录/剪映交付/任务名/剪映导入包/"]
    Stage --> Draft["原始输入目录/剪映交付/任务名/剪映草稿/"]
    Stage --> Register["本机剪映草稿根/root_meta_info.json"]
    Stage -- "追加 --handoff-zip" --> Zip["原始输入目录/剪映交付/任务名/Jianying-draft.zip"]
    Zip --> Import["jianying-draft-import · import-draft"]
    Import --> Register
```

交付回传到原始素材目录下的 `剪映交付/<任务名>/`，包含可编辑的 `剪映草稿/` 与按数字前缀分组的 `剪映导入包/`（依次为 `001-音频/`、`002-视频/`、`003-图像/`、`004-字幕/`，其中动画视频随视频镜头排入 `002-视频/`）。需要跨设备交付时，在 `build` 命令追加 `--handoff-zip` 生成 `Jianying-draft.zip`，接收端通过 `jianying-draft-import` 一键恢复并登记到剪映首页。

## 部署与多端挂载

准备 Windows 11 x64、本机剪映专业版、PowerShell 7、Python 3.11+ 和 Git。下面以默认部署目录 `$HOME\jianying-editing-suite` 为例，可按需替换为任意可写短英文路径（如 `D:\JES\app`）。在开发仓库根执行以下命令（`--ref` 可指定分支或提交哈希）：

```powershell
$deploy = Join-Path $HOME 'jianying-editing-suite'
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw '部署源码准备失败' }
& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw '运行时安装失败' }
$run = Join-Path $stage.source 'scripts/run.ps1'
```

持有离线缓存包时，在 `setup.ps1` 后追加 `-Offline -ArchiveCache <目录>`。若剪映安装在自定义路径，安装与运行脚本均支持传入 `-App <剪映安装目录>`。

首次部署或升级剪映版本时，使用新输出目录执行环境与合成验收：

```powershell
& $run -Workspace $deploy -SuiteArgs @('doctor')
& $run -Workspace $deploy -Tool draft -SuiteArgs @(
    'probe', '--required', 'read', 'create', '--output', (Join-Path $deploy 'private/native-check')
)
& $run -Workspace $deploy -SuiteArgs @('acceptance', (Join-Path $deploy 'private/acceptance'))
```

首次安装还需将测试草稿导入剪映当前草稿根，重开剪映确认首页卡片、四轨时间线与播放。首页验收步骤和 Agent 额度建议见[安装清单](INSTALL_PROMPT.md)。

验收通过后挂载用户级技能入口并核对状态：

```powershell
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
python -B .\scripts\deploy.py --workspace $deploy status
```

`activate` 默认挂载通用目录 `~/.agents/skills/`，并自动检测挂载本机已安装的客户端目录（`~/.codex/skills/`、`~/.claude/skills/`、`~/.cursor/skills/`、`~/.workbuddy/skills/`、`~/.gemini/config/skills/`），同时将已挂载客户端清单记录在 `deployment.json`。需要定向挂载时可重复传入 `--client <agents|codex|claude|cursor|workbuddy|antigravity>` 或 `--skill <技能名>`。

通过 GitHub Release 源码 ZIP 部署时，解压后在解压根运行 `pwsh -NoProfile -File scripts/setup.ps1`，以解压根作为 `$workspace` 执行同等探测与验收，并直接读取解压目录中的 `skills/<技能名>/SKILL.md`。

## 运行与调试

常规调用通过部署区的 `deployment.json` 定位已激活源码根；开发调试时将 `$workspace` 与源码根均指向开发仓库，或额外传 `-RuntimeRoot` 复用已有运行时。

```powershell
$workspace = Join-Path $HOME 'jianying-editing-suite'
$jobName = 'sample-edit'
$project = Join-Path $workspace "private/jobs/$jobName"
$receipt = Get-Content -Raw (Join-Path $workspace 'deployment.json') | ConvertFrom-Json
$run = Join-Path $workspace "$($receipt.source)/scripts/run.ps1"

& $run -Workspace $workspace -SuiteArgs @('prepare', $project, $inputFolder)
& $run -Workspace $workspace -SuiteArgs @('analyze', $project)
& $run -Workspace $workspace -SuiteArgs @('build', $project)
```

`prepare` 支持传入素材目录（按文件名排序读取视频）或显式视频路径序列，并通过 `--input-directory <目录>` 指定交付回传目录。剪辑编排示例见 [剪辑计划示例](examples/production-plan.json) 与 [视觉素材清单示例](examples/visual-assets.json)。

在运行时 `.local/runtime/.env` 中配置 `VOLC_AGENT_API_KEY` 后即可使用视频理解、云端旁白合成与语音转写；可设置 `VIDEO_MODEL` 指定视频输入模型（未设时沿用 `VISION_MODEL`）。`analyze` 优先按原片时间码分段上传视频分析画面动作与镜头变化；当目标模型仅支持图像输入时，自动抽取带原片时间码的序列帧通过 Agent Plan 视觉接口完成分析，并将结构化证据写入 `engineering/analysis/analysis.json`。

## 分支与发布

| 分支 | 定位 | 合并条件 |
| --- | --- | --- |
| `dev` | 日常开发与功能集成 | 本地单测与发行包校验通过 |
| `test` | 候选版本集成与回归 | 由 `dev` 经 PR 合入，Windows CI 通过 |
| `main` | 稳定部署基线 | 由 `test` 经 PR 合入，Windows CI 通过 |

正式版本在 `main` 上发布 `vMAJOR.MINOR.PATCH` 标签与 GitHub Release，附带源码 ZIP 与 `SHA256SUMS.txt` 校验文件。版本演进记录见 [开发记录](docs/DEVELOPMENT_LOG.md)。

## 适用范围与已知限制

- **运行平台**：面向 Windows 11 x64，已实测兼容剪映专业版 `11.9.3.14945` 与 **`12.1.0.15067`**（`bun.exe` 宿主指纹识别与中文环境草稿登记回读），剪映专业版与本地素材授权由使用者自行提供。
- **云端调用**：视频理解、语音合成、语音识别及 `env cloud-smoke` 依赖运行时 `.env` 中的 Agent Plan 凭据；离线剪辑、原创乐谱渲染与草稿封装可在无密钥环境下运行。
- **剪映首页登记**：写入本机 `root_meta_info.json` 需在剪映专业版保存并退出后执行；若构建时剪映处于运行状态，保存退出后重跑原 `build` 命令即可补齐登记。
- **已保存草稿再封装限制**：在剪映专业版 11.9.3.14945 编辑器内手工保存后的草稿，再次封装为便携 ZIP 时可能改变字幕描边与布局。跨路径草稿迁移建议先在独立目录完成原生读回校验后再登记，详细实测范围见 [验收记录](VERIFICATION.md)。

## 来源与许可

本套件整合了 [ClipSignal] 的剪辑工作流与 [剪映草稿协作] 的锁定运行时，详细出处与许可范围见 [第三方说明](THIRD_PARTY.md)。

[ClipSignal]: https://github.com/yuxuan6426/clipsignal
[剪映草稿协作]: https://github.com/yuxuan6426/jianying-draft-collab
