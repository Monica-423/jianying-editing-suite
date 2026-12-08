# 剪映剪辑技能套件

在 Windows 11 x64 上准备剪辑素材、分析内容、制作旁白和配乐、审核视觉素材、构建可编辑剪映草稿，或在新路径恢复草稿。可单独调用专项技能，也可由整片技能统筹。

| 技能 | 交付 |
| --- | --- |
| `$jianying-editing-suite` | 从素材到编号素材包和剪映首页草稿的整片流程 |
| `$jianying-media-prepare` | 素材哈希、帧时码、采样帧和解码结果 |
| `$jianying-media-analysis` | Agent Plan 视频/时序帧理解、语音转写和剪辑证据 |
| `$jianying-voice-captions` | 旁白 WAV、分段音轨和 SRT |
| `$jianying-music` | BGM、旁白避让混音和响度回执 |
| `$jianying-visual-assets` | 图页、封面和证据截图的来源清单与核验结果 |
| `$jianying-draft-build` | 编号素材包、可编辑草稿和按需交接 ZIP |
| `$jianying-draft-transfer` | 已有草稿封装、异路径恢复与可选登记 |
| `$jianying-draft-import` | 校验草稿交接 ZIP，恢复并登记到剪映首页 |

每个技能目录都可独立发现和调用。执行共用同一部署区的固定运行时。开发时以 [skills](skills) 中对应的 `SKILL.md` 为准。

## 工作区

| 目录 | 用途 |
| --- | --- |
| 开发仓库 | 保留 Git 历史和开发依赖。 |
| 部署工作区 | `deployment.json` 指向 `releases/<commit>/`，独立 `.local/runtime/` 保存锁定 Python 和音乐环境，`private/` 保存剪辑项目及回执。 |

## 分支与发布

| 分支 | 用途 | 合并条件 |
| --- | --- | --- |
| `dev` | 日常开发和功能集成。 |
| `test` | 候选版本集成与验收。`dev` 的改动经 CI 和 Windows 合成项目验收后合入。 |
| `main` | 稳定部署版本。验收通过的 `test` 版本合入后，部署工作区从 `main` 暂存源码快照。 |

```powershell
python -B scripts/deploy.py --workspace $deploy stage --ref main
```

正式版本使用 `vMAJOR.MINOR.PATCH` 标签，并附源码 ZIP 与 SHA-256。剪映版本相关限制和每次验收结果记录在 [验收记录](VERIFICATION.md)。

## 部署

准备本机剪映专业版、PowerShell 7、Windows Python 3.11+ 和 Git。在开发仓库执行以下命令，`--ref` 可传入指定提交。持有锁定下载物时，可在 `setup.ps1` 命令末尾加上 `-Offline -ArchiveCache <目录>`。安装和运行脚本都支持用 `-App <剪映安装目录>` 选择自定义安装。

```powershell
$deploy = 'D:\jianying-editing-suite'
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref HEAD | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw '部署源码准备失败' }
& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw '运行时安装失败' }
$run = Join-Path $stage.source 'scripts/run.ps1'
```

首次部署或更换剪映版本时，执行如下检查。探测和验收使用两个新输出目录，记录保存在 `private/`。

```powershell
& $run -Workspace $deploy -SuiteArgs @('doctor')
& $run -Workspace $deploy -Tool draft -SuiteArgs @(
    'probe', '--required', 'read', 'create', '--output', (Join-Path $deploy 'private/native-check')
)
& $run -Workspace $deploy -SuiteArgs @('acceptance', (Join-Path $deploy 'private/acceptance'))
```

验收通过后挂载入口。默认挂载全部技能，可重复传 `--skill <技能名>` 仅挂载指定技能。升级到新提交时先暂存和验收对应快照，再用同一命令切换活动版本。此前挂载的技能在升级时一并更新。

```powershell
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
python -B .\scripts\deploy.py --workspace $deploy status
```

入口写入用户目录下的 `.codex/skills/`、`.agents/skills/` 和已安装的 `.workbuddy/skills/`。重新扫描后，可用 `$` 加技能名调用。

通过源码 ZIP 使用固定发行版本时，在解压根运行 `pwsh -NoProfile -File scripts/setup.ps1`，以解压根作为 `$workspace`，按同样的探测与验收命令执行。可直接读取其中任一 `skills/<技能名>/SKILL.md` 运行相应能力。

## 运行与调试

项目放在套件工作区的 `private/jobs/<任务名>/`。`prepare` 接收素材文件夹，或按指定顺序接收一组视频。它将素材复制到项目的 `sources/`，分析和构建读取这些副本。中间文件、预览和回执保存在工作区项目的 `engineering/` 和 `delivery/`。

构建会将 `剪映导入包/` 和可编辑的 `剪映草稿/` 放回输入文件夹下的 `剪映交付/<任务名>/`，同时在剪映已退出时登记本机首页草稿。分散指定多个视频时，以第一个视频所在的文件夹作为回传位置，也可给 `prepare` 传入 `--input-directory <原始文件夹>`。

```powershell
$workspace = 'D:\jianying-editing-suite'
$jobName = 'sample-edit'
$project = Join-Path $workspace "private/jobs/$jobName"
$receipt = Get-Content -Raw (Join-Path $workspace 'deployment.json') | ConvertFrom-Json
$source = Join-Path $workspace $receipt.source
$run = Join-Path $source 'scripts/run.ps1'
```

调试开发版时将 `$workspace` 设为开发仓库目录，将 `$run` 设为 `Join-Path $workspace 'scripts/run.ps1'`，并在调用时传入 `-Workspace $workspace`。也可显式传入 `-RuntimeRoot` 指定已有的运行根。

```powershell
& $run -Workspace $workspace -SuiteArgs @('prepare', $project, $inputFolder)
& $run -Workspace $workspace -SuiteArgs @('build', $project)
& $run -Workspace $workspace -SuiteArgs @(
    'restore', $zip, '--projects', $recoveryRoot, '--name', '样例草稿'
)
```

编号素材目录依次是 `001-音频/`、`002-视频/`、`003-图像/` 和 `004-字幕/`。第三组存放项目使用的静态图像，动画视频随视频镜头排序。用户明确需要可迁移的草稿交接 ZIP 时，用 `build $project --handoff-zip` 生成用户目录中的 `Jianying-draft.zip`。收到交接 ZIP 时，用 `$jianying-draft-import` 的 `import-draft` 入口登记到剪映首页。如果构建时剪映仍在运行，保存并退出后重跑构建即可继续登记。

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
    Stage -- "用户请求交接" --> Zip["原始输入目录/剪映交付/任务名/Jianying-draft.zip"]
    Zip --> Import["skills/jianying-draft-import/SKILL.md · import-draft"]
    Import --> Register
```

参考 [剪辑计划](examples/production-plan.json) 与 [视觉素材清单](examples/visual-assets.json)。建议为本机运行时配置 Agent Plan 密钥 `VOLC_AGENT_API_KEY`，并在 `.env` 中设置支持视频输入的 `VIDEO_MODEL`。未单独指定时，视频理解沿用 `VISION_MODEL`。整片技能通过套件的 `analyze` 入口先生成有原片时间码的画面动作分析与转写，再把结构化证据用于剪辑编排，不依赖 harness 自身支持视觉输入。模型不接受视频时，套件会改用本地提取的时间序列帧并继续通过 Agent Plan 视觉接口分析。线上配音、识别和素材分析按任务授权提交相关数据；运行 `env cloud-smoke` 会向已配置模型提交合成的语音、图片和运动视频样例。

草稿迁移先在独立目录验证，用户要求登记且剪映已保存退出时再加 `--register`。剪映专业版 11.9.3.14945 在编辑器中保存后，草稿当前可能无法保真再封装。错误会指明受影响的文件，详细范围见 [验收记录](VERIFICATION.md)。

工作流来自 [ClipSignal] 与 [剪映草稿协作]。许可和分发范围见 [第三方说明](THIRD_PARTY.md)。

## 开发者资料

[开发指南](docs/DEVELOPMENT.md) 说明本地环境、命令入口、测试和分支晋级流程。[架构说明](docs/ARCHITECTURE.md) 描述套件各模块之间的数据与职责。[Agent 指南](docs/AI_AGENT_GUIDE.md) 为 AI 编码助手提供仓库地图和任务接续约定。[开发记录](docs/DEVELOPMENT_LOG.md) 汇总已发布版本、验收结果及已知限制。

[ClipSignal]: https://github.com/yuxuan6426/clipsignal
[剪映草稿协作]: https://github.com/yuxuan6426/jianying-draft-collab
