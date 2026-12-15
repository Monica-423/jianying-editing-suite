# 开发记录

本文件按时间顺序汇总本仓库的里程碑变更、分支/发布身份、实测验证结果与已知范围，供维护者与 Agent 快速接续上下文。

## 2026-12-16 · 双语仓库入口与产品/ASC 维护边界

### 交付内容

- 新增中英双语 README、安装清单、仓库维护入口、Agent 双轨指南、架构说明、开发指南与 ASC 维护指南，并在语言版本顶部互链。
- 明确产品源码开发仓库、产品部署工作区与 ASC 注册工作区的职责边界。ASC 注册与实际部署继续由 ASC 工作区管理，产品仓库中的 `asc/` 只保存带提交版本的源码快照。
- 更新部署与发行文件清单，将新增英文入口纳入产品快照和源码发行包。GitHub Pages 页面文件与样式保持原样。

### 验证范围

- 文档相对链接、双语互链与部署/发行文件清单均通过静态核对；PR #21、#22 的 Windows CI 通过。Pages 手动工作流的站点检查和部署通过，线上首页返回 HTTP 200；本次没有改动 `site/` 文件。

## 2026-12-09 · v0.1.2 Windows 首装修复、首页草稿验收与静态产品发布页

### 交付内容

- **剪映原生桥接 Windows 目录占用修复与 CI 护栏**：将 `third-party/jianying-draft-collab/.../scripts/native_bridge.py` 的默认子进程工作目录改为运行时根目录 `ROOT`（显式传入 `cwd` 保持原样），消除 Windows 原生子进程占用临时请求目录导致的清理共享冲突；同步更新 `runtime-manifest.json`（含旧版 `previous_sha256`）、`skill-manifest.json` 与 `THIRD_PARTY.md`，并在顶层 `tests/test_handoff.py` 新增标准库级 `native_bridge.transport` 工作目录回归测试接入 Windows CI。
- **Windows 新设备冷启动清单与首页草稿验收**：完善 `INSTALL_PROMPT.md`、`README.md`、`docs/AI_AGENT_GUIDE.md` 与 `VERIFICATION.md`，补充短英文路径、下载续传、剪映首页四轨草稿导入播放验收，以及在安装清单、README 与产品发布页注明首次冷启动安装约需 20M 累计 token（建议选用合适模型或预留充足额度，支持分段续装）。
- **零依赖静态产品发布页与 GitHub Pages 自动部署**：新增 `site/`（纯黑白极简、移动端优先的一句话接入器、四轨可编辑草稿交互预览与 9 技能入口）、`.github/workflows/pages.yml` 与 `tests/test_site.py`，并将 `scripts/release.py` 升版至 `0.1.2`。

### 验证范围

- 顶层 23 项单元测试、上游 `test_native_bridge.py` 20 项测试、`site/app.js` 语法检查与 `scripts/release.py`（161 个受管文件）哈希校验均通过；Windows 11 x64 + 剪映专业版 11.9.3.14945 新设备冷启动与首页播放实测记录见 [VERIFICATION.md](../VERIFICATION.md)。

---

## 2026-12-08 · v0.1.1 文档体系、AI-Native 入口与多端部署升级

### 交付内容

- **文档体系中文化与结构重构**：将 `docs/` 四篇开发文档、`README.md`、`INSTALL_PROMPT.md`、`AGENTS.md`、`VERIFICATION.md` 及 9 个 `skills/*/SKILL.md` 统一为简体中文，围绕能力交付、执行契约与集中适用范围重构内容。
- **AI-Native 一句话接入与双轨 Agent 入口**：在 `README.md` 置顶面向任意主流 Agent 的接入与日常调用双句卡片，默认工作区改为通用 `$HOME\jianying-editing-suite`；升级 `INSTALL_PROMPT.md` 为可执行安装验收清单；精简 `AGENTS.md` 为根部维护路由；将 `docs/AI_AGENT_GUIDE.md` 重构为「使用型 Agent」与「维护型 Agent」双轨手册。
- **多端 Agent 技能挂载与打包同步**：在 `scripts/deploy.py` 的 `PUBLIC_PATHS` 中补齐 `"docs"`，修复部署快照文档断链；扩展客户端检测与 `--client` 筛选（支持通用 `agents` 及 `codex`、`claude`、`cursor`、`workbuddy`、`antigravity`），并在 `deployment.json` 持久化 `clients` 清单（兼容旧版回执）。
- **版本与测试扩展**：`scripts/release.py` 升版至 `0.1.1`；`tests/test_deploy.py` 扩展至 7 项测试，覆盖 `docs` 快照导出、多端自动检测、`--client` 筛选与旧回执兼容。

### 验证范围

- 本版本聚焦文档、技能正文与部署脚本升级，剪映原生编解码器及 `third-party/` 锁定运行时保持 `v0.1.0` 基线不变。
- 具体顶层单元测试结果、发行包校验与 Windows CI 实测记录见 [VERIFICATION.md](../VERIFICATION.md) 与 `v0.1.1` GitHub Release 说明。

---

## 2026-12-08 · v0.1.0 首个稳定版与工作区交付能力

### 交付内容

- **`prepare`**：将源视频复制到 `private/jobs/<任务名>/sources/`，完成哈希核验与解码，记录原始输入目录并生成时码采样证据。
- **`build`**：将编号 `剪映导入包/` 与可编辑 `剪映草稿/` 原子回传至 `<原始输入目录>/剪映交付/<任务名>/`，支持按需追加 `--handoff-zip` 生成 `Jianying-draft.zip`。
- **`import-draft`**：校验便携草稿 ZIP 与素材哈希，重连本地媒体路径，通过原生桥接读回校验后登记到本机剪映草稿索引。
- **Windows CI**：建立 `.github/workflows/windows.yml`，在推送与 PR（含转为 Ready for Review）时自动运行顶层单测与源码发行包校验。

### 分支与发布身份

| 引用 | 提交 | 说明 |
| --- | --- | --- |
| `dev` | `1f30559` | 集成开发源码与 `v0.1.0` 验收记录 |
| `test` | `7b90466` | 经 Windows CI 验证的候选分支 |
| `main` | `4c01b5f` | `v0.1.0` 稳定基线 |
| `v0.1.0` | 标记于 `4c01b5f` | 首个公开源码发行版（157 个受管文件） |

Windows Actions 运行 [47997491745](https://github.com/Monica-423/jianying-editing-suite/actions/runs/47997491745) 在 `main` 上通过全部单元测试与发行包检查；发布的 GitHub Release 源码 ZIP 回下载后与 `SHA256SUMS.txt` 逐字节一致。

### 本地验收记录

- 顶层单元测试 14 项全部通过（含修复 Windows 临时短路径未归一化导致的路径比较问题）。
- 隔离部署区 `doctor` 与本地 `smoke` 通过（离线合成模式，仅检验本地流程）。
- 合成视频 `prepare` 通过，项目副本哈希与源记录一致。
- 已验收交接 ZIP 在隔离草稿根经 `import-draft` 恢复与原生读回通过，验证 4 轨、4 片段、3 处本地素材引用及登记草稿 ID。

### 已知范围

- 在剪映专业版 11.9.3.14945 编辑器内手工保存后的草稿再次封装为便携 ZIP 时，可能改变字幕描边或布局，详见 [VERIFICATION.md](../VERIFICATION.md)。
- `v0.1.0` 该轮隔离验收聚焦原生读回与本机异路径恢复；跨设备恢复验收排入后续版本计划。

---

## 记录规范

当改动影响受支持工作流、多端部署契约、版本发布或重要验证结论时，在文首新增带日期的里程碑节，依次记录交付内容、分支/版本身份、可复现的验证证据与适用范围。
