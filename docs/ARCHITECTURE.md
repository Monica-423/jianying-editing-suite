# 架构说明

[English](ARCHITECTURE.en.md)

## 运行时边界

本仓库由套件编排层、多端部署与发行脚本、9 个 Agent Skills、顶层测试、合成样例，以及哈希锁定的上游运行时快照组成。上游运行时固定存放在 `third-party/jianying-draft-collab/skills/jianying-draft-collab/`，受内部的 `runtime-manifest.json` 与外层的 `skill-manifest.json` 双重完整性校验。

命令调用链为 `scripts/run.ps1` -> `src/suite.py` -> `third-party/.../assets/runtime/scripts/`：

- **`scripts/run.ps1`**：解析目标工作区的 `.local/runtime/runtime-config.json`，定位锁定 Python 与 FFmpeg，注入当前进程所需环境变量后转发至套件 CLI（`-Tool suite`）或专项工具（`video` / `voice` / `music` / `draft` / `env`）。
- **`src/suite.py`**：统筹素材准备、视频分析、构建交付、草稿登记、便携封装、异路径恢复与界面验收回执更新。
- **锁定运行时**：负责视频渲染、旁白合成与对齐、乐谱配乐与混音、视觉接口适配及剪映原生能力桥接。

## 隔离部署与多端技能挂载

`scripts/deploy.py` 将指定 Git 提交的 `PUBLIC_PATHS` 导出为只读快照 `releases/<commit>/`，放置在独立部署工作区中（默认 `$HOME\jianying-editing-suite`），与 `.local/runtime/` 和 `private/` 协同运行。

执行 `deploy.py activate <commit>` 时，脚本在各客户端技能目录写入轻量转发 `SKILL.md`，并将当前激活的 `commit`、`source`、`skills` 和 `clients` 原子写入 `deployment.json`：

- 默认始终挂载 `~/.agents/skills/`（通用 Agent Skills 标准目录）。
- 自动检测并挂载本机已安装的 `~/.codex/skills/`、`~/.claude/skills/`、`~/.cursor/skills/`、`~/.workbuddy/skills/` 与 `~/.gemini/config/skills/`。
- 支持通过 `--client` 指定客户端子集；`deploy.py status` 按 `deployment.json` 中记录的 `clients` 核验挂载一致性，并在读取不含 `clients` 字段的旧版 `schema: 1` 回执时自动回退至本机目录检测。

## 项目数据流

```mermaid
flowchart LR
    Input["原始素材目录"] --> Prepare["prepare"]
    Prepare --> Sources["private/jobs/<任务名>/sources/"]
    Sources --> Analyze["analyze · 原片时间码画面与语音证据"]
    Analyze --> Plan["production-plan.json"]
    Plan --> Build["build · 预览与可编辑草稿"]
    Build --> Engineering["engineering/ · 缓存与回执"]
    Build --> Delivery["delivery/ · 编号素材包"]
    Delivery --> Return["原始素材目录/剪映交付/<任务名>/"]
    Build --> Register["剪映草稿根与索引"]
    Zip["交接 ZIP"] --> Import["import-draft"]
    Import --> Register
```

1. **`prepare`**：将源视频复制到 `private/jobs/<任务名>/sources/`，计算 SHA-256 并完成解码检查，在 `sources.json` 记录原始路径与回传目录。
2. **`analyze`**：按 30 秒窗口切分源片，优先经 Agent Plan 视频接口分析画面动作与镜头运动；遇到仅支持图像的模型时自动抽取带原片时间码的关键帧完成视觉分析，并同步执行 30 秒分片原声转写，生成 `engineering/analysis/analysis.json`。
3. **`build`**：按 `production-plan.json` 完成旁白、配乐、预览渲染与草稿装配，将清理掉本机绝对路径的 `剪映导入包/` 与已重连素材的 `剪映草稿/` 原子发布至 `<原始输入目录>/剪映交付/<任务名>/`，在剪映已退出时写入首页索引并记录 `engineering/registration.json`。追加 `--handoff-zip` 时同步输出便携交接包 `Jianying-draft.zip`。
4. **`pack` / `restore` / `import-draft`**：`pack` 校验时间线与媒体引用并生成带 SHA-256 清单的便携 ZIP；`restore` 与 `import-draft` 校验清单、安全解压、按目标位置重写路径并通过原生桥接读回校验，按需原子更新 `root_meta_info.json` 索引。

## 仓库模块地图

| 路径 | 职责 |
| --- | --- |
| `src/suite.py` | 套件 CLI 编排、工作区校验、原子交付、草稿恢复/登记与 UI 验收回执 |
| `src/analyze.py` | 按原片时间码分片的视频/时序帧理解、结构化场景时间校验与 ASR 调度 |
| `src/portable.py` | 便携草稿 ZIP 清单校验、路径安全检查、媒体重写与确定性草稿 ID 生成 |
| `scripts/run.ps1`、`scripts/setup.ps1` | 工作区运行时环境切换、命令分发与依赖安装 |
| `scripts/deploy.py` | 提交快照暂存、多端 Agent 技能转发挂载与部署状态校验 |
| `scripts/release.py` | 公开文件集校验、上游清单 SHA-256 核对、源码 ZIP 与 `SHA256SUMS.txt` 构建 |
| `skills/*/SKILL.md` | 9 个面向 Agent 的渐进披露工作流定义 |
| `docs/` | Agent 双轨指南、架构说明、开发指南与开发记录 |
| `site/`、`.github/workflows/pages.yml` | GitHub Pages 静态产品发布页（一句话接入器、交付工作台预览、9 技能路由器）与自动发布流 |
| `tests/` | 草稿交接（`test_handoff.py`）、视频分析（`test_analysis.py`）、多端部署（`test_deploy.py`）与站点校验（`test_site.py`）回归测试 |
| `examples/` | 合成剪辑计划与视觉素材清单示例 |
| `third-party/.../scripts/video.py` | 上游素材准备、计划校验、预览合成、导入包与草稿构建 |
| `third-party/.../scripts/pipeline.py` | 运行时配置加载、TTS/ASR 调度与字幕对齐 |
| `third-party/.../scripts/native_runtime.py`、`native_bridge.py` | 剪映安装探测、能力检查、原生读回与草稿操作 |
| `third-party/.../scripts/music*.py` | 乐谱渲染、旁白避让混音与响度回执 |
| `third-party/.../scripts/vision.py`、`visual_assets.py` | 视觉/视频接口适配、图页审核与来源校验 |

## 持久化状态与完整性机制

- **任务状态**：`state.json` 与 `sources.json` 记录任务阶段和源素材映射；`engineering/` 保存分析证据、中间音频、待确认云请求（`.pending`）及登记回执（`registration.json`）。`record-ui` 将用户在剪映界面中实测的首页卡片与播放结果独立写入回执，与自动原生读回状态明确区分。
- **源码完整性**：`scripts/release.py` 在构建源码包前校验 `third-party/jianying-draft-collab/skill-manifest.json` 中全部文件的 SHA-256，并在压缩完成后回读 ZIP 内每个成员逐一比对哈希。
