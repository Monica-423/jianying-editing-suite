---
name: jianying-media-analysis
description: "用 Agent Plan 理解已准备的剪映视频时序和画面动作，转写原声并输出可追踪到原素材的剪辑证据。"
---

# 剪映素材分析

从本技能目录的上两级定位源码根，按 [README](../../README.md) 使用 `scripts/run.ps1` 和所选工作区。项目需要来自 `prepare` 的 `sources.json`。

```powershell
& $run -Workspace $workspace -SuiteArgs @('analyze', $project)
```

此命令通过套件调用 Agent Plan。建议在运行时 `.env` 配置 `VOLC_AGENT_API_KEY`，并把 `VIDEO_MODEL` 设为支持视频输入的模型；省略该项时沿用 `VISION_MODEL`。套件先按原片时码把视频分段并转码，再优先提交视频片段分析场景、动作顺序、镜头运动和剪辑区间。若模型拒绝视频输入，套件从原片对应时段提取关键帧并逐张标注原片时码后交给 Agent Plan 视觉接口。先前成功分析的窗口会保留。该流程不要求调用此技能的 harness 模型支持视觉输入。

检查 `engineering/analysis/analysis.json` 中的媒体 SHA-256、`video_understanding.mode`、视频分析文本、每段原片时间范围和 ASR 片段偏移。时序帧后备会列明帧文件及时间码。每条分析依据原片画面，区分可见事实和待核推断。网络、鉴权或响应解析失败时查看 `engineering/analysis/` 中的 `.pending.json`，先对照服务端回执再处理，避免重复提交未决的付费请求。
