# 发布验收记录

## v0.1.4 增量验证（Windows 剪映专业版 12.1.0.15067 适配）

本版本同步本地 `jianying-draft-collab` 针对 Windows AMD64 **剪映专业版 `12.1.0.15067`** 的完整适配与首页登记加固：
- 在 `native-runtime-profiles.json` 中新增 `12.1.0.15067` 指纹档案（绑定安装自带 `bun.exe` 宿主与 5 个核心可执行/动态库 SHA-256），同时保持旧版 `11.7.0.14652` / `11.9.3.14945` 的 `vebun.exe` 兼容与 `JY_APP_OVERRIDE` 进程级覆写。
- 修复中文 Windows 环境下 `tasklist` 控制台代码页输出导致的解码异常（改为字节匹配 `b'jianyingpro.exe'`）。
- 强化 `draft_backend.install`：增加 `draft_id` 唯一性检查、写入 `draft_root_path` / `tm_draft_create` / `tm_draft_modified` / `draft_is_invisible` / `draft_cover`，并在写回 `root_meta_info.json` 后执行逐条回读校验与原索引备份留证。
- 实测 2026-12-27 已在 Windows AMD64 剪映专业版 `12.1.0.15067` 完成新草稿再封装、原生读回、首页登记与客户端首页可见性验收。

---

## v0.1.2 增量验证

本版本合入 GitHub Pages 零依赖静态产品发布页、Windows 原生桥接默认工作目录修复（消除临时请求目录共享冲突）、新设备冷启动与剪映首页草稿验收流程，以及首次安装约需 20M 累计 token 的额度提示。

| 检查 | 结果 |
| --- | --- |
| 顶层单元测试 | 23 项全部通过（`test_handoff.py` 10 项、`test_deploy.py` 7 项、`test_site.py` 4 项、`test_analysis.py` 2 项），含 `native_bridge.transport` 默认工作目录脱离临时请求目录与显式 `cwd` 保持的回归校验，以及静态站点资源完整性检查。 |
| 上游原生桥接回归 | `test_native_bridge.py` 20 项通过；PR #14 阶段隔离运行时 92 项测试中 89 项通过、3 项跳过。 |
| 静态页与发行归档 | `node --check site/app.js` 语法通过；`scripts/release.py` 构建 `jianying-editing-suite-v0.1.2-source.zip` 与 `SHA256SUMS.txt`，校验 161 个受管文件与上游锁定清单哈希一致。 |
| Windows CI、Pages 与发布核验 | 经 `dev -> test -> main` PR 触发 `windows-2025` runner 执行单元测试与发行归档检查，主分支自动完成 GitHub Pages 部署；GitHub Release 下载件与 `SHA256SUMS.txt` 逐字节核对记录在 `v0.1.2` Release 说明中。 |

---

## 新设备冷启动实测

在 Windows 11 x64 和剪映专业版 11.9.3.14945 上，从上游提交 `2615c93` 开始安装。工作区采用短英文路径 `D:\JES\app`。锁定归档通过 SHA-256 校验，发生下载中断后复用已验证缓存继续安装。

- 合成草稿创建时，剪映子进程占用请求临时目录，Python 清理目录时返回 Windows 共享冲突。桥接改用运行时目录作为默认工作目录，显式传入的工作目录仍按调用方参数处理。修复后的部署通过工具自检、原生探测和合成验收。
- 合成验收生成 12 秒预览并完成解码。草稿原生读回通过，包含 4 条轨道、4 个片段和 3 个本地素材引用。交接 ZIP 在异路径恢复后通过原生读回和隔离索引登记。
- 使用同一交接 ZIP 导入剪映实际草稿根，登记回执为 `registered: true`、`native_read: passed`。使用者随后打开剪映并确认验收完成。

| Codex 会话阶段 | 累计计入的 token |
| --- | ---: |
| 安装、下载续传、原生排障及合成验收 | 20,630,062 |
| 补做实际剪映首页登记 | 3,467,105 |
| 合计 | 24,097,167 |

数据来自本次 Codex 会话的本地累计记录，包含 20,624,587 缓存输入、3,443,910 未缓存输入和 28,670 输出。样本含中断恢复、重复模型请求及排障，安装时的额度准备可参考[安装清单](INSTALL_PROMPT.md#agent-额度)。

## v0.1.1 增量验证

本版本聚焦文档体系中文化、AI-Native 一句话入口、`skills/*/SKILL.md` 契约梳理以及 `scripts/deploy.py` 多端客户端挂载与 `docs` 快照同步，剪映原生编解码器与 `third-party/` 上游锁定运行时沿用 `v0.1.0` 已验收基线。

| 检查 | 结果 |
| --- | --- |
| 顶层单元测试 | 18 项全部通过（`test_handoff.py` 9 项、`test_analysis.py` 2 项、`test_deploy.py` 7 项），覆盖 `docs` 快照导出、`.agents`/`.codex`/`.claude`/`.cursor`/`.workbuddy`/`.gemini/config` 多端检测、`--client` 定向筛选与旧版 `deployment.json` 兼容。 |
| 发行源码归档 | `scripts/release.py` 构建 `jianying-editing-suite-v0.1.1-source.zip` 与 `SHA256SUMS.txt`，校验 161 个受管文件与上游锁定清单哈希一致。 |
| Windows CI 与发布核验 | 经 `dev -> test -> main` PR 触发 `windows-2025` runner 执行单元测试与发行归档检查；GitHub Release 下载件与 `SHA256SUMS.txt` 逐字节核对记录在 `v0.1.1` Release 说明中。 |

---

## v0.1.0 全量发布验收

验收环境为 Windows、剪映专业版 11.9.3.14945，采用合成视频、合成语音、原创测试配乐与测试字幕。

| 检查 | 结果 |
| --- | --- |
| 安装与技能发现 | 从锁定缓存安装运行时并通过工具检查；Windows 启用 `core.autocrlf=true` 检出时依赖文件仍通过 SHA-256 校验；Codex App Server 正确识别 `jianying-editing-suite`。 |
| 离线剪辑 | 12 秒合成预览通过完整解码；原生探测通过创建、读回、视频、音频、文本与独立副本操作。 |
| Agent Plan 联测 | 同一 12 秒合成项目完成语音转写、画面分析、中文旁白合成、字幕编排、乐谱配乐与预览构建；另用 3 秒向右运动合成短片调用 Agent Plan 视频输入，返回向右运动及 0–3 秒区间（回执模式 `agent_plan_video`），生成草稿含 4 轨、5 片段与 3 处本地素材引用。 |
| 剪映首页、编辑与导出 | 在本地草稿打开项目并播放至 12 秒结束；修改首条字幕、保存并重开后修改保留；导出 1920 × 1080 MP4（H.264 + AAC）通过完整解码。 |
| 套件草稿封装与异路径恢复 | 原素材路径移走后，公开合成样例恢复至新路径并通过原生读回，保留 4 轨、4 片段与 3 处本地素材引用。 |
| 工作区交付与草稿导入 | 隔离工作区通过 `doctor` 与本地 `smoke`；合成视频经 `prepare` 生成 `private/jobs/` 工作副本且 SHA-256 与输入目录回执准确；交接 ZIP 经 `import-draft` 恢复至隔离草稿根并通过原生读回与索引校验。 |
| 自动回归 | 顶层 14 项与隔离运行时 92 项测试通过，覆盖视频直传与时序帧回退、结构化场景时码校验、云端视频验收、缺失/篡改素材拦截、安全解压路径、异路径恢复、重复登记、并发索引保护与不可解码报错。 |
| Windows CI 与发行校验 | GitHub Actions `windows-2025` runner 通过 14 项测试与 `scripts/release.py out`（157 个受管文件），GitHub Release 源码 ZIP 回下载与 `SHA256SUMS.txt` 一致。 |

### 已知范围与平台限制

- **剪映手工保存后的再封装限制**：剪映专业版 11.9.3.14945 在编辑器内手工保存草稿后，会产生当前便携 ZIP 编解码器尚无法无损转换的扩展内容；原生蓝图可读回修改后的字幕与时码，但重建可能改变字幕描边与布局。
- **跨设备恢复范围**：现有实测覆盖本机异路径恢复，跨设备恢复验收排入后续版本计划。
