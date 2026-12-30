<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-zh-light.svg" />
    <img alt="jianying-editing-suite · 剪映剪辑技能套件" src="docs/assets/cover-zh-light.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a> · <a href="https://monica-423.github.io/jianying-editing-suite/">产品说明页</a> · <a href="INSTALL_PROMPT.md">安装清单</a> · <a href="VERIFICATION.md">验收记录</a> · <a href="AGENTS.md">仓库维护</a>
</p>

<p align="center">
  <img alt="Windows 11 x64" src="https://img.shields.io/badge/Platform-Windows%2011%20x64-0F172A?style=flat-square" />
  <img alt="Jianying Pro" src="https://img.shields.io/badge/Jianying%20Pro-11.9%20%7C%2012.1-C2410C?style=flat-square" />
  <img alt="9 Modular Skills" src="https://img.shields.io/badge/Agent%20Skills-9%20Modular-1E3A5F?style=flat-square" />
  <img alt="ASC 2.0 v2.2" src="https://img.shields.io/badge/ASC%202.0-v2.2%20Kernel-334155?style=flat-square" />
</p>

---

> **把几十段零散素材交给 AI 完成初剪，打开剪映直接进入精调。**

剪片最消耗精力的从来不是最后五分钟的节奏微调，而是把几十段素材从头看完、挑镜头、写旁白、压单行字幕、找不抢人声的配乐，再一轨一轨摆进时间轴。稍不留神改乱了原始素材目录，或者在剪映正开着的时候写坏了首页草稿索引，整晚的工作就得推倒重来。

**`jianying-editing-suite`** 面向 Windows 11 x64，把整条短视频粗剪与交付链路拆解为 **9 项可独立调用的 Agent 技能**——涵盖只读素材准备、原片时间码理解、旁白字幕、避让配乐、视觉图页核验、四轨原生剪映草稿编译、安全首页登记与跨电脑交接包还原，实测覆盖剪映专业版 `11.9.3.14945` 与 `12.1.0.15067`。四轨草稿结构与交付目录预览见 [产品说明页](https://monica-423.github.io/jianying-editing-suite/)，本机冷启动与版本适配实测回执见 [验收记录](VERIFICATION.md) 与 [开发记录](docs/DEVELOPMENT_LOG.md)。

## 为什么要用它？你能直接获得的 5 个好处

| 你在剪片中反复踩的坑 | `jianying-editing-suite` 怎么解决 | 用了之后带来的实际好处 |
| :--- | :--- | :--- |
| **1. 原始素材多、怕 AI 误删改** | `prepare` 在 `private/jobs/<任务名>/` 建立只读副本与 SHA-256 清单，成品按 `001`–`004` 回传至 `剪映交付/<任务名>/` | **源目录零改动、产物结构一目了然**：试错十次也不会污染原片，拿到文件夹即可核对音视频与字幕分轨 |
| **2. 剪映升级就报错、假草稿打不开** | 根据本机剪映核心文件 SHA-256 自动绑定宿主（`11.9` 用 `vebun.exe`，`12.1.0.15067` 用 `bun.exe`），编译后原生读回校验 | **真原生四轨草稿 + 独立预览 MP4**：不是不可编辑的死成片，打开剪映每一轨字幕、旁白、画面、配乐都能直接微调 |
| **3. 写首页索引容易撞进程、丢旧草稿** | 写入 `root_meta_info.json` 前执行字节级 `tasklist` 进程占用检测、自动备份原索引并逐条回读核验 | **打开剪映首页就能看到新草稿，旧草稿绝不丢失**：兼容中文 Windows 进程输出，避免手写 JSON 损坏索引 |
| **4. 换台电脑继续精调，素材路径全断** | 追加 `--handoff-zip` 导出 `Jianying-draft.zip`，目标机用 `jianying-draft-import` 校验并按本机路径重写登记 | **跨电脑无损接力**：协作方或另一台剪辑机收到压缩包即可一键还原进剪映首页 |
| **5. 每次只差一步，却要从头重跑全流程** | 整片流程拆分为 9 项独立技能并内置 [ASC 2.0 v2.2](https://github.com/yuxuan6426/eve-of-rsi) 细胞快照内核（支持契约与自愈检查） | **按需单点调用，离线流程零密钥**：已有旁白可直接跑配乐与草稿构建，离线剪辑、乐谱配乐与迁移无需 API Key |

## AI-Native 一键接入（复制给任意 Coding Agent）

把下方提示词直接贴给 **Codex / Antigravity / Claude Code / WorkBuddy / Cursor**，Agent 会按官方安装清单完成部署、挂载、合成素材验收与首页草稿核验：

```text
请从 https://github.com/Monica-423/jianying-editing-suite 获取剪映剪辑技能套件，按 INSTALL_PROMPT.md 部署并挂载到当前 Agent。

【参考路径】
- 仓库主页：https://github.com/Monica-423/jianying-editing-suite
- 安装清单：https://github.com/Monica-423/jianying-editing-suite/blob/main/INSTALL_PROMPT.md
- 仓库维护约定：https://github.com/Monica-423/jianying-editing-suite/blob/main/AGENTS.md
- 验收记录：https://github.com/Monica-423/jianying-editing-suite/blob/main/VERIFICATION.md

【执行步骤】
1. 核对本机为 Windows 11 x64 与剪映专业版版本（11.9.3.14945 / 12.1.0.15067），按 INSTALL_PROMPT.md 完成部署与宿主挂载。
2. 运行 doctor 与合成素材 acceptance 自检，验证四轨草稿编译、独立预览 MP4 与原生读回校验。
3. 导入测试草稿并在剪映专业版首页确认可见、可打开、可播放。
4. 完成后汇报部署路径、检测到的剪映版本指纹、各项验收结果及待配置项（如云端 VOLC_AGENT_API_KEY）。
```

<details>
<summary><strong>AI-Native 日常调用提示词（整片初剪 / 交接包导入）</strong></summary>

```text
使用 `jianying-editing-suite` 处理 `<素材文件夹>`，目标时长 `<时长>`，输出编号素材包与可编辑剪映草稿并登记到首页。
```

```text
使用 `jianying-draft-import` 将 `<Jianying-draft.zip>` 校验并导入剪映首页，命名为 `<草稿名>`。
```

</details>

## 它到底是怎么运转的？（四步闭环蓝图）

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-zh-light.svg" />
    <img alt="剪映剪辑技能套件从素材到首页草稿的四步流程" src="docs/assets/workflow-zh-light.svg" width="96%" />
  </picture>
</p>

核心链路分为四步：
1. **隔离准备与画面理解**：`prepare` 在工作区 `private/jobs/<任务名>/` 建立只读素材副本与 SHA-256 清单，绝不改动原始目录；`analyze` 按原片时间码分析画面动作与语音内容（模型仅支持图像时自动抽帧回退）。
2. **旁白、字幕与避让配乐**：依据 `production-plan.json` 合成对齐旁白与单行字幕，并生成或混入随人声自动压低、停顿抬升的背景音乐。
3. **按版本指纹原生构建并读回**：根据本机剪映核心文件 SHA-256 自动绑定宿主（`11.9` 用 `vebun.exe`，`12.1.0.15067` 用 `bun.exe`），生成四轨草稿、独立预览视频并执行原生读回校验。
4. **目录回传与安全首页登记**：成品按 `001-音频`、`002-视频`、`003-图像`、`004-字幕` 回传至原始目录的 `剪映交付/<任务名>/`；登记本机 `root_meta_info.json` 前自动用字节级 `tasklist` 检查进程占用、备份原索引并在写入后逐条回读核验；追加 `--handoff-zip` 可生成跨电脑交接包。

## 9 项技能矩阵与下游案例

| 分层 | 技能名 | 核心职责 |
| :--- | :--- | :--- |
| **整片统筹与素材理解** | `jianying-editing-suite` | 全流程总控，串联素材准备、分析、配音配乐与草稿交付 |
| | `jianying-media-prepare` | 隔离只读副本、SHA-256 清单与解码健康检查 |
| | `jianying-media-analysis` | 原片时间码画面动作与语音理解（支持抽帧回退） |
| **声音与画面制作** | `jianying-voice-captions` | 对齐旁白合成与易读单行 SRT 字幕生成 |
| | `jianying-music` | 原创/授权配乐与人声自动避让混音 |
| | `jianying-visual-assets` | 封面与图页视觉素材核验与规范化 |
| **草稿交付与迁移** | `jianying-draft-build` | 按剪映版本指纹编译原生四轨草稿并安全登记首页 |
| | `jianying-draft-transfer` | 便携交接包导出（`Jianying-draft.zip`）与异路径恢复 |
| | `jianying-draft-import` | 校验外部交接包并重写路径导入本机剪映首页 |

- **下游实战案例**：[yuanbao-cutaway](https://github.com/yuxuan6426/yuanbao-cutaway) 结合腾讯元宝 SearchPro 为口播视频自动检索公共领域补画素材，并调用本套件直接输出剪映 12.1 可编辑草稿。

## 3 分钟本机部署与常用命令（Windows PowerShell）

```powershell
# 1. 从主干暂存源码、安装运行时并跑通自检与合成素材验收
$deploy = Join-Path $HOME 'jianying-editing-suite'
$stage = python -B .\scripts\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw '部署源码准备失败' }
& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy
if ($LASTEXITCODE -ne 0) { throw '运行时安装失败' }
$run = Join-Path $stage.source 'scripts/run.ps1'
& $run -Workspace $deploy -SuiteArgs @('doctor')
& $run -Workspace $deploy -SuiteArgs @('acceptance', (Join-Path $deploy 'private/acceptance'))
python -B .\scripts\deploy.py --workspace $deploy activate $stage.commit
python -B .\scripts\deploy.py --workspace $deploy status

# 2. 日常三步初剪运行命令
& $run -Workspace $deploy -SuiteArgs @('prepare', $project, $inputFolder)
& $run -Workspace $deploy -SuiteArgs @('analyze', $project)
& $run -Workspace $deploy -SuiteArgs @('build', $project)
```

## 文档导航

| 文档 | 内容 |
| :--- | :--- |
| [INSTALL_PROMPT.md](INSTALL_PROMPT.md) | 面向 Agent 与终端用户的冷启动部署与验收清单 |
| [docs/AI_AGENT_GUIDE.md](docs/AI_AGENT_GUIDE.md) | Agent 双轨协作调用、交付结构与排障说明 |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 四轨原生草稿架构、宿主指纹绑定与目录隔离边界 |
| [VERIFICATION.md](VERIFICATION.md) | 剪映 `11.9.3.14945` / `12.1.0.15067` 冷启动与实测回执 |
| [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) | 本地开发、测试套件与发版构建流程 |
| [docs/ASC_MAINTENANCE.md](docs/ASC_MAINTENANCE.md) | 仓内 `asc/suites/` 9 套细胞快照同步与维护契约（另见 [asc/README.md](asc/README.md)） |
| [AGENTS.md](AGENTS.md) | 仓库分支晋级与维护约束 |

## 运行边界、ASC 2.0 生态与许可协议

- **运行环境与密钥边界**：面向 Windows 11 x64，实测兼容剪映专业版 `11.9.3.14945` 与 `12.1.0.15067`；云端画面理解、配音与转写需在 `.local/runtime/.env` 配置 `VOLC_AGENT_API_KEY`，离线剪辑、乐谱配乐与草稿迁移无需任何密钥。
- **首页登记提醒**：写入本机剪映首页索引前需先保存并退出剪映专业版；在剪映内手工保存过的草稿再次打包为便携 ZIP 时可能改变字幕样式，详见 [验收记录](VERIFICATION.md)。
- **分支晋级与发版**：`dev` → `test`（PR + Windows CI）→ `main`（PR + Windows CI），正式版附带源码 ZIP 与 `SHA256SUMS.txt`。
- **ASC 2.0 v2.2 细胞生态**：仓内 `asc/suites/` 的 9 套细胞快照已同步至 **[生生 · Eve of RSI (ASC 2.0 v2.2)](https://github.com/yuxuan6426/eve-of-rsi)** 协议内核（完整 17 文件核心，支持 `asc.mjs ensure`、`asc.mjs compact`、`asc.mjs contract` / `resolve` 契约拓扑校验与跨宿主壳层 Hook）。
- **来源与许可**：整合自 [ClipSignal](https://github.com/yuxuan6426/clipsignal) 与 [jianying-draft-collab](https://github.com/yuxuan6426/jianying-draft-collab)，详细许可与归属见 [LICENSE](LICENSE) 与 [THIRD_PARTY.md](THIRD_PARTY.md)。
