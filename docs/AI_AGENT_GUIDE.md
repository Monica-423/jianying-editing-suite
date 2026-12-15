# Agent 双轨指南

[English](AI_AGENT_GUIDE.en.md)

本指南分为两条工作轨道：前半部分面向**执行剪辑与草稿任务的 Agent**，后半部分面向**接手维护与发布本仓库的 Agent**。

---

## 面向使用型 Agent

### 1. 定位工作区与运行脚本

- **已部署环境**：读取部署工作区（默认 `$HOME\jianying-editing-suite`）的 `deployment.json`，通过其中的 `source` 字段拼接该版本的源码根，并使用 `Join-Path $source 'scripts/run.ps1'`，调用时始终传入 `-Workspace $workspace`。
- **开发调试环境**：将 `$workspace` 设为本仓库根目录，使用 `scripts/run.ps1 -Workspace $workspace`（也可通过 `-RuntimeRoot` 复用其他工作区的 `.local/runtime`）。

### 2. 任务到技能路由表

执行任务前读取对应技能的 `SKILL.md` 获取完整命令与参数契约：

| 用户意图 | 首选技能 | 核心入口 |
| --- | --- | --- |
| 从原始素材到可编辑草稿全链路制作 | [jianying-editing-suite](../skills/jianying-editing-suite/SKILL.md) | 依次串联准备、分析、编排、构建与登记 |
| 素材哈希校验、解码与抽帧采样 | [jianying-media-prepare](../skills/jianying-media-prepare/SKILL.md) | `run.ps1 -SuiteArgs @('prepare', ...)` |
| 原片画面动作理解与原声转写 | [jianying-media-analysis](../skills/jianying-media-analysis/SKILL.md) | `run.ps1 -SuiteArgs @('analyze', $project)` |
| 旁白组装、云端合成与字幕对齐 | [jianying-voice-captions](../skills/jianying-voice-captions/SKILL.md) | `run.ps1 -Tool voice -SuiteArgs @(...)` |
| 原创谱面配乐、授权音频与旁白避让混音 | [jianying-music](../skills/jianying-music/SKILL.md) | `run.ps1 -Tool music -SuiteArgs @(...)` |
| 图页、封面与截图来源清单及哈希审核 | [jianying-visual-assets](../skills/jianying-visual-assets/SKILL.md) | `run.ps1 -Tool video -SuiteArgs @('audit-images', ...)` |
| 构建编号素材包、草稿与首页登记 | [jianying-draft-build](../skills/jianying-draft-build/SKILL.md) | `run.ps1 -SuiteArgs @('build', $project)` |
| 封装已有草稿与隔离路径恢复 | [jianying-draft-transfer](../skills/jianying-draft-transfer/SKILL.md) | `pack` / `restore` |
| 校验并导入草稿交接 ZIP 到首页 | [jianying-draft-import](../skills/jianying-draft-import/SKILL.md) | `import-draft` |

### 3. 项目目录与状态契约

| 路径 | 作用与读取时机 |
| --- | --- |
| `private/jobs/<任务名>/sources/` | `prepare` 复制的源素材副本，后续分析与构建统一读取此处 |
| `private/jobs/<任务名>/sources.json` | 源视频哈希、时长、原始路径与交付回传目录映射 |
| `private/jobs/<任务名>/state.json` | 任务阶段（`prepared` / `built` / `registered`）与交付/登记汇总 |
| `private/jobs/<任务名>/engineering/analysis/analysis.json` | 原片时间码视频理解（`agent_plan_video` 或 `agent_plan_timed_frames`）与 ASR 转写证据 |
| `private/jobs/<任务名>/engineering/registration.json` | 草稿登记回执与剪映界面观察状态（经 `record-ui` 写入用户实测结果） |
| `<原始输入目录>/剪映交付/<任务名>/` | 交付给用户的 `剪映导入包/`、`剪映草稿/` 与按需生成的 `Jianying-draft.zip` |

### 4. 执行前置条件

- 首次部署或剪映更新后，先运行 `doctor`、原生 `probe` 与合成 `acceptance`。首次安装还需将合成草稿通过 `pack` 和 `import-draft` 登记到实际草稿根，并核对首页卡片和播放。工作区续装步骤与 Agent 额度建议见[安装清单](../INSTALL_PROMPT.md)。
- 需要视频理解、语音转写或云端旁白时，先确认运行时 `.env` 已配置 `VOLC_AGENT_API_KEY`。
- 向剪映首页写入索引（`build` 自动登记或 `import-draft`）前，确认用户已保存并退出剪映专业版。重新打开剪映确认首页卡片与播放。有套件项目关联时可使用 `record-ui` 记录结果，独立验收时将结果写入验收汇报。

---

## 面向维护型 Agent

### 1. 接手仓库的标准顺序

1. 读取根目录 [AGENTS.md](../AGENTS.md)、[ARCHITECTURE.md](ARCHITECTURE.md) 与 [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md)，确认当前分支基线、最新发行标签与已知限制。
2. 核对 `git status` 与分支状态（日常改动在 `dev` 分支进行），保留既有工作区修改。
3. 修改前先阅读对应实现源码（`src/`、`scripts/`）与关联测试（`tests/`），确保文档、命令契约与代码一致。

### 2. 变更类型与必跑校验矩阵

| 变更范围 | 同步要求 | 必跑验证 |
| --- | --- | --- |
| `src/suite.py`、`src/portable.py` | 同步受影响技能说明与命令行示例 | `unittest` 对应模块 + 全量 `tests/` |
| `src/analyze.py` | 同步 `jianying-media-analysis` 与 `README.md` | `test_analysis.py` + 全量 `tests/` |
| `scripts/deploy.py` | 同步 `README.md`、`INSTALL_PROMPT.md`、`docs/ARCHITECTURE.md` | `test_deploy.py`（含 `stage` 实测）+ 全量 `tests/` |
| 增删公开文件或 `docs/` | 同步 `scripts/deploy.py` 的 `PUBLIC_PATHS` 与 `scripts/release.py` 的 `PUBLIC` | `test_deploy.py` + `scripts/release.py <空目录>` |
| `skills/*/SKILL.md` | 核对 YAML frontmatter 的 `name` 与目录名一致及相对链接有效 | `test_deploy.py` + `scripts/release.py <空目录>` |
| `third-party/` 受管运行时 | 更新 `runtime-manifest.json`、`skill-manifest.json` 哈希与字节数，补充 `THIRD_PARTY.md` | 运行时 92 项测试 + 顶层 `tests/` + `scripts/release.py <空目录>` |

### 3. 验证口径与日志更新

- 自动化单测、发行包校验、原生桥接读回与剪映桌面界面播放属于不同层级的证据，在验收记录与交付说明中按实测层级准确标注。
- 涉及工作流契约变更、版本发布或重要验证更新时，在 [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md) 追加带日期的简洁条目，记录分支/版本标识、核心变化、可复现校验结果与已知范围。
- 涉及原生剪映写入的改动，先在隔离草稿根目录验证原生读回，确认无误后再触及默认草稿索引。
