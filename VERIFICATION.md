# 发布验收记录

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
