# 仓库维护入口（AGENTS.md）

[English](AGENTS.en.md)

本仓库提供 Windows 11 x64 剪映全链路编辑技能套件，包含套件编排层、多端部署工具、9 个 Agent Skills 与哈希锁定的上游运行时快照。

## 源码主权

| 路径 | 职责 |
| --- | --- |
| `src/` | 套件主控（`suite.py`）、视频与语音分析（`analyze.py`）、便携草稿编解码（`portable.py`） |
| `skills/*/SKILL.md` | 9 个面向 Agent 的可独立调用技能定义，命令与交付契约须与 `src/` 一致 |
| `scripts/` | 运行入口（`run.ps1`）、运行时安装（`setup.ps1`）、多端快照部署（`deploy.py`）与发行打包（`release.py`） |
| `docs/` | 面向用户、Agent 与维护者的中英双语入口文档 |
| `site/` | 零依赖静态产品发布页（经 `.github/workflows/pages.yml` 发布至 GitHub Pages，受 `tests/test_site.py` 校验） |
| `third-party/jianying-draft-collab/` | 哈希锁定的上游剪映运行时快照，受 `runtime-manifest.json` 与 `skill-manifest.json` 校验 |

## 高频校验命令

```powershell
# 顶层单元测试（覆盖草稿交接、视频分析与多端部署）
python -B -m unittest discover -s tests -v

# 公开源码发行包构建与第三方清单 SHA-256 校验（目标须为空目录）
python -B scripts/release.py <空输出目录>
```

开发态运行或调试套件时，通过 `scripts/run.ps1 -Workspace <目录>` 指定开发仓库或独立部署区；调试开发版直接读取本仓库 `skills/<技能名>/SKILL.md`。

## 工作区与变更约定

- **公开边界**：Git 仅跟踪公开源码、文档与合成样例；`.env`、`.local/`、`private/`、`out/`、真实用户素材与草稿统一留在本地忽略目录。
- **任务与交付流**：源素材副本与中间产物留在工作区 `private/jobs/<任务名>/`，成品回传原始输入目录的 `剪映交付/<任务名>/`；草稿迁移先保全原稿并在隔离路径完成原生读回验证。
- **清单双同步**：增删公开文件或文档时，同步更新 `scripts/deploy.py` 的 `PUBLIC_PATHS` 与 `scripts/release.py` 的 `PUBLIC`；修改 `third-party/` 受管文件时，同步更新 `runtime-manifest.json` 与 `skill-manifest.json` 的摘要、字节数及 `THIRD_PARTY.md` 来源说明，并执行运行时回归测试。
- **ASC 2.0 套件快照**：九个 Jianying ASC 套件以注册工作区的 `registry.json` 为来源，提交并通过各自 `audit` 后运行 `scripts/sync_asc_suites.py --workspace-root <ASC工作区>` 更新 `asc/`。产品源码发行 ZIP 包含完整 ASC 源码快照。产品用户部署与 ASC 套件注册部署使用各自入口，维护步骤见 `docs/ASC_MAINTENANCE.md`。

## 分支与发布流

1. 在 `dev` 完成改动并通过本地单测与 `scripts/release.py` 校验后推送。
2. 经 PR 将 `dev` 合入受保护的 `test`，等待 Windows CI 通过后经 PR 合入受保护的 `main`。
3. 正式版本在 `main` 打 `vMAJOR.MINOR.PATCH` 标签并上传 `scripts/release.py` 产物至 GitHub Release，回下载源码 ZIP 核对 `SHA256SUMS.txt` 一致。

## 按需查阅

- 首次接入与一句话安装：[INSTALL_PROMPT.md](INSTALL_PROMPT.md)
- 使用型与维护型 Agent 详细规程：[docs/AI_AGENT_GUIDE.md](docs/AI_AGENT_GUIDE.md)
- 模块架构、数据流与持久化状态：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 本地开发、测试矩阵与发布 SOP：[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- 版本里程碑与验收基线：[docs/DEVELOPMENT_LOG.md](docs/DEVELOPMENT_LOG.md) · [VERIFICATION.md](VERIFICATION.md)
